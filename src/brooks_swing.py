"""
brooks_swing.py — Brooks Price Action Swing Trading Decision Tool

配置:
  总资金: 4000 USDT
  单笔止损: 40 USDT (1.0%)
  风格: Swing only (不做 scalp)
  TF: 4h 主, 1h 确认

四个高胜率 Brooks swing setup:
  1. Failed BO + Reversal      (TR 假突破反转, 60%+ 胜率)
  2. 2nd Entry MTR at Climax   (Climax 后 2nd 反转, 65%+ 胜率)
  3. Wedge Reversal            (3-push 楔形反转, 60%+ 胜率)
  4. HL DB / LH DT             (趋势内 PB 完成形态, 55%+ 胜率)

用法:
  python brooks_swing.py BTC/USDT:USDT          # 默认 4h
  python brooks_swing.py BTC/USDT:USDT --tf 1h
  python brooks_swing.py --from-csv bars.csv    # 离线测试
  python brooks_swing.py --plan 74766 74450 75300 75800 long  # 直接算仓位
"""

import argparse
import csv
import math
import os
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional, Tuple

# ============================================================
# 配置
# ============================================================
TOTAL_CAPITAL_USDT = 4000.0
RISK_PER_TRADE_USDT = 40.0          # 每笔固定止损金额
MIN_RR_T1 = 1.5                     # T1 最低 R:R
MIN_STOP_PCT = 0.002                # 最小止损距离 0.2% (15m 上略放宽, scalp 防线)
MAX_STOP_PCT = 0.04                 # 最大止损距离 4% (超过此放弃)
SWING_TFS = ('15m', '30m', '1h', '2h', '4h', '6h', '12h', '1d')
# 15m swing = 持仓 1-8h, 4-32 bars, 仍属 swing 不属 scalp
# scalp = 1-3 bars 进出, 我们靠 MIN_STOP_PCT 和 MIN_RR_T1 过滤

# ============================================================
# Bar 分类 (Brooks 体系)
# ============================================================

class BarType(Enum):
    STRONG_BULL = "强阳"     # bull, body>50%, close in top 25%
    STRONG_BEAR = "强阴"
    BULL = "阳"              # bull, body>30%
    BEAR = "阴"
    DOJI = "十字"            # body < 25% range
    INSIDE = "孕线"          # high<prev_high, low>prev_low
    OUTSIDE = "包线"         # high>prev_high, low<prev_low

@dataclass
class Bar:
    ts: int       # epoch ms
    o: float
    h: float
    l: float
    c: float
    v: float
    idx: int = 0  # bar 序号

    @property
    def body(self) -> float:
        return abs(self.c - self.o)

    @property
    def range(self) -> float:
        return self.h - self.l

    @property
    def body_pct(self) -> float:
        return self.body / self.range if self.range > 0 else 0

    @property
    def upper_wick(self) -> float:
        return self.h - max(self.o, self.c)

    @property
    def lower_wick(self) -> float:
        return min(self.o, self.c) - self.l

    @property
    def is_bull(self) -> bool:
        return self.c > self.o

    @property
    def is_bear(self) -> bool:
        return self.c < self.o

    @property
    def close_in_top_quarter(self) -> bool:
        return self.range > 0 and (self.c - self.l) / self.range > 0.75

    @property
    def close_in_bottom_quarter(self) -> bool:
        return self.range > 0 and (self.h - self.c) / self.range > 0.75

    def classify(self, prev: Optional['Bar'] = None) -> BarType:
        if prev:
            if self.h <= prev.h and self.l >= prev.l:
                return BarType.INSIDE
            if self.h > prev.h and self.l < prev.l:
                return BarType.OUTSIDE
        if self.body_pct < 0.25:
            return BarType.DOJI
        if self.is_bull:
            return BarType.STRONG_BULL if self.close_in_top_quarter and self.body_pct > 0.5 else BarType.BULL
        if self.is_bear:
            return BarType.STRONG_BEAR if self.close_in_bottom_quarter and self.body_pct > 0.5 else BarType.BEAR
        return BarType.DOJI


# ============================================================
# 趋势检测 (基于 EMA + swing high/low)
# ============================================================

def ema(values: List[float], period: int) -> List[float]:
    if not values:
        return []
    k = 2.0 / (period + 1)
    out = [values[0]]
    for v in values[1:]:
        out.append(v * k + out[-1] * (1 - k))
    return out

def atr(bars: List[Bar], period: int = 14) -> List[float]:
    if not bars:
        return []
    trs = [bars[0].range]
    for i in range(1, len(bars)):
        tr = max(
            bars[i].h - bars[i].l,
            abs(bars[i].h - bars[i - 1].c),
            abs(bars[i].l - bars[i - 1].c),
        )
        trs.append(tr)
    return ema(trs, period)


class TrendState(Enum):
    BULL = "多头"
    BEAR = "空头"
    TR = "震荡"
    UNKNOWN = "未明"


def detect_trend(bars: List[Bar], ema20: List[float], lookback: int = 30) -> TrendState:
    """简化版趋势判定: 看最近 N bar 与 EMA 的关系 + swing 结构"""
    if len(bars) < lookback:
        return TrendState.UNKNOWN
    recent = bars[-lookback:]
    e_recent = ema20[-lookback:]
    above = sum(1 for b, e in zip(recent, e_recent) if b.c > e)
    below = lookback - above
    slope = (e_recent[-1] - e_recent[0]) / e_recent[0]
    if above > lookback * 0.7 and slope > 0.005:
        return TrendState.BULL
    if below > lookback * 0.7 and slope < -0.005:
        return TrendState.BEAR
    return TrendState.TR


# ============================================================
# Swing high/low 检测
# ============================================================

def find_swings(bars: List[Bar], strength: int = 3) -> Tuple[List[int], List[int]]:
    """返回 (swing_high_indices, swing_low_indices)"""
    highs, lows = [], []
    n = len(bars)
    for i in range(strength, n - strength):
        is_sh = all(bars[i].h >= bars[j].h for j in range(i - strength, i + strength + 1) if j != i)
        is_sl = all(bars[i].l <= bars[j].l for j in range(i - strength, i + strength + 1) if j != i)
        if is_sh:
            highs.append(i)
        if is_sl:
            lows.append(i)
    return highs, lows


# ============================================================
# Trading Range (TR) 检测
# ============================================================

@dataclass
class TR:
    start_idx: int
    end_idx: int
    high: float
    low: float

    @property
    def height(self) -> float:
        return self.high - self.low

    @property
    def height_pct(self) -> float:
        return self.height / ((self.high + self.low) / 2)

    @property
    def length(self) -> int:
        return self.end_idx - self.start_idx + 1


def detect_recent_tr(bars: List[Bar], min_bars: int = 8, max_bars: int = 40) -> Optional[TR]:
    """找最近一段 TR (最后 max_bars 内振幅有界的区域)"""
    if len(bars) < min_bars:
        return None
    end = len(bars) - 1
    lookback = min(max_bars, len(bars))
    seg = bars[-lookback:]
    seg_atr = atr(seg, period=14)[-1]
    # 从后向前找一段 close 都在 [hi, lo] 的区间
    for length in range(min_bars, lookback + 1):
        sub = seg[-length:]
        hi = max(b.h for b in sub)
        lo = min(b.l for b in sub)
        height = hi - lo
        # 必须 ≥ 2 ATR (有意义的 TR), 但 ≤ 6 ATR (避免吞下整段趋势)
        if 2 * seg_atr <= height <= 6 * seg_atr:
            return TR(start_idx=end - length + 1, end_idx=end, high=hi, low=lo)
    return None


# ============================================================
# Climax 检测 (3+ consecutive strong bars in same direction)
# ============================================================

@dataclass
class Climax:
    end_idx: int          # 最后一根 climax bar
    start_idx: int
    direction: str        # 'BUY' or 'SELL'
    extreme: float        # high (for buy climax) or low (for sell climax)
    bars_count: int


def detect_recent_climax(bars: List[Bar], lookback: int = 15) -> Optional[Climax]:
    if len(bars) < 5:
        return None
    seg = bars[-lookback:]
    # 检测最近 N bar 内的 climax
    # buy climax = 3+ consecutive bull bars closing near high
    # sell climax = 3+ consecutive bear bars closing near low
    for end in range(len(seg) - 1, 2, -1):
        # buy climax
        run = 0
        for i in range(end, -1, -1):
            b = seg[i]
            if b.is_bull and b.body_pct > 0.4 and b.close_in_top_quarter:
                run += 1
            else:
                break
        if run >= 3:
            global_end = len(bars) - len(seg) + end
            return Climax(
                end_idx=global_end,
                start_idx=global_end - run + 1,
                direction='BUY',
                extreme=max(b.h for b in seg[end - run + 1:end + 1]),
                bars_count=run,
            )
        # sell climax
        run = 0
        for i in range(end, -1, -1):
            b = seg[i]
            if b.is_bear and b.body_pct > 0.4 and b.close_in_bottom_quarter:
                run += 1
            else:
                break
        if run >= 3:
            global_end = len(bars) - len(seg) + end
            return Climax(
                end_idx=global_end,
                start_idx=global_end - run + 1,
                direction='SELL',
                extreme=min(b.l for b in seg[end - run + 1:end + 1]),
                bars_count=run,
            )
    return None


# ============================================================
# Wedge 检测 (3 pushes with decreasing momentum)
# ============================================================

def detect_wedge(bars: List[Bar], swings: Tuple[List[int], List[int]], direction: str) -> Optional[dict]:
    """
    direction='UP' = 找 wedge top (3 个 HH，每个 push 长度递减)
    direction='DOWN' = 找 wedge bot (3 个 LL，每个 push 长度递减)
    """
    highs, lows = swings
    pivots = highs if direction == 'UP' else lows
    if len(pivots) < 3:
        return None
    p3, p2, p1 = pivots[-1], pivots[-2], pivots[-3]
    if direction == 'UP':
        v1, v2, v3 = bars[p1].h, bars[p2].h, bars[p3].h
        if not (v1 < v2 < v3):
            return None
    else:
        v1, v2, v3 = bars[p1].l, bars[p2].l, bars[p3].l
        if not (v1 > v2 > v3):
            return None
    # momentum 递减检测: |v3-v2| < |v2-v1|
    push2 = abs(v2 - v1)
    push3 = abs(v3 - v2)
    if push3 >= push2:
        return None
    return {
        'direction': direction,
        'pivots': [p1, p2, p3],
        'levels': [v1, v2, v3],
        'last_push_idx': p3,
    }


# ============================================================
# 4 个 Setup 检测器
# ============================================================

class SetupType(Enum):
    FAILED_BO = "Failed BO + Reversal"
    MTR_2ND = "2nd Entry MTR at Climax"
    WEDGE_REV = "Wedge Reversal"
    HL_DB_LH_DT = "HL DB / LH DT in Trend"


@dataclass
class TradePlan:
    setup: SetupType
    side: str                 # 'LONG' or 'SHORT'
    entry: float
    stop: float
    target1: float
    target2: float
    confidence: int           # 1-5
    reason: str
    timestamp: int = 0
    symbol: str = ''
    timeframe: str = ''

    @property
    def risk_distance(self) -> float:
        return abs(self.entry - self.stop)

    @property
    def risk_pct(self) -> float:
        return self.risk_distance / self.entry

    @property
    def position_size(self) -> float:
        return RISK_PER_TRADE_USDT / self.risk_distance if self.risk_distance > 0 else 0

    @property
    def notional_usdt(self) -> float:
        return self.position_size * self.entry

    @property
    def leverage(self) -> float:
        return self.notional_usdt / TOTAL_CAPITAL_USDT

    @property
    def rr_t1(self) -> float:
        return abs(self.target1 - self.entry) / self.risk_distance if self.risk_distance > 0 else 0

    @property
    def rr_t2(self) -> float:
        return abs(self.target2 - self.entry) / self.risk_distance if self.risk_distance > 0 else 0

    def is_swing_quality(self) -> Tuple[bool, str]:
        """过滤 scalp 级别 setup"""
        if self.risk_pct < MIN_STOP_PCT:
            return False, f"止损距离 {self.risk_pct*100:.2f}% 太小 (<{MIN_STOP_PCT*100}%) — scalp 级别"
        if self.risk_pct > MAX_STOP_PCT:
            return False, f"止损距离 {self.risk_pct*100:.2f}% 太大 (>{MAX_STOP_PCT*100}%) — 风险过高"
        if self.rr_t1 < MIN_RR_T1:
            return False, f"T1 R:R={self.rr_t1:.2f} < {MIN_RR_T1}"
        return True, "OK"

    def render(self) -> str:
        ok, reason = self.is_swing_quality()
        ts = datetime.fromtimestamp(self.timestamp / 1000, tz=timezone.utc).strftime('%Y-%m-%d %H:%M UTC') if self.timestamp else ''
        lines = [
            f"╔════════════════════════════════════════════════════════════╗",
            f"║ {self.symbol} {self.timeframe}  {ts}",
            f"║ Setup: {self.setup.value}  ({'★' * self.confidence})",
            f"║ {self.side}  入场: {self.entry:.2f}  止损: {self.stop:.2f}",
            f"╠════════════════════════════════════════════════════════════╣",
            f"║ 止损距离: {self.risk_distance:.2f} ({self.risk_pct*100:.2f}%)",
            f"║ 仓位:     {self.position_size:.5f} 单位 = {self.notional_usdt:.2f} USDT",
            f"║ 杠杆:     {self.leverage:.2f}x  (4000 USDT 资金)",
            f"║ T1: {self.target1:.2f}  R:R = 1:{self.rr_t1:.2f}",
            f"║ T2: {self.target2:.2f}  R:R = 1:{self.rr_t2:.2f}",
            f"╠════════════════════════════════════════════════════════════╣",
            f"║ 理由: {self.reason}",
            f"║ 质量: {'✓ 通过' if ok else '✗ 拒绝 — ' + reason}",
            f"╚════════════════════════════════════════════════════════════╝",
        ]
        return '\n'.join(lines)


# --- Setup 1: Failed BO + Reversal ---
def detect_failed_bo_reversal(bars: List[Bar], symbol: str, tf: str) -> Optional[TradePlan]:
    """
    TR 边假突破 + 立即反转回 TR 内.
    多: TR 下沿被 break -> 下根 bull bar close back inside
    空: TR 上沿被 break -> 下根 bear bar close back inside
    """
    if len(bars) < 12:
        return None
    tr = detect_recent_tr(bars[:-2], min_bars=8, max_bars=30)
    if not tr:
        return None
    # 看最近 1-2 根 bar
    last = bars[-1]
    prev = bars[-2]
    # 多头: 前 bar 跌破 TR 低, 当前 bar bull 反包
    if prev.l < tr.low and last.is_bull and last.c > tr.low and last.body_pct > 0.4:
        entry = last.h + (last.range * 0.05)  # 突破 last bar high 入场
        stop = min(prev.l, last.l) - (last.range * 0.1)
        t1 = (tr.high + tr.low) / 2     # TR 中
        t2 = tr.high                    # TR 顶
        return TradePlan(
            setup=SetupType.FAILED_BO,
            side='LONG',
            entry=entry,
            stop=stop,
            target1=t1,
            target2=t2,
            confidence=4,
            reason=f"TR[{tr.low:.2f}-{tr.high:.2f}, {tr.length}bar] 下沿 Failed BO. Prev bar 假破到 {prev.l:.2f}, 当前 bull bar 反包收 {last.c:.2f}. Brooks 60%+ 胜率反转 setup.",
            timestamp=last.ts,
            symbol=symbol,
            timeframe=tf,
        )
    # 空头: 前 bar 突破 TR 高, 当前 bar bear 反包
    if prev.h > tr.high and last.is_bear and last.c < tr.high and last.body_pct > 0.4:
        entry = last.l - (last.range * 0.05)
        stop = max(prev.h, last.h) + (last.range * 0.1)
        t1 = (tr.high + tr.low) / 2
        t2 = tr.low
        return TradePlan(
            setup=SetupType.FAILED_BO,
            side='SHORT',
            entry=entry,
            stop=stop,
            target1=t1,
            target2=t2,
            confidence=4,
            reason=f"TR[{tr.low:.2f}-{tr.high:.2f}, {tr.length}bar] 上沿 Failed BO. Prev bar 假破到 {prev.h:.2f}, 当前 bear bar 反包收 {last.c:.2f}. Brooks 60%+ 胜率.",
            timestamp=last.ts,
            symbol=symbol,
            timeframe=tf,
        )
    return None


# --- Setup 2: 2nd Entry MTR at Climax ---
def detect_mtr_2nd_entry(bars: List[Bar], symbol: str, tf: str) -> Optional[TradePlan]:
    """
    Climax 后的 2nd entry MTR.
    1. 最近有 climax (3+ 同向强势 bar)
    2. 1st 反转尝试 (失败也行)
    3. PB 测试 climax extreme (不破)
    4. 2nd 反转 signal bar 在最后一根
    """
    if len(bars) < 12:
        return None
    cx = detect_recent_climax(bars[:-1], lookback=12)
    if not cx or cx.end_idx >= len(bars) - 2:
        return None
    last = bars[-1]
    a14 = atr(bars, 14)[-1]
    # buy climax -> 找 short 2nd entry
    if cx.direction == 'BUY':
        # 检查 climax 后是否有过下跌 (1st reversal) + PB 高点 < climax high
        post = bars[cx.end_idx + 1:]
        if len(post) < 2:
            return None
        post_high = max(b.h for b in post[:-1])
        if post_high >= cx.extreme:
            return None  # PB 太高, 不算 2nd entry
        # last bar 必须 bear 反转
        if not (last.is_bear and last.body_pct > 0.4 and last.close_in_bottom_quarter):
            return None
        entry = last.l - (a14 * 0.05)
        stop = cx.extreme + (a14 * 0.2)  # stop 在 climax 高之上
        risk = abs(entry - stop)
        t1 = entry - risk * 2.0
        t2 = entry - risk * 3.5
        return TradePlan(
            setup=SetupType.MTR_2ND,
            side='SHORT',
            entry=entry,
            stop=stop,
            target1=t1,
            target2=t2,
            confidence=5,
            reason=f"Buy Climax @ {cx.extreme:.2f} ({cx.bars_count} bars). 后续 PB 高 {post_high:.2f} 未破 climax 高. 当前 bear bar 形成 2nd entry MTR. Brooks 65%+ 胜率, swing 级别.",
            timestamp=last.ts,
            symbol=symbol,
            timeframe=tf,
        )
    # sell climax -> 找 long 2nd entry
    if cx.direction == 'SELL':
        post = bars[cx.end_idx + 1:]
        if len(post) < 2:
            return None
        post_low = min(b.l for b in post[:-1])
        if post_low <= cx.extreme:
            return None
        if not (last.is_bull and last.body_pct > 0.4 and last.close_in_top_quarter):
            return None
        entry = last.h + (a14 * 0.05)
        stop = cx.extreme - (a14 * 0.2)
        risk = abs(entry - stop)
        t1 = entry + risk * 2.0
        t2 = entry + risk * 3.5
        return TradePlan(
            setup=SetupType.MTR_2ND,
            side='LONG',
            entry=entry,
            stop=stop,
            target1=t1,
            target2=t2,
            confidence=5,
            reason=f"Sell Climax @ {cx.extreme:.2f} ({cx.bars_count} bars). 后续 PB 低 {post_low:.2f} 未破 climax 低. 当前 bull bar 形成 2nd entry MTR. Brooks 65%+ 胜率.",
            timestamp=last.ts,
            symbol=symbol,
            timeframe=tf,
        )
    return None


# --- Setup 3: Wedge Reversal ---
def detect_wedge_reversal(bars: List[Bar], symbol: str, tf: str) -> Optional[TradePlan]:
    if len(bars) < 25:
        return None
    swings = find_swings(bars, strength=3)
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    # wedge top -> short
    w = detect_wedge(bars, swings, 'UP')
    if w and w['last_push_idx'] >= len(bars) - 5:
        # 等反转 bar
        if not (last.is_bear and last.body_pct > 0.4 and last.close_in_bottom_quarter):
            return None
        wedge_high = w['levels'][-1]
        if last.h > wedge_high:
            return None
        entry = last.l - (a14 * 0.05)
        stop = wedge_high + (a14 * 0.15)
        risk = abs(entry - stop)
        t1 = bars[w['pivots'][0]].l   # 回测第一个 pivot 低
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        t2 = entry - risk * 3.0
        return TradePlan(
            setup=SetupType.WEDGE_REV,
            side='SHORT',
            entry=entry,
            stop=stop,
            target1=t1,
            target2=t2,
            confidence=4,
            reason=f"Wedge Top: 3 pushes [{w['levels'][0]:.2f}, {w['levels'][1]:.2f}, {w['levels'][2]:.2f}] momentum 递减. 当前 bear bar 形成反转. Brooks 60%+ 胜率.",
            timestamp=last.ts,
            symbol=symbol,
            timeframe=tf,
        )
    # wedge bot -> long
    w = detect_wedge(bars, swings, 'DOWN')
    if w and w['last_push_idx'] >= len(bars) - 5:
        if not (last.is_bull and last.body_pct > 0.4 and last.close_in_top_quarter):
            return None
        wedge_low = w['levels'][-1]
        if last.l < wedge_low:
            return None
        entry = last.h + (a14 * 0.05)
        stop = wedge_low - (a14 * 0.15)
        risk = abs(entry - stop)
        t1 = bars[w['pivots'][0]].h
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        t2 = entry + risk * 3.0
        return TradePlan(
            setup=SetupType.WEDGE_REV,
            side='LONG',
            entry=entry,
            stop=stop,
            target1=t1,
            target2=t2,
            confidence=4,
            reason=f"Wedge Bot: 3 pushes [{w['levels'][0]:.2f}, {w['levels'][1]:.2f}, {w['levels'][2]:.2f}] momentum 递减. 当前 bull bar 反转. Brooks 60%+ 胜率.",
            timestamp=last.ts,
            symbol=symbol,
            timeframe=tf,
        )
    return None


# --- Setup 4: HL DB / LH DT in Trend ---
def detect_hldb_lhdt(bars: List[Bar], symbol: str, tf: str) -> Optional[TradePlan]:
    if len(bars) < 30:
        return None
    closes = [b.c for b in bars]
    e20 = ema(closes, 20)
    trend = detect_trend(bars, e20)
    if trend == TrendState.TR or trend == TrendState.UNKNOWN:
        return None
    swings = find_swings(bars, strength=3)
    highs, lows = swings
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    # 多头: bull trend + 找最近 HL DB
    if trend == TrendState.BULL and len(lows) >= 2:
        l1, l2 = lows[-2], lows[-1]
        if bars[l2].l > bars[l1].l and l2 >= len(bars) - 6:
            # 检查是否有 DB 形态 (l2 区域有 2 次测试不破)
            if last.is_bull and last.body_pct > 0.4 and last.l >= bars[l2].l - a14 * 0.3:
                entry = last.h + a14 * 0.05
                stop = bars[l2].l - a14 * 0.2
                risk = abs(entry - stop)
                # T1 = recent swing high
                t1 = max(bars[i].h for i in highs[-3:]) if len(highs) >= 3 else entry + risk * 2.0
                if abs(t1 - entry) / risk < 1.5:
                    t1 = entry + risk * 1.8
                t2 = entry + risk * 3.0
                return TradePlan(
                    setup=SetupType.HL_DB_LH_DT,
                    side='LONG',
                    entry=entry,
                    stop=stop,
                    target1=t1,
                    target2=t2,
                    confidence=3,
                    reason=f"Bull trend HL DB: PB 低 {bars[l2].l:.2f} > 前低 {bars[l1].l:.2f}. 趋势内顺势 PB 完成. Brooks 55%+ 胜率.",
                    timestamp=last.ts,
                    symbol=symbol,
                    timeframe=tf,
                )
    # 空头: bear trend + 找最近 LH DT
    if trend == TrendState.BEAR and len(highs) >= 2:
        h1, h2 = highs[-2], highs[-1]
        if bars[h2].h < bars[h1].h and h2 >= len(bars) - 6:
            if last.is_bear and last.body_pct > 0.4 and last.h <= bars[h2].h + a14 * 0.3:
                entry = last.l - a14 * 0.05
                stop = bars[h2].h + a14 * 0.2
                risk = abs(entry - stop)
                t1 = min(bars[i].l for i in lows[-3:]) if len(lows) >= 3 else entry - risk * 2.0
                if abs(t1 - entry) / risk < 1.5:
                    t1 = entry - risk * 1.8
                t2 = entry - risk * 3.0
                return TradePlan(
                    setup=SetupType.HL_DB_LH_DT,
                    side='SHORT',
                    entry=entry,
                    stop=stop,
                    target1=t1,
                    target2=t2,
                    confidence=3,
                    reason=f"Bear trend LH DT: PB 高 {bars[h2].h:.2f} < 前高 {bars[h1].h:.2f}. 趋势内顺势 PB 完成. Brooks 55%+ 胜率.",
                    timestamp=last.ts,
                    symbol=symbol,
                    timeframe=tf,
                )
    return None


# ============================================================
# 主决策入口
# ============================================================

DETECTORS = [
    detect_mtr_2nd_entry,       # 优先级最高 (5★)
    detect_failed_bo_reversal,  # 4★
    detect_wedge_reversal,      # 4★
    detect_hldb_lhdt,           # 3★
]


def evaluate(bars: List[Bar], symbol: str, tf: str) -> List[TradePlan]:
    if tf not in SWING_TFS:
        print(f"[警告] {tf} 不在 swing TF 列表 {SWING_TFS} — 可能产生 scalp 信号", file=sys.stderr)
    plans = []
    for fn in DETECTORS:
        try:
            p = fn(bars, symbol, tf)
            if p:
                plans.append(p)
        except Exception as e:
            print(f"[detector {fn.__name__} error] {e}", file=sys.stderr)
    return plans


# ============================================================
# 数据获取 (ccxt Binance)
# ============================================================

SUPPORTED_EXCHANGES = ('okx', 'binance', 'bybit', 'gateio')

def fetch_klines(symbol: str, tf: str, limit: int = 200, exchange: str = 'okx') -> List[Bar]:
    try:
        import ccxt
    except ImportError:
        print("需要 ccxt: pip install ccxt", file=sys.stderr)
        sys.exit(1)
    if exchange not in SUPPORTED_EXCHANGES:
        print(f"不支持的 exchange {exchange}, 支持: {SUPPORTED_EXCHANGES}", file=sys.stderr)
        sys.exit(1)
    klass = getattr(ccxt, exchange)
    cfg = {'options': {'defaultType': 'swap' if exchange == 'okx' else 'future'}}
    ex = klass(cfg)
    ohlcv = ex.fetch_ohlcv(symbol, tf, limit=limit)
    return [Bar(ts=int(o[0]), o=o[1], h=o[2], l=o[3], c=o[4], v=o[5], idx=i)
            for i, o in enumerate(ohlcv)]


def load_csv(path: str) -> List[Bar]:
    """CSV 格式: ts,open,high,low,close,volume (header 可选)"""
    bars = []
    with open(path) as f:
        rdr = csv.reader(f)
        for i, row in enumerate(rdr):
            try:
                bars.append(Bar(ts=int(row[0]), o=float(row[1]), h=float(row[2]),
                                l=float(row[3]), c=float(row[4]), v=float(row[5]), idx=i))
            except (ValueError, IndexError):
                continue  # skip header
    return bars


# ============================================================
# 仓位计算 CLI (no-data 模式)
# ============================================================

def manual_plan(entry: float, stop: float, t1: float, t2: float, side: str) -> str:
    side = side.upper()
    risk = abs(entry - stop)
    if risk == 0:
        return "止损与入场相同, 无法计算"
    risk_pct = risk / entry
    sz = RISK_PER_TRADE_USDT / risk
    notional = sz * entry
    lev = notional / TOTAL_CAPITAL_USDT
    rr1 = abs(t1 - entry) / risk
    rr2 = abs(t2 - entry) / risk
    ok = "✓" if (risk_pct >= MIN_STOP_PCT and risk_pct <= MAX_STOP_PCT and rr1 >= MIN_RR_T1) else "✗"
    return (
        f"\n{side}  入场 {entry}  止损 {stop}  T1 {t1}  T2 {t2}\n"
        f"止损距离: {risk:.2f} ({risk_pct*100:.2f}%)\n"
        f"仓位:     {sz:.5f} 单位 = {notional:.2f} USDT\n"
        f"杠杆:     {lev:.2f}x  ({TOTAL_CAPITAL_USDT:.0f} USDT 资金)\n"
        f"R:R T1:   1:{rr1:.2f}\n"
        f"R:R T2:   1:{rr2:.2f}\n"
        f"风险:     {RISK_PER_TRADE_USDT:.0f} USDT ({RISK_PER_TRADE_USDT/TOTAL_CAPITAL_USDT*100:.1f}%)\n"
        f"质量:     {ok}\n"
    )


# ============================================================
# CLI
# ============================================================

def main():
    p = argparse.ArgumentParser(description="Brooks PA Swing Trading Decision Tool")
    p.add_argument('symbol', nargs='?', default='BTC/USDT:USDT', help="ccxt symbol (e.g. BTC/USDT:USDT)")
    p.add_argument('--tf', default='4h', help="Timeframe (default 4h)")
    p.add_argument('--limit', type=int, default=200, help="Bars to fetch")
    p.add_argument('--ex', default='okx', choices=SUPPORTED_EXCHANGES, help="交易所 (默认 okx, Binance 在中国/VM 出口被 451 拒绝)")
    p.add_argument('--from-csv', dest='csv', help="读取本地 CSV 而非 fetch")
    p.add_argument('--plan', nargs=5, metavar=('ENTRY', 'STOP', 'T1', 'T2', 'SIDE'),
                   help="直接算仓位: --plan 74766 74450 75300 75800 long")
    args = p.parse_args()

    if args.plan:
        e, s, t1, t2, side = args.plan
        print(manual_plan(float(e), float(s), float(t1), float(t2), side))
        return

    if args.csv:
        bars = load_csv(args.csv)
    else:
        print(f"获取 [{args.ex}] {args.symbol} {args.tf} 最近 {args.limit} bar...")
        bars = fetch_klines(args.symbol, args.tf, args.limit, args.ex)

    if not bars:
        print("没有数据", file=sys.stderr)
        sys.exit(1)

    last = bars[-1]
    print(f"已获取 {len(bars)} 根 K 线, 最后一根: O={last.o:.2f} H={last.h:.2f} L={last.l:.2f} C={last.c:.2f}")
    closes = [b.c for b in bars]
    e20 = ema(closes, 20)
    trend = detect_trend(bars, e20)
    a14 = atr(bars, 14)[-1]
    print(f"趋势: {trend.value}  |  ATR(14): {a14:.2f} ({a14/last.c*100:.2f}%)")

    plans = evaluate(bars, args.symbol, args.tf)
    if not plans:
        print("\n— 当前无 swing-quality setup. 等待中. —")
        return
    print(f"\n=== 检测到 {len(plans)} 个 setup ===")
    for plan in plans:
        print(plan.render())


if __name__ == '__main__':
    main()

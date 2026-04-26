"""
brooks_strict_v8.py — V8 严格版 Brooks PA detector

对 V7 的 3 个 setup (Wedge Reversal / Failed BO / BO Pullback) 按 Brooks 原文
严格化重写. 关键变化:

1. Wedge Reversal (§7.3-7.4)
   - 强制 TL break 前置 (连接 1st/2nd 回踩点的 trendline 被 signal bar close 破)
   - wedge duration ≥ 20 bars
   - second signal 机制 (前 10 bar 内有过同向反转 signal 但失败)
   - push 动量递减更严: push3 < 0.7 × push2
   - 强 trend filter: HTF 15h slope 不能太陡 (否则是 wedge flag, 不是 reversal)
   - T1 = wedge 起点 (measured move), T2 = 1x MM

2. Failed BO + Reversal (§5.4 + §2.9)
   - TR 最少 12 bar (原 8)
   - Signal bar = 强反转 bar (body > 0.6, close in extremity 1/4)
   - Close back inside TR by ≥ 0.3 × TR height
   - prev bar 必须是触破 bar (不是普通 bar)

3. Breakout Pullback (§5.2)
   - BO 后 PB 时间窗 1-5 bar (原 5-15)
   - PB 绝对不得跌破 BO bar low/high (strict)
   - BO bar body > 0.7 (原 0.6), close_in_top_quarter 保留
   - PB 深度 ≥ 30% BO bar height (防 drift)
   - Signal bar = 强反转 bar (body > 0.6)
   - 以 EMA20 slope 作 with-trend 确认
   - T1/T2 = measured move of BO leg (不是 R multiple)
"""

from typing import List, Optional, Tuple
from brooks_swing import (
    Bar, TradePlan, SetupType,
    ema, atr, find_swings,
    detect_recent_tr,
    RISK_PER_TRADE_USDT, TOTAL_CAPITAL_USDT,
)


# ============================================================
# Setup 标签
# ============================================================
class SetupTypeV8:
    WEDGE_REV = "Wedge Reversal (V8)"
    FAILED_BO = "Failed BO + Reversal (V8)"
    BO_PULLBACK = "Breakout Pullback (V8)"


# ============================================================
# Signal bar 质量辅助
# ============================================================
def is_strong_bull_reversal(b: Bar, *, min_body: float = 0.6) -> bool:
    return (
        b.is_bull
        and b.body_pct > min_body
        and b.close_in_top_quarter
        and b.lower_wick >= b.body * 0.15  # 有下影 (反转痕迹)
    )


def is_strong_bear_reversal(b: Bar, *, min_body: float = 0.6) -> bool:
    return (
        b.is_bear
        and b.body_pct > min_body
        and b.close_in_bottom_quarter
        and b.upper_wick >= b.body * 0.15
    )


def is_strong_bull_trend_bar(b: Bar) -> bool:
    """强势 with-trend bull bar (无 reversal 要求)"""
    return b.is_bull and b.body_pct > 0.6 and b.close_in_top_quarter


def is_strong_bear_trend_bar(b: Bar) -> bool:
    return b.is_bear and b.body_pct > 0.6 and b.close_in_bottom_quarter


# ============================================================
# HTF 趋势强度 (§7.8: 别在强势趋势里找 wedge 反转)
# ============================================================
def htf_slope_pct(bars: List[Bar], window: int = 60) -> float:
    """最近 window bar 的 EMA20 斜率 (normalize by price)"""
    if len(bars) < window:
        return 0.0
    closes = [b.c for b in bars[-window:]]
    e = ema(closes, 20)
    if len(e) < 2 or e[0] == 0:
        return 0.0
    return (e[-1] - e[0]) / e[0]


# ============================================================
# TL break 检查 (wedge)
# ============================================================
def wedge_tl_broken(bars: List[Bar], pivots: List[int], direction: str) -> bool:
    """
    For wedge UP (bull wedge top, looking for short):
      TL = line connecting 1st and 2nd pullback LOW between pushes.
      TL broken = last bar CLOSE < TL extrapolated to last bar index.
    For wedge DOWN: mirror.
    """
    if len(pivots) < 3:
        return False
    p1, p2, p3 = pivots
    if direction == 'UP':
        if p2 - p1 < 2 or p3 - p2 < 2:
            return False
        # find lowest low between p1 and p2, and between p2 and p3
        pb1 = min(range(p1 + 1, p2), key=lambda i: bars[i].l)
        pb2 = min(range(p2 + 1, p3), key=lambda i: bars[i].l)
        v1, v2 = bars[pb1].l, bars[pb2].l
        if pb2 == pb1:
            return False
        slope = (v2 - v1) / (pb2 - pb1)
        last_idx = len(bars) - 1
        tl_at_last = v2 + slope * (last_idx - pb2)
        return bars[-1].c < tl_at_last
    else:
        if p2 - p1 < 2 or p3 - p2 < 2:
            return False
        pb1 = max(range(p1 + 1, p2), key=lambda i: bars[i].h)
        pb2 = max(range(p2 + 1, p3), key=lambda i: bars[i].h)
        v1, v2 = bars[pb1].h, bars[pb2].h
        if pb2 == pb1:
            return False
        slope = (v2 - v1) / (pb2 - pb1)
        last_idx = len(bars) - 1
        tl_at_last = v2 + slope * (last_idx - pb2)
        return bars[-1].c > tl_at_last


# ============================================================
# Second signal (wedge) - 最近 10 bar 内有过同向 reversal 但失败
# ============================================================
def has_prior_reversal_signal(bars: List[Bar], *, direction: str, lookback: int = 10) -> bool:
    """
    direction='SHORT': 前 lookback bar (不含最后一根) 内有过 bear reversal bar
                       且该 bar 之后没有做新高 -> 说明第一次反转信号已出现但未突破
    direction='LONG': 镜像
    """
    if len(bars) < lookback + 2:
        return False
    segment = bars[-(lookback + 1):-1]  # 最后一根之前 10 bar
    last = bars[-1]
    if direction == 'SHORT':
        for b in segment:
            if is_strong_bear_reversal(b, min_body=0.5):
                # 看这根之后价格是否又创出更高 (signal 失败)
                idx = bars.index(b)
                subsequent = bars[idx + 1:-1]
                if subsequent and max(x.h for x in subsequent) >= b.h:
                    return True  # 第一次 signal 之后又被打穿高 = 失败, 现在是 2nd signal
        return False
    else:
        for b in segment:
            if is_strong_bull_reversal(b, min_body=0.5):
                idx = bars.index(b)
                subsequent = bars[idx + 1:-1]
                if subsequent and min(x.l for x in subsequent) <= b.l:
                    return True
        return False


# ============================================================
# V8.1 Wedge Reversal (Strict)
# ============================================================
def detect_wedge_reversal_v8(bars: List[Bar], symbol: str, tf: str) -> Optional[TradePlan]:
    """
    Brooks §7.3-7.4 strict wedge reversal.
    """
    if len(bars) < 35:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    swings = find_swings(bars, strength=3)
    highs, lows = swings

    slope = htf_slope_pct(bars, window=60)

    def find_3push(piv: List[int], direction: str) -> Optional[dict]:
        if len(piv) < 3:
            return None
        p1, p2, p3 = piv[-3], piv[-2], piv[-1]
        if p3 < len(bars) - 7:
            return None  # 3rd push 必须在最近 7 bar 内
        if direction == 'UP':
            v1, v2, v3 = bars[p1].h, bars[p2].h, bars[p3].h
            if not (v1 < v2 < v3):
                return None
        else:
            v1, v2, v3 = bars[p1].l, bars[p2].l, bars[p3].l
            if not (v1 > v2 > v3):
                return None
        push2 = abs(v2 - v1)
        push3 = abs(v3 - v2)
        if push3 >= 0.7 * push2:
            return None  # 动量未显著递减
        duration = p3 - p1
        if duration < 20:
            return None  # wedge 最少 20 bar
        return {
            'pivots': [p1, p2, p3],
            'levels': [v1, v2, v3],
            'duration': duration,
        }

    # Wedge top -> SHORT
    w = find_3push(highs, 'UP')
    if w:
        # 强 bull trend 过滤 (§7.8): slope > +5% over 60 bar = wedge flag 不是 reversal
        if slope > 0.05:
            return None
        # signal bar 要求
        if not is_strong_bear_reversal(last, min_body=0.6):
            return None
        # signal bar 不能新高
        wedge_high = w['levels'][-1]
        if last.h > wedge_high:
            return None
        # TL broken
        if not wedge_tl_broken(bars, w['pivots'], 'UP'):
            return None
        # second signal
        if not has_prior_reversal_signal(bars, direction='SHORT', lookback=10):
            return None
        entry = last.l - a14 * 0.05
        stop = wedge_high + a14 * 0.15
        risk = abs(entry - stop)
        wedge_start_low = min(bars[w['pivots'][0] - 2:w['pivots'][0] + 2], key=lambda b: b.l).l
        mm = wedge_high - wedge_start_low  # measured move = wedge height
        t1 = entry - mm * 0.6  # 60% of MM (conservative first exit)
        t2 = entry - mm * 1.2
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.WEDGE_REV,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
            reason=f"[V8 Wedge Top] 3 pushes [{w['levels'][0]:.0f}→{w['levels'][1]:.0f}→{w['levels'][2]:.0f}] "
                   f"duration={w['duration']}bar momentum ratio {(abs(w['levels'][2]-w['levels'][1])/(abs(w['levels'][1]-w['levels'][0])+1e-9)):.2f}. "
                   f"TL broken, 2nd signal, HTF slope={slope*100:.1f}%. Strong bear reversal bar.",
            timestamp=last.ts, symbol=symbol, timeframe=tf,
        )
        plan.setup_label = SetupTypeV8.WEDGE_REV
        return plan

    # Wedge bottom -> LONG
    w = find_3push(lows, 'DOWN')
    if w:
        if slope < -0.05:
            return None  # 强 bear trend 不抓 wedge bot
        if not is_strong_bull_reversal(last, min_body=0.6):
            return None
        wedge_low = w['levels'][-1]
        if last.l < wedge_low:
            return None
        if not wedge_tl_broken(bars, w['pivots'], 'DOWN'):
            return None
        if not has_prior_reversal_signal(bars, direction='LONG', lookback=10):
            return None
        entry = last.h + a14 * 0.05
        stop = wedge_low - a14 * 0.15
        risk = abs(entry - stop)
        wedge_start_high = max(bars[w['pivots'][0] - 2:w['pivots'][0] + 2], key=lambda b: b.h).h
        mm = wedge_start_high - wedge_low
        t1 = entry + mm * 0.6
        t2 = entry + mm * 1.2
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.WEDGE_REV,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
            reason=f"[V8 Wedge Bot] 3 pushes [{w['levels'][0]:.0f}→{w['levels'][1]:.0f}→{w['levels'][2]:.0f}] "
                   f"duration={w['duration']}bar. TL broken, 2nd signal, HTF slope={slope*100:.1f}%. Strong bull reversal bar.",
            timestamp=last.ts, symbol=symbol, timeframe=tf,
        )
        plan.setup_label = SetupTypeV8.WEDGE_REV
        return plan

    return None


# ============================================================
# V8.2 Failed BO + Reversal (Strict)
# ============================================================
def detect_failed_bo_v8(bars: List[Bar], symbol: str, tf: str) -> Optional[TradePlan]:
    """
    Brooks §5.4 + §2.9 strict: TR 假突破 + 立即强反转 bar.
    """
    if len(bars) < 18:
        return None
    tr = detect_recent_tr(bars[:-2], min_bars=12, max_bars=40)
    if not tr:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    prev = bars[-2]
    tr_height = tr.high - tr.low
    if tr_height <= 0:
        return None

    # --- LONG: TR 下沿 Failed BO ---
    if prev.l < tr.low and last.is_bull:
        # prev 必须是"有意义的"触破 (非噪声 wick)
        if tr.low - prev.l < a14 * 0.15:
            return None
        # signal bar 强反转
        if not is_strong_bull_reversal(last, min_body=0.6):
            return None
        # close back inside TR 且距 TR 下沿足够
        if last.c <= tr.low + tr_height * 0.3:
            return None
        entry = last.h + a14 * 0.05
        stop = min(prev.l, last.l) - a14 * 0.15
        risk = abs(entry - stop)
        t1 = (tr.high + tr.low) / 2  # TR 中
        t2 = tr.high                  # TR 顶
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.FAILED_BO,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
            reason=f"[V8 Failed BO Long] TR[{tr.low:.0f}-{tr.high:.0f}, {tr.length}bar]. "
                   f"Prev bar broke to {prev.l:.0f} (depth {tr.low-prev.l:.0f}). "
                   f"Strong bull reversal closed at {last.c:.0f} (back inside by {last.c-tr.low:.0f}).",
            timestamp=last.ts, symbol=symbol, timeframe=tf,
        )
        plan.setup_label = SetupTypeV8.FAILED_BO
        return plan

    # --- SHORT: TR 上沿 Failed BO ---
    if prev.h > tr.high and last.is_bear:
        if prev.h - tr.high < a14 * 0.15:
            return None
        if not is_strong_bear_reversal(last, min_body=0.6):
            return None
        if last.c >= tr.high - tr_height * 0.3:
            return None
        entry = last.l - a14 * 0.05
        stop = max(prev.h, last.h) + a14 * 0.15
        risk = abs(entry - stop)
        t1 = (tr.high + tr.low) / 2
        t2 = tr.low
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.FAILED_BO,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
            reason=f"[V8 Failed BO Short] TR[{tr.low:.0f}-{tr.high:.0f}, {tr.length}bar]. "
                   f"Prev broke to {prev.h:.0f}. Strong bear reversal closed at {last.c:.0f}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf,
        )
        plan.setup_label = SetupTypeV8.FAILED_BO
        return plan

    return None


# ============================================================
# V8.3 Breakout Pullback (Strict)
# ============================================================
def detect_bo_pullback_v8(bars: List[Bar], symbol: str, tf: str) -> Optional[TradePlan]:
    """
    Brooks §5.2 strict BPB:
      - BO 在最近 1-5 bar (exclusive last)
      - PB 未跌破 BO bar low/high (STRICT)
      - PB 深度 ≥ 30% BO bar height
      - Signal bar = strong reversal bar
      - With-trend (EMA20 60 bar 斜率确认)
      - T1/T2 = measured move of BO leg
    """
    if len(bars) < 30:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    slope = htf_slope_pct(bars, window=60)

    # BO 候选: 倒数第 2 到第 5 根
    for bo_back in range(2, 6):
        if len(bars) - bo_back - 10 < 0:
            continue
        bo_idx = len(bars) - bo_back
        bo = bars[bo_idx]

        # --- Bull BO -> LONG BPB ---
        if bo.is_bull and bo.body_pct > 0.7 and bo.close_in_top_quarter:
            # 必须 with-trend (slope > 0)
            if slope < 0.005:
                continue
            prior_high = max(b.h for b in bars[max(0, bo_idx - 10):bo_idx])
            if bo.c <= prior_high + a14 * 0.3:
                continue  # BO 不够显著
            post = bars[bo_idx + 1:-1]  # BO 之后到 signal 之前
            if not post:
                continue
            pb_low = min(b.l for b in post)
            # STRICT: PB 不得破 BO bar low
            if pb_low < bo.l:
                continue
            # PB 深度 ≥ 30% BO bar height
            bo_height = bo.h - bo.l
            if bo_height <= 0:
                continue
            pb_depth = bo.h - pb_low
            if pb_depth < bo_height * 0.3:
                continue
            # Signal bar 强反转 (bull)
            if not is_strong_bull_reversal(last, min_body=0.6):
                continue
            # last.l 接近 pb_low
            if last.l > pb_low + a14 * 0.5:
                continue
            entry = last.h + a14 * 0.05
            stop = min(last.l, pb_low) - a14 * 0.15
            risk = abs(entry - stop)
            # measured move of BO leg = BO bar height × 2 (Brooks 保守估计)
            mm = bo_height
            t1 = bo.h + mm * 1.0
            t2 = bo.h + mm * 2.0
            if abs(t1 - entry) / risk < 1.5:
                t1 = entry + risk * 1.8
            if abs(t2 - entry) / risk < 2.5:
                t2 = entry + risk * 3.0
            plan = TradePlan(
                setup=SetupType.FAILED_BO,  # 借 enum
                side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
                reason=f"[V8 BPB Long] BO bar -{bo_back} (body={bo.body_pct:.2f}, broke prior high {prior_high:.0f}+{bo.c-prior_high:.0f}). "
                       f"PB low {pb_low:.0f} held BO low {bo.l:.0f}. "
                       f"PB depth {pb_depth:.0f} ({pb_depth/bo_height*100:.0f}% of BO). "
                       f"Slope={slope*100:.1f}%. Strong bull reversal signal.",
                timestamp=last.ts, symbol=symbol, timeframe=tf,
            )
            plan.setup_label = SetupTypeV8.BO_PULLBACK
            return plan

        # --- Bear BO -> SHORT BPB ---
        if bo.is_bear and bo.body_pct > 0.7 and bo.close_in_bottom_quarter:
            if slope > -0.005:
                continue
            prior_low = min(b.l for b in bars[max(0, bo_idx - 10):bo_idx])
            if bo.c >= prior_low - a14 * 0.3:
                continue
            post = bars[bo_idx + 1:-1]
            if not post:
                continue
            pb_high = max(b.h for b in post)
            if pb_high > bo.h:
                continue  # STRICT
            bo_height = bo.h - bo.l
            if bo_height <= 0:
                continue
            pb_depth = pb_high - bo.l
            if pb_depth < bo_height * 0.3:
                continue
            if not is_strong_bear_reversal(last, min_body=0.6):
                continue
            if last.h < pb_high - a14 * 0.5:
                continue
            entry = last.l - a14 * 0.05
            stop = max(last.h, pb_high) + a14 * 0.15
            risk = abs(entry - stop)
            mm = bo_height
            t1 = bo.l - mm * 1.0
            t2 = bo.l - mm * 2.0
            if abs(t1 - entry) / risk < 1.5:
                t1 = entry - risk * 1.8
            if abs(t2 - entry) / risk < 2.5:
                t2 = entry - risk * 3.0
            plan = TradePlan(
                setup=SetupType.FAILED_BO,
                side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
                reason=f"[V8 BPB Short] BO bar -{bo_back} (body={bo.body_pct:.2f}). "
                       f"PB high {pb_high:.0f} held BO high {bo.h:.0f}. Slope={slope*100:.1f}%.",
                timestamp=last.ts, symbol=symbol, timeframe=tf,
            )
            plan.setup_label = SetupTypeV8.BO_PULLBACK
            return plan

    return None


# ============================================================
# V8 detector list
# ============================================================
DETECTORS_V8 = [
    detect_wedge_reversal_v8,
    detect_failed_bo_v8,
    detect_bo_pullback_v8,
]

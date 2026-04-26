"""
brooks_context.py — Market context layer (P0 + P1 改造)

- MarketState 6 档分类 (借鉴 ict-stradegy/src/core/market_context.py)
- overlap_score 0-1 range/trend 连续评分 (借鉴 ajvvandy/Price-Action-Analyzer)
- microchannel_lengths 连续 HL/LH 计数 (Brooks 原则: 微通道未断不反转)
- passes_gate(plan, ctx) 决定 detector 产出的 plan 是否通过 context 过滤

不动 brooks_swing*.py 任何现有函数. 上层 (brooks_backtest_v7 / 未来 dryrun v7) 在
调用 detector 之前算一次 ctx, detector 产出 plan 后用 passes_gate 过滤.

借鉴来源 (详见 UPSTREAM_REFS.md):
  - ict-stradegy: MarketState enum, HH/HL trend bar 分类
  - Price-Action-Analyzer: overlap_score / microchannel_lengths / always-in
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Tuple

from brooks_swing import Bar, TradePlan, ema
from typing import Optional


class MarketState(Enum):
    BULL_TREND = 'BULL_TREND'         # 强多 (HH/HL + trend bar 密集)
    BULL_CHANNEL = 'BULL_CHANNEL'     # 弱多 (HH/HL 但 trend bar 稀疏)
    BEAR_TREND = 'BEAR_TREND'
    BEAR_CHANNEL = 'BEAR_CHANNEL'
    TRADING_RANGE = 'TRADING_RANGE'   # 无方向, HH/HL 不占优
    BREAKOUT = 'BREAKOUT'             # 正在突破 (保留, 目前未产出此状态)


@dataclass
class MarketContext:
    state: MarketState
    overlap: float              # 0 = pure trend, 1 = pure range
    bull_microchannel: int      # 连续 HL 长度 (多头微通道)
    bear_microchannel: int      # 连续 LH 长度 (空头微通道)
    recent_high: float
    recent_low: float

    @property
    def is_bull(self) -> bool:
        return self.state in (MarketState.BULL_TREND, MarketState.BULL_CHANNEL)

    @property
    def is_bear(self) -> bool:
        return self.state in (MarketState.BEAR_TREND, MarketState.BEAR_CHANNEL)

    @property
    def is_range(self) -> bool:
        return self.state == MarketState.TRADING_RANGE

    @property
    def is_trending(self) -> bool:
        return self.is_bull or self.is_bear


# ============================================================
# 基础指标
# ============================================================

def microchannel_lengths(bars: List[Bar]) -> Tuple[int, int]:
    """返回 (bull_microchannel_len, bear_microchannel_len) — 连续 HL / LH 的长度.

    Brooks 原则: 微通道未断, 反转是错的. bull_len ≥ 6 时禁做空反转.
    """
    if len(bars) < 2:
        return 0, 0
    bull = 0
    bear = 0
    # 向前扫, 每根 bar 相对前根刷新连击
    for i in range(1, len(bars)):
        if bars[i].l > bars[i - 1].l:
            bull += 1
        else:
            bull = 0
        if bars[i].h < bars[i - 1].h:
            bear += 1
        else:
            bear = 0
    return bull, bear


def overlap_score(bars: List[Bar], window: int = 20) -> float:
    """0 = pure trend, 1 = pure range.

    融合两个信号:
      1. mid-time ratio: 最近 window bar 内 close 在中轴 ±20% 范围内的比例
      2. failed-breakout ratio: 最近 window bar 内 close 突破 window 高/低但下一根拉回的比例

    返回 0.7 × mid_time + 0.3 × fail_bo, clip 到 [0, 1]
    """
    if len(bars) < window + 2:
        return 0.5
    seg = bars[-window:]
    highs = [b.h for b in seg]
    lows = [b.l for b in seg]
    closes = [b.c for b in seg]
    hh = max(highs)
    ll = min(lows)
    width = hh - ll
    if width <= 0:
        return 1.0  # 完全无波动视为极端 range
    mid = (hh + ll) / 2
    mid_time = sum(1 for c in closes if abs(c - mid) < 0.2 * width) / window
    # failed BO: 本根 close 突破 window 的前一半 hh/ll, 下根收回
    half = seg[:window // 2]
    second = seg[window // 2:]
    hh_first = max(b.h for b in half)
    ll_first = min(b.l for b in half)
    fail_up = sum(1 for i in range(len(second) - 1)
                  if second[i].c > hh_first and second[i + 1].c < hh_first)
    fail_dn = sum(1 for i in range(len(second) - 1)
                  if second[i].c < ll_first and second[i + 1].c > ll_first)
    fail_bo = (fail_up + fail_dn) / max(len(second) - 1, 1)
    score = 0.7 * mid_time + 0.3 * fail_bo
    return max(0.0, min(1.0, score))


def _ema_slope(bars: List[Bar], period: int = 20) -> float:
    """EMA{period} 最近 period bar 的斜率 (相对值), 用于兜底判方向."""
    closes = [b.c for b in bars]
    if len(closes) < period + 2:
        return 0.0
    e = ema(closes, period)
    start = e[-period] if e[-period] else e[-1]
    if start == 0:
        return 0.0
    return (e[-1] - e[-period]) / start


def classify_market(bars: List[Bar], lookback: int = 20,
                    ov: Optional[float] = None) -> MarketState:
    """HH/HL 计数 (50% 阈值) + EMA slope 兜底 → 6 档 MarketState.

    两阶段:
      1. HH/HL 或 LH/LL > 50% (单条件)  → BULL_*/BEAR_*
      2. 都未占优但 overlap < 0.5 (非纯 range): EMA slope 兜底判弱 channel
      3. 否则 TRADING_RANGE

    strong trend vs channel: trend bar 比例 > 50% → TREND, 否则 CHANNEL.
    """
    if len(bars) < max(5, lookback // 2):
        return MarketState.TRADING_RANGE
    recent = bars[-lookback:] if len(bars) >= lookback else bars[:]
    highs = [b.h for b in recent]
    lows = [b.l for b in recent]
    total = len(recent) - 1
    hh = sum(1 for i in range(1, len(highs)) if highs[i] > highs[i - 1])
    hl = sum(1 for i in range(1, len(lows)) if lows[i] > lows[i - 1])
    lh = sum(1 for i in range(1, len(highs)) if highs[i] < highs[i - 1])
    ll = sum(1 for i in range(1, len(lows)) if lows[i] < lows[i - 1])
    bull_tb = sum(1 for b in recent if b.is_bull and b.body_pct >= 0.6)
    bear_tb = sum(1 for b in recent if b.is_bear and b.body_pct >= 0.6)

    thr_50 = total * 0.5
    bull_score = max(hh, hl)
    bear_score = max(lh, ll)

    # 第一阶段: HH 或 HL 有一项 > 50% 且明显压过反向
    if bull_score > thr_50 and bull_score > bear_score:
        if bull_tb > len(recent) * 0.5:
            return MarketState.BULL_TREND
        return MarketState.BULL_CHANNEL
    if bear_score > thr_50 and bear_score > bull_score:
        if bear_tb > len(recent) * 0.5:
            return MarketState.BEAR_TREND
        return MarketState.BEAR_CHANNEL

    # 第二阶段: EMA slope 兜底 (弱方向, overlap 非极端 range)
    if ov is None:
        ov = overlap_score(bars, window=lookback)
    if ov < 0.5:
        slope = _ema_slope(bars, period=20)
        if slope > 0.005:
            return MarketState.BULL_CHANNEL
        if slope < -0.005:
            return MarketState.BEAR_CHANNEL

    return MarketState.TRADING_RANGE


def analyze_context(bars: List[Bar], state_lookback: int = 60,
                    overlap_window: int = 30) -> MarketContext:
    """一次算出 MarketContext.

    尺度分层 (Brooks HTF 原则):
      - state: 60 bar (~15h on 15m) 判趋势 — HTF, 高于任何 setup detector 的窗口
      - overlap: 30 bar (~7.5h) — 中间尺度, 判 range/trend 浓度
      - microchannel: 20 bar (~5h) — 局部微结构
    """
    ov = overlap_score(bars, window=overlap_window)
    state = classify_market(bars, lookback=state_lookback, ov=ov)
    bull_mc, bear_mc = microchannel_lengths(bars[-20:] if len(bars) >= 20 else bars)
    recent = bars[-state_lookback:] if len(bars) >= state_lookback else bars
    rh = max(b.h for b in recent)
    rl = min(b.l for b in recent)
    return MarketContext(
        state=state, overlap=ov,
        bull_microchannel=bull_mc, bear_microchannel=bear_mc,
        recent_high=rh, recent_low=rl,
    )


# ============================================================
# Gate
# ============================================================

# setup-level gate 规则 (Brooks 原则):
#   Wedge Reversal        — fade 趋势的最后一推, 只在 TREND / CHANNEL 里做, 方向要逆势
#   Breakout Pullback     — 突破顺势回调, 只在 TREND / CHANNEL 里做, 方向要顺势
#   Failed BO Reversal    — fade 区间失败突破, 只在 TRADING_RANGE 里做
# microchannel: 微通道 ≥ 6 时禁反向 setup
# overlap: ≥ 0.85 强 range 禁 BO PB; ≤ 0.15 强 trend 禁 Failed BO Reversal

# setup.value 字符串对应 brooks_swing.py SetupType enum
WEDGE_SETUP = 'Wedge Reversal'
BO_PB_SETUPS = ('Breakout Pullback', '[v5 BO-PB-Long]', '[v5 BO-PB-Short]')  # v5 BO PB 借用 FAILED_BO enum, 靠 reason 区分
FAILED_BO_SETUP = 'Failed Breakout + Reversal'


def _setup_label(plan: TradePlan) -> str:
    return getattr(plan, 'setup_label', None) or plan.setup.value


def _is_bo_pullback(plan: TradePlan) -> bool:
    return plan.reason.startswith('[v5 BO-PB-')


def _is_failed_bo(plan: TradePlan) -> bool:
    # v5 BO PB 借 enum=FAILED_BO, 靠 reason 排除
    return plan.setup.value == FAILED_BO_SETUP and not _is_bo_pullback(plan)


def passes_gate(plan: TradePlan, ctx: MarketContext,
                microchannel_threshold: int = 6,
                overlap_range_threshold: float = 0.85,
                overlap_trend_threshold: float = 0.15) -> Tuple[bool, str]:
    """返回 (是否通过, 原因字符串).

    原因便于日志归因 / 回测统计."""
    label = _setup_label(plan)
    side = plan.side

    # ---- 1. Setup-level state gate ----
    if label == WEDGE_SETUP:
        # Wedge Bottom (LONG) fade 下跌 → 只在 BEAR_CHANNEL/TREND 允许
        # Wedge Top   (SHORT) fade 上涨 → 只在 BULL_CHANNEL/TREND 允许
        if side == 'LONG' and not ctx.is_bear:
            return False, f"GATE: Wedge LONG 需要 BEAR env, 当前 {ctx.state.value}"
        if side == 'SHORT' and not ctx.is_bull:
            return False, f"GATE: Wedge SHORT 需要 BULL env, 当前 {ctx.state.value}"

    elif _is_bo_pullback(plan):
        # BO Pullback 顺势: LONG 需要 BULL_*, SHORT 需要 BEAR_*
        if side == 'LONG' and not ctx.is_bull:
            return False, f"GATE: BO-PB LONG 需要 BULL env, 当前 {ctx.state.value}"
        if side == 'SHORT' and not ctx.is_bear:
            return False, f"GATE: BO-PB SHORT 需要 BEAR env, 当前 {ctx.state.value}"
        # overlap 极端 range 禁
        if ctx.overlap >= overlap_range_threshold:
            return False, f"GATE: BO-PB 在强 range (overlap={ctx.overlap:.2f}) 禁"

    elif _is_failed_bo(plan):
        # Failed BO Reversal 只在 TRADING_RANGE 有效
        if not ctx.is_range:
            return False, f"GATE: Failed BO 需要 TRADING_RANGE, 当前 {ctx.state.value}"
        # overlap 极端 trend 禁 (区间 fade 在强趋势里是死路)
        if ctx.overlap <= overlap_trend_threshold:
            return False, f"GATE: Failed BO 在强 trend (overlap={ctx.overlap:.2f}) 禁"

    # 其他 setup (H2/L2, LLDB/HHDT, MTR, HLDB/LHDT) 在 brooks_swing 里自带 trend gate, 不再叠加

    # ---- 2. Microchannel gate ----
    if side == 'LONG' and ctx.bear_microchannel >= microchannel_threshold:
        return False, (f"GATE: bear microchannel ({ctx.bear_microchannel}) "
                       f"≥ {microchannel_threshold}, 禁做多反转")
    if side == 'SHORT' and ctx.bull_microchannel >= microchannel_threshold:
        return False, (f"GATE: bull microchannel ({ctx.bull_microchannel}) "
                       f"≥ {microchannel_threshold}, 禁做空反转")

    return True, "PASS"

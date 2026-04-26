"""
brooks_v9_setups_oib.py — OIB (Outside/Inside Bar) 触发 setup.

Brooks Trends Ch2:
  Outside Bar (OB): high > prev high AND low < prev low - 反转/方向澄清
  Inside Bar (IB): high <= prev high AND low >= prev low - 突破准备
  ii (2 IB) / iii (3 IB): tight 整合 - 突破 / 反转触发器

Setup:
  1. ii_at_extreme    在 TR 边或 trend extreme 的 ii pattern → 反向 reversal
  2. ii_breakout      ii pattern 突破 prev IB high/low → 顺势继续
  3. ob_continuation  OB close 朝 trend 方向 → 顺势加仓机会
"""
from typing import List, Optional
from brooks_swing import (
    Bar, TradePlan, SetupType,
    ema, atr, find_swings,
    detect_recent_tr,
)
from tf_profile import TfProfile
from signal_bar import grade_bull_signal, grade_bear_signal
from oib_signals import (
    is_outside_bar, is_inside_bar, consecutive_inside_bars,
    outside_bar_direction, inside_bar_breakout_direction,
)


class SetupV9OIB:
    II_AT_EXTREME = "ii Reversal at Extreme"
    II_BREAKOUT = "ii Breakout (with-trend)"
    OB_CONTINUATION = "Outside Bar Continuation"


def _attach(plan: TradePlan, signal_bar: Bar, label: str) -> TradePlan:
    plan.signal_bar = signal_bar
    plan.setup_label = label
    return plan


def _htf_slope(bars: List[Bar], tf: TfProfile) -> float:
    if len(bars) < tf.htf_window:
        return 0.0
    closes = [b.c for b in bars[-tf.htf_window:]]
    e = ema(closes, 20)
    if not e or e[0] == 0:
        return 0.0
    return (e[-1] - e[0]) / e[0]


# ============================================================
# ii at extreme — reversal trigger
# ============================================================
def detect_ii_at_extreme_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Brooks: 'ii' at TR edge or trend extreme often = reversal trigger.
    Setup logic:
      - last bar is IB (and previous is also IB, so ii pattern)
      - ii pattern is at recent high/low extreme
      - reversal entry on opposite side of ii high/low
    """
    if len(bars) < 25:
        return None
    ii_count = consecutive_inside_bars(bars, idx=-1)
    if ii_count < 2:
        return None
    a14 = atr(bars, 14)[-1]

    # ii high/low
    ii_seg = bars[-(ii_count + 1):]  # include the bar before first IB
    ii_high = max(b.h for b in ii_seg)
    ii_low = min(b.l for b in ii_seg)

    # Find recent extreme (last 30 bars)
    recent = bars[-30:-ii_count]
    if not recent:
        return None
    recent_high = max(b.h for b in recent)
    recent_low = min(b.l for b in recent)

    last = bars[-1]

    # SHORT setup: ii at recent high (within 0.5% of high)
    if abs(ii_high - recent_high) / recent_high < 0.005:
        # Trigger: break ii_low → SHORT
        # Use last bar as signal; entry on break of ii_low
        entry = ii_low - a14 * 0.05
        stop = ii_high + a14 * 0.15
        risk = abs(entry - stop)
        # Targets: 1×, 2× ii range
        ii_range = ii_high - ii_low
        # Enforce minimum target
        t1 = entry - max(risk * 1.8, ii_range * 1.0)
        t2 = entry - max(risk * 3.0, ii_range * 2.0)
        plan = TradePlan(
            setup=SetupType.FAILED_BO,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=3,
            reason=f"[V9 ii at high] ii ({ii_count} IBs) at recent high {ii_high:.0f}, range {ii_range:.0f}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9OIB.II_AT_EXTREME)

    # LONG setup: ii at recent low
    if abs(ii_low - recent_low) / recent_low < 0.005:
        entry = ii_high + a14 * 0.05
        stop = ii_low - a14 * 0.15
        risk = abs(entry - stop)
        ii_range = ii_high - ii_low
        t1 = entry + max(risk * 1.8, ii_range * 1.0)
        t2 = entry + max(risk * 3.0, ii_range * 2.0)
        plan = TradePlan(
            setup=SetupType.FAILED_BO,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=3,
            reason=f"[V9 ii at low] ii ({ii_count} IBs) at recent low {ii_low:.0f}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9OIB.II_AT_EXTREME)
    return None


# ============================================================
# Outside Bar continuation
# ============================================================
def detect_ob_continuation_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    OB closes in trend direction → with-trend continuation.

    判据:
      - last bar is OB
      - close direction matches HTF slope direction
      - HTF slope > 0.005 (or < -0.005)
      - OB body ≥ 0.5
    """
    if len(bars) < 25:
        return None
    last = bars[-1]
    if not is_outside_bar(bars, idx=-1):
        return None
    if last.body_pct < 0.5:
        return None
    a14 = atr(bars, 14)[-1]
    slope = _htf_slope(bars, tf)
    direction = outside_bar_direction(last)

    # Bull OB in bull trend → LONG
    if direction == 'BULL' and slope > 0.005:
        entry = last.h + a14 * 0.05
        stop = last.l - a14 * 0.15
        risk = abs(entry - stop)
        t1 = entry + risk * 1.8
        t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=3,
            reason=f"[V9 OB Cont LONG] OB body={last.body_pct:.2f}, bull close at {last.c:.0f}, HTF slope {slope*100:.1f}%",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9OIB.OB_CONTINUATION)

    # Bear OB in bear trend → SHORT
    if direction == 'BEAR' and slope < -0.005:
        entry = last.l - a14 * 0.05
        stop = last.h + a14 * 0.15
        risk = abs(entry - stop)
        t1 = entry - risk * 1.8
        t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=3,
            reason=f"[V9 OB Cont SHORT] OB body={last.body_pct:.2f}, bear close at {last.c:.0f}, HTF slope {slope*100:.1f}%",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9OIB.OB_CONTINUATION)

    return None


DETECTORS_V9_OIB = [
    detect_ii_at_extreme_v9,
    detect_ob_continuation_v9,
]

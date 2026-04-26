"""
brooks_v9_setups_more.py — 更多 setup.

  - detect_three_push_pb_v9       (TR Ch18 §17vicenarius-dec, 顺势 wedge flag)
  - detect_expanding_triangle_v9  (Reversals Ch6 §17vicenarius-terdec, Best Trades #7)
"""
from typing import List, Optional
from brooks_swing import (
    Bar, TradePlan, SetupType,
    ema, atr, find_swings,
)
from tf_profile import TfProfile
from signal_bar import grade_bull_signal, grade_bear_signal
from second_entry import is_second_entry


class SetupV9More:
    THREE_PUSH_PB = "Three Pushes Pullback (Wedge Flag)"
    EXPANDING_TRI = "Expanding Triangle Reversal"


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
# Three Pushes Pullback (顺势 wedge flag — Brooks TR Ch18)
# ============================================================
def detect_three_push_pb_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    与 wedge reversal 区别:
      Wedge Reversal: 在 trend 末端 3 推后反向 (countertrend)
      Three Push PB: 在 trend 中部 3 推回调后顺势 (with-trend)
                     Bull trend 里 wedge 朝下 = bear flag → bounce LONG
                     Bear trend 里 wedge 朝上 = bull flag → drop SHORT

    Brooks: trend 中的 3 推回调通常是好的顺势入场 (wedge bull/bear flag).

    判据:
      - HTF slope 明确 (|slope| > 0.01)
      - 反方向找 3 推 (在 bull trend 里找 3 个递增 lower lows = wedge 朝下)
      - 推动量递减 (push3 < 0.7 × push2)
      - signal bar = with-trend reversal (顺 trend, 不是反 trend)
      - 入场 = trend 方向
    """
    if len(bars) < max(35, tf.wedge_min_duration + 10):
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    swings = find_swings(bars, strength=tf.swing_pivot_strength)
    highs, lows = swings
    slope = _htf_slope(bars, tf)

    # ---- Bull trend → 3 PB lows (wedge bear flag) → LONG
    if slope > 0.01 and len(lows) >= 3:
        l1, l2, l3 = lows[-3], lows[-2], lows[-1]
        if l3 < len(bars) - 7:
            return None
        # 3 个递减低 (wedge 朝下)
        v1, v2, v3 = bars[l1].l, bars[l2].l, bars[l3].l
        if not (v1 > v2 > v3):
            return None
        push2 = abs(v2 - v1)
        push3 = abs(v3 - v2)
        if push3 >= 0.7 * push2:
            return None
        if l3 - l1 < tf.wedge_min_duration // 2:
            return None
        # signal bar = strong bull (with-trend)
        if grade_bull_signal(last) < 4:
            return None
        if last.l > v3 + a14 * 1.0:
            return None
        # entry = signal bar high break
        entry = last.h + a14 * 0.05
        stop = v3 - a14 * 0.15
        risk = abs(entry - stop)
        # T1 = wedge 起点 (l1's swing) — but we want to go up, so T1 = recent rally high
        recent_highs = [bars[i].h for i in highs if i > l1]
        if recent_highs:
            t1 = max(recent_highs)
        else:
            t1 = entry + risk * 1.8
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 3-Push PB Long] Bull trend (slope {slope*100:.1f}%), wedge bear flag {v1:.0f}→{v2:.0f}→{v3:.0f} (momentum decay). Strong bull signal grade={grade_bull_signal(last)}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9More.THREE_PUSH_PB)

    # ---- Bear trend → 3 rally highs (wedge bull flag) → SHORT
    if slope < -0.01 and len(highs) >= 3:
        h1, h2, h3 = highs[-3], highs[-2], highs[-1]
        if h3 < len(bars) - 7:
            return None
        v1, v2, v3 = bars[h1].h, bars[h2].h, bars[h3].h
        if not (v1 < v2 < v3):
            return None
        push2 = abs(v2 - v1)
        push3 = abs(v3 - v2)
        if push3 >= 0.7 * push2:
            return None
        if h3 - h1 < tf.wedge_min_duration // 2:
            return None
        if grade_bear_signal(last) < 4:
            return None
        if last.h < v3 - a14 * 1.0:
            return None
        entry = last.l - a14 * 0.05
        stop = v3 + a14 * 0.15
        risk = abs(entry - stop)
        recent_lows = [bars[i].l for i in lows if i > h1]
        if recent_lows:
            t1 = min(recent_lows)
        else:
            t1 = entry - risk * 1.8
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 3-Push PB Short] Bear trend (slope {slope*100:.1f}%), wedge bull flag {v1:.0f}→{v2:.0f}→{v3:.0f}. Strong bear signal grade={grade_bear_signal(last)}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9More.THREE_PUSH_PB)

    return None


# ============================================================
# Expanding Triangle (Reversals Ch6 — Best Trades #7)
# ============================================================
def detect_expanding_triangle_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Expanding Triangle / Megaphone:
      - 至少 5 个 swing 点 (3 highs + 2 lows OR 2 highs + 3 lows)
      - Highs 递增 (HH), Lows 递减 (LL) — 幅度逐次扩大
      - 末端反转 = 价格在 5th touch 反向 (从最高点反向 SHORT, 或最低点反向 LONG)

    Brooks: Expanding 三角通常发生在 climax 区, traders confused, 反转后 measured
    move = entire triangle height.

    判据:
      - 最近 htf_window 内 3 个 HH (递增) 和 3 个 LL (递减)
      - 间距合理 (≥ swing_pivot_strength × 2)
      - signal bar 在最新 swing 反向
      - 2nd entry 验证
    """
    if len(bars) < tf.htf_window:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    swings = find_swings(bars, strength=tf.swing_pivot_strength)
    highs, lows = swings

    # Need 3+ highs and 2+ lows (or vice versa)
    if len(highs) < 3 or len(lows) < 2:
        return None

    # Recent window
    cutoff = len(bars) - tf.htf_window
    recent_highs = [h for h in highs if h >= cutoff]
    recent_lows = [l for l in lows if l >= cutoff]
    if len(recent_highs) < 3 or len(recent_lows) < 3:
        return None

    # Check expanding pattern: last 3 highs HH, last 3 lows LL
    h1, h2, h3 = recent_highs[-3:]
    l1, l2, l3 = recent_lows[-3:]
    hh_pattern = bars[h1].h < bars[h2].h < bars[h3].h
    ll_pattern = bars[l1].l > bars[l2].l > bars[l3].l

    if not (hh_pattern and ll_pattern):
        return None

    # Pushes must expand
    h_push2 = bars[h2].h - bars[h1].h
    h_push3 = bars[h3].h - bars[h2].h
    l_push2 = bars[l1].l - bars[l2].l
    l_push3 = bars[l2].l - bars[l3].l

    if h_push3 < h_push2 * 1.1 or l_push3 < l_push2 * 1.1:
        return None  # not expanding enough

    # Most recent extreme: which is more recent, h3 or l3?
    most_recent = max(h3, l3)
    if most_recent < len(bars) - 7:
        return None

    if h3 > l3:
        # SHORT setup: last extreme was high
        if grade_bear_signal(last) < 4:
            return None
        if last.h > bars[h3].h:
            return None
        is2nd, why2 = is_second_entry(bars, 'SHORT', tf, min_first_grade=3)
        if not is2nd:
            return None
        entry = last.l - a14 * 0.05
        stop = bars[h3].h + a14 * 0.15
        risk = abs(entry - stop)
        # Triangle height target
        tri_height = bars[h3].h - bars[l3].l
        t1 = bars[l3].l + tri_height * 0.5
        t2 = bars[l3].l
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.MTR_2ND,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 Expanding Tri Top] HH {bars[h1].h:.0f}→{bars[h2].h:.0f}→{bars[h3].h:.0f}, LL {bars[l1].l:.0f}→{bars[l2].l:.0f}→{bars[l3].l:.0f} (expanding). Bear rev grade={grade_bear_signal(last)}. {why2}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9More.EXPANDING_TRI)
    else:
        # LONG setup
        if grade_bull_signal(last) < 4:
            return None
        if last.l < bars[l3].l:
            return None
        is2nd, why2 = is_second_entry(bars, 'LONG', tf, min_first_grade=3)
        if not is2nd:
            return None
        entry = last.h + a14 * 0.05
        stop = bars[l3].l - a14 * 0.15
        risk = abs(entry - stop)
        tri_height = bars[h3].h - bars[l3].l
        t1 = bars[h3].h - tri_height * 0.5
        t2 = bars[h3].h
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.MTR_2ND,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 Expanding Tri Bot] HH {bars[h1].h:.0f}→{bars[h2].h:.0f}→{bars[h3].h:.0f}, LL {bars[l1].l:.0f}→{bars[l2].l:.0f}→{bars[l3].l:.0f} (expanding). Bull rev grade={grade_bull_signal(last)}. {why2}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9More.EXPANDING_TRI)


DETECTORS_V9_MORE = [
    detect_three_push_pb_v9,
    detect_expanding_triangle_v9,
]

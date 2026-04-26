"""
brooks_v9_setups_v5_reconnect.py — 接回 v5 detector，严格化为 V9.

v5 写过但 V7/V8 没用：
  - detect_hldb_lhdt    顺势 HL DB (bull) / LH DT (bear)
  - detect_lldb_hhdt    反转 LL DB / HH DT  (bear/bull trend 力竭后反转)
  - detect_h2_l2        已经在 brooks_v9_setups.py 单独接回

V9 严格化要点:
  - signal bar 必须 grade ≥ 3 (顺势) 或 ≥ 4 (反转)
  - HTF slope 验证趋势方向
  - LL DB / HH DT 要求 second-entry 确认（避免在强趋势里抓底）
  - delta 阈值用 ATR 标定 (TF-aware)
"""
from typing import List, Optional
from brooks_swing import (
    Bar, TradePlan, SetupType,
    ema, atr, find_swings,
)
from tf_profile import TfProfile
from signal_bar import grade_bull_signal, grade_bear_signal
from second_entry import is_second_entry


class SetupV9Reconnect:
    HLDB_LHDT = "HL DB / LH DT in Trend"
    LLDB_HHDT = "LL DB / HH DT (Failed Leg)"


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
# HL DB / LH DT in Trend (顺势 PB 反转 = 顺势再入场 = bull/bear flag 末端)
# ============================================================
def detect_hldb_lhdt_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Brooks: HL Double Bottom in Bull Trend = bull flag 形成末端的 2 次测试不破.
    LH Double Top in Bear Trend = bear flag 末端 2 次测试不上.

    与 H2/L2 区别: H2/L2 要求 PB 的 swing low/high 计数 (2 次回调), 这个是
    单次回调中价格 2 次测试同一支撑/阻力 (相邻 bar 的 low/high 接近).
    """
    if len(bars) < 30:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    swings = find_swings(bars, strength=tf.swing_pivot_strength)
    highs, lows = swings
    slope = _htf_slope(bars, tf)

    # HL DB (bull trend → LONG)
    if slope > 0.005 and len(lows) >= 2:
        l1_idx, l2_idx = lows[-2], lows[-1]
        if l2_idx < len(bars) - tf.bo_pullback_max_bars - 2:
            return None
        # HL: l2 >= l1
        if bars[l2_idx].l < bars[l1_idx].l:
            return None
        # 2 lows must be near each other (ATR 0.6)
        if abs(bars[l2_idx].l - bars[l1_idx].l) > a14 * 0.6:
            return None
        # Signal bar with-trend grade ≥ 3
        if grade_bull_signal(last) < 3:
            return None
        if last.l > bars[l2_idx].l + a14 * 0.6:
            return None

        entry = last.h + a14 * 0.05
        stop = bars[l2_idx].l - a14 * 0.2
        risk = abs(entry - stop)
        # T1 = nearest swing high after l1
        nearby_highs = [bars[i].h for i in highs if l1_idx < i < l2_idx]
        if nearby_highs:
            t1 = max(nearby_highs)
        else:
            t1 = entry + risk * 1.8
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 HL DB] Bull (slope {slope*100:.1f}%), L1={bars[l1_idx].l:.0f} L2={bars[l2_idx].l:.0f} (Δ={abs(bars[l2_idx].l-bars[l1_idx].l):.0f}). Bull signal grade={grade_bull_signal(last)}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9Reconnect.HLDB_LHDT)

    # LH DT (bear trend → SHORT)
    if slope < -0.005 and len(highs) >= 2:
        h1_idx, h2_idx = highs[-2], highs[-1]
        if h2_idx < len(bars) - tf.bo_pullback_max_bars - 2:
            return None
        if bars[h2_idx].h > bars[h1_idx].h:
            return None
        if abs(bars[h2_idx].h - bars[h1_idx].h) > a14 * 0.6:
            return None
        if grade_bear_signal(last) < 3:
            return None
        if last.h < bars[h2_idx].h - a14 * 0.6:
            return None

        entry = last.l - a14 * 0.05
        stop = bars[h2_idx].h + a14 * 0.2
        risk = abs(entry - stop)
        nearby_lows = [bars[i].l for i in lows if h1_idx < i < h2_idx]
        if nearby_lows:
            t1 = min(nearby_lows)
        else:
            t1 = entry - risk * 1.8
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 LH DT] Bear (slope {slope*100:.1f}%), H1={bars[h1_idx].h:.0f} H2={bars[h2_idx].h:.0f} (Δ={abs(bars[h2_idx].h-bars[h1_idx].h):.0f}). Bear signal grade={grade_bear_signal(last)}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9Reconnect.HLDB_LHDT)

    return None


# ============================================================
# LL DB / HH DT (失败 leg extension → 反转)
# ============================================================
def detect_lldb_hhdt_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Brooks: LL DB in bear trend = 第二次新低但幅度小 → bear 力竭, 反转做多.
    HH DT in bull trend = 第二次新高但幅度小 → bull 力竭, 反转做空.

    关键区别 vs HL DB:
      HL DB: l2 >= l1 (PB 抬高)
      LL DB: l2 < l1 但幅度小 (失败 leg)

    V9 严格:
      - delta < 0.5 ATR (只允许极小新低)
      - signal bar grade ≥ 4 (反转级)
      - 2nd entry 验证
    """
    if len(bars) < 30:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    swings = find_swings(bars, strength=tf.swing_pivot_strength)
    highs, lows = swings
    slope = _htf_slope(bars, tf)

    # LL DB: bear trend exhausting → LONG
    if slope < -0.005 and len(lows) >= 2:
        l1_idx, l2_idx = lows[-2], lows[-1]
        if l2_idx < len(bars) - 6:
            return None
        if bars[l2_idx].l >= bars[l1_idx].l:
            return None  # not LL
        delta = bars[l1_idx].l - bars[l2_idx].l
        if delta > a14 * 0.5:
            return None  # leg too strong (still trend)
        if grade_bull_signal(last) < 4:
            return None
        if last.l > bars[l2_idx].l + a14 * 1.5:
            return None
        is2nd, why2 = is_second_entry(bars, 'LONG', tf, min_first_grade=3)
        if not is2nd:
            return None

        entry = last.h + a14 * 0.05
        stop = bars[l2_idx].l - a14 * 0.2
        risk = abs(entry - stop)
        mid_highs = [bars[i].h for i in highs if l1_idx < i < l2_idx]
        if mid_highs:
            t1 = max(mid_highs)
        else:
            t1 = entry + risk * 2.0
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        t2 = entry + risk * 3.5
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 LL DB] Bear exhaust: L1={bars[l1_idx].l:.0f} → L2={bars[l2_idx].l:.0f} (Δ={delta:.0f}<0.5ATR). Bull rev grade={grade_bull_signal(last)}. {why2}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9Reconnect.LLDB_HHDT)

    # HH DT: bull trend exhausting → SHORT
    if slope > 0.005 and len(highs) >= 2:
        h1_idx, h2_idx = highs[-2], highs[-1]
        if h2_idx < len(bars) - 6:
            return None
        if bars[h2_idx].h <= bars[h1_idx].h:
            return None
        delta = bars[h2_idx].h - bars[h1_idx].h
        if delta > a14 * 0.5:
            return None
        if grade_bear_signal(last) < 4:
            return None
        if last.h < bars[h2_idx].h - a14 * 1.5:
            return None
        is2nd, why2 = is_second_entry(bars, 'SHORT', tf, min_first_grade=3)
        if not is2nd:
            return None

        entry = last.l - a14 * 0.05
        stop = bars[h2_idx].h + a14 * 0.2
        risk = abs(entry - stop)
        mid_lows = [bars[i].l for i in lows if h1_idx < i < h2_idx]
        if mid_lows:
            t1 = min(mid_lows)
        else:
            t1 = entry - risk * 2.0
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        t2 = entry - risk * 3.5
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 HH DT] Bull exhaust: H1={bars[h1_idx].h:.0f} → H2={bars[h2_idx].h:.0f} (Δ={delta:.0f}<0.5ATR). Bear rev grade={grade_bear_signal(last)}. {why2}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9Reconnect.LLDB_HHDT)

    return None


DETECTORS_V9_RECONNECT = [
    detect_hldb_lhdt_v9,
    detect_lldb_hhdt_v9,
]

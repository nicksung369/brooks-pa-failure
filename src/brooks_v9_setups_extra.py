"""
brooks_v9_setups_extra.py — P1-C 补充 setup (Best Trades 系列).

  - detect_final_flag_v9     (§17bis / Reversals Ch7, Best Trades #3)
  - detect_dt_bear_flag_v9   (§6 + §17ter, Best Trades #4)
  - detect_db_pullback_v9    (§6 + §17ter, Best Trades #5)
  - detect_ma_gap_bar_v9     (§17vicenarius-sept, Best Trades #6)
  - detect_h3_l3_v9          (§4, wedge bull/bear flag 形)

接入方式: brooks_backtest_v9.py 把 DETECTORS_V9 + DETECTORS_V9_EXTRA 合并即可.
"""
from typing import List, Optional
from brooks_swing import (
    Bar, TradePlan, SetupType,
    ema, atr, find_swings,
)
from tf_profile import TfProfile
from signal_bar import (
    grade_bull_signal, grade_bear_signal,
    is_strong_bull_reversal, is_strong_bear_reversal,
)
from second_entry import is_second_entry
from climax_counter import count_climaxes


class SetupV9Extra:
    FINAL_FLAG = "Final Flag Reversal"
    DT_BEAR_FLAG = "Double Top Bear Flag"
    DB_PULLBACK = "Double Bottom Pullback"
    MA_GAP_BAR = "MA Gap Bar Pullback"
    H3_L3 = "H3 / L3 (3rd PB wedge flag)"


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
# Final Flag (Brooks §17bis / Reversals Ch7)
# ============================================================
def detect_final_flag_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Final Flag = 趋势末端的 horizontal TR (3-10 overlapping bars at extreme),
    含 opposite trend bars and big tails. 反转入场 = trend bar 在反方向破 flag.

    判据:
      - 之前有明确 trend (slope > 0.05 over htf_window)
      - 最近 final_flag_min_overlap bar 形成 horizontal TR (bar overlap ≥ 60%)
      - flag 期间至少 1 根反向 trend bar 或 1 根带大反向 wick 的 bar
      - signal bar = 强反转 bar 在 flag 的反方向 (grade ≥ 4)
      - 入场 = signal bar 反向破 flag low/high
    """
    flag_len = tf.final_flag_min_overlap
    if len(bars) < tf.htf_window + flag_len + 5:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]

    # Earlier window for prior trend
    pre_seg = bars[-(tf.htf_window + flag_len):-flag_len]
    if len(pre_seg) < tf.htf_window // 2:
        return None
    pre_closes = [b.c for b in pre_seg]
    pre_e = ema(pre_closes, 20)
    if len(pre_e) < 2 or pre_e[0] == 0:
        return None
    pre_slope = (pre_e[-1] - pre_e[0]) / pre_e[0]

    # Flag window = last `flag_len` bars BEFORE current
    flag_seg = bars[-(flag_len + 1):-1]
    flag_high = max(b.h for b in flag_seg)
    flag_low = min(b.l for b in flag_seg)
    flag_height = flag_high - flag_low
    if flag_height <= 0 or flag_height > a14 * 4:
        return None  # flag should be tight

    # Bar overlap rate: count bars whose body is contained in middle 60% of flag
    mid_low = flag_low + flag_height * 0.2
    mid_high = flag_high - flag_height * 0.2
    overlap = sum(1 for b in flag_seg if mid_low <= min(b.o, b.c) and max(b.o, b.c) <= mid_high)
    if overlap < flag_len * 0.5:
        return None

    # Opposite trend bar present in flag
    cc_ff = count_climaxes(bars, tf)

    if pre_slope > 0.05:
        # Climax exhaustion required for final flag reversal
        if cc_ff.bull_count < 1:
            return None
        # Bull trend → final bull flag → look for bear reversal SHORT
        opp_bars = [b for b in flag_seg if b.is_bear and b.body_pct > 0.5]
        if not opp_bars:
            return None
        if grade_bear_signal(last) < 4:
            return None
        # last bar must close below flag low or be strong bear reversal at flag high
        if last.c >= flag_low - a14 * 0.05:
            # need to be strong reversal at top, breaking through is_signal
            if last.h < flag_high - a14 * 0.3:
                return None
        entry = last.l - a14 * 0.05
        stop = max(flag_high, last.h) + a14 * 0.15
        risk = abs(entry - stop)
        # Targets: trend mid + trend start
        trend_high = max(b.h for b in pre_seg)
        trend_low = min(b.l for b in pre_seg)
        trend_height = trend_high - trend_low
        t1 = entry - trend_height * 0.4
        t2 = trend_low + trend_height * 0.1
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.MTR_2ND,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 Final Flag Top] Prior bull (slope {pre_slope*100:.1f}%), {overlap}/{flag_len} bars overlap in {flag_low:.0f}-{flag_high:.0f}. Strong bear rev grade={grade_bear_signal(last)}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9Extra.FINAL_FLAG)

    if pre_slope < -0.05:
        if cc_ff.bear_count < 1:
            return None
        opp_bars = [b for b in flag_seg if b.is_bull and b.body_pct > 0.5]
        if not opp_bars:
            return None
        if grade_bull_signal(last) < 4:
            return None
        if last.c <= flag_high + a14 * 0.05:
            if last.l > flag_low + a14 * 0.3:
                return None
        entry = last.h + a14 * 0.05
        stop = min(flag_low, last.l) - a14 * 0.15
        risk = abs(entry - stop)
        trend_high = max(b.h for b in pre_seg)
        trend_low = min(b.l for b in pre_seg)
        trend_height = trend_high - trend_low
        t1 = entry + trend_height * 0.4
        t2 = trend_high - trend_height * 0.1
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.MTR_2ND,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 Final Flag Bot] Prior bear (slope {pre_slope*100:.1f}%), {overlap}/{flag_len} bars overlap in {flag_low:.0f}-{flag_high:.0f}. Strong bull rev grade={grade_bull_signal(last)}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9Extra.FINAL_FLAG)

    return None


# ============================================================
# Double Top Bear Flag (Brooks §6 + §17ter)
# ============================================================
def detect_dt_bear_flag_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Double Top: 2 swing highs within 0.5% of each other in last htf_window.
    Bear flag forms at the second top (lower-2 short at MA test).

    判据:
      - 找 2 个 swing high (相距 ≥ 8 bar) within 0.5% tolerance
      - 第二个 high 在最近 ≤ 8 bar
      - 第二个 high 接近 EMA20 (within 1 ATR)
      - signal bar = strong bear rev (grade ≥ 4)
      - 2nd entry confirmed
    """
    if len(bars) < tf.htf_window + 5:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    swings = find_swings(bars, strength=tf.swing_pivot_strength)
    highs, _ = swings
    if len(highs) < 2:
        return None
    closes = [b.c for b in bars]
    e20 = ema(closes, 20)

    # Look for double top in recent highs
    recent_highs = [h for h in highs if h >= len(bars) - tf.htf_window]
    if len(recent_highs) < 2:
        return None

    # Try pairs (top1, top2) with top2 most recent
    for i in range(len(recent_highs) - 1, -1, -1):
        top2_idx = recent_highs[i]
        if top2_idx < len(bars) - 8:
            continue  # second top must be recent
        for j in range(i - 1, -1, -1):
            top1_idx = recent_highs[j]
            if top2_idx - top1_idx < 8:
                continue
            if top2_idx - top1_idx > tf.htf_window:
                break
            top1_h = bars[top1_idx].h
            top2_h = bars[top2_idx].h
            tol = max(top1_h, top2_h) * 0.005  # 0.5%
            if abs(top1_h - top2_h) > tol:
                continue
            # Top2 near EMA (Low 2 short at MA test)
            ema_at_top2 = e20[top2_idx]
            if abs(top2_h - ema_at_top2) > a14 * 1.5:
                continue
            # Signal bar = strong bear reversal (now)
            if grade_bear_signal(last) < 4:
                continue
            # Last bar must not exceed top2.h
            if last.h > max(top1_h, top2_h):
                continue
            # 2nd entry
            is2nd, why2 = is_second_entry(bars, 'SHORT', tf, min_first_grade=3)
            if not is2nd:
                continue

            entry = last.l - a14 * 0.05
            stop = max(top1_h, top2_h, last.h) + a14 * 0.15
            risk = abs(entry - stop)
            # Find lowest pivot between tops as T1
            mid_seg = bars[top1_idx:top2_idx]
            mid_low = min(b.l for b in mid_seg)
            t1 = mid_low
            if abs(t1 - entry) / risk < 1.5:
                t1 = entry - risk * 1.8
            t2 = entry - (entry - mid_low) * 1.5
            if abs(t2 - entry) / risk < 2.5:
                t2 = entry - risk * 3.0
            plan = TradePlan(
                setup=SetupType.MTR_2ND,
                side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
                reason=f"[V9 DT Bear Flag] DT @ {top1_h:.0f}/{top2_h:.0f} (Δ={abs(top1_h-top2_h):.1f}), top2 near EMA. Strong bear rev grade={grade_bear_signal(last)}. {why2}",
                timestamp=last.ts, symbol=symbol, timeframe=tf.name,
            )
            return _attach(plan, last, SetupV9Extra.DT_BEAR_FLAG)
    return None


# ============================================================
# Double Bottom Pullback (Brooks §6 + §17ter)
# ============================================================
def detect_db_pullback_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """Mirror of DT Bear Flag for LONG entry at second bottom + BO test."""
    if len(bars) < tf.htf_window + 5:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    swings = find_swings(bars, strength=tf.swing_pivot_strength)
    _, lows = swings
    if len(lows) < 2:
        return None
    closes = [b.c for b in bars]
    e20 = ema(closes, 20)

    recent_lows = [l for l in lows if l >= len(bars) - tf.htf_window]
    if len(recent_lows) < 2:
        return None

    for i in range(len(recent_lows) - 1, -1, -1):
        bot2_idx = recent_lows[i]
        if bot2_idx < len(bars) - 8:
            continue
        for j in range(i - 1, -1, -1):
            bot1_idx = recent_lows[j]
            if bot2_idx - bot1_idx < 8:
                continue
            if bot2_idx - bot1_idx > tf.htf_window:
                break
            bot1_l = bars[bot1_idx].l
            bot2_l = bars[bot2_idx].l
            tol = min(bot1_l, bot2_l) * 0.005
            if abs(bot1_l - bot2_l) > tol:
                continue
            ema_at_bot2 = e20[bot2_idx]
            if abs(bot2_l - ema_at_bot2) > a14 * 1.5:
                continue
            if grade_bull_signal(last) < 4:
                continue
            if last.l < min(bot1_l, bot2_l):
                continue
            is2nd, why2 = is_second_entry(bars, 'LONG', tf, min_first_grade=3)
            if not is2nd:
                continue

            entry = last.h + a14 * 0.05
            stop = min(bot1_l, bot2_l, last.l) - a14 * 0.15
            risk = abs(entry - stop)
            mid_seg = bars[bot1_idx:bot2_idx]
            mid_high = max(b.h for b in mid_seg)
            t1 = mid_high
            if abs(t1 - entry) / risk < 1.5:
                t1 = entry + risk * 1.8
            t2 = entry + (mid_high - entry) * 1.5
            if abs(t2 - entry) / risk < 2.5:
                t2 = entry + risk * 3.0
            plan = TradePlan(
                setup=SetupType.MTR_2ND,
                side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
                reason=f"[V9 DB Pullback] DB @ {bot1_l:.0f}/{bot2_l:.0f} (Δ={abs(bot1_l-bot2_l):.1f}), bot2 near EMA. Strong bull rev grade={grade_bull_signal(last)}. {why2}",
                timestamp=last.ts, symbol=symbol, timeframe=tf.name,
            )
            return _attach(plan, last, SetupV9Extra.DB_PULLBACK)
    return None


# ============================================================
# MA Gap Bar (Brooks §17vicenarius-sept)
# ============================================================
def detect_ma_gap_bar_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Brooks: bar that has been away from EMA20 for 20+ bars (no touch) is at trend
    extreme. Reversal back to EMA is high probability (counter-trend scalp).

    判据:
      - last 20-30 bar 都没碰过 EMA20 (high < ema for bear gap, low > ema for bull gap)
      - 当前 bar = 强反转 grade 4+
      - 入场 = signal bar 反向破
      - 目标 = EMA20
    """
    gap_lookback = 20
    if len(bars) < gap_lookback + 10:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    closes = [b.c for b in bars]
    e20 = ema(closes, 20)

    seg = bars[-gap_lookback:]
    e_seg = e20[-gap_lookback:]

    # Bull gap: all bars' low > EMA (price way above MA)
    above_count = sum(1 for b, e in zip(seg, e_seg) if b.l > e)
    below_count = sum(1 for b, e in zip(seg, e_seg) if b.h < e)

    # SHORT bar: 20+ bars all above EMA → counter-trend SHORT to EMA
    if above_count >= gap_lookback - 1:
        gap_size = (last.l - e20[-1]) / e20[-1]
        if gap_size < 0.005:  # need real gap (≥ 0.5%)
            return None
        if grade_bear_signal(last) < 4:
            return None
        entry = last.l - a14 * 0.05
        stop = last.h + a14 * 0.15
        risk = abs(entry - stop)
        t1 = e20[-1] + a14 * 0.5  # near EMA
        t2 = e20[-1]
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.MTR_2ND,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=3,
            reason=f"[V9 MA Gap SHORT] {gap_lookback}+ bars above EMA20. Gap {gap_size*100:.2f}%. Strong bear rev grade={grade_bear_signal(last)}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9Extra.MA_GAP_BAR)

    # LONG: 20+ bars all below EMA
    if below_count >= gap_lookback - 1:
        gap_size = (e20[-1] - last.h) / e20[-1]
        if gap_size < 0.005:
            return None
        if grade_bull_signal(last) < 4:
            return None
        entry = last.h + a14 * 0.05
        stop = last.l - a14 * 0.15
        risk = abs(entry - stop)
        t1 = e20[-1] - a14 * 0.5
        t2 = e20[-1]
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.MTR_2ND,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=3,
            reason=f"[V9 MA Gap LONG] {gap_lookback}+ bars below EMA20. Gap {gap_size*100:.2f}%. Strong bull rev grade={grade_bull_signal(last)}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9Extra.MA_GAP_BAR)
    return None


# ============================================================
# H3 / L3 (Brooks §4 — 3rd PB = wedge bull flag / wedge bear flag)
# ============================================================
def detect_h3_l3_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    H3 = bull trend with 3 pullbacks (wedge bull flag).
    L3 = bear trend with 3 rallies (wedge bear flag).

    比 H2/L2 严格度高 (额外多一推) 但 trader's equation 仍正期望.
    入场逻辑同 H2/L2，targets 略保守 (因为更接近 trend 末端).
    """
    if len(bars) < 40:
        return None
    closes = [b.c for b in bars]
    e20 = ema(closes, 20)
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    swings = find_swings(bars, strength=tf.swing_pivot_strength)
    highs, lows = swings
    if len(e20) < tf.htf_window:
        return None

    closes_recent = [b.c for b in bars[-tf.htf_window:]]
    e_recent = ema(closes_recent, 20)
    if e_recent[0] == 0:
        return None
    slope = (e_recent[-1] - e_recent[0]) / e_recent[0]

    # H3 (bull trend with 3 PB lows)
    if slope > 0.005 and len(lows) >= 3 and len(highs) >= 2:
        l1, l2, l3 = lows[-3], lows[-2], lows[-1]
        if l3 < len(bars) - tf.bo_pullback_max_bars - 2:
            return None
        # All HL or equal
        if not (bars[l1].l <= bars[l2].l <= bars[l3].l):
            return None
        # Highs between
        h_between = [h for h in highs if l2 < h < l3]
        if not h_between:
            return None
        h2_idx = h_between[-1]
        # Signal bar
        if grade_bull_signal(last) < 3:
            return None
        if last.l > bars[l3].l + a14 * 1.5:
            return None
        entry = last.h + a14 * 0.05
        stop = bars[l3].l - a14 * 0.2
        risk = abs(entry - stop)
        t1 = bars[h2_idx].h
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.5
        t2 = entry + risk * 2.5  # 保守 (trend 接近末端)
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=3,
            reason=f"[V9 H3] Bull (slope {slope*100:.1f}%), 3 PBs L1/L2/L3 = {bars[l1].l:.0f}/{bars[l2].l:.0f}/{bars[l3].l:.0f}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9Extra.H3_L3)

    # L3 mirror
    if slope < -0.005 and len(highs) >= 3 and len(lows) >= 2:
        h1, h2, h3 = highs[-3], highs[-2], highs[-1]
        if h3 < len(bars) - tf.bo_pullback_max_bars - 2:
            return None
        if not (bars[h1].h >= bars[h2].h >= bars[h3].h):
            return None
        l_between = [l for l in lows if h2 < l < h3]
        if not l_between:
            return None
        l2_idx = l_between[-1]
        if grade_bear_signal(last) < 3:
            return None
        if last.h < bars[h3].h - a14 * 1.5:
            return None
        entry = last.l - a14 * 0.05
        stop = bars[h3].h + a14 * 0.2
        risk = abs(entry - stop)
        t1 = bars[l2_idx].l
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.5
        t2 = entry - risk * 2.5
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=3,
            reason=f"[V9 L3] Bear (slope {slope*100:.1f}%), 3 rallies H1/H2/H3 = {bars[h1].h:.0f}/{bars[h2].h:.0f}/{bars[h3].h:.0f}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9Extra.H3_L3)

    return None


# ============================================================
# Detector list (extra)
# ============================================================
DETECTORS_V9_EXTRA = [
    detect_final_flag_v9,    # Best Trades #3
    detect_dt_bear_flag_v9,  # Best Trades #4
    detect_db_pullback_v9,   # Best Trades #5
    detect_ma_gap_bar_v9,    # Best Trades #6
    detect_h3_l3_v9,         # H2/L2 顺势扩展
]

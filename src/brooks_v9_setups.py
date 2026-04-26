"""
brooks_v9_setups.py — V9 Brooks PA detectors using new foundation.

Refactor of V8 strict detectors + new setups:
  V8 carry-overs (refactored to use SignalBar grading + 2nd entry primitive):
    - detect_wedge_reversal_v9
    - detect_failed_bo_v9
    - detect_bo_pullback_v9
  P0 add (re-attach v5 with strict guards):
    - detect_h2_l2_v9       (Brooks §4 顺势主力)
  P1 add (new):
    - detect_mtr_v9         (Brooks §11 Best Trades #1)
    - detect_two_failed_v9  (Brooks §17qua #10)

All detectors share these properties:
  - Take TfProfile for time-aware thresholds
  - Use signal_bar grade ladder (not binary body_pct)
  - Attach signal_bar + setup_label to plan for downstream gate
  - Use TL primitives where appropriate
"""
from typing import List, Optional
from brooks_swing import (
    Bar, TradePlan, SetupType,
    ema, atr, find_swings,
    detect_recent_tr,
    RISK_PER_TRADE_USDT, TOTAL_CAPITAL_USDT,
)
from tf_profile import TfProfile
from signal_bar import (
    grade_bull_signal, grade_bear_signal,
    is_strong_bull_reversal, is_strong_bear_reversal,
    is_acceptable_bull_with_trend, is_acceptable_bear_with_trend,
)
from second_entry import is_second_entry
from trend_lines import fit_wedge_tl, detect_major_tl_break
from climax_counter import count_climaxes, consecutive_climax_count


# ============================================================
# Setup labels
# ============================================================
class SetupV9:
    WEDGE_REV = "Wedge Reversal (V9)"
    FAILED_BO = "Failed BO + Reversal (V9)"
    BO_PULLBACK = "Breakout Pullback (V9)"
    H2_L2 = "H2 / L2 (PB count)"
    MTR = "Major Trend Reversal (V9)"
    TWO_FAILED = "2 Failed Attempts → Reversal"


# ============================================================
# Helpers
# ============================================================
def _htf_slope(bars: List[Bar], tf: TfProfile) -> float:
    if len(bars) < tf.htf_window:
        return 0.0
    closes = [b.c for b in bars[-tf.htf_window:]]
    e = ema(closes, 20)
    if not e or e[0] == 0:
        return 0.0
    return (e[-1] - e[0]) / e[0]


def _attach(plan: TradePlan, signal_bar: Bar, label: str) -> TradePlan:
    plan.signal_bar = signal_bar
    plan.setup_label = label
    return plan


# ============================================================
# V9.1 Wedge Reversal (uses TL primitive + signal bar grade + 2nd entry)
# ============================================================
def detect_wedge_reversal_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    if len(bars) < max(35, tf.wedge_min_duration + 10):
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    swings = find_swings(bars, strength=tf.swing_pivot_strength)
    highs, lows = swings
    slope = _htf_slope(bars, tf)

    def find_3push(piv: List[int], direction: str):
        if len(piv) < 3:
            return None
        p1, p2, p3 = piv[-3], piv[-2], piv[-1]
        if p3 < len(bars) - 7:
            return None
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
            return None
        if p3 - p1 < tf.wedge_min_duration:
            return None
        return {'pivots': [p1, p2, p3], 'levels': [v1, v2, v3]}

    # Climax counter for wedge — exhaustion signal
    cc_w = count_climaxes(bars, tf)

    # ---- Wedge top → SHORT
    w = find_3push(highs, 'UP')
    if w:
        if slope > 0.05:
            return None  # strong bull = wedge flag, skip
        # Climax requirement: at least 1 bull climax in window
        if cc_w.bull_count < 1:
            return None
        # Signal bar: bear reversal grade >= 4
        if grade_bear_signal(last) < 4:
            return None
        wedge_high = w['levels'][-1]
        if last.h > wedge_high:
            return None
        # TL break
        tl = fit_wedge_tl(bars, w['pivots'], 'UP')
        if not tl or not tl.is_broken_by(bars):
            return None
        # 2nd entry
        is2nd, why2 = is_second_entry(bars, 'SHORT', tf, min_first_grade=3)
        if not is2nd:
            return None
        entry = last.l - a14 * 0.05
        stop = wedge_high + a14 * 0.15
        risk = abs(entry - stop)
        wedge_start_low = min(bars[w['pivots'][0] - 2:w['pivots'][0] + 2], key=lambda b: b.l).l
        mm = wedge_high - wedge_start_low
        t1 = entry - mm * 0.6
        t2 = entry - mm * 1.2
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.WEDGE_REV,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
            reason=f"[V9 Wedge Top] 3 pushes momentum decay, TL broken, 2nd entry. {why2}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9.WEDGE_REV)

    # ---- Wedge bottom → LONG
    w = find_3push(lows, 'DOWN')
    if w:
        if slope < -0.05:
            return None
        if cc_w.bear_count < 1:
            return None
        if grade_bull_signal(last) < 4:
            return None
        wedge_low = w['levels'][-1]
        if last.l < wedge_low:
            return None
        tl = fit_wedge_tl(bars, w['pivots'], 'DOWN')
        if not tl or not tl.is_broken_by(bars):
            return None
        is2nd, why2 = is_second_entry(bars, 'LONG', tf, min_first_grade=3)
        if not is2nd:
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
            reason=f"[V9 Wedge Bot] 3 pushes momentum decay, TL broken, 2nd entry. {why2}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9.WEDGE_REV)

    return None


# ============================================================
# V9.2 Failed BO + Reversal (TR-edge false break)
# ============================================================
def detect_failed_bo_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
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

    # ---- LONG: TR low Failed BO
    if prev.l < tr.low and last.is_bull:
        if tr.low - prev.l < a14 * 0.15:
            return None
        if grade_bull_signal(last) < 4:
            return None
        if last.c <= tr.low + tr_height * 0.3:
            return None
        entry = last.h + a14 * 0.05
        stop = min(prev.l, last.l) - a14 * 0.15
        risk = abs(entry - stop)
        t1 = (tr.high + tr.low) / 2
        t2 = tr.high
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.FAILED_BO,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
            reason=f"[V9 Failed BO Long] TR[{tr.low:.0f}-{tr.high:.0f}] prev broke {prev.l:.0f}, strong bull rev grade={grade_bull_signal(last)}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9.FAILED_BO)

    # ---- SHORT: TR high Failed BO
    if prev.h > tr.high and last.is_bear:
        if prev.h - tr.high < a14 * 0.15:
            return None
        if grade_bear_signal(last) < 4:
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
            reason=f"[V9 Failed BO Short] TR[{tr.low:.0f}-{tr.high:.0f}] prev broke {prev.h:.0f}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9.FAILED_BO)

    return None


# ============================================================
# V9.3 Breakout Pullback (with-trend)
# ============================================================
def detect_bo_pullback_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    if len(bars) < 30:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    slope = _htf_slope(bars, tf)

    for bo_back in range(tf.bo_pullback_min_bars, tf.bo_pullback_max_bars + 1):
        if len(bars) - bo_back - 10 < 0:
            continue
        bo_idx = len(bars) - bo_back
        bo = bars[bo_idx]

        # Bull BO → LONG BPB
        if bo.is_bull and bo.body_pct > 0.7 and bo.close_in_top_quarter:
            if slope < 0.005:
                continue
            prior_high = max(b.h for b in bars[max(0, bo_idx - 10):bo_idx])
            if bo.c <= prior_high + a14 * 0.3:
                continue
            post = bars[bo_idx + 1:-1]
            if not post:
                continue
            pb_low = min(b.l for b in post)
            if pb_low < bo.l:
                continue
            bo_height = bo.h - bo.l
            if bo_height <= 0:
                continue
            pb_depth = bo.h - pb_low
            if pb_depth < bo_height * 0.3:
                continue
            if grade_bull_signal(last) < 4:
                continue
            if last.l > pb_low + a14 * 0.5:
                continue
            entry = last.h + a14 * 0.05
            stop = min(last.l, pb_low) - a14 * 0.15
            risk = abs(entry - stop)
            mm = bo_height
            t1 = bo.h + mm * 1.0
            t2 = bo.h + mm * 2.0
            if abs(t1 - entry) / risk < 1.5:
                t1 = entry + risk * 1.8
            if abs(t2 - entry) / risk < 2.5:
                t2 = entry + risk * 3.0
            plan = TradePlan(
                setup=SetupType.FAILED_BO,
                side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
                reason=f"[V9 BPB Long] BO bar -{bo_back}, PB low {pb_low:.0f} held BO low {bo.l:.0f}, slope {slope*100:.1f}%",
                timestamp=last.ts, symbol=symbol, timeframe=tf.name,
            )
            return _attach(plan, last, SetupV9.BO_PULLBACK)

        # Bear BO → SHORT BPB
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
                continue
            bo_height = bo.h - bo.l
            if bo_height <= 0:
                continue
            pb_depth = pb_high - bo.l
            if pb_depth < bo_height * 0.3:
                continue
            if grade_bear_signal(last) < 4:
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
                reason=f"[V9 BPB Short] BO bar -{bo_back}, PB high {pb_high:.0f} held BO high {bo.h:.0f}",
                timestamp=last.ts, symbol=symbol, timeframe=tf.name,
            )
            return _attach(plan, last, SetupV9.BO_PULLBACK)
    return None


# ============================================================
# V9.4 H2 / L2 Pullback Counting (Brooks §4 with-trend main setup)
# ============================================================
def detect_h2_l2_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Brooks §4: H2 = bull trend, 2 pullback completed, signal bar at PB low.
    L2 mirror.

    V9 strict (vs v5):
      - Trend confirmed by EMA20 slope >= 0.005 (bull) / <= -0.005 (bear)
      - Signal bar grade >= 3 (with-trend = lower bar OK per §2.4)
      - L2/H2 must be HL (bull) or LH (bear) — not LL/HH
      - L2 within last bo_pullback_max_bars
    """
    if len(bars) < 30:
        return None
    closes = [b.c for b in bars]
    e20 = ema(closes, 20)
    if len(e20) < tf.htf_window:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    swings = find_swings(bars, strength=tf.swing_pivot_strength)
    highs, lows = swings
    # Trend by slope
    slope = _htf_slope(bars, tf)
    is_bull = slope > 0.005
    is_bear = slope < -0.005
    if not (is_bull or is_bear):
        return None

    # ---- H2 (bull trend → LONG)
    if is_bull and len(lows) >= 2 and len(highs) >= 1:
        l1_idx, l2_idx = lows[-2], lows[-1]
        if l2_idx < len(bars) - tf.bo_pullback_max_bars - 2:
            return None
        h_between = [h for h in highs if l1_idx < h < l2_idx]
        if not h_between:
            return None
        h1_idx = h_between[-1]
        # HL or equal
        if bars[l2_idx].l < bars[l1_idx].l:
            return None
        if bars[h1_idx].h <= bars[l1_idx].h:
            return None
        # Signal bar with-trend
        if grade_bull_signal(last) < 3:
            return None
        if last.l > bars[l2_idx].l + a14 * 1.5:
            return None
        entry = last.h + a14 * 0.05
        stop = bars[l2_idx].l - a14 * 0.2
        risk = abs(entry - stop)
        t1 = bars[h1_idx].h
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        t2 = bars[h1_idx].h + (bars[h1_idx].h - bars[l2_idx].l)
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 H2] Bull trend slope {slope*100:.1f}%, L1 {bars[l1_idx].l:.0f} → H1 {bars[h1_idx].h:.0f} → L2 {bars[l2_idx].l:.0f} (HL). Bull signal grade={grade_bull_signal(last)}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9.H2_L2)

    # ---- L2 (bear trend → SHORT)
    if is_bear and len(highs) >= 2 and len(lows) >= 1:
        h1_idx, h2_idx = highs[-2], highs[-1]
        if h2_idx < len(bars) - tf.bo_pullback_max_bars - 2:
            return None
        l_between = [l for l in lows if h1_idx < l < h2_idx]
        if not l_between:
            return None
        l1_idx = l_between[-1]
        if bars[h2_idx].h > bars[h1_idx].h:
            return None
        if bars[l1_idx].l >= bars[h1_idx].l:
            return None
        if grade_bear_signal(last) < 3:
            return None
        if last.h < bars[h2_idx].h - a14 * 1.5:
            return None
        entry = last.l - a14 * 0.05
        stop = bars[h2_idx].h + a14 * 0.2
        risk = abs(entry - stop)
        t1 = bars[l1_idx].l
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        t2 = bars[l1_idx].l - (bars[h2_idx].h - bars[l1_idx].l)
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 L2] Bear trend slope {slope*100:.1f}%, H1 {bars[h1_idx].h:.0f} → L1 {bars[l1_idx].l:.0f} → H2 {bars[h2_idx].h:.0f} (LH). Bear signal grade={grade_bear_signal(last)}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9.H2_L2)

    return None


# ============================================================
# V9.5 Major Trend Reversal (Brooks §11 Best Trades #1)
# ============================================================
def detect_mtr_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Brooks §11.1 four elements (MUST ALL HOLD):
      1. A trend on the chart
      2. Counter-trend move strong enough to break TL (and usually MA)
      3. Test of trend's extreme (HH/DT/LH for bull→bear, LL/DB/HL for bear→bull)
      4. Second reversal going far enough

    Implementation:
      - Window = htf_window × 1.5 (need to see "trend → break → test")
      - Step 1: detect prior trend (slope abs > 0.05 over first 60% of window)
      - Step 2: detect TL break in middle 20% of window
      - Step 3: test of old extreme = recent swing in last 20% close to but
        not exceeding old extreme by much (>5 ATR fail per §11.4)
      - Step 4: current bar = strong reversal signal (grade 4+)
        AND 2nd entry (prior failed reversal in last lookback)
    """
    win = int(tf.htf_window * 1.5)
    if len(bars) < win + 5:
        return None

    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    seg = bars[-win:]
    n = len(seg)
    n_global = len(bars)

    # Step 1: prior trend in first 60% of window
    early = seg[:int(n * 0.6)]
    if len(early) < 20:
        return None
    early_closes = [b.c for b in early]
    early_e = ema(early_closes, 20)
    if len(early_e) < 2 or early_e[0] == 0:
        return None
    early_slope = (early_e[-1] - early_e[0]) / early_e[0]

    # Step 2-4 differs by bull-end-reversal (we go SHORT) vs bear-end-reversal (LONG)
    swings_global = find_swings(bars, strength=tf.swing_pivot_strength)
    swing_highs, swing_lows = swings_global

    # Climax check: 3+ climaxes in same direction → mandatory 10-bar 2-leg PB
    # (Brooks Trends Ch2: 3 climaxes →强制等 PB)
    cc = count_climaxes(bars, tf)

    # ---- BULL trend ending → SHORT MTR
    if early_slope > 0.05:
        # If 3+ bull climaxes recently, the trend is exhausting fast — high conviction
        bull_climax_count = cc.bull_count
        # If too few climaxes (no exhaustion signal), MTR is premature
        if bull_climax_count < 1:
            return None
        # Find the trend extreme = highest high in early+mid 80%
        scan_until = int(n * 0.85)
        if scan_until <= 0:
            return None
        extreme_idx_local = max(range(scan_until), key=lambda i: seg[i].h)
        extreme_high = seg[extreme_idx_local].h
        extreme_idx_global = (n_global - n) + extreme_idx_local

        # Step 2: TL break — recent close below a bull TL
        recent_lows = [l for l in swing_lows if l > extreme_idx_global and l < n_global - 2]
        if len(recent_lows) < 2:
            return None
        # Use bull TL between most recent 2 PB lows BEFORE the test
        tl_break_event = detect_major_tl_break(bars, swing_highs, swing_lows,
                                                lookback=win)
        if tl_break_event != 'BULL_TL_BROKEN':
            return None

        # Step 3: test of extreme — most recent swing high near extreme
        tested_idx = None
        for h in reversed(swing_highs):
            if h <= extreme_idx_global:
                break
            if h >= n_global - 6:
                continue
            tested_idx = h
            break
        if tested_idx is None:
            return None
        test_h = bars[tested_idx].h
        # Test must be near extreme: |test - extreme| / extreme < 0.5%, or LH
        diff_pct = abs(test_h - extreme_high) / extreme_high * 100
        if diff_pct > 1.0:
            return None
        # If test made HH > extreme, must not be too high (Brooks: HH > 5 bar restart count)
        if test_h > extreme_high:
            bars_above = sum(1 for i in range(tested_idx, n_global)
                             if bars[i].h > extreme_high)
            if bars_above > 5:
                return None

        # Step 4: current bar = strong bear reversal AND 2nd entry
        if grade_bear_signal(last) < 4:
            return None
        is2nd, why2 = is_second_entry(bars, 'SHORT', tf, min_first_grade=3)
        if not is2nd:
            return None

        entry = last.l - a14 * 0.05
        stop = max(test_h, last.h) + a14 * 0.15
        risk = abs(entry - stop)
        # T1 = trend start (wedge/flag origin) — approximate as start of early window
        trend_start_low = min(seg[:int(n * 0.3)], key=lambda b: b.l).l
        t1 = trend_start_low + (extreme_high - trend_start_low) * 0.5
        t2 = trend_start_low
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.MTR_2ND,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
            reason=f"[V9 MTR Top] Prior bull trend (slope {early_slope*100:.1f}%), TL broken, test of extreme {extreme_high:.0f} ({diff_pct:.2f}% off), strong bear reversal 2nd entry. {why2}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9.MTR)

    # ---- BEAR trend ending → LONG MTR
    if early_slope < -0.05:
        bear_climax_count = cc.bear_count
        if bear_climax_count < 1:
            return None
        scan_until = int(n * 0.85)
        if scan_until <= 0:
            return None
        extreme_idx_local = min(range(scan_until), key=lambda i: seg[i].l)
        extreme_low = seg[extreme_idx_local].l
        extreme_idx_global = (n_global - n) + extreme_idx_local

        tl_break_event = detect_major_tl_break(bars, swing_highs, swing_lows,
                                                lookback=win)
        if tl_break_event != 'BEAR_TL_BROKEN':
            return None

        tested_idx = None
        for l in reversed(swing_lows):
            if l <= extreme_idx_global:
                break
            if l >= n_global - 6:
                continue
            tested_idx = l
            break
        if tested_idx is None:
            return None
        test_l = bars[tested_idx].l
        diff_pct = abs(test_l - extreme_low) / extreme_low * 100
        if diff_pct > 1.0:
            return None
        if test_l < extreme_low:
            bars_below = sum(1 for i in range(tested_idx, n_global)
                             if bars[i].l < extreme_low)
            if bars_below > 5:
                return None

        if grade_bull_signal(last) < 4:
            return None
        is2nd, why2 = is_second_entry(bars, 'LONG', tf, min_first_grade=3)
        if not is2nd:
            return None

        entry = last.h + a14 * 0.05
        stop = min(test_l, last.l) - a14 * 0.15
        risk = abs(entry - stop)
        trend_start_high = max(seg[:int(n * 0.3)], key=lambda b: b.h).h
        t1 = trend_start_high - (trend_start_high - extreme_low) * 0.5
        t2 = trend_start_high
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.MTR_2ND,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
            reason=f"[V9 MTR Bot] Prior bear trend (slope {early_slope*100:.1f}%), TL broken, test of extreme {extreme_low:.0f} ({diff_pct:.2f}% off), strong bull reversal 2nd entry. {why2}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9.MTR)

    return None


# ============================================================
# V9.6 2 Failed Attempts → Reversal (Brooks §17qua #10)
# ============================================================
def detect_two_failed_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Brooks §17qua #10: "2 failed attempts in same direction at SAME PRICE LEVEL
    → reverse trade is high probability."

    V9.1 修正 (V9.0 太松导致 87% 交易都是这个 setup):
      - 2 failed attempts 必须在 ATR 0.8 范围内 (同一价位 cluster)
      - first attempt 的 signal bar 必须 grade >= 4 (强 signal 失败才有意义)
      - current bar 必须 grade 5 (最强反转 bar)
      - 2 failed attempts 间隔不能太近 (≥ 3 bar)
      - lookback 缩短到 second_entry_lookback (不是 ×2)
    """
    lookback = tf.second_entry_lookback
    if len(bars) < lookback + 5:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]

    def count_failed(side: str) -> List[int]:
        from second_entry import find_first_attempt
        results = []
        cursor_end = len(bars) - 2
        while cursor_end > len(bars) - lookback - 2:
            sub = bars[:cursor_end + 1]
            idx = find_first_attempt(sub, side=side,
                                      lookback=lookback,
                                      min_grade=4,                     # ↑ from 3
                                      max_followthrough_bars=lookback // 2)
            if idx is None:
                break
            # Avoid too-close repeats
            if results and abs(idx - results[-1]) < 3:
                cursor_end = idx - 2
                continue
            results.append(idx)
            cursor_end = idx - 2
            if len(results) >= 2:
                break
        return results

    # 2 failed bull → SHORT
    failed_bulls = count_failed('LONG')
    if (len(failed_bulls) >= 2
        and grade_bear_signal(last) >= 5):                            # ↑ from 4
        # Failed attempts must cluster near same price (ATR 0.8 range)
        f1_h = bars[failed_bulls[0]].h
        f2_h = bars[failed_bulls[1]].h
        if abs(f1_h - f2_h) > a14 * 0.8:
            return None
        recent_high = max(f1_h, f2_h)
        entry = last.l - a14 * 0.05
        stop = max(recent_high, last.h) + a14 * 0.15
        risk = abs(entry - stop)
        t1 = entry - risk * 1.8
        t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.FAILED_BO,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
            reason=f"[V9.1 2-Failed Short] 2 prior bull attempts clustered @ {f1_h:.0f}/{f2_h:.0f} (Δ={abs(f1_h-f2_h):.1f}<0.8ATR). Grade-5 bear reversal.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9.TWO_FAILED)

    # 2 failed bear → LONG
    failed_bears = count_failed('SHORT')
    if (len(failed_bears) >= 2
        and grade_bull_signal(last) >= 5):
        f1_l = bars[failed_bears[0]].l
        f2_l = bars[failed_bears[1]].l
        if abs(f1_l - f2_l) > a14 * 0.8:
            return None
        recent_low = min(f1_l, f2_l)
        entry = last.h + a14 * 0.05
        stop = min(recent_low, last.l) - a14 * 0.15
        risk = abs(entry - stop)
        t1 = entry + risk * 1.8
        t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.FAILED_BO,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
            reason=f"[V9.1 2-Failed Long] 2 prior bear attempts clustered @ {f1_l:.0f}/{f2_l:.0f} (Δ={abs(f1_l-f2_l):.1f}<0.8ATR). Grade-5 bull reversal.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9.TWO_FAILED)

    return None


# ============================================================
# V9 detector roster
# ============================================================
DETECTORS_V9 = [
    detect_mtr_v9,            # Best Trades #1 (highest priority)
    detect_two_failed_v9,     # Best Trades #10
    detect_wedge_reversal_v9,
    detect_failed_bo_v9,
    detect_h2_l2_v9,          # with-trend backbone
    detect_bo_pullback_v9,
]

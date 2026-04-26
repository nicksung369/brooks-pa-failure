"""
traders_equation.py — Brooks Trader's Equation P × R scoring.

Brooks §0.3, §17, §17sept-decim:
  P(success) × Reward > P(failure) × Risk
  Equivalent to: Expectancy > 0

This module:
  - Assigns probability based on AlwaysIn alignment + setup type + signal bar grade
  - Computes expectancy in R-units
  - Returns pass/fail + reason

§17nov-decim.10: When clear AI exists, do NOT take counter-trend trades
(probability would need to be ≥ 70% which is rare → expected value negative)
"""
from dataclasses import dataclass
from typing import Tuple, Optional

from typing import List
from brooks_swing import TradePlan, Bar
from alwaysin import AlwaysInSignal
from signal_bar import signal_bar_grade
from magnet import find_magnets, MagnetLevel


# ============================================================
# Setup classification (with-trend vs counter-trend)
# ============================================================
WITH_TREND_SETUPS = {
    'H2 / L2 (PB count)',
    'HL DB / LH DT in Trend',
    'Breakout Pullback',
    'Breakout Pullback (V8)',
    'Breakout Pullback (V9)',
    'MA Gap Bar Pullback',
    'Spike-Channel PB to EMA',
}

COUNTER_TREND_SETUPS = {
    'Wedge Reversal',
    'Wedge Reversal (V8)',
    'Wedge Reversal (V9)',
    'Failed BO + Reversal',
    'Failed BO + Reversal (V8)',
    'Failed BO + Reversal (V9)',
    '2nd Entry MTR at Climax',
    'LL DB / HH DT',
    'Major Trend Reversal (V9)',
    'Final Flag Reversal',
    'Double Top Bear Flag',
    'Double Bottom Pullback',
    '2 Failed Attempts → Reversal',
}


def classify_setup_direction(setup_label: str) -> str:
    """Return 'WITH_TREND' / 'COUNTER_TREND' / 'NEUTRAL'."""
    if setup_label in WITH_TREND_SETUPS:
        return 'WITH_TREND'
    if setup_label in COUNTER_TREND_SETUPS:
        return 'COUNTER_TREND'
    return 'NEUTRAL'


# ============================================================
# Trader's Equation evaluation
# ============================================================
@dataclass
class EquationResult:
    p_win: float
    expectancy_R: float    # = p_win × t1_R - (1-p_win) × 1
    expectancy_R_t2: float # = p_win × t2_R - (1-p_win) × 1
    pass_gate: bool
    reason: str


# Probability matrix
# Rows: setup direction vs AI direction
# Cols: signal bar grade (1-5)
#
# §17nov-decim.9: clear AI + with-trend = P >= 0.60 (default)
# Counter-trend against clear AI = block (P would be <0.40)
def assess_probability(
    plan: TradePlan,
    ai: AlwaysInSignal,
    setup_label: str,
) -> Tuple[float, str]:
    """Return (P, reason) for trader's equation."""
    setup_dir = classify_setup_direction(setup_label)
    sb_grade = signal_bar_grade(_plan_signal_bar(plan), plan.side)

    side_matches_ai = (
        (plan.side == 'LONG' and ai.direction == 'LONG') or
        (plan.side == 'SHORT' and ai.direction == 'SHORT')
    )
    side_against_ai = (
        (plan.side == 'LONG' and ai.direction == 'SHORT') or
        (plan.side == 'SHORT' and ai.direction == 'LONG')
    )

    # Case 1: With-trend setup, AI matches → high P
    if setup_dir == 'WITH_TREND' and side_matches_ai:
        if ai.is_strong:
            base_p = 0.65 + 0.02 * (sb_grade - 3)  # 0.61-0.69
        elif ai.is_clear:
            base_p = 0.60 + 0.02 * (sb_grade - 3)
        else:
            base_p = 0.55 + 0.02 * (sb_grade - 3)
        return min(0.75, max(0.50, base_p)), f"WT+AI_match grade={sb_grade}"

    # Case 2: With-trend setup, AI neutral (TR) → moderate P
    if setup_dir == 'WITH_TREND' and ai.direction == 'NEUTRAL':
        base_p = 0.52 + 0.02 * (sb_grade - 3)
        return min(0.62, max(0.50, base_p)), f"WT+AI_TR grade={sb_grade}"

    # Case 3: Counter-trend setup, AI strong against → BLOCK
    if setup_dir == 'COUNTER_TREND' and side_against_ai and ai.is_strong:
        return 0.30, f"CT vs strong AI (grade={sb_grade}) - BLOCK"

    # Case 4: Counter-trend setup, AI clear against → strong filter
    if setup_dir == 'COUNTER_TREND' and side_against_ai and ai.is_clear:
        # only allow if signal bar is reversal-quality (grade 4+)
        if sb_grade >= 4:
            base_p = 0.48 + 0.02 * (sb_grade - 4)
            return base_p, f"CT vs clear AI but strong reversal bar grade={sb_grade}"
        return 0.40, f"CT vs clear AI weak signal grade={sb_grade}"

    # Case 5: Counter-trend in TR (Brooks §17nov-decim.7: TR is for fading)
    # V9.1 收紧: TR 里 CT setup 默认更保守 (TR 里大多 fade 也会失败)
    if setup_dir == 'COUNTER_TREND' and ai.direction == 'NEUTRAL':
        if sb_grade >= 5:
            return 0.55, f"CT in TR with grade-5 bar"
        if sb_grade == 4:
            return 0.50, f"CT in TR with grade-4 bar"
        return 0.45, f"CT in TR weak grade={sb_grade}"

    # Case 6: With-trend setup AGAINST AI (rare, e.g. H2 long during bear AI)
    if setup_dir == 'WITH_TREND' and side_against_ai:
        return 0.40, f"WT vs AI conflict grade={sb_grade}"

    # Case 7: Counter-trend SAME SIDE as AI (e.g. short Wedge top during bear AI)
    # This is actually with-flow, just labeled CT — but rare so probability lower
    if setup_dir == 'COUNTER_TREND' and side_matches_ai:
        if ai.is_strong:
            base_p = 0.58 + 0.02 * (sb_grade - 3)
        elif ai.is_clear:
            base_p = 0.53 + 0.02 * (sb_grade - 3)
        else:
            base_p = 0.50 + 0.02 * (sb_grade - 3)
        return min(0.68, max(0.48, base_p)), f"CT_aligned_with_AI grade={sb_grade}"

    # Default: NEUTRAL
    return 0.48, f"NEUTRAL grade={sb_grade}"


def _plan_signal_bar(plan: TradePlan):
    """Extract signal bar from plan (entry-1)... actually plans don't carry bar.
    We approximate via plan attribute or skip. Detectors should set signal_bar."""
    # We'll attach signal_bar to plan by detector. Fall back to None handling.
    sb = getattr(plan, 'signal_bar', None)
    if sb is not None:
        return sb
    # Fallback: synthesize a "neutral" bar to get grade 3
    class _Stub:
        c = plan.entry; o = plan.entry; h = plan.entry; l = plan.entry
        body = 0; range = 1; body_pct = 0.5
        upper_wick = 0.5; lower_wick = 0.5
        is_bull = plan.side == 'LONG'; is_bear = plan.side == 'SHORT'
        close_in_top_quarter = False; close_in_bottom_quarter = False
    return _Stub()


def assess_magnet_penalty(plan: TradePlan, bars: Optional[List[Bar]] = None,
                          tf=None) -> Tuple[float, str]:
    """
    Brooks TR Ch9 §17vicenarius-ter: magnet level 是潜在阻力/支撑.
    如果 plan 的 T1 远离最近 magnet 或 magnet 在反方向 → bonus.
    如果 magnet 紧贴 entry 在 plan 方向上 → penalty (走不到 T1).

    Returns (penalty_R, reason). Negative penalty = bonus.
    """
    if bars is None or tf is None:
        return 0.0, "no magnet data"
    try:
        magnets = find_magnets(bars, tf, lookback=80)
    except Exception:
        return 0.0, "magnet calc err"
    if not magnets:
        return 0.0, "no magnets"

    risk_dist = abs(plan.entry - plan.stop)
    t1_dist = abs(plan.target1 - plan.entry)
    if risk_dist <= 0 or t1_dist <= 0:
        return 0.0, "zero distance"

    # Find magnet between entry and T1 (in plan direction)
    blocking = None
    if plan.side == 'LONG':
        for m in magnets:
            if plan.entry < m.price < plan.target1:
                if blocking is None or m.price < blocking.price:
                    blocking = m
    else:  # SHORT
        for m in magnets:
            if plan.target1 < m.price < plan.entry:
                if blocking is None or m.price > blocking.price:
                    blocking = m

    if blocking is None:
        return 0.0, "no blocking magnet between entry and T1"

    # Penalty proportional to "how much of T1 distance is blocked"
    blocked_dist = abs(blocking.price - plan.entry)
    block_ratio = blocked_dist / t1_dist
    if block_ratio < 0.3:
        # Magnet very close to entry - penalty heavy
        penalty = 0.10 * blocking.strength
        return penalty, f"strong magnet @ {blocking.price:.0f} ({blocking.kind}) blocks {block_ratio*100:.0f}% to T1 — penalty {penalty:+.2f}R"
    if block_ratio < 0.6:
        # Magnet midway
        penalty = 0.05 * blocking.strength
        return penalty, f"magnet @ {blocking.price:.0f} mid-path"
    # Magnet near T1, mild penalty (cushion)
    penalty = 0.02 * blocking.strength
    return penalty, f"magnet @ {blocking.price:.0f} near T1"


def evaluate_traders_equation(
    plan: TradePlan,
    ai: AlwaysInSignal,
    *,
    min_expectancy_R: float = 0.10,
    setup_label: Optional[str] = None,
    bars: Optional[List[Bar]] = None,
    tf=None,
) -> EquationResult:
    """
    Brooks §0.3: trade if P × Reward > Q × Risk.
    In R-units: trade if expectancy >= min_expectancy_R (default 0.10R).

    A higher threshold (e.g. 0.20R) would be more conservative.
    """
    if setup_label is None:
        setup_label = getattr(plan, 'setup_label', None) or plan.setup.value

    p_win, reason = assess_probability(plan, ai, setup_label)

    # Reward in R-units
    risk_dist = abs(plan.entry - plan.stop)
    if risk_dist <= 0:
        return EquationResult(p_win, 0.0, 0.0, False, "no risk distance")
    t1_R = abs(plan.target1 - plan.entry) / risk_dist
    t2_R = abs(plan.target2 - plan.entry) / risk_dist

    # Expectancy = P × Reward - (1-P) × 1R
    # Use t1 as primary expectancy (conservative, since most trades exit at T1)
    # Use blended: 50% T1, 50% T2 weighted by probability of running
    blended_R = 0.6 * t1_R + 0.4 * t2_R  # roughly Brooks "scale-out at MM"
    expectancy_R = p_win * blended_R - (1 - p_win) * 1.0
    expectancy_R_t2 = p_win * t2_R - (1 - p_win) * 1.0

    # Magnet penalty (subtract from expectancy)
    magnet_pen, magnet_reason = assess_magnet_penalty(plan, bars, tf)
    expectancy_R -= magnet_pen

    pass_gate = expectancy_R >= min_expectancy_R
    reason_full = f"{reason} | P={p_win:.2f} t1R={t1_R:.2f} t2R={t2_R:.2f} EV={expectancy_R:+.2f}R | {magnet_reason}"

    return EquationResult(
        p_win=p_win,
        expectancy_R=expectancy_R,
        expectancy_R_t2=expectancy_R_t2,
        pass_gate=pass_gate,
        reason=reason_full,
    )

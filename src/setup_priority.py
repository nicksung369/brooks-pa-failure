"""
setup_priority.py — Trend Day → setup 选择反馈.

不同的 trend day type 应该用不同的 setup 优先级 (Brooks Trends Ch22-25):

  TIGHT_TR → 全禁单 (Brooks #52-53)
  TREND →    倾向 with-trend (H2/L2, BPB, S+C, HL DB, Stairs); 屏蔽弱 CT
  TRENDING_TR → BPB + Tight TR Fade + H2/L2 (TR-stack 中的 with-trend)
  REVERSAL → MTR / Wedge / Final Flag / 2-Failed (反转主力)
  RESUMPTION → 顺势 (with prior trend) BPB / H2/L2 / S+C
  TR (no clear day) → Failed BO / Tight TR Fade / 2-Failed
"""
from typing import Set


# Setup classification
WITH_TREND_SETUPS: Set[str] = {
    "H2 / L2 (PB count)",
    "HL DB / LH DT in Trend",
    "Breakout Pullback (V9)",
    "Spike-Channel PB to EMA",
    "First MA Gap Bar",
    "Three Pushes Pullback (Wedge Flag)",
    "Stairs / Broad Channel PB",
    "H3 / L3 (3rd PB wedge flag)",
    "Outside Bar Continuation",
}

REVERSAL_SETUPS: Set[str] = {
    "Major Trend Reversal (V9)",
    "Wedge Reversal (V9)",
    "Final Flag Reversal",
    "Double Top Bear Flag",
    "Double Bottom Pullback",
    "MA Gap Bar Pullback",
    "Expanding Triangle Reversal",
    "Climactic Reversal",
    "Trapped Traders → Reverse",
    "2 Failed Attempts → Reversal",
    "LL DB / HH DT (Failed Leg)",
    "HTF Final Reversal",
    "Twenty Gap Bars Reversal",
    "ii Reversal at Extreme",
}

RANGE_SETUPS: Set[str] = {
    "Failed BO + Reversal (V9)",
    "Tight TR Fade",
    "ii Reversal at Extreme",
}


def is_setup_allowed_on_day(setup_label: str, day_type: str,
                             day_direction: str = 'NONE') -> bool:
    """
    Returns True if this setup is OK to trade on this day type.

    day_type: 'TIGHT_TR' / 'TREND' / 'TRENDING_TR' / 'REVERSAL' / 'RESUMPTION' / 'TR' / 'UNCLEAR'
    day_direction: 'BULL' / 'BEAR' / 'NONE' (only meaningful for TREND types)
    """
    if day_type == 'TIGHT_TR':
        return False  # nothing trades

    if day_type == 'TREND':
        # Strong trend day: only with-trend setups + reversals at extreme
        # Disallow weak CT
        if setup_label in REVERSAL_SETUPS:
            # Allow only highest quality reversals on strong trend days
            high_quality = {
                "Major Trend Reversal (V9)",
                "Final Flag Reversal",
                "HTF Final Reversal",
                "Climactic Reversal",
            }
            return setup_label in high_quality
        return setup_label in WITH_TREND_SETUPS

    if day_type == 'TRENDING_TR':
        # Multi-TR stack: BPB + range fade + with-trend
        good = (WITH_TREND_SETUPS | RANGE_SETUPS) - {
            "Stairs / Broad Channel PB",  # 这个对 Trending TR 不合适
        }
        return setup_label in good

    if day_type == 'REVERSAL':
        # Reversal day: prefer reversal setups
        return setup_label in REVERSAL_SETUPS

    if day_type == 'RESUMPTION':
        # Yesterday's trend continued: with-trend
        return setup_label in WITH_TREND_SETUPS

    # Default TR / UNCLEAR: allow range setups + light reversals
    return setup_label in (RANGE_SETUPS | {
        "MA Gap Bar Pullback",
        "ii Reversal at Extreme",
        "2 Failed Attempts → Reversal",
    })

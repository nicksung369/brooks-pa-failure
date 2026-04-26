"""
signal_bar.py — Brooks signal bar 5-tier grading.

Brooks §2.5 / §2.6:
  Bull signal bar quality ladder (strong → weak):
    5. Strong bull trend bar (大实体, shaved top, close 在最高 1/8)
    4. Bull reversal bar (下影 + close 在上 1/4)
    3. Bull body normal size (body 0.4-0.6)
    2. Doji with bullish bias (small body but lower wick > body)
    1. Weak bull (small body 大上影)

§2.4 (核心): "the more countertrend, the more important the appearance of the signal bar"
- 强趋势 with-trend: grade 3+ 即可
- 反转/逆势: 必须 grade 4+ (reversal bar 或 strong trend bar)
"""
from typing import Tuple
from brooks_swing import Bar


# ============================================================
# Bull signal bar grading
# ============================================================
def grade_bull_signal(bar: Bar) -> int:
    """Return grade 1-5 for bull signal bar quality."""
    if bar.range <= 0:
        return 1
    body_pct = bar.body_pct
    upper_wick_pct = bar.upper_wick / bar.range
    lower_wick_pct = bar.lower_wick / bar.range
    close_in_top_eighth = bar.range > 0 and (bar.c - bar.l) / bar.range > 0.875

    # Grade 5: Strong bull trend bar
    if bar.is_bull and body_pct > 0.75 and close_in_top_eighth and upper_wick_pct < 0.15:
        return 5

    # Grade 4: Bull reversal bar (下影 + close 在上 1/4)
    if bar.is_bull and body_pct > 0.5 and bar.close_in_top_quarter and lower_wick_pct >= 0.15:
        return 4

    # Grade 4: Strong bull trend bar (大实体 close 在上 1/4 但无明显下影)
    if bar.is_bull and body_pct > 0.65 and bar.close_in_top_quarter:
        return 4

    # Grade 3: Bull body normal size
    if bar.is_bull and body_pct > 0.4 and bar.c > (bar.h + bar.l) / 2:
        return 3

    # Grade 2: Doji with bullish bias (small body but lower wick > upper wick)
    if body_pct < 0.3 and lower_wick_pct > upper_wick_pct + 0.1 and bar.c >= bar.o:
        return 2

    # Grade 1: Everything else (weak bull, bear, doji bear-bias)
    return 1


def grade_bear_signal(bar: Bar) -> int:
    """Return grade 1-5 for bear signal bar quality."""
    if bar.range <= 0:
        return 1
    body_pct = bar.body_pct
    upper_wick_pct = bar.upper_wick / bar.range
    lower_wick_pct = bar.lower_wick / bar.range
    close_in_bottom_eighth = bar.range > 0 and (bar.h - bar.c) / bar.range > 0.875

    if bar.is_bear and body_pct > 0.75 and close_in_bottom_eighth and lower_wick_pct < 0.15:
        return 5

    if bar.is_bear and body_pct > 0.5 and bar.close_in_bottom_quarter and upper_wick_pct >= 0.15:
        return 4

    if bar.is_bear and body_pct > 0.65 and bar.close_in_bottom_quarter:
        return 4

    if bar.is_bear and body_pct > 0.4 and bar.c < (bar.h + bar.l) / 2:
        return 3

    if body_pct < 0.3 and upper_wick_pct > lower_wick_pct + 0.1 and bar.c <= bar.o:
        return 2

    return 1


# ============================================================
# Convenience predicates (replace V8's binary checks)
# ============================================================
def is_strong_bull_reversal(bar: Bar, *, min_grade: int = 4) -> bool:
    """Counter-trend / reversal long entry: grade >= 4 required."""
    return grade_bull_signal(bar) >= min_grade


def is_strong_bear_reversal(bar: Bar, *, min_grade: int = 4) -> bool:
    return grade_bear_signal(bar) >= min_grade


def is_acceptable_bull_with_trend(bar: Bar, *, min_grade: int = 3) -> bool:
    """With-trend long entry: grade >= 3 typically OK (Brooks §2.4)."""
    return grade_bull_signal(bar) >= min_grade


def is_acceptable_bear_with_trend(bar: Bar, *, min_grade: int = 3) -> bool:
    return grade_bear_signal(bar) >= min_grade


def signal_bar_grade(bar: Bar, side: str) -> int:
    """Return grade for given trade side."""
    return grade_bull_signal(bar) if side == 'LONG' else grade_bear_signal(bar)


def grade_to_label(grade: int) -> str:
    return {
        5: 'STRONG_TREND_BAR',
        4: 'REVERSAL_BAR',
        3: 'NORMAL_BODY',
        2: 'DOJI_BIAS',
        1: 'WEAK',
    }.get(grade, 'WEAK')

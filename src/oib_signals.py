"""
oib_signals.py — Outside / Inside Bar 利用 (Brooks §1.4-1.5).

Brooks Trends Ch2:
  Outside Bar (OB): high > prev high AND low < prev low
    - Often reversal signal at extreme
    - "Outside-then-inside" = directional clue (close direction)

  Inside Bar (IB): high <= prev high AND low >= prev low
    - Tight consolidation
    - Breakout direction = setup
    - 2 inside bars = "ii" pattern, 3 = "iii"
    - Brooks: ii / iii at extremes often = reversal trigger

Used as:
  - Entry trigger: OB close direction predicts next bar
  - Continuation: IB breakout entry
  - Reversal: ii at TR extreme / climax exhaustion
"""
from typing import List, Tuple, Optional
from brooks_swing import Bar


def is_outside_bar(bars: List[Bar], idx: int = -1) -> bool:
    if len(bars) < 2 or idx == 0:
        return False
    cur = bars[idx]
    prev = bars[idx - 1]
    return cur.h > prev.h and cur.l < prev.l


def is_inside_bar(bars: List[Bar], idx: int = -1) -> bool:
    if len(bars) < 2 or idx == 0:
        return False
    cur = bars[idx]
    prev = bars[idx - 1]
    return cur.h <= prev.h and cur.l >= prev.l


def consecutive_inside_bars(bars: List[Bar], idx: int = -1) -> int:
    """Count consecutive IBs ending at idx. 'ii' returns 2, 'iii' returns 3."""
    count = 0
    i = idx if idx >= 0 else len(bars) + idx
    while i > 0 and is_inside_bar(bars, i):
        count += 1
        i -= 1
    return count


def outside_bar_direction(bar: Bar) -> str:
    """Direction of OB by close. 'BULL' / 'BEAR' / 'NEUTRAL'."""
    if bar.range <= 0:
        return 'NEUTRAL'
    pos = (bar.c - bar.l) / bar.range
    if pos > 0.65:
        return 'BULL'
    if pos < 0.35:
        return 'BEAR'
    return 'NEUTRAL'


def inside_bar_breakout_direction(bars: List[Bar], idx: int = -1) -> Optional[str]:
    """
    For an IB, return likely breakout direction based on:
      - close vs midpoint
      - prior trend context (if any)

    Used as continuation trigger.
    """
    if not is_inside_bar(bars, idx):
        return None
    bar = bars[idx]
    if bar.range <= 0:
        return None
    mid = (bar.h + bar.l) / 2
    if bar.c > mid + bar.range * 0.1:
        return 'BULL'
    if bar.c < mid - bar.range * 0.1:
        return 'BEAR'
    return None


def detect_ii_pattern(bars: List[Bar]) -> Tuple[bool, str]:
    """
    Brooks 'ii' = 2 consecutive inside bars. 'iii' = 3.
    Often reversal trigger if at extreme of recent move.
    Returns (is_ii_or_more, label).
    """
    n = consecutive_inside_bars(bars, idx=-1)
    if n >= 3:
        return True, 'iii'
    if n >= 2:
        return True, 'ii'
    return False, ''

"""
trend_lines.py — Trend line / trend channel line primitives.

Brooks Trends Ch13 / §12bis:
  - Bull TL: line connecting two pullback lows (defines bull trend support)
  - Bear TL: connecting two rally highs (bear trend resistance)
  - TCL (Trend Channel Line): parallel line through the highest high in bull
    trend (or lowest low in bear) — overshoot is reversal signal

Used by: wedge reversal (TL break prerequisite), MTR (trend break detection),
spike-channel (channel TL detection).
"""
from dataclasses import dataclass
from typing import List, Optional
from brooks_swing import Bar


@dataclass
class TrendLine:
    p1_idx: int
    p2_idx: int
    p1_value: float
    p2_value: float
    line_type: str    # 'BULL_TL' (lows ascending) / 'BEAR_TL' (highs descending) /
                      # 'BULL_TCL' (highs in bull trend, parallel) / 'BEAR_TCL'

    @property
    def slope(self) -> float:
        if self.p2_idx == self.p1_idx:
            return 0.0
        return (self.p2_value - self.p1_value) / (self.p2_idx - self.p1_idx)

    def value_at(self, idx: int) -> float:
        return self.p1_value + self.slope * (idx - self.p1_idx)

    def is_broken_by(self, bars: List[Bar]) -> bool:
        """For BULL_TL/TCL: bull trend, bull TL break = close below TL.
        For BEAR_TL/TCL: bear trend, bear TL break = close above TL."""
        if not bars:
            return False
        last_idx = len(bars) - 1
        last_close = bars[-1].c
        v = self.value_at(last_idx)
        if self.line_type in ('BULL_TL', 'BULL_TCL'):
            return last_close < v
        else:
            return last_close > v


def fit_bull_trend_line(bars: List[Bar], pullback_lows: List[int]) -> Optional[TrendLine]:
    """
    Bull TL = line connecting 2 most recent pullback lows in a bull trend.
    Both lows must be ascending (HL).
    Returns None if can't be fitted.
    """
    if len(pullback_lows) < 2:
        return None
    p1_idx = pullback_lows[-2]
    p2_idx = pullback_lows[-1]
    p1_v = bars[p1_idx].l
    p2_v = bars[p2_idx].l
    # Must be ascending
    if p2_v <= p1_v:
        return None
    return TrendLine(p1_idx, p2_idx, p1_v, p2_v, 'BULL_TL')


def fit_bear_trend_line(bars: List[Bar], rally_highs: List[int]) -> Optional[TrendLine]:
    if len(rally_highs) < 2:
        return None
    p1_idx = rally_highs[-2]
    p2_idx = rally_highs[-1]
    p1_v = bars[p1_idx].h
    p2_v = bars[p2_idx].h
    if p2_v >= p1_v:
        return None
    return TrendLine(p1_idx, p2_idx, p1_v, p2_v, 'BEAR_TL')


def fit_tcl_for_bull(bars: List[Bar], swing_highs: List[int],
                     bull_tl: TrendLine) -> Optional[TrendLine]:
    """TCL parallel to bull TL, anchored at highest high in trend."""
    if not swing_highs:
        return None
    # Find the highest of the swing highs (between TL anchors)
    candidates = [h for h in swing_highs if bull_tl.p1_idx <= h <= bull_tl.p2_idx + 5]
    if not candidates:
        candidates = swing_highs[-2:]
    high_idx = max(candidates, key=lambda h: bars[h].h)
    return TrendLine(
        p1_idx=high_idx,
        p2_idx=high_idx + 1,
        p1_value=bars[high_idx].h,
        p2_value=bars[high_idx].h + bull_tl.slope,  # parallel
        line_type='BULL_TCL',
    )


def fit_tcl_for_bear(bars: List[Bar], swing_lows: List[int],
                     bear_tl: TrendLine) -> Optional[TrendLine]:
    if not swing_lows:
        return None
    candidates = [l for l in swing_lows if bear_tl.p1_idx <= l <= bear_tl.p2_idx + 5]
    if not candidates:
        candidates = swing_lows[-2:]
    low_idx = min(candidates, key=lambda l: bars[l].l)
    return TrendLine(
        p1_idx=low_idx,
        p2_idx=low_idx + 1,
        p1_value=bars[low_idx].l,
        p2_value=bars[low_idx].l + bear_tl.slope,
        line_type='BEAR_TCL',
    )


# ============================================================
# Wedge-specific TL fitting (between 1st-2nd push pullbacks)
# ============================================================
def fit_wedge_tl(bars: List[Bar], pivots: List[int], direction: str) -> Optional[TrendLine]:
    """
    For bull wedge top (direction='UP'): TL connects 2 lowest lows between
    pushes (1st-2nd PB low, 2nd-3rd PB low). When signal bar breaks below this
    TL, bull TL is broken.
    For bear wedge bottom (direction='DOWN'): mirror with pullback highs.
    """
    if len(pivots) < 3:
        return None
    p1, p2, p3 = pivots
    if direction == 'UP':
        if p2 - p1 < 2 or p3 - p2 < 2:
            return None
        pb1 = min(range(p1 + 1, p2), key=lambda i: bars[i].l)
        pb2 = min(range(p2 + 1, p3), key=lambda i: bars[i].l)
        if pb2 == pb1:
            return None
        return TrendLine(pb1, pb2, bars[pb1].l, bars[pb2].l, 'BULL_TL')
    else:
        if p2 - p1 < 2 or p3 - p2 < 2:
            return None
        pb1 = max(range(p1 + 1, p2), key=lambda i: bars[i].h)
        pb2 = max(range(p2 + 1, p3), key=lambda i: bars[i].h)
        if pb2 == pb1:
            return None
        return TrendLine(pb1, pb2, bars[pb1].h, bars[pb2].h, 'BEAR_TL')


# ============================================================
# Major TL break detection (for MTR prerequisite)
# ============================================================
def detect_major_tl_break(bars: List[Bar], swing_highs: List[int],
                          swing_lows: List[int], lookback: int = 50) -> Optional[str]:
    """
    Detect if the dominant trend line in last `lookback` bars has been broken.
    Returns 'BULL_TL_BROKEN' / 'BEAR_TL_BROKEN' / None.

    Used as MTR prerequisite (Brooks §11.1 step 2: countertrend strong enough
    to break TL).
    """
    if len(bars) < lookback:
        return None
    # Filter swings to lookback window
    n = len(bars)
    cut = n - lookback
    recent_highs = [h for h in swing_highs if h >= cut and h < n - 2]
    recent_lows = [l for l in swing_lows if l >= cut and l < n - 2]

    bull_tl = fit_bull_trend_line(bars, recent_lows)
    if bull_tl and bull_tl.is_broken_by(bars):
        return 'BULL_TL_BROKEN'

    bear_tl = fit_bear_trend_line(bars, recent_highs)
    if bear_tl and bear_tl.is_broken_by(bars):
        return 'BEAR_TL_BROKEN'

    return None

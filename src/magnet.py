"""
magnet.py — Brooks magnet level detection.

Brooks TR Ch9 / §17vicenarius-ter:
  Magnet levels = price levels that "pull" price toward them, often serving as:
  - Targets (T1/T2) when price is moving toward them
  - Reversal zones when price tests them after extended move
  - Filters (don't take CT trade right above a magnet)

Sources of magnets:
  1. Recent swing highs / lows (touched 2+ times)
  2. Round numbers (psychological levels)
  3. EMA20 (when price has been away for 20+ bars)
  4. Prior session highs/lows (only useful with HTF data — skip for now)
"""
from dataclasses import dataclass
from typing import List
from brooks_swing import Bar, find_swings, ema
from tf_profile import TfProfile


@dataclass
class MagnetLevel:
    price: float
    kind: str           # 'swing_high' / 'swing_low' / 'round_number' / 'ema20'
    strength: int       # 1-3 (touch count or significance)
    distance_pct: float # |current - price| / current * 100

    @property
    def is_above_current(self) -> bool:
        return self.distance_pct > 0  # caller must compute relative to current

    def __repr__(self):
        return f"<{self.kind} @ {self.price:.2f} strength={self.strength}>"


# ============================================================
# Round number detection (price-scale-aware)
# ============================================================
def _round_numbers_near(price: float, n: int = 3) -> List[float]:
    """
    Find n nearest 'round' price levels around `price`.
    Magnitude heuristic:
      - price > 50000: round to 1000s
      - price > 5000:  round to 500s
      - price > 500:   round to 100s
      - price > 50:    round to 10s
      - price > 5:     round to 1s
      - else:          round to 0.1s
    """
    if price >= 50000:
        unit = 1000
    elif price >= 5000:
        unit = 500
    elif price >= 500:
        unit = 100
    elif price >= 50:
        unit = 10
    elif price >= 5:
        unit = 1
    else:
        unit = 0.1
    base = round(price / unit) * unit
    levels = []
    for k in range(-n, n + 1):
        levels.append(base + k * unit)
    return levels


# ============================================================
# Swing-based magnets
# ============================================================
def _significant_swings(bars: List[Bar], swing_idxs: List[int],
                       use_high: bool, tolerance: float = 0.003) -> List[tuple]:
    """
    Group swing levels that are within `tolerance` of each other (touched 2+ times).
    Returns list of (mean_price, touch_count).
    """
    if not swing_idxs:
        return []
    levels = [bars[i].h if use_high else bars[i].l for i in swing_idxs]
    levels.sort()
    groups = []
    current = [levels[0]]
    for v in levels[1:]:
        if abs(v - current[-1]) / current[-1] < tolerance:
            current.append(v)
        else:
            groups.append(current)
            current = [v]
    groups.append(current)
    return [(sum(g) / len(g), len(g)) for g in groups]


# ============================================================
# Main API
# ============================================================
def find_magnets(bars: List[Bar], tf: TfProfile, *, lookback: int = 100,
                 max_distance_pct: float = 5.0) -> List[MagnetLevel]:
    """
    Return magnet levels within `max_distance_pct` of current price.
    Sorted by absolute distance (closest first).
    """
    if not bars:
        return []
    current = bars[-1].c
    n = len(bars)
    cut = max(0, n - lookback)
    seg = bars[cut:]

    magnets: List[MagnetLevel] = []

    # 1. Swing highs / lows in lookback window
    sh, sl = find_swings(seg, strength=tf.swing_pivot_strength)
    for price, count in _significant_swings(seg, sh, use_high=True):
        d = (price - current) / current * 100
        if abs(d) <= max_distance_pct:
            magnets.append(MagnetLevel(
                price=price, kind='swing_high',
                strength=min(3, count), distance_pct=d,
            ))
    for price, count in _significant_swings(seg, sl, use_high=False):
        d = (price - current) / current * 100
        if abs(d) <= max_distance_pct:
            magnets.append(MagnetLevel(
                price=price, kind='swing_low',
                strength=min(3, count), distance_pct=d,
            ))

    # 2. Round numbers
    for rn in _round_numbers_near(current, n=2):
        d = (rn - current) / current * 100
        if 0.05 < abs(d) <= max_distance_pct:  # exclude current
            magnets.append(MagnetLevel(
                price=rn, kind='round_number',
                strength=2, distance_pct=d,
            ))

    # 3. EMA20 magnet (only relevant if price has been away from EMA for a while)
    closes = [b.c for b in bars]
    e20 = ema(closes, 20)
    ema_v = e20[-1]
    bars_above = sum(1 for i in range(-min(20, n), 0) if bars[i].c > e20[i])
    bars_below = min(20, n) - bars_above
    away_from_ema = bars_above > 17 or bars_below > 17  # 85%+ on one side
    if away_from_ema:
        d = (ema_v - current) / current * 100
        if abs(d) <= max_distance_pct:
            magnets.append(MagnetLevel(
                price=ema_v, kind='ema20',
                strength=2, distance_pct=d,
            ))

    # Sort by absolute distance
    magnets.sort(key=lambda m: abs(m.distance_pct))
    return magnets


def nearest_magnet_in_direction(bars: List[Bar], tf: TfProfile,
                                direction: str) -> MagnetLevel | None:
    """direction='LONG' returns nearest magnet ABOVE current. 'SHORT' nearest BELOW."""
    magnets = find_magnets(bars, tf)
    for m in magnets:
        if direction == 'LONG' and m.distance_pct > 0:
            return m
        if direction == 'SHORT' and m.distance_pct < 0:
            return m
    return None

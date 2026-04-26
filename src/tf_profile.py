"""
tf_profile.py — Timeframe-aware parameter abstraction.

Brooks §0.4 / §11.7: PA is timeframe-agnostic; same patterns at different TFs.
But absolute thresholds (bar counts, stop %, hold duration) must scale.

This module defines TfProfile dataclass and 6 standard profiles for
1m / 5m / 15m / 1h / 4h / 1d. Use `from_label('15m')` to fetch.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class TfProfile:
    name: str
    bars_per_hour: float
    bars_per_day: float

    # Trend / Always-In / context windows (in bars)
    htf_window: int          # bars for HTF slope / state classification
    overlap_window: int      # for overlap_score
    microchannel_window: int # bars for microchannel scan

    # Pattern detection (in bars)
    swing_pivot_strength: int   # for find_swings; 3 typical
    wedge_min_duration: int     # 1st push to 3rd push min span (Brooks: 20+ bars on any TF)
    bo_pullback_max_bars: int   # PB window after BO bar (Brooks: 1-5 on any TF)
    bo_pullback_min_bars: int   # PB at least N bars (avoid same-bar)
    second_entry_lookback: int  # bars to scan for prior failed attempt
    climax_lookback: int        # bars for climax detection
    final_flag_min_overlap: int # bars of overlap to call "final flag"

    # Trade management (in bars)
    max_hold_bars: int       # timeout

    # Stop sizing (in % of price)
    min_stop_pct: float      # too tight = scalp, skip
    max_stop_pct: float      # too wide = bad RR, skip

    # Risk
    risk_per_trade_usdt: float
    total_capital_usdt: float


# ============================================================
# Standard profiles
# ============================================================
PROFILES = {
    '1m': TfProfile(
        name='1m',
        bars_per_hour=60, bars_per_day=1440,
        htf_window=240,             # 4h
        overlap_window=120,         # 2h
        microchannel_window=60,
        swing_pivot_strength=3,
        wedge_min_duration=60,      # 60 bars = 1h on 1m
        bo_pullback_max_bars=10,
        bo_pullback_min_bars=2,
        second_entry_lookback=30,
        climax_lookback=30,
        final_flag_min_overlap=20,
        max_hold_bars=240,          # 4h
        min_stop_pct=0.001,         # 0.1%
        max_stop_pct=0.015,
        risk_per_trade_usdt=40.0,
        total_capital_usdt=4000.0,
    ),
    '5m': TfProfile(
        name='5m',
        bars_per_hour=12, bars_per_day=288,
        htf_window=144,             # 12h
        overlap_window=60,          # 5h
        microchannel_window=30,
        swing_pivot_strength=3,
        wedge_min_duration=30,      # 30 bars = 2.5h
        bo_pullback_max_bars=8,
        bo_pullback_min_bars=2,
        second_entry_lookback=20,
        climax_lookback=20,
        final_flag_min_overlap=15,
        max_hold_bars=144,          # 12h
        min_stop_pct=0.0015,
        max_stop_pct=0.025,
        risk_per_trade_usdt=40.0,
        total_capital_usdt=4000.0,
    ),
    '15m': TfProfile(
        name='15m',
        bars_per_hour=4, bars_per_day=96,
        htf_window=60,              # 15h
        overlap_window=30,          # 7.5h
        microchannel_window=20,
        swing_pivot_strength=3,
        wedge_min_duration=20,      # 5h
        bo_pullback_max_bars=5,
        bo_pullback_min_bars=2,
        second_entry_lookback=15,
        climax_lookback=15,
        final_flag_min_overlap=10,
        max_hold_bars=96,           # 24h
        min_stop_pct=0.002,
        max_stop_pct=0.04,
        risk_per_trade_usdt=40.0,
        total_capital_usdt=4000.0,
    ),
    '1h': TfProfile(
        name='1h',
        bars_per_hour=1, bars_per_day=24,
        htf_window=24,              # 1d
        overlap_window=12,
        microchannel_window=10,
        swing_pivot_strength=3,
        wedge_min_duration=15,      # 15h
        bo_pullback_max_bars=4,
        bo_pullback_min_bars=2,
        second_entry_lookback=10,
        climax_lookback=10,
        final_flag_min_overlap=8,
        max_hold_bars=48,           # 2d
        min_stop_pct=0.005,
        max_stop_pct=0.06,
        risk_per_trade_usdt=40.0,
        total_capital_usdt=4000.0,
    ),
    '4h': TfProfile(
        name='4h',
        bars_per_hour=0.25, bars_per_day=6,
        htf_window=18,              # 3d
        overlap_window=8,
        microchannel_window=6,
        swing_pivot_strength=3,
        wedge_min_duration=10,
        bo_pullback_max_bars=4,
        bo_pullback_min_bars=2,
        second_entry_lookback=8,
        climax_lookback=8,
        final_flag_min_overlap=6,
        max_hold_bars=24,           # 4d
        min_stop_pct=0.01,
        max_stop_pct=0.10,
        risk_per_trade_usdt=40.0,
        total_capital_usdt=4000.0,
    ),
    '1d': TfProfile(
        name='1d',
        bars_per_hour=1/24, bars_per_day=1,
        htf_window=20,              # ~1 month
        overlap_window=10,
        microchannel_window=5,
        swing_pivot_strength=3,
        wedge_min_duration=8,
        bo_pullback_max_bars=3,
        bo_pullback_min_bars=1,
        second_entry_lookback=8,
        climax_lookback=6,
        final_flag_min_overlap=5,
        max_hold_bars=14,
        min_stop_pct=0.02,
        max_stop_pct=0.20,
        risk_per_trade_usdt=40.0,
        total_capital_usdt=4000.0,
    ),
}


def from_label(tf: str) -> TfProfile:
    """Get standard profile. Falls back to 15m if unknown."""
    return PROFILES.get(tf, PROFILES['15m'])


def hours_to_bars(hours: float, tf: TfProfile) -> int:
    """Convert duration to bar count for given TF."""
    return max(1, int(round(hours * tf.bars_per_hour)))

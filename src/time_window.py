"""
time_window.py — Crypto session + funding time filters.

Crypto is 24/7 but liquidity / volatility patterns:
  - Asia open: 00-02 UTC (lower vol)
  - Asia main: 02-08 UTC
  - EU open: 07-09 UTC (vol pickup)
  - EU main: 09-13 UTC
  - US open: 13-15 UTC (high vol)
  - US main: 15-21 UTC
  - US close → Asia: 21-00 UTC

Funding rates (Binance perp): 00:00 / 08:00 / 16:00 UTC.
Funding ± 30 min often has spike-flush patterns.

Best trading windows for swing PA on 15m:
  - EU+US overlap: 13-16 UTC (peak liquidity)
  - US main: 14-21 UTC

Avoid:
  - Asia thin hours: 22-02 UTC (whipsaw)
  - 5min around funding (spike artifacts)
"""
from datetime import datetime, timezone
from typing import Tuple


def utc_hour(ts_ms: int) -> int:
    """Return UTC hour 0-23 for epoch-ms timestamp."""
    return datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).hour


def utc_minute(ts_ms: int) -> int:
    return datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).minute


def near_funding_time(ts_ms: int, window_min: int = 5) -> bool:
    """True if ts is within ±window_min of 00/08/16 UTC."""
    dt = datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc)
    h = dt.hour
    m = dt.minute
    funding_hours = (0, 8, 16)
    for fh in funding_hours:
        # Distance to funding hour boundary in minutes
        if h == fh and m <= window_min:
            return True
        # Just before (e.g., 7:55 close to 8:00)
        if h == (fh - 1) % 24 and m >= 60 - window_min:
            return True
    return False


def session_label(ts_ms: int) -> str:
    """Return session label: 'ASIA_THIN' / 'ASIA_MAIN' / 'EU_OPEN' / 'EU_MAIN' /
    'US_OVERLAP' / 'US_MAIN' / 'US_CLOSE'."""
    h = utc_hour(ts_ms)
    if 22 <= h or h < 2:
        return 'ASIA_THIN'
    if 2 <= h < 7:
        return 'ASIA_MAIN'
    if 7 <= h < 9:
        return 'EU_OPEN'
    if 9 <= h < 13:
        return 'EU_MAIN'
    if 13 <= h < 16:
        return 'US_OVERLAP'   # Best
    if 16 <= h < 21:
        return 'US_MAIN'
    if 21 <= h < 22:
        return 'US_CLOSE'
    return 'UNKNOWN'


def is_low_quality_time(ts_ms: int) -> Tuple[bool, str]:
    """
    Returns (is_low_quality, reason). Low-quality times to skip entries:
      - Asia thin hours (22-02 UTC)
      - Within 5 min of funding (00/08/16 UTC)
    """
    if near_funding_time(ts_ms, window_min=5):
        return True, "within 5min of funding"
    sess = session_label(ts_ms)
    if sess == 'ASIA_THIN':
        return True, f"thin Asia session"
    return False, sess


def session_quality(ts_ms: int) -> int:
    """
    Return 1-5 quality rating for this time:
      5 = US_OVERLAP (best)
      4 = US_MAIN, EU_MAIN
      3 = EU_OPEN, ASIA_MAIN
      2 = US_CLOSE
      1 = ASIA_THIN
    """
    sess = session_label(ts_ms)
    quality = {
        'US_OVERLAP': 5,
        'US_MAIN': 4, 'EU_MAIN': 4,
        'EU_OPEN': 3, 'ASIA_MAIN': 3,
        'US_CLOSE': 2,
        'ASIA_THIN': 1,
    }
    return quality.get(sess, 3)

"""
htf_loader.py — HTF (Higher Timeframe) data flow.

Brooks §0.4: each pattern is "micro" on STF, "standard" on current TF, "tight"
on HTF. Real PA always cross-checks HTF.

Two modes:
  1. **Aggregation mode** (default, single-CSV): aggregate current-TF bars into
     HTF bars on-the-fly. Approximates HTF candles by chunking N current-TF bars.
  2. **Native mode** (dual-CSV): provide a separate HTF CSV (e.g. 1h CSV alongside
     15m CSV). For each current-TF index, look up the most recent HTF bar with ts
     ≤ current ts. More accurate boundaries (HTF candle uses native exchange data).

Standard pairings:
  - 5m  → 30m / 1h
  - 15m → 1h / 4h
  - 1h  → 4h / 1d
"""
from typing import List, Optional
from brooks_swing import Bar
from tf_profile import TfProfile, from_label


# Module-level state for native-mode HTF bars (set via load_native_htf)
_NATIVE_HTF_BARS: List[Bar] = []
_NATIVE_HTF_LABEL: str = ''


def load_native_htf(htf_csv: str, htf_label: str) -> int:
    """Load native HTF bars from CSV (sets module state). Returns # bars loaded.

    Use when running backtest with --htf-csv to use real HTF candles instead
    of aggregating current-TF bars.
    """
    global _NATIVE_HTF_BARS, _NATIVE_HTF_LABEL
    from brooks_backtest import load_bars as _load
    _NATIVE_HTF_BARS = _load(htf_csv)
    _NATIVE_HTF_LABEL = htf_label
    return len(_NATIVE_HTF_BARS)


def native_htf_loaded() -> bool:
    return bool(_NATIVE_HTF_BARS)


def get_native_htf_window(current_ts: int, max_htf_bars: int = 100) -> List[Bar]:
    """For native mode: return HTF bars that closed BEFORE current_ts."""
    if not _NATIVE_HTF_BARS:
        return []
    # Linear scan from end (HTF small list, OK)
    out = []
    for b in reversed(_NATIVE_HTF_BARS):
        if b.ts < current_ts:
            out.append(b)
            if len(out) >= max_htf_bars:
                break
    out.reverse()
    return out


# HTF pairing recommendations (Brooks ratio ~ 4-5x)
HTF_PAIRING = {
    '1m':  '5m',
    '5m':  '30m',
    '15m': '1h',
    '1h':  '4h',
    '4h':  '1d',
    '1d':  '1d',  # no HTF for 1d
}

HTF_BARS_PER = {
    '5m':  5,    # 5 × 1m
    '30m': 6,    # 6 × 5m
    '1h':  4,    # 4 × 15m  (or 12 × 5m, 60 × 1m)
    '4h':  4,    # 4 × 1h   (or 16 × 15m)
    '1d':  6,    # 6 × 4h   (or 24 × 1h, 96 × 15m)
}


def htf_bars_per(current_tf: str, htf: str) -> int:
    """How many current-TF bars compose 1 HTF bar."""
    minutes = {'1m': 1, '5m': 5, '15m': 15, '30m': 30, '1h': 60, '4h': 240, '1d': 1440}
    if current_tf not in minutes or htf not in minutes:
        return 4  # default
    return max(1, minutes[htf] // minutes[current_tf])


def aggregate_htf(bars: List[Bar], bars_per_htf: int) -> List[Bar]:
    """
    Aggregate sequential current-TF bars into HTF bars.

    Each HTF bar covers `bars_per_htf` consecutive current-TF bars:
      - open = first bar's open
      - high = max high
      - low  = min low
      - close = last bar's close
      - volume = sum
      - ts = first bar's ts (start of HTF candle)

    Returns list of HTF bars. Length ≈ len(bars) / bars_per_htf.
    """
    if not bars or bars_per_htf < 1:
        return []
    htf_bars = []
    n = len(bars)
    for start in range(0, n, bars_per_htf):
        chunk = bars[start:start + bars_per_htf]
        if not chunk:
            continue
        # Only emit if chunk is complete OR it's the last partial chunk and we
        # want to know "in-progress" HTF data. For backtest realism, only emit
        # complete chunks.
        if len(chunk) < bars_per_htf:
            continue  # incomplete, skip
        htf_bars.append(Bar(
            ts=chunk[0].ts,
            o=chunk[0].o,
            h=max(b.h for b in chunk),
            l=min(b.l for b in chunk),
            c=chunk[-1].c,
            v=sum(b.v for b in chunk),
            idx=len(htf_bars),
        ))
    return htf_bars


def htf_window_for(bars: List[Bar], current_tf_label: str,
                   htf_label: Optional[str] = None,
                   max_htf_bars: int = 100) -> List[Bar]:
    """
    Get the most recent HTF bars (up to max_htf_bars) for the current bar window.

    If native HTF loaded, use that. Otherwise aggregate from current-TF bars.

    If htf_label is None, use HTF_PAIRING default.
    """
    # Native mode: use loaded HTF CSV
    if _NATIVE_HTF_BARS and bars:
        current_ts = bars[-1].ts + 1  # exclude current bar's ts
        return get_native_htf_window(current_ts, max_htf_bars=max_htf_bars)

    # Aggregation mode
    if htf_label is None:
        htf_label = HTF_PAIRING.get(current_tf_label, '1h')
    bpt = htf_bars_per(current_tf_label, htf_label)
    htf_bars = aggregate_htf(bars, bpt)
    if max_htf_bars > 0:
        htf_bars = htf_bars[-max_htf_bars:]
    return htf_bars


def get_htf_state_at(bars: List[Bar], current_tf_label: str,
                     htf_label: Optional[str] = None) -> dict:
    """
    Quick HTF context snapshot for current bar:
      - htf_slope: EMA20 slope on HTF
      - htf_state: 'BULL'/'BEAR'/'TR'
      - htf_recent_high / htf_recent_low: from HTF
    """
    htf_bars = htf_window_for(bars, current_tf_label, htf_label, max_htf_bars=50)
    if len(htf_bars) < 5:
        return {'htf_slope': 0.0, 'htf_state': 'TR',
                'htf_recent_high': 0, 'htf_recent_low': 0,
                'htf_bars_count': len(htf_bars)}
    closes = [b.c for b in htf_bars]
    # Simple EMA20 slope
    from brooks_swing import ema
    e = ema(closes, min(20, len(closes)))
    slope = (e[-1] - e[0]) / e[0] if e[0] > 0 else 0.0
    state = 'TR'
    if slope > 0.01:
        state = 'BULL'
    elif slope < -0.01:
        state = 'BEAR'
    return {
        'htf_slope': slope,
        'htf_state': state,
        'htf_recent_high': max(b.h for b in htf_bars),
        'htf_recent_low': min(b.l for b in htf_bars),
        'htf_bars_count': len(htf_bars),
        'htf_label': htf_label or HTF_PAIRING.get(current_tf_label, '?'),
    }

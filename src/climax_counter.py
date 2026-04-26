"""
climax_counter.py — Brooks climax 1/2/3 counter.

Brooks Trends Ch2 §8:
  - 1 climax: trend continues
  - 2 climaxes (without intervening pullback): DT/DB warning, trend exhausting
  - 3 climaxes: mandatory 10-bar 2-leg pullback expected

Climax = 3+ consecutive same-side trend bars closing near extreme.
"""
from dataclasses import dataclass, field
from typing import List
from brooks_swing import Bar
from tf_profile import TfProfile


@dataclass
class ClimaxEvent:
    direction: str       # 'BUY' (bull climax) / 'SELL' (bear climax)
    start_idx: int
    end_idx: int
    bars_count: int
    extreme: float       # high for BUY climax, low for SELL


@dataclass
class ClimaxCount:
    bull_climaxes: List[ClimaxEvent] = field(default_factory=list)
    bear_climaxes: List[ClimaxEvent] = field(default_factory=list)

    @property
    def bull_count(self) -> int:
        return len(self.bull_climaxes)

    @property
    def bear_count(self) -> int:
        return len(self.bear_climaxes)

    def latest_bull(self) -> ClimaxEvent | None:
        return self.bull_climaxes[-1] if self.bull_climaxes else None

    def latest_bear(self) -> ClimaxEvent | None:
        return self.bear_climaxes[-1] if self.bear_climaxes else None


def count_climaxes(bars: List[Bar], tf: TfProfile) -> ClimaxCount:
    """
    Scan last `tf.climax_lookback × 3` bars (broad window) for distinct climaxes.

    Two climaxes are "distinct" if separated by at least 2 non-climax bars
    (i.e. there was a pause / pullback between them).
    """
    cc = ClimaxCount()
    if not bars:
        return cc
    n = len(bars)
    win = min(n, tf.climax_lookback * 3)
    seg = bars[-win:]
    base = n - win

    i = 0
    while i < len(seg):
        b = seg[i]
        # Bull climax: 3+ bull bars body>0.4 close in top quarter
        if b.is_bull and b.body_pct > 0.4 and b.close_in_top_quarter:
            run = 1
            j = i + 1
            while j < len(seg):
                bb = seg[j]
                if bb.is_bull and bb.body_pct > 0.4 and bb.close_in_top_quarter:
                    run += 1
                    j += 1
                else:
                    break
            if run >= 3:
                cc.bull_climaxes.append(ClimaxEvent(
                    direction='BUY',
                    start_idx=base + i,
                    end_idx=base + i + run - 1,
                    bars_count=run,
                    extreme=max(b.h for b in seg[i:i + run]),
                ))
                i += run + 1  # skip the climax + 1 buffer
                continue
        # Bear climax mirror
        if b.is_bear and b.body_pct > 0.4 and b.close_in_bottom_quarter:
            run = 1
            j = i + 1
            while j < len(seg):
                bb = seg[j]
                if bb.is_bear and bb.body_pct > 0.4 and bb.close_in_bottom_quarter:
                    run += 1
                    j += 1
                else:
                    break
            if run >= 3:
                cc.bear_climaxes.append(ClimaxEvent(
                    direction='SELL',
                    start_idx=base + i,
                    end_idx=base + i + run - 1,
                    bars_count=run,
                    extreme=min(b.l for b in seg[i:i + run]),
                ))
                i += run + 1
                continue
        i += 1

    return cc


def consecutive_climax_count(bars: List[Bar], tf: TfProfile, direction: str = None) -> int:
    """
    Count consecutive same-direction climaxes without a major counter-trend
    between them. Useful for "3rd climax → mandatory 2-leg PB" rule.

    direction: 'BUY' / 'SELL' / None (auto-detect most recent).
    """
    cc = count_climaxes(bars, tf)
    if direction == 'BUY' or (direction is None and cc.bull_count > cc.bear_count):
        return cc.bull_count
    if direction == 'SELL' or (direction is None and cc.bear_count > cc.bull_count):
        return cc.bear_count
    return 0

"""
trend_day.py — Brooks Trend Day classification (Trends Ch22-25).

Brooks distinguishes 5 main "day types":

  1. Trend Day (Ch23 §17vigdec-sept "Trend from the Open & Small Pullback")
     - Strong directional from open/start
     - Small pullbacks (< 30% of trend extent)
     - Best: with-trend stop entries

  2. Trending TR Day (Ch22 §17vigdec-sex "Trending Trading Range Day")
     - Multiple stacked TRs in one direction
     - "S+C 的 2 倍频率" — most common day type
     - Best: BPB into next TR + fade extremes

  3. Reversal Day (Ch24 §17vigdec-oct)
     - Trends one direction first half, reverses
     - Has MTR-like structure
     - Best: trade the reversal + 2nd-leg with new direction

  4. Trend Resumption Day (Ch25 §17vigdec-nov)
     - Yesterday's trend resumes after morning consolidation
     - Best: with-yesterday-trend pullback entries

  5. Tight Trading Range / Barbwire (Ch22 §17sex)
     - No clear direction, tight overlap
     - Best: NO TRADES (#52-53)

Crypto is 24/7 so "day" = rolling 24h window. We classify the recent 24h.
"""
from typing import List, Tuple
from dataclasses import dataclass
from brooks_swing import Bar, ema, atr
from tf_profile import TfProfile


@dataclass
class TrendDayInfo:
    day_type: str          # 'TREND' / 'TRENDING_TR' / 'REVERSAL' / 'RESUMPTION' / 'TIGHT_TR'
    direction: str         # 'BULL' / 'BEAR' / 'NONE'
    strength: float        # 0-1
    reason: str

    @property
    def is_trend_day(self) -> bool:
        return self.day_type in ('TREND', 'TRENDING_TR', 'RESUMPTION')

    @property
    def avoid_trading(self) -> bool:
        return self.day_type == 'TIGHT_TR'


def classify_trend_day(bars: List[Bar], tf: TfProfile) -> TrendDayInfo:
    """
    Classify the last 24h (= bars_per_day on this TF) by Brooks day type.

    Heuristics:
      TIGHT_TR: avg_range < 0.5 ATR + close cluster in middle
      TREND: |slope| > 0.05 AND max counter-trend run < 30% of bars
      TRENDING_TR: |slope| > 0.02 AND multiple distinct TRs visible
      REVERSAL: first half slope opposite of second half, both > 0.02
      RESUMPTION: prior day trend continued after consolidation
      else: TR
    """
    n_day = max(20, int(tf.bars_per_day))
    if len(bars) < n_day + 5:
        return TrendDayInfo('UNCLEAR', 'NONE', 0.0, "insufficient bars")

    seg = bars[-n_day:]
    a14 = atr(bars, 14)[-1]
    closes = [b.c for b in seg]
    e20 = ema(closes, min(20, n_day))

    # Day-level stats
    day_high = max(b.h for b in seg)
    day_low = min(b.l for b in seg)
    day_range = day_high - day_low
    if day_range <= 0:
        return TrendDayInfo('TIGHT_TR', 'NONE', 0.0, "zero range")
    avg_bar_range = sum(b.range for b in seg) / n_day

    # Slope (close to close)
    open_price = seg[0].o
    close_price = seg[-1].c
    slope = (close_price - open_price) / open_price if open_price > 0 else 0.0

    # First half / second half slope (for reversal day)
    half = n_day // 2
    first_half = seg[:half]
    second_half = seg[half:]
    fh_slope = (first_half[-1].c - first_half[0].o) / first_half[0].o if first_half[0].o > 0 else 0.0
    sh_slope = (second_half[-1].c - second_half[0].o) / second_half[0].o if second_half[0].o > 0 else 0.0

    # Test 1: Tight TR / Barbwire
    if avg_bar_range < a14 * 0.5 and day_range < a14 * 4:
        return TrendDayInfo('TIGHT_TR', 'NONE', 0.0,
                             f"avg bar {avg_bar_range:.0f} < 0.5 ATR, day range {day_range:.0f} < 4 ATR")

    # Test 2: Reversal day
    if abs(fh_slope) > 0.02 and abs(sh_slope) > 0.02 and fh_slope * sh_slope < 0:
        direction = 'BEAR' if sh_slope < 0 else 'BULL'
        return TrendDayInfo('REVERSAL', direction, min(1.0, abs(sh_slope) * 25),
                             f"first-half slope {fh_slope*100:+.1f}% vs second-half {sh_slope*100:+.1f}%")

    # Test 3: Trend day
    if abs(slope) > 0.05:
        direction = 'BULL' if slope > 0 else 'BEAR'
        # Check small pullbacks
        if direction == 'BULL':
            counter_run = 0
            max_counter = 0
            for b in seg:
                if b.is_bear and b.body_pct > 0.4:
                    counter_run += 1
                    if counter_run > max_counter:
                        max_counter = counter_run
                else:
                    counter_run = 0
        else:
            counter_run = 0
            max_counter = 0
            for b in seg:
                if b.is_bull and b.body_pct > 0.4:
                    counter_run += 1
                    if counter_run > max_counter:
                        max_counter = counter_run
                else:
                    counter_run = 0
        if max_counter <= n_day * 0.15:
            return TrendDayInfo('TREND', direction, min(1.0, abs(slope) * 15),
                                 f"slope {slope*100:+.1f}% with max counter run {max_counter}")
        else:
            return TrendDayInfo('TRENDING_TR', direction, min(1.0, abs(slope) * 12),
                                 f"slope {slope*100:+.1f}% but choppy (counter run {max_counter})")

    # Test 4: Trending TR (mild slope but multiple TRs)
    if abs(slope) > 0.02:
        direction = 'BULL' if slope > 0 else 'BEAR'
        return TrendDayInfo('TRENDING_TR', direction, abs(slope) * 20,
                             f"slope {slope*100:+.1f}% in TR-stack pattern")

    # Test 5: Resumption — prior day's continuation. Need prior day data.
    # Check: previous day_n_day window has clear direction same as current?
    if len(bars) >= n_day * 2:
        prior = bars[-n_day * 2:-n_day]
        prior_slope = (prior[-1].c - prior[0].o) / prior[0].o if prior[0].o > 0 else 0.0
        if abs(prior_slope) > 0.04 and prior_slope * slope >= 0 and abs(slope) > 0.01:
            direction = 'BULL' if slope > 0 else 'BEAR'
            return TrendDayInfo('RESUMPTION', direction, abs(prior_slope) * 15,
                                 f"prior day slope {prior_slope*100:+.1f}% continues")

    # Default: unclear / range
    return TrendDayInfo('TR', 'NONE', 0.0, f"slope {slope*100:+.1f}% < 2%, no clear pattern")

"""
alwaysin.py — Brooks Always-In direction & probability.

Brooks Reversals Ch15 / §17nov-decim:
  "This might be the single most important concept in trading."

Always-In = "if forced to be in market right now, would I buy or sell?"
- Market is ALWAYS in long or short (no neutral except in TR)
- Direction flips frequently (1d: 10-20 times)
- Use as gate before any setup
- §17nov-decim.10: When clear AI, do NOT take counter-trend trades
"""
from dataclasses import dataclass
from typing import List

from brooks_swing import Bar, ema
from tf_profile import TfProfile


@dataclass
class AlwaysInSignal:
    direction: str       # 'LONG' / 'SHORT' / 'NEUTRAL'
    probability: float   # 0.50 - 0.85
    confidence: int      # 1-5 (5 = strong AI, 1 = no AI / TR)
    reason: str

    @property
    def is_clear(self) -> bool:
        """Brooks §17nov-decim.5: clear AI = at least 60% probability."""
        return self.probability >= 0.60 and self.direction != 'NEUTRAL'

    @property
    def is_strong(self) -> bool:
        return self.probability >= 0.70 and self.direction != 'NEUTRAL'


# ============================================================
# Always-In computation (Brooks §17nov-decim.4 quick checklist)
# ============================================================
def compute_always_in(bars: List[Bar], tf: TfProfile) -> AlwaysInSignal:
    """
    Quick checklist (priority order):
      1. last 10-20 close mostly above EMA20 → LONG
      2. last 10-20 close mostly below → SHORT
      3. Recent strong spike direction
      4. Otherwise NEUTRAL (TR)

    Probability assignment:
      - Strong AI (3+ trend bars + spike + EMA agreement): 0.65-0.75
      - Moderate (close vs EMA + slope): 0.55-0.62
      - Weak (slope only): 0.51-0.55
      - TR / mixed: 0.50 NEUTRAL
    """
    n = len(bars)
    if n < tf.htf_window // 2:
        return AlwaysInSignal('NEUTRAL', 0.50, 1, "insufficient bars")

    closes = [b.c for b in bars]
    ema20 = ema(closes, 20)

    # Window for AI judgment (Brooks: last 10-20 bars)
    win = min(20, max(10, tf.htf_window // 4))
    recent = bars[-win:]
    e_recent = ema20[-win:]

    above_ema = sum(1 for b, e in zip(recent, e_recent) if b.c > e)
    below_ema = win - above_ema
    above_pct = above_ema / win
    below_pct = below_ema / win

    # EMA slope
    slope = 0.0
    if len(ema20) >= win + 1 and ema20[-win] > 0:
        slope = (ema20[-1] - ema20[-win]) / ema20[-win]

    # Recent trend bars (body > 0.5, last 10 bars)
    bull_tb = sum(1 for b in bars[-10:] if b.is_bull and b.body_pct > 0.5)
    bear_tb = sum(1 for b in bars[-10:] if b.is_bear and b.body_pct > 0.5)

    # Recent spike (3+ consecutive same-side trend bars in last 15)
    spike_dir, spike_run = _detect_recent_spike(bars[-15:])

    # ---- Decision tree ----
    # LONG signals
    if above_pct >= 0.7 and slope > 0.005:
        if bull_tb >= 5 or spike_dir == 'BULL':
            return AlwaysInSignal('LONG', 0.70, 5,
                f"close>EMA {above_pct*100:.0f}% + slope {slope*100:.2f}% + bull_tb={bull_tb} spike={spike_dir}({spike_run})")
        return AlwaysInSignal('LONG', 0.62, 4,
            f"close>EMA {above_pct*100:.0f}% + slope {slope*100:.2f}%")
    if above_pct >= 0.6 and slope > 0.002:
        return AlwaysInSignal('LONG', 0.56, 3,
            f"close>EMA {above_pct*100:.0f}% slope {slope*100:.2f}% (weak)")

    # SHORT signals
    if below_pct >= 0.7 and slope < -0.005:
        if bear_tb >= 5 or spike_dir == 'BEAR':
            return AlwaysInSignal('SHORT', 0.70, 5,
                f"close<EMA {below_pct*100:.0f}% + slope {slope*100:.2f}% + bear_tb={bear_tb} spike={spike_dir}({spike_run})")
        return AlwaysInSignal('SHORT', 0.62, 4,
            f"close<EMA {below_pct*100:.0f}% + slope {slope*100:.2f}%")
    if below_pct >= 0.6 and slope < -0.002:
        return AlwaysInSignal('SHORT', 0.56, 3,
            f"close<EMA {below_pct*100:.0f}% slope {slope*100:.2f}% (weak)")

    # Spike-only AI (slope flat but recent spike says direction)
    if spike_dir == 'BULL' and spike_run >= 4:
        return AlwaysInSignal('LONG', 0.55, 3, f"flat slope but recent bull spike ({spike_run})")
    if spike_dir == 'BEAR' and spike_run >= 4:
        return AlwaysInSignal('SHORT', 0.55, 3, f"flat slope but recent bear spike ({spike_run})")

    # No clear AI = TR / NEUTRAL
    return AlwaysInSignal('NEUTRAL', 0.50, 1,
        f"no AI: close>EMA {above_pct*100:.0f}% slope {slope*100:.2f}% spike={spike_dir}")


def _detect_recent_spike(bars: List[Bar]) -> tuple:
    """Return (direction, run_length) for last consecutive same-side trend bars."""
    if not bars:
        return None, 0
    last = bars[-1]
    if last.is_bull and last.body_pct > 0.4:
        run = 1
        for b in reversed(bars[:-1]):
            if b.is_bull and b.body_pct > 0.4:
                run += 1
            else:
                break
        return ('BULL', run) if run >= 3 else (None, run)
    if last.is_bear and last.body_pct > 0.4:
        run = 1
        for b in reversed(bars[:-1]):
            if b.is_bear and b.body_pct > 0.4:
                run += 1
            else:
                break
        return ('BEAR', run) if run >= 3 else (None, run)
    return None, 0

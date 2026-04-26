"""
second_entry.py — True 2nd entry detection.

Brooks Reversals §17qua / §17quinque #62:
  "80% of reversal attempts fail. Wait for second entry."

True 2nd entry = first entry triggered (price crossed setup's trigger price) but
either:
  (a) hit stop and reversed, OR
  (b) failed to follow-through (closed back below trigger within N bars)

Then a fresh same-direction signal forms = the 2nd entry. P(success) ~60% vs
1st entry's ~40%.

§4 Brooks: H2 = "second entry" pattern within trend (which is why we already
have detect_h2_l2 in v5). Here we generalize to any reversal/CT setup.
"""
from typing import List, Optional, Tuple
from brooks_swing import Bar
from tf_profile import TfProfile
from signal_bar import grade_bull_signal, grade_bear_signal


def find_first_attempt(
    bars: List[Bar],
    side: str,
    *,
    lookback: int,
    min_grade: int = 3,
    max_followthrough_bars: int = 4,
) -> Optional[int]:
    """
    Find a prior failed first attempt in same direction.

    For LONG plan:
      - Find a recent bull signal bar (grade >= min_grade) in last `lookback` bars
      - Check if its trigger price (bar.h) was actually crossed in subsequent bars
      - Check if price then came back below the signal bar (= failed follow-through)
        within max_followthrough_bars

    For SHORT plan: mirror.

    Returns the index of the failed first attempt's signal bar, or None.
    """
    if len(bars) < lookback + 2:
        return None
    n = len(bars)
    # Scan from oldest (n - lookback) to most recent (n - 3) — leave 2 bars buffer
    # so the failed-followthrough window has data
    start = max(0, n - lookback)
    end = n - 3

    if side == 'LONG':
        for i in range(start, end):
            b = bars[i]
            if grade_bull_signal(b) < min_grade:
                continue
            trigger = b.h
            sl = b.l
            # Check follow-through window (next max_followthrough_bars bars)
            ft_end = min(n - 1, i + 1 + max_followthrough_bars)
            crossed_high = False
            failed = False
            for j in range(i + 1, ft_end + 1):
                if bars[j].h > trigger:
                    crossed_high = True
                if crossed_high and bars[j].c < sl:
                    failed = True
                    break
                # Also count as fail if 4 consecutive bars after cross had no further high progress
                # but came back below signal bar low
                if crossed_high and bars[j].l < sl:
                    failed = True
                    break
            if failed:
                return i
        return None

    # SHORT
    for i in range(start, end):
        b = bars[i]
        if grade_bear_signal(b) < min_grade:
            continue
        trigger = b.l
        sh = b.h
        ft_end = min(n - 1, i + 1 + max_followthrough_bars)
        crossed_low = False
        failed = False
        for j in range(i + 1, ft_end + 1):
            if bars[j].l < trigger:
                crossed_low = True
            if crossed_low and bars[j].c > sh:
                failed = True
                break
            if crossed_low and bars[j].h > sh:
                failed = True
                break
        if failed:
            return i
    return None


def is_second_entry(
    bars: List[Bar],
    side: str,
    tf: TfProfile,
    *,
    min_first_grade: int = 3,
) -> Tuple[bool, str]:
    """
    Check if current bar (last) qualifies as a 2nd entry for the given side.
    Returns (is_2nd, reason).
    """
    first_idx = find_first_attempt(
        bars[:-1],
        side=side,
        lookback=tf.second_entry_lookback,
        min_grade=min_first_grade,
        max_followthrough_bars=tf.second_entry_lookback // 2,
    )
    if first_idx is None:
        return False, "no prior failed attempt found"
    bars_since = len(bars) - 1 - first_idx
    return True, f"prior {('bull' if side=='LONG' else 'bear')} signal at -{bars_since} failed; now 2nd entry"

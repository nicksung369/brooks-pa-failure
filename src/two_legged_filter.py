"""
two_legged_filter.py — Brooks "Always look for two legs" filter.

Brooks Trends Ch20 / §17vigdec-quat:
  "Always look for two legs (#67)"
  Pullback in a trend usually goes 2 legs before resuming.
  Counter-trend reversal usually needs 2 attempts before sticking.

Used as filter for with-trend pullback entries (BPB, H2/L2) — only enter if
the current pullback has shown 2 legs (drop-recover-drop, or rise-retrace-rise).

For reversal setups (Wedge, MTR, etc.), the 2nd-entry primitive already covers
this — so two_legged is mainly used for with-trend entries.
"""
from typing import List, Tuple
from brooks_swing import Bar, atr
from tf_profile import TfProfile


def has_two_leg_pullback(bars: List[Bar], side: str, tf: TfProfile,
                         lookback: int = None) -> Tuple[bool, str]:
    """
    For LONG entry (in bull trend): looks for 2-leg pullback DOWN from the most
    recent swing high in lookback window:
      - Leg 1: drop from local high
      - Mid recovery: rise of >= 0.3 ATR
      - Leg 2: another drop reaching ≤ Leg 1's bottom (or close to it)

    For SHORT entry: mirror — 2-leg rally up.

    Returns (has_two_legs, reason).
    """
    if lookback is None:
        lookback = max(8, tf.bo_pullback_max_bars * 3)
    if len(bars) < lookback + 5:
        return False, "insufficient bars"
    a14 = atr(bars, 14)[-1]
    seg = bars[-lookback:]

    if side == 'LONG':
        # Find local high in first half of segment
        first_half = seg[:lookback // 2]
        if not first_half:
            return False, "empty first half"
        local_high_idx = max(range(len(first_half)), key=lambda i: first_half[i].h)
        local_high = first_half[local_high_idx].h

        # After local high, find leg-1 low
        post = seg[local_high_idx + 1:]
        if len(post) < 4:
            return False, "post-high too short"
        # Leg 1: lowest low in first half of post
        leg1_zone = post[:max(2, len(post) // 2)]
        leg1_low_idx_local = min(range(len(leg1_zone)), key=lambda i: leg1_zone[i].l)
        leg1_low = leg1_zone[leg1_low_idx_local].l

        # Mid recovery: highest high after leg1 low, before next drop
        post_leg1 = post[leg1_low_idx_local + 1:]
        if len(post_leg1) < 2:
            return False, "no recovery zone"
        # Find a recovery > 0.3 ATR
        for i in range(len(post_leg1)):
            if post_leg1[i].h - leg1_low >= a14 * 0.3:
                # Now find leg 2 = another drop reaching near leg1_low
                leg2_zone = post_leg1[i:]
                if not leg2_zone:
                    continue
                leg2_low = min(b.l for b in leg2_zone)
                if leg2_low <= leg1_low + a14 * 0.3:
                    return True, f"2-leg PB: leg1={leg1_low:.0f}, recovery, leg2={leg2_low:.0f}"
        return False, "single-leg PB or no second leg"

    if side == 'SHORT':
        first_half = seg[:lookback // 2]
        if not first_half:
            return False, "empty"
        local_low_idx = min(range(len(first_half)), key=lambda i: first_half[i].l)
        local_low = first_half[local_low_idx].l
        post = seg[local_low_idx + 1:]
        if len(post) < 4:
            return False, "post-low too short"
        leg1_zone = post[:max(2, len(post) // 2)]
        leg1_high_idx_local = max(range(len(leg1_zone)), key=lambda i: leg1_zone[i].h)
        leg1_high = leg1_zone[leg1_high_idx_local].h
        post_leg1 = post[leg1_high_idx_local + 1:]
        if len(post_leg1) < 2:
            return False, "no retrace zone"
        for i in range(len(post_leg1)):
            if leg1_high - post_leg1[i].l >= a14 * 0.3:
                leg2_zone = post_leg1[i:]
                if not leg2_zone:
                    continue
                leg2_high = max(b.h for b in leg2_zone)
                if leg2_high >= leg1_high - a14 * 0.3:
                    return True, f"2-leg rally: leg1={leg1_high:.0f}, retrace, leg2={leg2_high:.0f}"
        return False, "single-leg rally"

    return False, "unknown side"

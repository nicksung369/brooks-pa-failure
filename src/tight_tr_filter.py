"""
tight_tr_filter.py — Brooks Tight TR / Barbwire 禁单 filter.

Brooks §17quinque #52-53:
  "Tight TR is the worst environment. Stop entry almost always loses."
  "TR trumps everything — no matter how many other reasons to trade."

Tight TR / Barbwire 特征:
  - 连续 5+ 根 bar 极小 (range < 0.5 × ATR)
  - 3+ 根 doji 或 indecisive bar
  - bars 高度重叠 (close 集中在 segment 中段)
  - 没有清晰方向 (HH/HL 与 LH/LL 数量接近)

用法: 在 backtest 主循环里, 计算 ai 之后, 过这关. 命中 → skip 入场.
"""
from typing import List, Tuple
from brooks_swing import Bar, atr
from tf_profile import TfProfile


def is_tight_tr(bars: List[Bar], tf: TfProfile,
                lookback: int = None) -> Tuple[bool, str]:
    """
    Returns (is_tight, reason).

    Heuristic:
      1. Average bar range in last `lookback` bars < 0.5 × ATR(14) → tight
      2. ≥ 60% bars are dojis (body_pct < 0.3) → barbwire
      3. ≥ 70% bar centers cluster in middle 40% of segment range → no direction
    """
    if lookback is None:
        lookback = max(8, tf.microchannel_window // 2)
    if len(bars) < lookback + 14:
        return False, "insufficient bars"
    seg = bars[-lookback:]
    a14 = atr(bars, 14)[-1]

    # Test 1: avg bar range
    avg_range = sum(b.range for b in seg) / len(seg)
    if avg_range < a14 * 0.5:
        return True, f"tight_bars: avg_range={avg_range:.1f} < 0.5*ATR={a14*0.5:.1f}"

    # Test 2: doji density
    doji_count = sum(1 for b in seg if b.body_pct < 0.3)
    if doji_count >= lookback * 0.6:
        return True, f"barbwire: {doji_count}/{lookback} dojis (body<0.3)"

    # Test 3: centering / overlap
    hh = max(b.h for b in seg)
    ll = min(b.l for b in seg)
    seg_height = hh - ll
    if seg_height <= 0:
        return True, "zero range"
    mid = (hh + ll) / 2
    centered = sum(1 for b in seg if abs(b.c - mid) < seg_height * 0.2)
    if centered >= lookback * 0.7:
        return True, f"centered: {centered}/{lookback} closes in middle 40%"

    return False, "ok"

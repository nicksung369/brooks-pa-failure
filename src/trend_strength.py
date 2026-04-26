"""
trend_strength.py — Brooks Signs of Strength in Trend (Trends Ch19 §17vigdec-ter).

Brooks: 一个 trend 是 "strong" 还是 "channel" 取决于多项指标. 强趋势中:
  - with-trend 入场胜率 ↑ (P 可达 0.70+)
  - reversal setup 几乎必败 (#56)

Used by: traders_equation 增强 P 估计; MTR detector 用作 negative filter
(强 trend 的 reversal 非常危险).

Brooks 14 项 Signs of Strength (Trends Ch19):
  1. Trend bars (large bodies) 占 50%+
  2. shaved bars (无 tail)
  3. 连续同向 close (close > prev close 持续)
  4. micro channel (close-only sequences)
  5. 几乎无 pullback (≤ 2 bar)
  6. 突破 prior swing 大幅
  7. spike + channel 形态
  8. 大幅穿越 EMA20
  9. 5+ trend bars 一段
  10. opposite trend bar 极少
  11. 大幅 measured move 实现
  12. 高 volume 突破 (我们没 volume 数据)
  13. consensus break (多 prior swing 被穿)
  14. continuation through round numbers

我们这里量化 1-11 (跳过 volume + round numbers).
"""
from typing import List
from dataclasses import dataclass
from brooks_swing import Bar, ema, atr
from tf_profile import TfProfile


@dataclass
class StrengthScore:
    score: float          # 0.0 - 1.0
    direction: str        # 'BULL' / 'BEAR' / 'NONE'
    components: dict      # which signs of strength fired

    @property
    def is_strong(self) -> bool:
        """Brooks: strong trend = score >= 0.65"""
        return self.score >= 0.65

    @property
    def is_very_strong(self) -> bool:
        return self.score >= 0.80


def score_trend_strength(bars: List[Bar], tf: TfProfile,
                          window: int = None) -> StrengthScore:
    """
    Score the "Signs of Strength" in current trend in last window bars.

    Signs (each 0-1):
      A. trend_bar_pct: % bars with body > 0.5 (max 1.0 at 70%+)
      B. shaved_bar_pct: % bars with negligible opposing tail
      C. consecutive_close: max run of same-direction closes
      D. micro_channel: bull = no LL in last 5+ / bear = no HH
      E. small_pullbacks: max bars in any opposite-direction PB
      F. big_breakouts: # times closed > prior 10-bar high (or < low)
      G. ema_distance: avg distance from EMA in window (normalized)
      H. opposite_bars_few: <= 20% trend bars in opposite direction
    """
    if window is None:
        window = max(20, tf.htf_window // 3)
    if len(bars) < window + 5:
        return StrengthScore(0.0, 'NONE', {})
    seg = bars[-window:]
    closes = [b.c for b in bars]
    e20 = ema(closes, 20)
    e_seg = e20[-window:]
    a14 = atr(bars, 14)[-1]

    # Direction: based on slope
    slope = (e_seg[-1] - e_seg[0]) / e_seg[0] if e_seg[0] > 0 else 0.0
    if abs(slope) < 0.01:
        return StrengthScore(0.0, 'NONE', {'reason': f'slope {slope*100:.2f}% too flat'})
    direction = 'BULL' if slope > 0 else 'BEAR'

    components = {}
    score_sum = 0.0
    weight_sum = 0.0

    # A. Trend bar density
    if direction == 'BULL':
        trend_bars = sum(1 for b in seg if b.is_bull and b.body_pct > 0.5)
    else:
        trend_bars = sum(1 for b in seg if b.is_bear and b.body_pct > 0.5)
    a_score = min(1.0, trend_bars / window / 0.5)  # 50% trend bars = 1.0
    components['A_trend_bar_pct'] = a_score
    score_sum += a_score * 1.5; weight_sum += 1.5

    # B. Shaved bars (small opposite tail)
    if direction == 'BULL':
        shaved = sum(1 for b in seg if b.is_bull and b.body_pct > 0.6 and b.upper_wick < b.body * 0.15)
    else:
        shaved = sum(1 for b in seg if b.is_bear and b.body_pct > 0.6 and b.lower_wick < b.body * 0.15)
    b_score = min(1.0, shaved / window / 0.3)  # 30% shaved = 1.0
    components['B_shaved'] = b_score
    score_sum += b_score; weight_sum += 1

    # C. Consecutive same-direction closes (max run)
    max_run = 0
    cur_run = 0
    prev_close = closes[-window - 1] if len(closes) > window else closes[0]
    for c in closes[-window:]:
        if (direction == 'BULL' and c > prev_close) or (direction == 'BEAR' and c < prev_close):
            cur_run += 1
            if cur_run > max_run:
                max_run = cur_run
        else:
            cur_run = 0
        prev_close = c
    c_score = min(1.0, max_run / 7.0)  # 7-bar run = 1.0
    components['C_max_consec_close'] = c_score
    score_sum += c_score; weight_sum += 1

    # D. Micro channel (no opposite swing in 5+)
    micro_run = 0
    if direction == 'BULL':
        for i in range(1, len(seg)):
            if seg[i].l > seg[i - 1].l:
                micro_run += 1
            else:
                micro_run = 0
    else:
        for i in range(1, len(seg)):
            if seg[i].h < seg[i - 1].h:
                micro_run += 1
            else:
                micro_run = 0
    d_score = min(1.0, micro_run / 5.0)
    components['D_micro_channel'] = d_score
    score_sum += d_score; weight_sum += 1

    # E. Small pullbacks (max counter-trend run small)
    counter_run = 0
    max_counter = 0
    if direction == 'BULL':
        for b in seg:
            if b.is_bear and b.body_pct > 0.4:
                counter_run += 1
                if counter_run > max_counter:
                    max_counter = counter_run
            else:
                counter_run = 0
    else:
        for b in seg:
            if b.is_bull and b.body_pct > 0.4:
                counter_run += 1
                if counter_run > max_counter:
                    max_counter = counter_run
            else:
                counter_run = 0
    e_score = max(0.0, 1.0 - max_counter / 4.0)  # 0 counter run = 1.0; 4 = 0
    components['E_small_pullbacks'] = e_score
    score_sum += e_score; weight_sum += 1

    # F. Big breakouts (closes beyond prior 10-bar high/low)
    bo_count = 0
    for i in range(10, len(seg)):
        prior = seg[i - 10:i]
        if direction == 'BULL':
            prior_high = max(b.h for b in prior)
            if seg[i].c > prior_high:
                bo_count += 1
        else:
            prior_low = min(b.l for b in prior)
            if seg[i].c < prior_low:
                bo_count += 1
    f_score = min(1.0, bo_count / max(window - 10, 1) / 0.2)
    components['F_breakouts'] = f_score
    score_sum += f_score; weight_sum += 1

    # G. Distance from EMA (avg)
    avg_dist = sum(abs(b.c - e) for b, e in zip(seg, e_seg)) / window
    norm_dist = avg_dist / a14
    g_score = min(1.0, norm_dist / 1.5)  # 1.5 ATR avg distance = 1.0
    components['G_ema_distance'] = g_score
    score_sum += g_score; weight_sum += 1

    # H. Opposite bars few
    if direction == 'BULL':
        opp = sum(1 for b in seg if b.is_bear and b.body_pct > 0.5)
    else:
        opp = sum(1 for b in seg if b.is_bull and b.body_pct > 0.5)
    h_score = max(0.0, 1.0 - opp / window / 0.2)  # >20% opposite = 0
    components['H_few_opposite'] = h_score
    score_sum += h_score; weight_sum += 1

    final_score = score_sum / weight_sum if weight_sum > 0 else 0.0
    return StrengthScore(final_score, direction, components)

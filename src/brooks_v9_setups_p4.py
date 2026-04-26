"""
brooks_v9_setups_p4.py — P4 setup (Trend Day-aware).

  - detect_stairs_v9         (Trends Ch26 §17vigdec-dec, 顺势 PB at TL)
  - detect_twenty_gap_v9     (TR Ch13 §17vicenarius-sex, counter-trend at extreme)
  - detect_tight_tr_fade_v9  (TR Ch22 §17sex-decim, 区间内 fade 两端)
  - detect_htf_final_rev_v9  (TR Ch11 §17vicenarius-quart, HTF 极值反转)

注意: HTF Final Reversal 需要 HTF 数据流支持，会调用 htf_loader.
"""
from typing import List, Optional
from brooks_swing import (
    Bar, TradePlan, SetupType,
    ema, atr, find_swings,
    detect_recent_tr,
)
from tf_profile import TfProfile
from signal_bar import grade_bull_signal, grade_bear_signal
from second_entry import is_second_entry
from htf_loader import get_htf_state_at, htf_window_for


class SetupV9P4:
    STAIRS = "Stairs / Broad Channel PB"
    TWENTY_GAP = "Twenty Gap Bars Reversal"
    TIGHT_TR_FADE = "Tight TR Fade"
    HTF_FINAL_REV = "HTF Final Reversal"


def _attach(plan: TradePlan, signal_bar: Bar, label: str) -> TradePlan:
    plan.signal_bar = signal_bar
    plan.setup_label = label
    return plan


def _htf_slope(bars: List[Bar], tf: TfProfile) -> float:
    if len(bars) < tf.htf_window:
        return 0.0
    closes = [b.c for b in bars[-tf.htf_window:]]
    e = ema(closes, 20)
    if not e or e[0] == 0:
        return 0.0
    return (e[-1] - e[0]) / e[0]


# ============================================================
# Stairs / Broad Channel — 顺势 PB at lower TL of bull channel
# ============================================================
def detect_stairs_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Brooks Stairs: 趋势中 stair-step 形 — 每段 push 后浅 PB, 然后再 push.
    判据 (相比 Spike-Channel):
      - HTF slope 中等 (0.02 < |slope| < 0.05)
      - 最近 30 bar 至少有 3 次 micro-pullback (连续 3+ 下跌 bar after rally)
      - PB 浅 (≤ 1 ATR), 比 spike-channel 更平
      - signal bar 顺势 grade ≥ 3
    """
    if len(bars) < 35:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    swings = find_swings(bars, strength=tf.swing_pivot_strength)
    highs, lows = swings
    slope = _htf_slope(bars, tf)

    # Bull stairs → LONG
    if 0.02 < slope < 0.05 and len(lows) >= 3:
        l1, l2, l3 = lows[-3], lows[-2], lows[-1]
        # All HL (ascending lows = stair pattern)
        if not (bars[l1].l < bars[l2].l < bars[l3].l):
            return None
        # Each PB shallow (< 1 ATR depth)
        for li in (l1, l2, l3):
            # Look for the high before this low
            highs_before = [bars[h].h for h in highs if h < li and h > (l1 - 5 if li == l1 else lows[lows.index(li) - 1])]
            if highs_before:
                pb_depth = max(highs_before) - bars[li].l
                if pb_depth > a14 * 1.5:
                    return None
        # l3 within last 5 bars
        if l3 < len(bars) - 6:
            return None
        if grade_bull_signal(last) < 3:
            return None
        if last.l > bars[l3].l + a14 * 1.0:
            return None

        entry = last.h + a14 * 0.05
        stop = bars[l3].l - a14 * 0.2
        risk = abs(entry - stop)
        # Targets: next "step" = avg push height
        push_heights = []
        for li in (l1, l2):
            highs_after = [bars[h].h for h in highs if h > li and h < (l3 if li == l1 else l3)]
            if highs_after:
                push_heights.append(max(highs_after) - bars[li].l)
        avg_push = sum(push_heights) / len(push_heights) if push_heights else a14 * 2
        t1 = bars[l3].l + avg_push * 0.7
        t2 = bars[l3].l + avg_push * 1.4
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 Stairs Long] Mid-bull stairs (slope {slope*100:.1f}%), 3 HL PBs L1/L2/L3={bars[l1].l:.0f}/{bars[l2].l:.0f}/{bars[l3].l:.0f}, avg push={avg_push:.0f}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9P4.STAIRS)

    # Bear stairs → SHORT (mirror)
    if -0.05 < slope < -0.02 and len(highs) >= 3:
        h1, h2, h3 = highs[-3], highs[-2], highs[-1]
        if not (bars[h1].h > bars[h2].h > bars[h3].h):
            return None
        for hi in (h1, h2, h3):
            lows_before = [bars[l].l for l in lows if l < hi and l > (h1 - 5 if hi == h1 else highs[highs.index(hi) - 1])]
            if lows_before:
                pb_depth = bars[hi].h - min(lows_before)
                if pb_depth > a14 * 1.5:
                    return None
        if h3 < len(bars) - 6:
            return None
        if grade_bear_signal(last) < 3:
            return None
        if last.h < bars[h3].h - a14 * 1.0:
            return None
        entry = last.l - a14 * 0.05
        stop = bars[h3].h + a14 * 0.2
        risk = abs(entry - stop)
        push_heights = []
        for hi in (h1, h2):
            lows_after = [bars[l].l for l in lows if l > hi and l < (h3 if hi == h1 else h3)]
            if lows_after:
                push_heights.append(bars[hi].h - min(lows_after))
        avg_push = sum(push_heights) / len(push_heights) if push_heights else a14 * 2
        t1 = bars[h3].h - avg_push * 0.7
        t2 = bars[h3].h - avg_push * 1.4
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 Stairs Short] Mid-bear stairs (slope {slope*100:.1f}%), 3 LH PBs",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9P4.STAIRS)
    return None


# ============================================================
# Twenty Gap Bars Reversal (counter-trend at extreme)
# ============================================================
def detect_twenty_gap_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Brooks TR Ch13: 20+ bars 与 EMA 没接触 = trend extreme. 越长越极端,
    counter-trend reversal 概率上升.

    与 detect_ma_gap_bar_v9 区别:
      MA Gap Bar (Ch13 v9 现有): 20+ bars 没触 EMA 就触发反转
      Twenty Gap V9 (此): 类似但要求 30+ bars 极端极值 + ii pattern 触发

    判据:
      - 30+ bars 全部 above/below EMA20
      - 当前 bar 是 ii pattern (2+ inside bars in row) 或者 strong reversal
      - ii pattern 在 extreme = 高概率反转
    """
    from oib_signals import consecutive_inside_bars
    gap_lookback = 30
    if len(bars) < gap_lookback + 5:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    closes = [b.c for b in bars]
    e20 = ema(closes, 20)

    seg = bars[-gap_lookback:]
    e_seg = e20[-gap_lookback:]
    above_count = sum(1 for b, e in zip(seg, e_seg) if b.l > e)
    below_count = sum(1 for b, e in zip(seg, e_seg) if b.h < e)

    ii_count = consecutive_inside_bars(bars, idx=-1)

    # Bull gap (above EMA 30+ bars) → SHORT
    if above_count >= gap_lookback - 1:
        gap_size = (last.l - e20[-1]) / e20[-1]
        if gap_size < 0.01:  # require ≥1% gap
            return None
        # Trigger: ii pattern OR strong bear reversal
        if not (ii_count >= 2 or grade_bear_signal(last) >= 5):
            return None
        entry = last.l - a14 * 0.05
        stop = max(b.h for b in bars[-3:]) + a14 * 0.15
        risk = abs(entry - stop)
        t1 = e20[-1] + a14 * 0.5
        t2 = e20[-1]
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.MTR_2ND,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=3,
            reason=f"[V9 Twenty Gap SHORT] {above_count}/{gap_lookback} bars above EMA, gap {gap_size*100:.2f}%, ii_count={ii_count}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9P4.TWENTY_GAP)

    # Bear gap → LONG
    if below_count >= gap_lookback - 1:
        gap_size = (e20[-1] - last.h) / e20[-1]
        if gap_size < 0.01:
            return None
        if not (ii_count >= 2 or grade_bull_signal(last) >= 5):
            return None
        entry = last.h + a14 * 0.05
        stop = min(b.l for b in bars[-3:]) - a14 * 0.15
        risk = abs(entry - stop)
        t1 = e20[-1] - a14 * 0.5
        t2 = e20[-1]
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.MTR_2ND,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=3,
            reason=f"[V9 Twenty Gap LONG] {below_count}/{gap_lookback} bars below EMA, gap {gap_size*100:.2f}%, ii_count={ii_count}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9P4.TWENTY_GAP)
    return None


# ============================================================
# Tight TR Fade (区间两端 fade)
# ============================================================
def detect_tight_tr_fade_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    在已经形成的 TR 内, fade 两端 (touch top → SHORT, touch bottom → LONG).

    与 Failed BO 区别:
      Failed BO: 必须有 TR 边假突破 + 反包
      Tight TR Fade: TR 还未被破, 在边缘 touch 即 fade (不需 BO)

    判据:
      - TR 已经形成 (≥ 12 bar)
      - TR 高度 < 4 ATR (tight)
      - 当前 bar 在 TR 上沿 (high ≥ tr.high - 0.3 ATR) 或下沿
      - signal bar 反向 grade ≥ 4
    """
    if len(bars) < 18:
        return None
    tr = detect_recent_tr(bars[:-1], min_bars=12, max_bars=40)
    if not tr:
        return None
    a14 = atr(bars, 14)[-1]
    tr_height = tr.high - tr.low
    if tr_height > a14 * 4:
        return None
    last = bars[-1]

    # SHORT at TR top
    if last.h >= tr.high - a14 * 0.3 and last.h <= tr.high + a14 * 0.3:
        if grade_bear_signal(last) < 4:
            return None
        entry = last.l - a14 * 0.05
        stop = max(last.h, tr.high) + a14 * 0.15
        risk = abs(entry - stop)
        t1 = (tr.high + tr.low) / 2
        t2 = tr.low
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.FAILED_BO,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=3,
            reason=f"[V9 Tight TR Fade Top] TR[{tr.low:.0f}-{tr.high:.0f}, {tr.length}b], last touched top {last.h:.0f}, bear rev grade={grade_bear_signal(last)}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9P4.TIGHT_TR_FADE)

    # LONG at TR bottom
    if last.l <= tr.low + a14 * 0.3 and last.l >= tr.low - a14 * 0.3:
        if grade_bull_signal(last) < 4:
            return None
        entry = last.h + a14 * 0.05
        stop = min(last.l, tr.low) - a14 * 0.15
        risk = abs(entry - stop)
        t1 = (tr.high + tr.low) / 2
        t2 = tr.high
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.FAILED_BO,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=3,
            reason=f"[V9 Tight TR Fade Bot] TR[{tr.low:.0f}-{tr.high:.0f}, {tr.length}b], last touched bottom {last.l:.0f}, bull rev grade={grade_bull_signal(last)}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9P4.TIGHT_TR_FADE)
    return None


# ============================================================
# HTF Final Reversal (TR Ch11)
# ============================================================
def detect_htf_final_rev_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Brooks TR Ch11 §17vicenarius-quart: 在 HTF 极值附近的反转最高质量.

    判据:
      - 当前价位接近 HTF 最近 50 bar 的最高 / 最低 (within 0.5%)
      - HTF slope 已转向 (反转方向)
      - 当前 TF 上 strong reversal grade ≥ 4
      - 2nd entry 验证

    需要 HTF 数据 (调用 htf_loader).
    """
    if len(bars) < tf.htf_window + 5:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    htf_state = get_htf_state_at(bars, tf.name)
    if htf_state['htf_bars_count'] < 5:
        return None

    htf_high = htf_state['htf_recent_high']
    htf_low = htf_state['htf_recent_low']

    # SHORT at HTF high
    near_htf_top = abs(last.h - htf_high) / htf_high < 0.005
    if near_htf_top and last.h <= htf_high + a14 * 0.3:
        if grade_bear_signal(last) < 4:
            return None
        # HTF slope must be flat or turning (not strong bull)
        if htf_state['htf_slope'] > 0.03:
            return None
        is2nd, why2 = is_second_entry(bars, 'SHORT', tf, min_first_grade=3)
        if not is2nd:
            return None
        entry = last.l - a14 * 0.05
        stop = max(last.h, htf_high) + a14 * 0.15
        risk = abs(entry - stop)
        # Target: HTF range mid + low
        htf_height = htf_high - htf_low
        t1 = htf_high - htf_height * 0.35
        t2 = htf_low + htf_height * 0.1
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.MTR_2ND,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
            reason=f"[V9 HTF Final Rev Top] At HTF {htf_state.get('htf_label','?')} high {htf_high:.0f} ({(last.h-htf_high)/htf_high*100:+.2f}%), HTF slope {htf_state['htf_slope']*100:.1f}%. {why2}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9P4.HTF_FINAL_REV)

    # LONG at HTF low
    near_htf_bot = abs(last.l - htf_low) / htf_low < 0.005
    if near_htf_bot and last.l >= htf_low - a14 * 0.3:
        if grade_bull_signal(last) < 4:
            return None
        if htf_state['htf_slope'] < -0.03:
            return None
        is2nd, why2 = is_second_entry(bars, 'LONG', tf, min_first_grade=3)
        if not is2nd:
            return None
        entry = last.h + a14 * 0.05
        stop = min(last.l, htf_low) - a14 * 0.15
        risk = abs(entry - stop)
        htf_height = htf_high - htf_low
        t1 = htf_low + htf_height * 0.35
        t2 = htf_high - htf_height * 0.1
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.MTR_2ND,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=5,
            reason=f"[V9 HTF Final Rev Bot] At HTF {htf_state.get('htf_label','?')} low {htf_low:.0f}, HTF slope {htf_state['htf_slope']*100:.1f}%. {why2}",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9P4.HTF_FINAL_REV)

    return None


DETECTORS_V9_P4 = [
    detect_htf_final_rev_v9,    # 高优先级 (HTF 极值)
    detect_stairs_v9,
    detect_twenty_gap_v9,
    detect_tight_tr_fade_v9,
]

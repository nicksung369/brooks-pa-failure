"""
brooks_v9_setups_p3.py — P3 高价值 setup.

  - detect_spike_channel_v9     (Trends Ch21 §12, "最常见趋势类型", 顺势 + TCL fade)
  - detect_first_ma_gap_v9      (TR Ch14 §17vicenarius-sept, trend 中第一次脱 MA)
  - detect_climactic_rev_v9     (Trends Ch2 §8, 单根极端 spike + 2-bar reversal)
  - detect_trapped_traders_v9   (TR Ch32 §17oct-decim, 失败 setup → 反向高概率)
"""
from typing import List, Optional
from brooks_swing import (
    Bar, TradePlan, SetupType,
    ema, atr, find_swings,
)
from tf_profile import TfProfile
from signal_bar import grade_bull_signal, grade_bear_signal
from second_entry import find_first_attempt


class SetupV9P3:
    SC_PB_EMA = "Spike-Channel PB to EMA"
    SC_TCL_FADE = "Spike-Channel TCL Fade"
    FIRST_MA_GAP = "First MA Gap Bar"
    CLIMACTIC_REV = "Climactic Reversal"
    TRAPPED = "Trapped Traders → Reverse"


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
# Spike and Channel — PB to EMA (Brooks §12)
# ============================================================
def _detect_recent_spike(bars: List[Bar], lookback: int = 30) -> Optional[dict]:
    """
    Find a recent "spike": 3+ consecutive same-direction trend bars covering
    > 2 ATR in extent. Returns {direction, start_idx, end_idx, extent} or None.
    """
    if len(bars) < lookback:
        return None
    a14 = atr(bars, 14)[-1]
    seg = bars[-lookback:]
    base = len(bars) - lookback

    # Scan from latest end backward
    for end_local in range(len(seg) - 1, 4, -1):
        # Bull spike?
        run = 0
        for i in range(end_local, -1, -1):
            b = seg[i]
            if b.is_bull and b.body_pct > 0.5:
                run += 1
            else:
                break
        if run >= 3:
            spike_seg = seg[end_local - run + 1:end_local + 1]
            extent = max(b.h for b in spike_seg) - min(b.l for b in spike_seg)
            if extent > a14 * 2:
                return {
                    'direction': 'BULL',
                    'start_idx': base + end_local - run + 1,
                    'end_idx': base + end_local,
                    'extent': extent,
                    'high': max(b.h for b in spike_seg),
                    'low': min(b.l for b in spike_seg),
                }
        # Bear spike?
        run = 0
        for i in range(end_local, -1, -1):
            b = seg[i]
            if b.is_bear and b.body_pct > 0.5:
                run += 1
            else:
                break
        if run >= 3:
            spike_seg = seg[end_local - run + 1:end_local + 1]
            extent = max(b.h for b in spike_seg) - min(b.l for b in spike_seg)
            if extent > a14 * 2:
                return {
                    'direction': 'BEAR',
                    'start_idx': base + end_local - run + 1,
                    'end_idx': base + end_local,
                    'extent': extent,
                    'high': max(b.h for b in spike_seg),
                    'low': min(b.l for b in spike_seg),
                }
    return None


def detect_spike_channel_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Spike-Channel 顺势 PB to EMA:
      - Recent spike (3+ trend bars, extent > 2 ATR) in last 30 bars
      - After spike, 1-10 bar pullback toward EMA20
      - Current bar at/near EMA20 with reversal signal in spike direction
      - Setup: enter spike direction
    """
    if len(bars) < 35:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    closes = [b.c for b in bars]
    e20 = ema(closes, 20)
    ema_now = e20[-1]

    spike = _detect_recent_spike(bars[:-1], lookback=30)
    if not spike:
        return None
    # Spike must be reasonably recent (PB ≤ 10 bars after spike end)
    bars_since = len(bars) - 1 - spike['end_idx']
    if bars_since > 10 or bars_since < 1:
        return None

    if spike['direction'] == 'BULL':
        # Looking for LONG: PB to EMA, then resume
        if grade_bull_signal(last) < 3:
            return None
        # Last bar must be near EMA (within 1 ATR)
        if abs(last.l - ema_now) > a14:
            return None
        # PB low must have touched EMA approximately
        post_spike = bars[spike['end_idx'] + 1:]
        pb_low = min(b.l for b in post_spike) if post_spike else last.l
        if pb_low > ema_now + a14 * 0.5:
            return None  # PB didn't reach EMA
        if pb_low < spike['low'] - a14 * 0.3:
            return None  # PB went below spike start - too deep

        entry = last.h + a14 * 0.05
        stop = pb_low - a14 * 0.2
        risk = abs(entry - stop)
        # Targets: spike high + 1×spike extent (T1), + 2× (T2)
        t1 = spike['high'] + spike['extent'] * 0.5
        t2 = spike['high'] + spike['extent'] * 1.0
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 S+C Long] Bull spike {spike['low']:.0f}→{spike['high']:.0f} (extent {spike['extent']:.0f}), PB to EMA={ema_now:.0f}, low={pb_low:.0f}. Bull signal grade={grade_bull_signal(last)}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9P3.SC_PB_EMA)

    if spike['direction'] == 'BEAR':
        if grade_bear_signal(last) < 3:
            return None
        if abs(last.h - ema_now) > a14:
            return None
        post_spike = bars[spike['end_idx'] + 1:]
        pb_high = max(b.h for b in post_spike) if post_spike else last.h
        if pb_high < ema_now - a14 * 0.5:
            return None
        if pb_high > spike['high'] + a14 * 0.3:
            return None

        entry = last.l - a14 * 0.05
        stop = pb_high + a14 * 0.2
        risk = abs(entry - stop)
        t1 = spike['low'] - spike['extent'] * 0.5
        t2 = spike['low'] - spike['extent'] * 1.0
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 S+C Short] Bear spike {spike['high']:.0f}→{spike['low']:.0f} (extent {spike['extent']:.0f}), PB to EMA={ema_now:.0f}, high={pb_high:.0f}. Bear signal grade={grade_bear_signal(last)}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9P3.SC_PB_EMA)

    return None


# ============================================================
# First MA Gap Bar (Brooks TR Ch14)
# ============================================================
def detect_first_ma_gap_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    First MA Gap Bar: trend bars 长期 (20+ bars) 与 EMA20 紧密接触, 然后第一根
    bar gap 出 EMA. 这通常发生在 trend 加速时, 是顺势继续 setup.

    判据:
      - 最近 25 bar 中, ≥ 80% 触及 EMA20 (high>=ema>=low)
      - 倒数第 2 根 bar 还在 touching EMA
      - last bar = trend bar gap 出 EMA, body > 0.6
      - 入场 = 顺势 stop entry on last bar's high/low
    """
    if len(bars) < 30:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    prev = bars[-2]
    closes = [b.c for b in bars]
    e20 = ema(closes, 20)
    if len(e20) < 30:
        return None
    ema_now = e20[-1]

    # Window: last 25 bars excluding current
    pre_window = bars[-26:-1]
    pre_e = e20[-26:-1]
    touched = 0
    for b, e in zip(pre_window, pre_e):
        if b.l <= e <= b.h:
            touched += 1
    if touched < len(pre_window) * 0.8:
        return None

    # prev bar must touch EMA
    if not (prev.l <= e20[-2] <= prev.h):
        return None

    # last bar must gap (no EMA touch) and be strong trend bar
    if last.l <= ema_now <= last.h:
        return None  # still touching, not gapped
    if last.body_pct < 0.6:
        return None

    # LONG: gap above EMA, bull bar
    if last.l > ema_now and last.is_bull:
        gap = (last.l - ema_now) / ema_now
        if gap < 0.002:
            return None
        # Slope must be bullish (we're trending up)
        slope = _htf_slope(bars, tf)
        if slope < 0.002:
            return None
        entry = last.h + a14 * 0.05
        stop = last.l - a14 * 0.15
        risk = abs(entry - stop)
        t1 = entry + risk * 2.0
        t2 = entry + risk * 3.5
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 First MA Gap LONG] {touched}/{len(pre_window)} bars touched EMA, last gapped to {last.l:.0f} (EMA={ema_now:.0f}, gap {gap*100:.2f}%). Bull body={last.body_pct:.2f}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9P3.FIRST_MA_GAP)

    # SHORT: gap below EMA, bear bar
    if last.h < ema_now and last.is_bear:
        gap = (ema_now - last.h) / ema_now
        if gap < 0.002:
            return None
        slope = _htf_slope(bars, tf)
        if slope > -0.002:
            return None
        entry = last.l - a14 * 0.05
        stop = last.h + a14 * 0.15
        risk = abs(entry - stop)
        t1 = entry - risk * 2.0
        t2 = entry - risk * 3.5
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[V9 First MA Gap SHORT] {touched}/{len(pre_window)} bars touched EMA, last gapped to {last.h:.0f} (EMA={ema_now:.0f}, gap {gap*100:.2f}%). Bear body={last.body_pct:.2f}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf.name,
        )
        return _attach(plan, last, SetupV9P3.FIRST_MA_GAP)

    return None


# ============================================================
# Climactic Reversal (Brooks Trends Ch2 §8)
# ============================================================
def detect_climactic_rev_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Climactic Reversal:
      - 最近 1-3 bar 内有一根极端 spike (body > 1.5 ATR)
      - last bar = 强反转 bar (grade ≥ 4) 在反方向
      - 这是 reversal scalp setup, 通常 1×ATR target

    与 MTR 区别: 这里不要求前置 trend, 只看 spike + 2-bar reversal pattern.
    """
    if len(bars) < 20:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]

    # Look for extreme bar in last 1-3 bars (excluding current)
    for back in range(1, 4):
        if back >= len(bars):
            continue
        candidate = bars[-1 - back]
        if candidate.body < a14 * 1.5:
            continue
        # Bull climactic → SHORT setup
        if candidate.is_bull and grade_bear_signal(last) >= 4:
            # Last must be near or below candidate close
            if last.h > candidate.h:
                continue  # not yet reversed enough
            if last.c >= candidate.c - a14 * 0.3:
                continue
            entry = last.l - a14 * 0.05
            stop = max(candidate.h, last.h) + a14 * 0.15
            risk = abs(entry - stop)
            t1 = entry - risk * 1.5
            t2 = entry - risk * 2.5
            plan = TradePlan(
                setup=SetupType.MTR_2ND,
                side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=3,
                reason=f"[V9 Climactic Top] Extreme bull bar -{back} (body={candidate.body:.0f}, {candidate.body/a14:.1f}×ATR). Strong bear rev grade={grade_bear_signal(last)}.",
                timestamp=last.ts, symbol=symbol, timeframe=tf.name,
            )
            return _attach(plan, last, SetupV9P3.CLIMACTIC_REV)
        # Bear climactic → LONG setup
        if candidate.is_bear and grade_bull_signal(last) >= 4:
            if last.l < candidate.l:
                continue
            if last.c <= candidate.c + a14 * 0.3:
                continue
            entry = last.h + a14 * 0.05
            stop = min(candidate.l, last.l) - a14 * 0.15
            risk = abs(entry - stop)
            t1 = entry + risk * 1.5
            t2 = entry + risk * 2.5
            plan = TradePlan(
                setup=SetupType.MTR_2ND,
                side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=3,
                reason=f"[V9 Climactic Bot] Extreme bear bar -{back} (body={candidate.body:.0f}, {candidate.body/a14:.1f}×ATR). Strong bull rev grade={grade_bull_signal(last)}.",
                timestamp=last.ts, symbol=symbol, timeframe=tf.name,
            )
            return _attach(plan, last, SetupV9P3.CLIMACTIC_REV)
    return None


# ============================================================
# Trapped Traders → Reverse (Brooks TR Ch32)
# ============================================================
def detect_trapped_traders_v9(bars: List[Bar], symbol: str, tf: TfProfile) -> Optional[TradePlan]:
    """
    Trapped Traders: 最近有过 setup signal triggered 但走不动 (< 0.5R) 又反向, traders
    被困. 解套抛压/抢救买盘 → 反向 momentum.

    判据:
      - last 8-15 bars 内有 strong signal (grade ≥ 4)
      - signal 触发 (后续 bar high/low 越过 signal high/low)
      - 但走 < 0.5×ATR 后即反向 (next 4 bars within)
      - 当前 bar = 强反向 reversal grade ≥ 4
      - setup: enter opposite direction
    """
    lookback = 12
    if len(bars) < lookback + 5:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]
    n = len(bars)

    # Check if last bar's reversal direction has had a recent failed same-direction signal
    # Two cases:
    # A: failed bull signal → trapped longs → SHORT setup now (last is bear rev)
    # B: failed bear signal → trapped shorts → LONG setup now (last is bull rev)

    def find_trapped(side_failed: str) -> Optional[int]:
        """Find recent same-direction signal that triggered but failed quickly."""
        for back in range(3, lookback + 1):
            i = n - 1 - back
            if i < 0:
                continue
            b = bars[i]
            if side_failed == 'BULL':
                if grade_bull_signal(b) < 4:
                    continue
                trigger = b.h
                # Did price cross trigger in next 1-3 bars?
                end = min(n - 1, i + 4)
                crossed = any(bars[j].h > trigger for j in range(i + 1, end + 1))
                if not crossed:
                    continue
                # Did it advance < 0.5 ATR before reversing?
                max_after = max(bars[j].h for j in range(i + 1, end + 1))
                if max_after - trigger > a14 * 0.5:
                    continue
                # Did it then close back below b.l within max 4 bars?
                fail_end = min(n - 2, i + 5)
                failed = any(bars[j].c < b.l for j in range(i + 1, fail_end + 1))
                if failed:
                    return i
            else:  # BEAR
                if grade_bear_signal(b) < 4:
                    continue
                trigger = b.l
                end = min(n - 1, i + 4)
                crossed = any(bars[j].l < trigger for j in range(i + 1, end + 1))
                if not crossed:
                    continue
                min_after = min(bars[j].l for j in range(i + 1, end + 1))
                if trigger - min_after > a14 * 0.5:
                    continue
                fail_end = min(n - 2, i + 5)
                failed = any(bars[j].c > b.h for j in range(i + 1, fail_end + 1))
                if failed:
                    return i
        return None

    # Trapped longs → SHORT setup
    if grade_bear_signal(last) >= 4:
        trapped_idx = find_trapped('BULL')
        if trapped_idx is not None:
            trap_bar = bars[trapped_idx]
            entry = last.l - a14 * 0.05
            stop = max(last.h, trap_bar.h) + a14 * 0.15
            risk = abs(entry - stop)
            t1 = entry - risk * 1.8
            t2 = entry - risk * 3.0
            plan = TradePlan(
                setup=SetupType.MTR_2ND,
                side='SHORT', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
                reason=f"[V9 Trapped Longs] Failed bull signal at -{n-1-trapped_idx} ({trap_bar.h:.0f}). Strong bear rev grade={grade_bear_signal(last)}.",
                timestamp=last.ts, symbol=symbol, timeframe=tf.name,
            )
            return _attach(plan, last, SetupV9P3.TRAPPED)

    # Trapped shorts → LONG setup
    if grade_bull_signal(last) >= 4:
        trapped_idx = find_trapped('BEAR')
        if trapped_idx is not None:
            trap_bar = bars[trapped_idx]
            entry = last.h + a14 * 0.05
            stop = min(last.l, trap_bar.l) - a14 * 0.15
            risk = abs(entry - stop)
            t1 = entry + risk * 1.8
            t2 = entry + risk * 3.0
            plan = TradePlan(
                setup=SetupType.MTR_2ND,
                side='LONG', entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
                reason=f"[V9 Trapped Shorts] Failed bear signal at -{n-1-trapped_idx} ({trap_bar.l:.0f}). Strong bull rev grade={grade_bull_signal(last)}.",
                timestamp=last.ts, symbol=symbol, timeframe=tf.name,
            )
            return _attach(plan, last, SetupV9P3.TRAPPED)

    return None


DETECTORS_V9_P3 = [
    detect_spike_channel_v9,
    detect_first_ma_gap_v9,
    detect_climactic_rev_v9,
    detect_trapped_traders_v9,
]

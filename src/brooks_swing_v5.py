"""
brooks_swing_v5.py — 扩展 3 类新 setup

v1 (4 setup) + 3 新 setup = 7 setup:
  ✅ HL DB / LH DT in Trend   (v1)
  ✅ 2nd Entry MTR at Climax  (v1)
  ✅ Wedge Reversal           (v1)
  ✅ Failed BO + Reversal     (v1)
  🆕 H2 / L2 (Pullback Count) — Brooks 最核心 pullback 计数
  🆕 Breakout Pullback        — BO + 回测 BO 点 + 顺势
  🆕 LL DB / HH DT            — 失败 leg extension 反转

用法与 v1/v3 相同, 在 brooks_backtest.py 里 --version v5
"""

from typing import List, Optional
from dataclasses import dataclass

from brooks_swing import (
    Bar, TradePlan, SetupType, TrendState,
    ema, atr, find_swings, detect_trend,
    detect_failed_bo_reversal,
    detect_mtr_2nd_entry,
    detect_wedge_reversal,
    detect_hldb_lhdt,
    RISK_PER_TRADE_USDT, TOTAL_CAPITAL_USDT,
)


# ============================================================
# 扩展 SetupType
# ============================================================

class SetupTypeV5:
    """str label (避免和 v1 的 Enum 冲突)"""
    H2_L2 = "H2 / L2 (PB count)"
    BO_PULLBACK = "Breakout Pullback"
    LL_DB_HH_DT = "LL DB / HH DT"


# ============================================================
# Setup 5: H2 / L2 Pullback Counting
# ============================================================

def detect_h2_l2(bars: List[Bar], symbol: str, tf: str) -> Optional[TradePlan]:
    """
    H2: bull trend 中, 经过 2 次 PB 后 2nd PB 结束 + bull signal bar
    L2: bear trend 中, 经过 2 次 rally 后 2nd rally 结束 + bear signal bar

    结构要求:
      bull: l1 (first PB low) → h1 (H1 new high) → l2 (second PB low, l2 >= l1) → signal bar
      bear: h1 (first rally high) → l1 (L1 new low) → h2 (second rally high, h2 <= h1) → signal bar
    """
    if len(bars) < 30:
        return None
    closes = [b.c for b in bars]
    e20 = ema(closes, 20)
    trend = detect_trend(bars, e20, lookback=30)
    if trend == TrendState.UNKNOWN or trend == TrendState.TR:
        return None
    highs, lows = find_swings(bars, strength=3)
    a14 = atr(bars, 14)[-1]
    last = bars[-1]

    # H2 (bull trend)
    if trend == TrendState.BULL and len(lows) >= 2 and len(highs) >= 1:
        l1_idx, l2_idx = lows[-2], lows[-1]
        # l2 必须在最近 8 bar 内 (PB 刚完成)
        if l2_idx < len(bars) - 8:
            return None
        # 中间必须有 swing high h1 (l1 < h1 < l2)
        h_between = [h for h in highs if l1_idx < h < l2_idx]
        if not h_between:
            return None
        h1_idx = h_between[-1]
        # l2.l >= l1.l (HL 或等高)
        if bars[l2_idx].l < bars[l1_idx].l:
            return None
        # H1 必须高于 l1 附近的 bar (确实有 bull leg)
        if bars[h1_idx].h <= bars[l1_idx].h:
            return None
        # signal bar: bull body ≥ 0.4, close 在上半
        if not (last.is_bull and last.body_pct > 0.4 and last.c > (last.h + last.l) / 2):
            return None
        # 且 last 的 low 应接近 l2 (不远离 PB 区)
        if last.l > bars[l2_idx].l + a14 * 1.5:
            return None
        entry = last.h + a14 * 0.05
        stop = bars[l2_idx].l - a14 * 0.2
        risk = abs(entry - stop)
        # T1 = H1, T2 = H1 + (H1 - L2) (measured move)
        t1 = bars[h1_idx].h
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        t2 = bars[h1_idx].h + (bars[h1_idx].h - bars[l2_idx].l)
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry + risk * 3.0
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,  # 借用 enum (在回测里 setup 字符串会 override)
            side='LONG',
            entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[v5 H2] Bull trend H2: L1 {bars[l1_idx].l:.0f} → H1 {bars[h1_idx].h:.0f} → L2 {bars[l2_idx].l:.0f} (HL). Signal bar bull body={last.body_pct:.2f}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf,
        )
        plan.setup_label = SetupTypeV5.H2_L2  # 自定义属性
        return plan

    # L2 (bear trend)
    if trend == TrendState.BEAR and len(highs) >= 2 and len(lows) >= 1:
        h1_idx, h2_idx = highs[-2], highs[-1]
        if h2_idx < len(bars) - 8:
            return None
        l_between = [l for l in lows if h1_idx < l < h2_idx]
        if not l_between:
            return None
        l1_idx = l_between[-1]
        if bars[h2_idx].h > bars[h1_idx].h:
            return None  # 必须 LH 或等高
        if bars[l1_idx].l >= bars[h1_idx].l:
            return None
        if not (last.is_bear and last.body_pct > 0.4 and last.c < (last.h + last.l) / 2):
            return None
        if last.h < bars[h2_idx].h - a14 * 1.5:
            return None
        entry = last.l - a14 * 0.05
        stop = bars[h2_idx].h + a14 * 0.2
        risk = abs(entry - stop)
        t1 = bars[l1_idx].l
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        t2 = bars[l1_idx].l - (bars[h2_idx].h - bars[l1_idx].l)
        if abs(t2 - entry) / risk < 2.5:
            t2 = entry - risk * 3.0
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='SHORT',
            entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[v5 L2] Bear trend L2: H1 {bars[h1_idx].h:.0f} → L1 {bars[l1_idx].l:.0f} → H2 {bars[h2_idx].h:.0f} (LH). Signal bar bear body={last.body_pct:.2f}.",
            timestamp=last.ts, symbol=symbol, timeframe=tf,
        )
        plan.setup_label = SetupTypeV5.H2_L2
        return plan
    return None


# ============================================================
# Setup 6: Breakout Pullback
# ============================================================

def detect_bo_pullback(bars: List[Bar], symbol: str, tf: str) -> Optional[TradePlan]:
    """
    Bullish BO PB: 最近 5-20 bar 内有强势 bullish BO bar → PB 回测 BO 点 → bull signal bar
    Bearish BO PB: 镜像
    """
    if len(bars) < 25:
        return None
    a14 = atr(bars, 14)[-1]
    last = bars[-1]

    # 搜索最近 5-15 bar 内的 BO candidate
    for look_back in range(5, 16):
        if len(bars) - look_back - 10 < 0:
            continue
        bo_idx = len(bars) - look_back
        bo_bar = bars[bo_idx]
        # --- Bullish BO PB ---
        if bo_bar.is_bull and bo_bar.body_pct > 0.6 and bo_bar.close_in_top_quarter:
            prior_high = max(b.h for b in bars[max(0, bo_idx - 10):bo_idx])
            # 必须明显突破 prior high (body 大, close > prior_high + 0.2 ATR)
            if bo_bar.c <= prior_high + a14 * 0.2:
                continue
            bo_level = (bo_bar.o + bo_bar.l) / 2  # BO 点 (bar 的下半区)
            post = bars[bo_idx + 1:]
            # PB 必须回到 bo_level 附近但不破 bo_bar.l
            if not post:
                continue
            pb_low = min(b.l for b in post[:-1]) if len(post) > 1 else post[0].l
            if pb_low > bo_bar.h - a14 * 0.3:
                continue  # PB 太浅 (未回到 BO 点)
            if pb_low < bo_bar.l - a14 * 0.3:
                continue  # PB 太深 (BO 失败)
            # signal bar 必须是 bull
            if not (last.is_bull and last.body_pct > 0.4 and last.c > (last.h + last.l) / 2):
                continue
            # 且 last.l 接近 pb_low (在 PB 区底部)
            if last.l > pb_low + a14 * 0.5:
                continue
            entry = last.h + a14 * 0.05
            stop = min(last.l, pb_low) - a14 * 0.2
            risk = abs(entry - stop)
            t1 = bo_bar.h + a14 * 1.0
            if abs(t1 - entry) / risk < 1.5:
                t1 = entry + risk * 1.8
            t2 = entry + risk * 3.0
            plan = TradePlan(
                setup=SetupType.FAILED_BO,  # 借用 enum
                side='LONG',
                entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
                reason=f"[v5 BO-PB-Long] Strong bull BO bar at {bo_idx-len(bars)} (body {bo_bar.body_pct:.2f}, broke {prior_high:.0f}). PB low {pb_low:.0f} held BO zone {bo_bar.l:.0f}-{bo_bar.h:.0f}. Signal bull bar.",
                timestamp=last.ts, symbol=symbol, timeframe=tf,
            )
            plan.setup_label = SetupTypeV5.BO_PULLBACK
            return plan
        # --- Bearish BO PB ---
        if bo_bar.is_bear and bo_bar.body_pct > 0.6 and bo_bar.close_in_bottom_quarter:
            prior_low = min(b.l for b in bars[max(0, bo_idx - 10):bo_idx])
            if bo_bar.c >= prior_low - a14 * 0.2:
                continue
            bo_level = (bo_bar.o + bo_bar.h) / 2
            post = bars[bo_idx + 1:]
            if not post:
                continue
            pb_high = max(b.h for b in post[:-1]) if len(post) > 1 else post[0].h
            if pb_high < bo_bar.l + a14 * 0.3:
                continue
            if pb_high > bo_bar.h + a14 * 0.3:
                continue
            if not (last.is_bear and last.body_pct > 0.4 and last.c < (last.h + last.l) / 2):
                continue
            if last.h < pb_high - a14 * 0.5:
                continue
            entry = last.l - a14 * 0.05
            stop = max(last.h, pb_high) + a14 * 0.2
            risk = abs(entry - stop)
            t1 = bo_bar.l - a14 * 1.0
            if abs(t1 - entry) / risk < 1.5:
                t1 = entry - risk * 1.8
            t2 = entry - risk * 3.0
            plan = TradePlan(
                setup=SetupType.FAILED_BO,
                side='SHORT',
                entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
                reason=f"[v5 BO-PB-Short] Strong bear BO bar (body {bo_bar.body_pct:.2f}, broke {prior_low:.0f}). PB high {pb_high:.0f} held. Signal bear bar.",
                timestamp=last.ts, symbol=symbol, timeframe=tf,
            )
            plan.setup_label = SetupTypeV5.BO_PULLBACK
            return plan
    return None


# ============================================================
# Setup 7: LL DB / HH DT (失败 leg extension)
# ============================================================

def detect_lldb_hhdt(bars: List[Bar], symbol: str, tf: str) -> Optional[TradePlan]:
    """
    LL DB: bear trend 中, L2 略低于 L1 但反转 (bear 力竭)
    HH DT: bull trend 中, H2 略高于 H1 但反转 (bull 力竭)

    核心区别 vs HL DB / LH DT:
      HL DB: l2 >= l1 (PB 越来越高, 顺势)
      LL DB: l2 < l1 但幅度小 (bear 失败, 反转)
    """
    if len(bars) < 30:
        return None
    closes = [b.c for b in bars]
    e20 = ema(closes, 20)
    trend = detect_trend(bars, e20)
    highs, lows = find_swings(bars, strength=3)
    a14 = atr(bars, 14)[-1]
    last = bars[-1]

    # LL DB (bear trend failed → long)
    if trend == TrendState.BEAR and len(lows) >= 2:
        l1_idx, l2_idx = lows[-2], lows[-1]
        if l2_idx < len(bars) - 6:
            return None
        if bars[l2_idx].l >= bars[l1_idx].l:
            return None  # 不是 LL
        # 幅度要小 (l2 只比 l1 低 0.3 ATR 以内)
        delta = bars[l1_idx].l - bars[l2_idx].l
        if delta > a14 * 0.8:
            return None  # leg 太强, 还是趋势延续, 不是 DB
        # signal bar bull
        if not (last.is_bull and last.body_pct > 0.4 and last.c > (last.h + last.l) / 2):
            return None
        if last.l > bars[l2_idx].l + a14 * 1.5:
            return None
        entry = last.h + a14 * 0.05
        stop = bars[l2_idx].l - a14 * 0.2
        risk = abs(entry - stop)
        # T1 = 中间 pivot high 或 2×risk
        mid_highs = [h for h in highs if l1_idx < h < l2_idx]
        if mid_highs:
            t1 = bars[mid_highs[-1]].h
        else:
            t1 = entry + risk * 2.0
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry + risk * 1.8
        t2 = entry + risk * 3.5  # 反转通常走更远
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='LONG',
            entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[v5 LL DB] Bear trend exhaust: L1 {bars[l1_idx].l:.0f} → L2 {bars[l2_idx].l:.0f} (delta {delta:.0f} < {a14*0.8:.0f}). Bull reversal signal.",
            timestamp=last.ts, symbol=symbol, timeframe=tf,
        )
        plan.setup_label = SetupTypeV5.LL_DB_HH_DT
        return plan

    # HH DT (bull trend failed → short)
    if trend == TrendState.BULL and len(highs) >= 2:
        h1_idx, h2_idx = highs[-2], highs[-1]
        if h2_idx < len(bars) - 6:
            return None
        if bars[h2_idx].h <= bars[h1_idx].h:
            return None
        delta = bars[h2_idx].h - bars[h1_idx].h
        if delta > a14 * 0.8:
            return None
        if not (last.is_bear and last.body_pct > 0.4 and last.c < (last.h + last.l) / 2):
            return None
        if last.h < bars[h2_idx].h - a14 * 1.5:
            return None
        entry = last.l - a14 * 0.05
        stop = bars[h2_idx].h + a14 * 0.2
        risk = abs(entry - stop)
        mid_lows = [l for l in lows if h1_idx < l < h2_idx]
        if mid_lows:
            t1 = bars[mid_lows[-1]].l
        else:
            t1 = entry - risk * 2.0
        if abs(t1 - entry) / risk < 1.5:
            t1 = entry - risk * 1.8
        t2 = entry - risk * 3.5
        plan = TradePlan(
            setup=SetupType.HL_DB_LH_DT,
            side='SHORT',
            entry=entry, stop=stop, target1=t1, target2=t2, confidence=4,
            reason=f"[v5 HH DT] Bull trend exhaust: H1 {bars[h1_idx].h:.0f} → H2 {bars[h2_idx].h:.0f} (delta {delta:.0f} < {a14*0.8:.0f}). Bear reversal signal.",
            timestamp=last.ts, symbol=symbol, timeframe=tf,
        )
        plan.setup_label = SetupTypeV5.HH_DT if hasattr(SetupTypeV5, 'HH_DT') else SetupTypeV5.LL_DB_HH_DT
        return plan
    return None


# ============================================================
# v5 Evaluate: v1 的 4 个 + 新 3 个
# ============================================================

DETECTORS_V5 = [
    detect_mtr_2nd_entry,         # v1 5★
    detect_failed_bo_reversal,    # v1 4★
    detect_wedge_reversal,        # v1 4★
    detect_h2_l2,                 # v5 🆕 4★
    detect_bo_pullback,           # v5 🆕 4★
    detect_lldb_hhdt,             # v5 🆕 4★
    detect_hldb_lhdt,             # v1 3★ (顺势兜底)
]


def evaluate_v5(bars: List[Bar], symbol: str, tf: str) -> List[TradePlan]:
    if not bars:
        return []
    plans = []
    for fn in DETECTORS_V5:
        try:
            p = fn(bars, symbol, tf)
            if p:
                plans.append(p)
        except Exception as e:
            import sys
            print(f"[v5 detector {fn.__name__} error] {e}", file=sys.stderr)
    return plans

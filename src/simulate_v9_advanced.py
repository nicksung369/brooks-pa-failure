"""
simulate_v9_advanced.py — V9.5 advanced trade simulation.

加 V9.4 (simulate_v9.py) 没有的:
  1. **Scale-in**: 入场后若价朝反方向走 0.3-0.5R 但未触 stop, 在新 signal bar 加仓
     (Brooks #60: experienced trader scales in)
  2. **Dynamic exit ("现在不入就出", Brooks #70)**: 持仓中每 K bar 重新评估 EQ.
     如 EQ < 0 (例如 AlwaysIn 翻向反方向) → 当前 bar close 平仓.

保持向后兼容:  simulate_trade_v9 仍可用. simulate_trade_v9_adv 新加 features.
"""
from typing import List, Optional
from brooks_swing import Bar, TradePlan
from brooks_backtest import Trade
from signal_bar import grade_bull_signal, grade_bear_signal
from alwaysin import compute_always_in
from tf_profile import TfProfile


def simulate_trade_v9_adv(plan: TradePlan, bars: List[Bar], entry_idx: int,
                           tf: TfProfile,
                           max_hold: int = 96,
                           t1_partial_pct: float = 50.0,
                           trail_lookback: int = 3,
                           risk_usdt: float = 40.0,
                           # Scale-in params
                           scale_in_enabled: bool = True,
                           scale_in_distance_R: float = 0.4,
                           scale_in_window: int = 6,
                           scale_in_extra_size_pct: float = 50.0,
                           # Dynamic exit params
                           dynamic_exit_enabled: bool = True,
                           dynamic_exit_check_every: int = 8,
                           ) -> Trade:
    """
    Returns Trade with possibly updated entry_price (avg if scale-in fired) and
    additional flags:
      - trade.scaled_in: bool
      - trade.scale_in_idx: int or None
      - trade.dynamic_exit: bool
    """
    trade = Trade(plan=plan, entry_idx=entry_idx, entry_price=bars[entry_idx].o)
    trade.scaled_in = False
    trade.scale_in_idx = None
    trade.dynamic_exit = False
    side = plan.side
    entry = trade.entry_price
    stop = plan.stop
    t1 = plan.target1
    t2 = plan.target2
    if entry == stop:
        trade.exit_idx = entry_idx
        trade.exit_price = entry
        trade.pnl_usdt = 0.0
        trade.exit_reason = 'NO_FILL'
        return trade

    risk_dist = abs(entry - stop)
    base_size = risk_usdt / risk_dist
    cur_size = base_size
    cur_avg_entry = entry
    half = base_size * t1_partial_pct / 100.0
    rest = base_size - half  # will recalc if scale-in fires
    pnl_realized = 0.0
    cur_stop = stop
    in_trail_mode = False

    end = min(entry_idx + max_hold + 1, len(bars))
    for j in range(entry_idx + 1, end):
        bar = bars[j]
        # Bars-since-entry (1-indexed)
        bars_since = j - entry_idx

        # -----------------------------------------------------------------
        # 1. Scale-in check (only before T1)
        # -----------------------------------------------------------------
        if (scale_in_enabled and not trade.hit_t1
                and not trade.scaled_in
                and bars_since <= scale_in_window
                and bars_since >= 2):
            # Has price moved against entry by >= scale_in_distance_R but not stopped?
            if side == 'LONG':
                drawdown = (entry - bar.l) / risk_dist if risk_dist > 0 else 0
                if drawdown >= scale_in_distance_R and bar.l > stop:
                    # Look for same-direction strong signal in last 2 bars
                    if grade_bull_signal(bar) >= 4 or (j > entry_idx + 1 and grade_bull_signal(bars[j-1]) >= 4):
                        # Scale in at this bar's close
                        add_size = base_size * scale_in_extra_size_pct / 100.0
                        new_total = cur_size + add_size
                        cur_avg_entry = (cur_size * cur_avg_entry + add_size * bar.c) / new_total
                        cur_size = new_total
                        # Recompute partials
                        half = cur_size * t1_partial_pct / 100.0
                        rest = cur_size - half
                        trade.scaled_in = True
                        trade.scale_in_idx = j
                        trade.scale_in_price = bar.c
            else:
                rally = (bar.h - entry) / risk_dist if risk_dist > 0 else 0
                if rally >= scale_in_distance_R and bar.h < stop:
                    if grade_bear_signal(bar) >= 4 or (j > entry_idx + 1 and grade_bear_signal(bars[j-1]) >= 4):
                        add_size = base_size * scale_in_extra_size_pct / 100.0
                        new_total = cur_size + add_size
                        cur_avg_entry = (cur_size * cur_avg_entry + add_size * bar.c) / new_total
                        cur_size = new_total
                        half = cur_size * t1_partial_pct / 100.0
                        rest = cur_size - half
                        trade.scaled_in = True
                        trade.scale_in_idx = j
                        trade.scale_in_price = bar.c

        # -----------------------------------------------------------------
        # 2. Stop / T1 / T2 logic (use cur_avg_entry)
        # -----------------------------------------------------------------
        if side == 'LONG':
            if bar.l <= cur_stop:
                if not trade.hit_t1:
                    trade.exit_idx = j
                    trade.exit_price = cur_stop
                    trade.pnl_usdt = (cur_stop - cur_avg_entry) * cur_size
                    trade.exit_reason = 'STOP'
                    trade.bars_held = j - entry_idx
                    return trade
                else:
                    pnl_realized += (cur_stop - cur_avg_entry) * rest
                    trade.exit_idx = j
                    trade.exit_price = cur_stop
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1+TRAIL' if in_trail_mode else 'T1+BE'
                    trade.bars_held = j - entry_idx
                    return trade
            if not trade.hit_t1 and bar.h >= t1:
                trade.hit_t1 = True
                pnl_realized += (t1 - cur_avg_entry) * half
                if t1_partial_pct >= 99.99:
                    trade.exit_idx = j
                    trade.exit_price = t1
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1'
                    trade.bars_held = j - entry_idx
                    return trade
                cur_stop = cur_avg_entry  # BE on avg entry (not original)
                in_trail_mode = False
                if bar.h >= t2:
                    pnl_realized += (t2 - cur_avg_entry) * rest
                    trade.exit_idx = j
                    trade.exit_price = t2
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1+T2'
                    trade.bars_held = j - entry_idx
                    return trade
            if trade.hit_t1 and bar.h >= t2:
                pnl_realized += (t2 - cur_avg_entry) * rest
                trade.exit_idx = j
                trade.exit_price = t2
                trade.pnl_usdt = pnl_realized
                trade.exit_reason = 'T1+T2'
                trade.bars_held = j - entry_idx
                return trade
            if trade.hit_t1 and j >= entry_idx + trail_lookback + 1:
                window_low = min(b.l for b in bars[j - trail_lookback:j])
                if window_low > cur_stop:
                    cur_stop = window_low
                    in_trail_mode = True
        else:  # SHORT
            if bar.h >= cur_stop:
                if not trade.hit_t1:
                    trade.exit_idx = j
                    trade.exit_price = cur_stop
                    trade.pnl_usdt = (cur_avg_entry - cur_stop) * cur_size
                    trade.exit_reason = 'STOP'
                    trade.bars_held = j - entry_idx
                    return trade
                else:
                    pnl_realized += (cur_avg_entry - cur_stop) * rest
                    trade.exit_idx = j
                    trade.exit_price = cur_stop
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1+TRAIL' if in_trail_mode else 'T1+BE'
                    trade.bars_held = j - entry_idx
                    return trade
            if not trade.hit_t1 and bar.l <= t1:
                trade.hit_t1 = True
                pnl_realized += (cur_avg_entry - t1) * half
                if t1_partial_pct >= 99.99:
                    trade.exit_idx = j
                    trade.exit_price = t1
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1'
                    trade.bars_held = j - entry_idx
                    return trade
                cur_stop = cur_avg_entry
                in_trail_mode = False
                if bar.l <= t2:
                    pnl_realized += (cur_avg_entry - t2) * rest
                    trade.exit_idx = j
                    trade.exit_price = t2
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1+T2'
                    trade.bars_held = j - entry_idx
                    return trade
            if trade.hit_t1 and bar.l <= t2:
                pnl_realized += (cur_avg_entry - t2) * rest
                trade.exit_idx = j
                trade.exit_price = t2
                trade.pnl_usdt = pnl_realized
                trade.exit_reason = 'T1+T2'
                trade.bars_held = j - entry_idx
                return trade
            if trade.hit_t1 and j >= entry_idx + trail_lookback + 1:
                window_high = max(b.h for b in bars[j - trail_lookback:j])
                if window_high < cur_stop:
                    cur_stop = window_high
                    in_trail_mode = True

        # -----------------------------------------------------------------
        # 3. Dynamic exit ("现在不入就出"): every check_every bars, recompute AlwaysIn
        # -----------------------------------------------------------------
        if (dynamic_exit_enabled and bars_since > 0
                and bars_since % dynamic_exit_check_every == 0):
            try:
                ai = compute_always_in(bars[:j + 1], tf)
                if ai.is_strong:
                    flipped = (
                        (side == 'LONG' and ai.direction == 'SHORT') or
                        (side == 'SHORT' and ai.direction == 'LONG')
                    )
                    if flipped:
                        # Exit at this bar's close
                        if side == 'LONG':
                            if trade.hit_t1:
                                pnl_realized += (bar.c - cur_avg_entry) * rest
                                trade.pnl_usdt = pnl_realized
                            else:
                                trade.pnl_usdt = (bar.c - cur_avg_entry) * cur_size
                        else:
                            if trade.hit_t1:
                                pnl_realized += (cur_avg_entry - bar.c) * rest
                                trade.pnl_usdt = pnl_realized
                            else:
                                trade.pnl_usdt = (cur_avg_entry - bar.c) * cur_size
                        trade.exit_idx = j
                        trade.exit_price = bar.c
                        trade.exit_reason = 'AI_FLIP' if not trade.hit_t1 else 'T1+AI_FLIP'
                        trade.bars_held = bars_since
                        trade.dynamic_exit = True
                        return trade
            except Exception:
                pass  # don't fail the trade due to AI calc error

    # Timeout
    last = bars[end - 1]
    last_price = last.c
    if side == 'LONG':
        if trade.hit_t1:
            pnl_realized += (last_price - cur_avg_entry) * rest
            trade.pnl_usdt = pnl_realized
        else:
            trade.pnl_usdt = (last_price - cur_avg_entry) * cur_size
    else:
        if trade.hit_t1:
            pnl_realized += (cur_avg_entry - last_price) * rest
            trade.pnl_usdt = pnl_realized
        else:
            trade.pnl_usdt = (cur_avg_entry - last_price) * cur_size
    trade.exit_idx = end - 1
    trade.exit_price = last_price
    trade.exit_reason = 'T1+TIMEOUT' if trade.hit_t1 else 'TIMEOUT'
    trade.bars_held = end - 1 - entry_idx
    return trade

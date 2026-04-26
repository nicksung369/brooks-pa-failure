"""
simulate_v9.py — Trade simulation with true trail stop + scale-out at MM.

vs simulate_trade in brooks_backtest.py:
  - After T1 hit, instead of static BE, trail stop by N-bar swing low/high
  - Optional T1 partial close (default 50%)
  - Time-stop unchanged (max_hold)
  - Scale-out at T1 / T2 by MM (preserved from plan.target1/2)

This new sim is opt-in via brooks_backtest_v9.py --use-trail-stop flag.
"""
from typing import List
from brooks_swing import Bar, TradePlan
from brooks_backtest import Trade


def simulate_trade_v9(plan: TradePlan, bars: List[Bar], entry_idx: int,
                      max_hold: int, t1_partial_pct: float = 50.0,
                      trail_lookback: int = 3,
                      risk_usdt: float = 40.0) -> Trade:
    """
    V9 simulator with trail stop:
      - T1 partial close (t1_partial_pct of size)
      - After T1: stop trails by lowest low / highest high of last `trail_lookback` bars
      - T2 closes remainder
      - max_hold timeout

    Compatible Trade output structure with simulate_trade.
    """
    trade = Trade(plan=plan, entry_idx=entry_idx, entry_price=bars[entry_idx].o)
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

    size = risk_usdt / abs(entry - stop)
    half = size * t1_partial_pct / 100.0
    rest = size - half
    pnl_realized = 0.0
    cur_stop = stop
    in_trail_mode = False

    end = min(entry_idx + max_hold + 1, len(bars))
    for j in range(entry_idx + 1, end):
        bar = bars[j]
        if side == 'LONG':
            # Stop hit
            if bar.l <= cur_stop:
                if not trade.hit_t1:
                    trade.exit_idx = j
                    trade.exit_price = cur_stop
                    trade.pnl_usdt = (cur_stop - entry) * size
                    trade.exit_reason = 'STOP'
                    trade.bars_held = j - entry_idx
                    return trade
                else:
                    pnl_realized += (cur_stop - entry) * rest
                    trade.exit_idx = j
                    trade.exit_price = cur_stop
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1+TRAIL' if in_trail_mode else 'T1+BE'
                    trade.bars_held = j - entry_idx
                    return trade
            # T1 hit
            if not trade.hit_t1 and bar.h >= t1:
                trade.hit_t1 = True
                pnl_realized += (t1 - entry) * half
                if t1_partial_pct >= 99.99:
                    # Full close at T1
                    trade.exit_idx = j
                    trade.exit_price = t1
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1'
                    trade.bars_held = j - entry_idx
                    return trade
                cur_stop = entry  # BE first
                in_trail_mode = False
                # Same-bar T2?
                if bar.h >= t2:
                    pnl_realized += (t2 - entry) * rest
                    trade.exit_idx = j
                    trade.exit_price = t2
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1+T2'
                    trade.bars_held = j - entry_idx
                    return trade
            # T2 hit (after T1 already)
            if trade.hit_t1 and bar.h >= t2:
                pnl_realized += (t2 - entry) * rest
                trade.exit_idx = j
                trade.exit_price = t2
                trade.pnl_usdt = pnl_realized
                trade.exit_reason = 'T1+T2'
                trade.bars_held = j - entry_idx
                return trade
            # Trail stop after T1
            if trade.hit_t1 and j >= entry_idx + trail_lookback + 1:
                window_low = min(b.l for b in bars[j - trail_lookback:j])
                # Only trail UP (never down for LONG)
                if window_low > cur_stop:
                    cur_stop = window_low
                    in_trail_mode = True
        else:  # SHORT
            if bar.h >= cur_stop:
                if not trade.hit_t1:
                    trade.exit_idx = j
                    trade.exit_price = cur_stop
                    trade.pnl_usdt = (entry - cur_stop) * size
                    trade.exit_reason = 'STOP'
                    trade.bars_held = j - entry_idx
                    return trade
                else:
                    pnl_realized += (entry - cur_stop) * rest
                    trade.exit_idx = j
                    trade.exit_price = cur_stop
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1+TRAIL' if in_trail_mode else 'T1+BE'
                    trade.bars_held = j - entry_idx
                    return trade
            if not trade.hit_t1 and bar.l <= t1:
                trade.hit_t1 = True
                pnl_realized += (entry - t1) * half
                if t1_partial_pct >= 99.99:
                    trade.exit_idx = j
                    trade.exit_price = t1
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1'
                    trade.bars_held = j - entry_idx
                    return trade
                cur_stop = entry
                in_trail_mode = False
                if bar.l <= t2:
                    pnl_realized += (entry - t2) * rest
                    trade.exit_idx = j
                    trade.exit_price = t2
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1+T2'
                    trade.bars_held = j - entry_idx
                    return trade
            if trade.hit_t1 and bar.l <= t2:
                pnl_realized += (entry - t2) * rest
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

    # Timeout
    last = bars[end - 1]
    last_price = last.c
    if side == 'LONG':
        if trade.hit_t1:
            pnl_realized += (last_price - entry) * rest
            trade.pnl_usdt = pnl_realized
        else:
            trade.pnl_usdt = (last_price - entry) * size
    else:
        if trade.hit_t1:
            pnl_realized += (entry - last_price) * rest
            trade.pnl_usdt = pnl_realized
        else:
            trade.pnl_usdt = (entry - last_price) * size
    trade.exit_idx = end - 1
    trade.exit_price = last_price
    trade.exit_reason = 'T1+TIMEOUT' if trade.hit_t1 else 'TIMEOUT'
    trade.bars_held = end - 1 - entry_idx
    return trade

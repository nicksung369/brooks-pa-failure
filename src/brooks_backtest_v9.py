"""
brooks_backtest_v9.py — V9 backtest with Always-In + Trader's Equation gate.

Pipeline per bar:
  1. Detect plans via DETECTORS_V9
  2. Quality check (rr_t1, stop_pct)
  3. Compute AlwaysIn signal
  4. Pass plan through Trader's Equation gate (P × R)
  5. If gate passes, simulate trade with fees + true trail stop

Compared to V8:
  - + AlwaysIn-based probability assessment per plan
  - + Trader's Equation gate (drop trades with EV < 0.10R)
  - + Setup priority (MTR > 2-Failed > Wedge > FailedBO > H2/L2 > BPB)
  - + Signal-bar-grade-aware risk sizing (grade 5 = full risk, grade 3 = 0.5×)
  - All bar-count thresholds via TfProfile

Usage:
  python3 brooks_backtest_v9.py --csv btc_15m_360d.csv --symbol BTC/USDT:USDT --tf 15m
"""
import argparse
import csv
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from typing import List

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brooks_swing import Bar
from brooks_backtest import Trade, load_bars, simulate_trade
from tf_profile import from_label, TfProfile
from alwaysin import compute_always_in
from traders_equation import evaluate_traders_equation
from signal_bar import signal_bar_grade
from tight_tr_filter import is_tight_tr
from two_legged_filter import has_two_leg_pullback
from simulate_v9 import simulate_trade_v9
from simulate_v9_advanced import simulate_trade_v9_adv
from setup_priority import is_setup_allowed_on_day
from brooks_v9_setups import DETECTORS_V9, SetupV9
from brooks_v9_setups_extra import DETECTORS_V9_EXTRA, SetupV9Extra
from brooks_v9_setups_v5_reconnect import DETECTORS_V9_RECONNECT, SetupV9Reconnect
from brooks_v9_setups_p3 import DETECTORS_V9_P3, SetupV9P3
from brooks_v9_setups_more import DETECTORS_V9_MORE, SetupV9More
from brooks_v9_setups_p4 import DETECTORS_V9_P4, SetupV9P4
from brooks_v9_setups_oib import DETECTORS_V9_OIB, SetupV9OIB
from trend_strength import score_trend_strength
from trend_day import classify_trend_day
from time_window import is_low_quality_time, session_label
from htf_loader import get_htf_state_at, load_native_htf, native_htf_loaded
from llm_judge import judge as llm_judge, JudgeCache


# Combined detector list (priority preserved)
# Order: Best Trades top priority first, with-trend backbone, P3 setups
DETECTORS_ALL_V9 = (
    DETECTORS_V9_P4[0:1]          # HTF Final Reversal (highest quality)
    + DETECTORS_V9[:2]            # MTR, Two-Failed
    + DETECTORS_V9_EXTRA[:4]      # Final Flag, DT bear, DB pullback, MA gap
    + DETECTORS_V9_MORE[1:2]      # Expanding Triangle (Best Trades #7)
    + DETECTORS_V9_P3[2:4]        # Climactic, Trapped (reversal P3)
    + DETECTORS_V9_P3[0:1]        # Spike-Channel (顺势 P3 #1)
    + DETECTORS_V9_P3[1:2]        # First MA Gap (顺势)
    + DETECTORS_V9_MORE[0:1]      # Three Pushes Pullback (顺势 wedge flag)
    + DETECTORS_V9_P4[1:2]        # Stairs / Broad Channel
    + DETECTORS_V9[2:5]           # Wedge, Failed BO, H2/L2
    + DETECTORS_V9_RECONNECT      # HL DB / LH DT, LL DB / HH DT
    + DETECTORS_V9_EXTRA[4:5]     # H3/L3
    + DETECTORS_V9_OIB            # ii at extreme + OB continuation
    + DETECTORS_V9_P4[2:4]        # Twenty Gap, Tight TR Fade (lower priority)
    + DETECTORS_V9[5:6]           # BPB
)


# With-trend setups that should require 2-leg pullback filter
WITH_TREND_NEEDING_TWO_LEG = {
    "H2 / L2 (PB count)",
    "HL DB / LH DT in Trend",
    "Breakout Pullback (V9)",
    "Spike-Channel PB to EMA",
    "First MA Gap Bar",
    "Three Pushes Pullback (Wedge Flag)",
}


# Counter-trend setups that should be blocked in very strong trends (Brooks #56)
COUNTER_TREND_NEEDS_WEAK_TREND = {
    "Major Trend Reversal (V9)",
    "Wedge Reversal (V9)",
    "Final Flag Reversal",
    "Double Top Bear Flag",
    "Double Bottom Pullback",
    "Expanding Triangle Reversal",
    "2 Failed Attempts → Reversal",
    "LL DB / HH DT (Failed Leg)",
}

T1_PCT_DEFAULT = 50  # V9 default: 50% partial at T1, trail rest


def _apply_cost(trade: Trade, risk_usdt: float, fee_pct: float, slippage_pct: float) -> float:
    if risk_usdt <= 0 or trade.entry_price <= 0:
        return 0.0
    stop_dist = abs(trade.entry_price - trade.plan.stop)
    if stop_dist <= 0:
        return 0.0
    size = risk_usdt / stop_dist
    notional = size * trade.entry_price
    per_side = fee_pct + slippage_pct
    cost = 2.0 * notional * per_side
    trade.pnl_usdt -= cost
    return cost


def _risk_for_grade(base_risk: float, grade: int) -> float:
    """Scale risk by signal bar grade. Grade 5 = full, 4 = 0.8×, 3 = 0.5×, <3 = skip."""
    if grade >= 5:
        return base_risk
    if grade == 4:
        return base_risk * 0.8
    if grade == 3:
        return base_risk * 0.5
    return 0.0


def run_v9(bars: List[Bar], tf: TfProfile, symbol: str,
           warmup: int = 60,
           fee_pct: float = 0.0, slippage_pct: float = 0.0,
           min_expectancy_R: float = 0.10,
           grade_scale_risk: bool = True,
           use_trail_stop: bool = True,
           t1_partial_pct: float = 50.0,
           use_tight_tr_filter: bool = True,
           use_two_leg_filter: bool = True,
           use_magnet_in_eq: bool = True,
           use_strength_filter: bool = True,
           use_time_filter: bool = True,
           use_trend_day_filter: bool = True,
           use_setup_priority: bool = True,
           use_advanced_sim: bool = True,
           scale_in_enabled: bool = True,
           dynamic_exit_enabled: bool = True,
           use_llm_judge: bool = False,
           llm_model: str = 'gpt-5.4-mini',
           llm_cache_path: str = '',
           verbose: bool = False) -> dict:
    trades: List[Trade] = []
    total_cost = 0.0
    detected = 0
    skipped_quality = 0
    skipped_eq_gate = 0
    skipped_llm = 0
    llm_calls = 0
    llm_cache_hits = 0
    llm_fail = 0
    llm_cache = JudgeCache(llm_cache_path) if use_llm_judge and llm_cache_path else None
    skipped_grade = 0
    skipped_tight_tr = 0
    skipped_two_leg = 0
    skipped_strong_trend = 0
    skipped_low_time = 0
    skipped_tight_day = 0
    skipped_priority = 0
    scale_in_count = 0
    dynamic_exit_count = 0
    open_trade_until = -1
    cur_day_type = None
    cur_day_dir = None
    session_counts = defaultdict(int)
    trend_day_counts = defaultdict(int)
    setup_counts = defaultdict(int)
    eq_block_reasons = defaultdict(int)
    ai_state_counts = defaultdict(int)

    WINDOW_CAP = 500  # tail-only window for helpers/detectors (avoid O(n²))
    for i in range(warmup, len(bars) - 1):
        if i < open_trade_until:
            continue
        window = bars[max(0, i + 1 - WINDOW_CAP):i + 1]
        cur_bar = bars[i]

        # Time-of-day filter (Asia thin / funding window)
        if use_time_filter:
            low, time_reason = is_low_quality_time(cur_bar.ts)
            if low:
                skipped_low_time += 1
                continue
        sess = session_label(cur_bar.ts)
        session_counts[sess] += 1

        # Trend day filter: skip Tight TR days entirely; cache day type
        if use_trend_day_filter or use_setup_priority:
            td = classify_trend_day(window, tf)
            trend_day_counts[td.day_type] += 1
            cur_day_type = td.day_type
            cur_day_dir = td.direction
            if use_trend_day_filter and td.avoid_trading:
                skipped_tight_day += 1
                continue
        else:
            cur_day_type = 'UNKNOWN'
            cur_day_dir = 'NONE'

        # AlwaysIn for this bar
        ai = compute_always_in(window, tf)
        ai_state_counts[f"{ai.direction}/conf={ai.confidence}"] += 1

        # Tight TR / Barbwire filter (bar-level)
        if use_tight_tr_filter:
            tight, _ = is_tight_tr(window, tf)
            if tight:
                skipped_tight_tr += 1
                continue

        # Run detectors in priority order, take first hit
        plan = None
        for fn in DETECTORS_ALL_V9:
            try:
                p = fn(window, symbol, tf)
            except Exception as e:
                print(f"[detector {fn.__name__} err] {e}", file=sys.stderr)
                continue
            if p:
                plan = p
                break

        if plan is None:
            continue

        # Quality check
        ok_q, _ = plan.is_swing_quality()
        if not ok_q:
            skipped_quality += 1
            continue
        detected += 1

        label = getattr(plan, 'setup_label', plan.setup.value)

        # Setup priority filter: this setup allowed on this day type?
        if use_setup_priority and cur_day_type:
            if not is_setup_allowed_on_day(label, cur_day_type, cur_day_dir):
                skipped_priority += 1
                continue

        # Two-legged pullback filter (with-trend setups only)
        if use_two_leg_filter and label in WITH_TREND_NEEDING_TWO_LEG:
            has2leg, _ = has_two_leg_pullback(window, plan.side, tf)
            if not has2leg:
                skipped_two_leg += 1
                continue

        # Strong-trend filter (Brooks #56: don't take CT in very strong trends)
        if use_strength_filter and label in COUNTER_TREND_NEEDS_WEAK_TREND:
            ts = score_trend_strength(window, tf)
            if ts.is_very_strong:
                # Direction matters: only block CT against the strong trend
                if (ts.direction == 'BULL' and plan.side == 'SHORT') or \
                   (ts.direction == 'BEAR' and plan.side == 'LONG'):
                    skipped_strong_trend += 1
                    continue

        # Trader's Equation gate
        eq = evaluate_traders_equation(
            plan, ai,
            min_expectancy_R=min_expectancy_R,
            bars=window if use_magnet_in_eq else None,
            tf=tf if use_magnet_in_eq else None,
        )
        if not eq.pass_gate:
            skipped_eq_gate += 1
            eq_block_reasons[eq.reason.split('|')[0].strip()] += 1
            continue

        # LLM judge gate (final layer)
        if use_llm_judge:
            cached = None
            if llm_cache is not None:
                cached = llm_cache.get(cur_bar.ts, label, plan.side)
            if cached is not None:
                llm_cache_hits += 1
                jres = cached
            else:
                jres = llm_judge(window, plan, ai, day_type=cur_day_type or 'TR',
                                 model=llm_model)
                llm_calls += 1
                if jres.error:
                    llm_fail += 1
                if llm_cache is not None:
                    llm_cache.put(cur_bar.ts, label, plan.side, jres)
                    if llm_calls % 25 == 0:
                        llm_cache.save()
            if not jres.pass_:
                skipped_llm += 1
                continue

        # Risk sizing by signal bar grade
        sb = getattr(plan, 'signal_bar', None)
        grade = signal_bar_grade(sb, plan.side) if sb else 3
        if grade_scale_risk:
            risk = _risk_for_grade(tf.risk_per_trade_usdt, grade)
            if risk <= 0:
                skipped_grade += 1
                continue
        else:
            risk = tf.risk_per_trade_usdt

        # Simulate
        if i + 1 >= len(bars):
            continue
        entry_idx = i + 1
        if use_advanced_sim:
            t = simulate_trade_v9_adv(plan, bars, entry_idx, tf,
                                       max_hold=tf.max_hold_bars,
                                       t1_partial_pct=t1_partial_pct,
                                       trail_lookback=3,
                                       risk_usdt=risk,
                                       scale_in_enabled=scale_in_enabled,
                                       dynamic_exit_enabled=dynamic_exit_enabled)
            if getattr(t, 'scaled_in', False):
                scale_in_count += 1
            if getattr(t, 'dynamic_exit', False):
                dynamic_exit_count += 1
        elif use_trail_stop:
            t = simulate_trade_v9(plan, bars, entry_idx,
                                   max_hold=tf.max_hold_bars,
                                   t1_partial_pct=t1_partial_pct,
                                   trail_lookback=3,
                                   risk_usdt=risk)
        else:
            t = simulate_trade(plan, bars, entry_idx,
                                max_hold=tf.max_hold_bars, t1_pct=0,
                                risk_usdt=risk)
        # Track equation result on trade for diagnostics
        t.plan.eq_p = eq.p_win
        t.plan.eq_R = eq.expectancy_R
        t.plan.signal_bar_grade = grade

        if fee_pct > 0 or slippage_pct > 0:
            total_cost += _apply_cost(t, risk, fee_pct, slippage_pct)

        setup_counts[label] += 1
        trades.append(t)
        open_trade_until = t.exit_idx + 1
        if verbose:
            print(t.render())

    if llm_cache is not None:
        llm_cache.save()
    return _summarize(trades, bars, detected, skipped_quality, skipped_eq_gate,
                       skipped_grade, skipped_tight_tr, skipped_two_leg,
                       skipped_strong_trend, skipped_low_time, skipped_tight_day,
                       skipped_priority, scale_in_count, dynamic_exit_count,
                       total_cost, fee_pct, slippage_pct,
                       setup_counts, eq_block_reasons, ai_state_counts,
                       session_counts, trend_day_counts, tf,
                       skipped_llm=skipped_llm, llm_calls=llm_calls,
                       llm_cache_hits=llm_cache_hits, llm_fail=llm_fail)


def _summarize(trades, bars, detected, skipped_quality, skipped_eq_gate,
               skipped_grade, skipped_tight_tr, skipped_two_leg,
               skipped_strong_trend, skipped_low_time, skipped_tight_day,
               skipped_priority, scale_in_count, dynamic_exit_count,
               total_cost, fee_pct, slippage_pct,
               setup_counts, eq_block_reasons, ai_state_counts,
               session_counts, trend_day_counts, tf,
               skipped_llm: int = 0, llm_calls: int = 0,
               llm_cache_hits: int = 0, llm_fail: int = 0):
    n = len(trades)
    s = {
        'tf': tf.name,
        'trades': n, 'detected': detected,
        'skipped_quality': skipped_quality,
        'skipped_eq_gate': skipped_eq_gate,
        'skipped_grade': skipped_grade,
        'skipped_tight_tr': skipped_tight_tr,
        'skipped_two_leg': skipped_two_leg,
        'skipped_strong_trend': skipped_strong_trend,
        'skipped_low_time': skipped_low_time,
        'skipped_tight_day': skipped_tight_day,
        'skipped_priority': skipped_priority,
        'scale_in_count': scale_in_count,
        'dynamic_exit_count': dynamic_exit_count,
        'session_counts': dict(session_counts),
        'trend_day_counts': dict(trend_day_counts),
        'bars': len(bars),
        'total_cost': total_cost,
        'fee_pct': fee_pct, 'slippage_pct': slippage_pct,
        'setup_counts': dict(setup_counts),
        'eq_block_reasons': dict(eq_block_reasons),
        'ai_state_counts': dict(ai_state_counts),
        'skipped_llm': skipped_llm,
        'llm_calls': llm_calls,
        'llm_cache_hits': llm_cache_hits,
        'llm_fail': llm_fail,
    }
    if n == 0:
        return s
    wins = [t for t in trades if t.pnl_usdt > 0]
    losses = [t for t in trades if t.pnl_usdt < 0]
    breakevens = [t for t in trades if t.pnl_usdt == 0]
    total_pnl = sum(t.pnl_usdt for t in trades)
    avg_win = sum(t.pnl_usdt for t in wins) / len(wins) if wins else 0
    avg_loss = sum(t.pnl_usdt for t in losses) / len(losses) if losses else 0
    avg_R = total_pnl / tf.risk_per_trade_usdt / n

    eq = [tf.total_capital_usdt]
    for t in trades:
        eq.append(eq[-1] + t.pnl_usdt)
    peak = eq[0]; max_dd = 0
    for v in eq:
        if v > peak:
            peak = v
        dd = peak - v
        if dd > max_dd:
            max_dd = dd

    per_setup = defaultdict(lambda: {'n': 0, 'w': 0, 'pnl': 0.0})
    for t in trades:
        label = getattr(t.plan, 'setup_label', t.plan.setup.value)
        per_setup[label]['n'] += 1
        if t.pnl_usdt > 0:
            per_setup[label]['w'] += 1
        per_setup[label]['pnl'] += t.pnl_usdt

    grade_stats = defaultdict(lambda: {'n': 0, 'w': 0, 'pnl': 0.0})
    for t in trades:
        g = getattr(t.plan, 'signal_bar_grade', 3)
        grade_stats[g]['n'] += 1
        if t.pnl_usdt > 0:
            grade_stats[g]['w'] += 1
        grade_stats[g]['pnl'] += t.pnl_usdt

    exit_reason = defaultdict(int)
    for t in trades:
        exit_reason[t.exit_reason] += 1

    s.update({
        'wins': len(wins), 'losses': len(losses), 'breakevens': len(breakevens),
        'win_rate': len(wins) / n * 100,
        'total_pnl_usdt': total_pnl,
        'total_return_pct': total_pnl / tf.total_capital_usdt * 100,
        'avg_win_usdt': avg_win, 'avg_loss_usdt': avg_loss,
        'avg_R': avg_R,
        'profit_factor': abs(sum(t.pnl_usdt for t in wins)) /
                         abs(sum(t.pnl_usdt for t in losses)) if losses else float('inf'),
        'max_dd_usdt': max_dd,
        'max_dd_pct': max_dd / tf.total_capital_usdt * 100,
        'per_setup': dict(per_setup),
        'grade_stats': dict(grade_stats),
        'exit_reason': dict(exit_reason),
    })
    return s


def render_summary(s: dict, symbol: str) -> str:
    if s.get('trades', 0) == 0:
        return (f"[{symbol}] V9 无成交. bars={s.get('bars',0)} detected={s.get('detected',0)} "
                f"skipped_quality={s.get('skipped_quality',0)} "
                f"skipped_eq_gate={s.get('skipped_eq_gate',0)}")
    days = s['bars'] / (24 * 4)  # rough days assuming 15m. We use TF below.
    cost_pct = (s['fee_pct'] + s['slippage_pct']) * 2 * 100
    lines = [
        f"════════ {symbol} V9 (Brooks PA + Always-In + Trader's Eq) ════════",
        f"  TF:           {s['tf']}",
        f"  跨度:         {s['bars']} bar",
        f"  Cost model:   fee {s['fee_pct']*100:.3f}% + slip {s['slippage_pct']*100:.3f}% / side = {cost_pct:.3f}% round-trip",
        f"  总手续费:     {s['total_cost']:.2f} USDT",
        f"  检测 setup:   {s['detected']}",
        f"  拒 (质量):    {s['skipped_quality']}",
        f"  拒 (EQ gate): {s['skipped_eq_gate']}",
        f"  拒 (grade):   {s['skipped_grade']}",
        f"  拒 (TightTR): {s['skipped_tight_tr']}",
        f"  拒 (2-Leg):   {s['skipped_two_leg']}",
        f"  拒 (StrongTrend): {s['skipped_strong_trend']}",
        f"  拒 (LowTime): {s['skipped_low_time']}",
        f"  拒 (TightDay): {s['skipped_tight_day']}",
        f"  拒 (Priority): {s['skipped_priority']}",
        f"  拒 (LLM):     {s.get('skipped_llm', 0)}  (calls={s.get('llm_calls', 0)}, cache_hit={s.get('llm_cache_hits', 0)}, fail={s.get('llm_fail', 0)})",
        f"  Scale-in 次数: {s['scale_in_count']}",
        f"  Dynamic Exit: {s['dynamic_exit_count']}",
        f"  成交:         {s['trades']} 笔 (W{s['wins']} / L{s['losses']} / BE{s['breakevens']})",
        f"  胜率:         {s['win_rate']:.1f}%",
        f"  总盈亏(净):   {s['total_pnl_usdt']:+.2f} USDT ({s['total_return_pct']:+.2f}%)",
        f"  平均 R/笔:    {s['avg_R']:+.3f}R",
        f"  平均盈/亏:    {s['avg_win_usdt']:+.2f} / {s['avg_loss_usdt']:+.2f} USDT",
        f"  Profit Fct:   {s['profit_factor']:.2f}",
        f"  Max DD:       {s['max_dd_usdt']:.2f} USDT ({s['max_dd_pct']:.2f}%)",
        f"  各 setup:",
    ]
    for label, d in sorted(s['per_setup'].items(), key=lambda x: -x[1]['n']):
        wr = d['w'] / d['n'] * 100 if d['n'] else 0
        lines.append(f"    {label:<30} n={d['n']:>3}  win={wr:>5.1f}%  P&L={d['pnl']:+.2f}U")
    lines.append(f"  Signal bar grade 分布:")
    for g, d in sorted(s['grade_stats'].items()):
        wr = d['w'] / d['n'] * 100 if d['n'] else 0
        lines.append(f"    grade {g:<2} n={d['n']:>3}  win={wr:>5.1f}%  P&L={d['pnl']:+.2f}U")
    lines.append(f"  AI 状态分布 (top 6):")
    for state, c in sorted(s['ai_state_counts'].items(), key=lambda x: -x[1])[:6]:
        lines.append(f"    {state:<22} {c}")
    if s.get('session_counts'):
        lines.append(f"  时段分布:")
        for sess, c in sorted(s['session_counts'].items(), key=lambda x: -x[1]):
            lines.append(f"    {sess:<14} {c}")
    if s.get('trend_day_counts'):
        lines.append(f"  Trend Day 类型分布 (top 5):")
        for td, c in sorted(s['trend_day_counts'].items(), key=lambda x: -x[1])[:5]:
            lines.append(f"    {td:<14} {c}")
    lines.append(f"  EQ gate 拒绝原因 top 5:")
    for reason, c in sorted(s['eq_block_reasons'].items(), key=lambda x: -x[1])[:5]:
        lines.append(f"    {reason[:50]:<50} {c}")
    lines.append(f"  出场原因:")
    for r, c in sorted(s['exit_reason'].items(), key=lambda x: -x[1]):
        lines.append(f"    {r:<14} {c}")
    lines.append("═══════════════════════════════════════════")
    return '\n'.join(lines)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--csv', required=True)
    p.add_argument('--symbol', required=True)
    p.add_argument('--tf', default='15m')
    p.add_argument('--warmup', type=int, default=60)
    p.add_argument('--verbose', action='store_true')
    p.add_argument('--fee-pct', type=float, default=0.0004)
    p.add_argument('--slippage-pct', type=float, default=0.0001)
    p.add_argument('--no-cost', action='store_true')
    p.add_argument('--min-eq-R', type=float, default=0.15)
    p.add_argument('--no-grade-risk', action='store_true',
                   help="禁用按 grade 缩放风险 (恢复固定 40U)")
    p.add_argument('--no-trail-stop', action='store_true',
                   help="禁用 trail stop (V8 行为, T1 + BE)")
    p.add_argument('--no-tight-tr-filter', action='store_true',
                   help="禁用 Tight TR / Barbwire filter")
    p.add_argument('--no-two-leg-filter', action='store_true',
                   help="禁用 Two-legged pullback filter (with-trend setups)")
    p.add_argument('--no-magnet', action='store_true',
                   help="禁用 magnet level penalty in EQ scoring")
    p.add_argument('--no-strength-filter', action='store_true',
                   help="禁用 strong-trend filter (CT 在强势 trend 中阻止入场)")
    p.add_argument('--no-time-filter', action='store_true',
                   help="禁用时间过滤 (Asia thin / funding window)")
    p.add_argument('--no-trend-day-filter', action='store_true',
                   help="禁用 trend day 过滤 (Tight TR Day 不入场)")
    p.add_argument('--no-setup-priority', action='store_true',
                   help="禁用 trend day → setup 优先级反馈")
    p.add_argument('--no-advanced-sim', action='store_true',
                   help="禁用 advanced sim (用 simulate_v9 不带 scale-in/dyn exit)")
    p.add_argument('--no-scale-in', action='store_true',
                   help="禁用 scale-in")
    p.add_argument('--no-dynamic-exit', action='store_true',
                   help="禁用 dynamic exit (AI flip)")
    p.add_argument('--htf-csv', help="(可选) Native HTF CSV (real HTF 数据)")
    p.add_argument('--htf-tf', default='1h', help="HTF label, default 1h")
    p.add_argument('--t1-partial-pct', type=float, default=50.0,
                   help="T1 部分平仓比例 (default 50%%)")
    p.add_argument('--llm-judge', action='store_true',
                   help="启用 LLM judge gate (CLIProxyAPI)")
    p.add_argument('--llm-model', default='gpt-5.4-mini',
                   help="LLM model id (default gpt-5.4-mini)")
    p.add_argument('--llm-cache', default='',
                   help="LLM judge cache path (.json). 空则不缓存")
    args = p.parse_args()

    if args.no_cost:
        args.fee_pct = 0.0
        args.slippage_pct = 0.0

    tf = from_label(args.tf)
    bars = load_bars(args.csv)
    if args.htf_csv:
        n = load_native_htf(args.htf_csv, args.htf_tf)
        print(f"[+] Native HTF loaded: {args.htf_tf} bars={n} from {args.htf_csv}")
    print(f"[+] V9 Brooks | TF={tf.name} | bars={len(bars)} | "
          f"fee={args.fee_pct*100:.3f}% + slip={args.slippage_pct*100:.3f}% | "
          f"min_EQ_R={args.min_eq_R} | grade_risk={not args.no_grade_risk} | "
          f"adv_sim={not args.no_advanced_sim} | "
          f"htf_native={native_htf_loaded()}")

    s = run_v9(bars, tf, args.symbol,
                warmup=args.warmup,
                fee_pct=args.fee_pct, slippage_pct=args.slippage_pct,
                min_expectancy_R=args.min_eq_R,
                grade_scale_risk=not args.no_grade_risk,
                use_trail_stop=not args.no_trail_stop,
                t1_partial_pct=args.t1_partial_pct,
                use_tight_tr_filter=not args.no_tight_tr_filter,
                use_two_leg_filter=not args.no_two_leg_filter,
                use_magnet_in_eq=not args.no_magnet,
                use_strength_filter=not args.no_strength_filter,
                use_time_filter=not args.no_time_filter,
                use_trend_day_filter=not args.no_trend_day_filter,
                use_setup_priority=not args.no_setup_priority,
                use_advanced_sim=not args.no_advanced_sim,
                scale_in_enabled=not args.no_scale_in,
                dynamic_exit_enabled=not args.no_dynamic_exit,
                use_llm_judge=args.llm_judge,
                llm_model=args.llm_model,
                llm_cache_path=args.llm_cache,
                verbose=args.verbose)
    print(render_summary(s, args.symbol))


if __name__ == '__main__':
    main()

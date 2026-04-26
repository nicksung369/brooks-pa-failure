"""
brooks_backtest_v8.py — V8 严格 Brooks detector backtest.

与 V7 相比:
  - 使用 brooks_strict_v8.DETECTORS_V8 (3 个严格 setup)
  - 无外部 context gate (每个 detector 内置 Brooks 规则)
  - fee + slip 模型同 V7 (默认 0.04% + 0.01%)

用法:
  python3 brooks_backtest_v8.py --csv btc_15m_360d.csv --symbol BTC/USDT:USDT
  python3 brooks_backtest_v8.py --csv btc_15m_binance_usdc_360d.csv --symbol BTC/USDC:USDC
"""
import argparse
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from typing import List

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brooks_swing import Bar, RISK_PER_TRADE_USDT, TOTAL_CAPITAL_USDT
from brooks_backtest import Trade, load_bars, simulate_trade
from brooks_strict_v8 import DETECTORS_V8, SetupTypeV8


MAX_HOLD_BARS = 96
T1_PCT = 0      # 全仓单次平仓 (与 V7 一致)


def _apply_cost(trade: Trade, risk_usdt: float, fee_pct: float,
                slippage_pct: float) -> float:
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


def run_v8(bars: List[Bar], tf: str, symbol: str, warmup: int = 60,
           fee_pct: float = 0.0, slippage_pct: float = 0.0,
           verbose: bool = False) -> dict:
    trades: List[Trade] = []
    total_cost = 0.0
    detected = 0
    skipped_quality = 0
    open_trade_until = -1
    setup_counts: dict = defaultdict(int)

    for i in range(warmup, len(bars) - 1):
        if i < open_trade_until:
            continue
        window = bars[:i + 1]
        plans = []
        for fn in DETECTORS_V8:
            try:
                p = fn(window, symbol, tf)
                if p:
                    plans.append(p)
            except Exception as e:
                print(f"[detector {fn.__name__} err] {e}", file=sys.stderr)
        for plan in plans:
            ok_q, _ = plan.is_swing_quality()
            if not ok_q:
                skipped_quality += 1
                continue
            detected += 1
            if i + 1 >= len(bars):
                continue
            entry_idx = i + 1
            t = simulate_trade(plan, bars, entry_idx,
                               max_hold=MAX_HOLD_BARS, t1_pct=T1_PCT,
                               risk_usdt=RISK_PER_TRADE_USDT)
            if fee_pct > 0 or slippage_pct > 0:
                total_cost += _apply_cost(t, RISK_PER_TRADE_USDT,
                                          fee_pct, slippage_pct)
            label = getattr(plan, 'setup_label', plan.setup.value)
            setup_counts[label] += 1
            trades.append(t)
            open_trade_until = t.exit_idx + 1
            if verbose:
                print(t.render())
            break

    return _summarize(trades, bars, detected, skipped_quality, total_cost,
                      fee_pct, slippage_pct, setup_counts)


def _summarize(trades, bars, detected, skipped_quality, total_cost,
               fee_pct, slippage_pct, setup_counts):
    n = len(trades)
    s = {
        'trades': n, 'detected': detected, 'skipped_quality': skipped_quality,
        'bars': len(bars), 'total_cost': total_cost,
        'fee_pct': fee_pct, 'slippage_pct': slippage_pct,
        'setup_counts': dict(setup_counts),
    }
    if n == 0:
        return s
    wins = [t for t in trades if t.pnl_usdt > 0]
    losses = [t for t in trades if t.pnl_usdt < 0]
    breakevens = [t for t in trades if t.pnl_usdt == 0]
    total_pnl = sum(t.pnl_usdt for t in trades)
    avg_win = sum(t.pnl_usdt for t in wins) / len(wins) if wins else 0
    avg_loss = sum(t.pnl_usdt for t in losses) / len(losses) if losses else 0
    avg_R = total_pnl / RISK_PER_TRADE_USDT / n

    # max DD
    eq = [TOTAL_CAPITAL_USDT]
    for t in trades:
        eq.append(eq[-1] + t.pnl_usdt)
    peak = eq[0]; max_dd = 0
    for v in eq:
        if v > peak:
            peak = v
        dd = peak - v
        if dd > max_dd:
            max_dd = dd

    # per-setup stats
    per_setup = defaultdict(lambda: {'n': 0, 'w': 0, 'pnl': 0.0})
    for t in trades:
        label = getattr(t.plan, 'setup_label', t.plan.setup.value)
        per_setup[label]['n'] += 1
        if t.pnl_usdt > 0:
            per_setup[label]['w'] += 1
        per_setup[label]['pnl'] += t.pnl_usdt

    # exit reason
    exit_reason = defaultdict(int)
    for t in trades:
        exit_reason[t.exit_reason] += 1

    s.update({
        'wins': len(wins), 'losses': len(losses), 'breakevens': len(breakevens),
        'win_rate': len(wins) / n * 100,
        'total_pnl_usdt': total_pnl,
        'total_return_pct': total_pnl / TOTAL_CAPITAL_USDT * 100,
        'avg_win_usdt': avg_win, 'avg_loss_usdt': avg_loss,
        'avg_R': avg_R,
        'profit_factor': abs(sum(t.pnl_usdt for t in wins)) /
                         abs(sum(t.pnl_usdt for t in losses)) if losses else float('inf'),
        'max_dd_usdt': max_dd,
        'max_dd_pct': max_dd / TOTAL_CAPITAL_USDT * 100,
        'per_setup': dict(per_setup),
        'exit_reason': dict(exit_reason),
    })
    return s


def render_summary(s: dict, symbol: str) -> str:
    if s.get('trades', 0) == 0:
        return (f"[{symbol}] 无成交. bars={s.get('bars',0)} "
                f"detected={s.get('detected',0)} "
                f"skipped_quality={s.get('skipped_quality',0)} "
                f"fee={s.get('total_cost',0):.2f}")
    days = s['bars'] / 96.0
    cost_pct = (s.get('fee_pct', 0) + s.get('slippage_pct', 0)) * 2 * 100
    lines = [
        f"════════ {symbol} V8 (STRICT Brooks) ════════",
        f"  跨度:         {days:.1f} 天 ({s['bars']} bar)",
        f"  Cost model:   fee {s['fee_pct']*100:.3f}% + slip {s['slippage_pct']*100:.3f}% / side = {cost_pct:.3f}% round-trip",
        f"  总手续费:     {s['total_cost']:.2f} USDT",
        f"  检测 setup:   {s['detected']}",
        f"  拒 (质量):    {s['skipped_quality']}",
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
        lines.append(f"    {label:<28} n={d['n']:>3}  win={wr:>5.1f}%  P&L={d['pnl']:+.2f}U")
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
    p.add_argument('--out-csv', help="导出交易明细")
    p.add_argument('--fee-pct', type=float, default=0.0004)
    p.add_argument('--slippage-pct', type=float, default=0.0001)
    p.add_argument('--no-cost', action='store_true')
    args = p.parse_args()

    if args.no_cost:
        args.fee_pct = 0.0
        args.slippage_pct = 0.0

    bars = load_bars(args.csv)
    print(f"[+] V8 STRICT Brooks | bars={len(bars)} | fee={args.fee_pct*100:.3f}% + slip={args.slippage_pct*100:.3f}% / side")

    s = run_v8(bars, args.tf, args.symbol,
               warmup=args.warmup, fee_pct=args.fee_pct,
               slippage_pct=args.slippage_pct, verbose=args.verbose)
    print(render_summary(s, args.symbol))

    if args.out_csv:
        import csv
        with open(args.out_csv, 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['ts', 'setup', 'side', 'entry', 'stop', 't1', 't2',
                        'exit_price', 'exit_reason', 'bars_held', 'pnl_usdt'])
            # Note: we don't keep trades here; would need to refactor run_v8 to return them.
        print(f"[✓] 导出 {args.out_csv} (trade details not yet implemented in v8)")


if __name__ == '__main__':
    main()

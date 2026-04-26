"""
brooks_backtest_v7.py — V7 context-gated backtest (P0+P1)

对比 V6:
  - 主循环调用 detector 前先算 MarketContext
  - 每个 plan 再经 passes_gate(plan, ctx) 过滤
  - 统计 gate 拦截原因, 供调参

用法:
  python3 brooks_backtest_v7.py --csv btc_15m_360d.csv --symbol BTC/USDT:USDT
  python3 brooks_backtest_v7.py --csv eth_15m_360d.csv --symbol ETH/USDT:USDT \
    --skip bo_pullback --last-days 30
  python3 brooks_backtest_v7.py --csv btc_15m_360d.csv --symbol BTC/USDT:USDT \
    --no-gate   # 基准对照 (等价 v6)
"""
import argparse
import csv
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from typing import List

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brooks_swing import Bar, RISK_PER_TRADE_USDT, TOTAL_CAPITAL_USDT
from brooks_swing_v5 import (
    detect_failed_bo_reversal,
    detect_wedge_reversal,
    detect_bo_pullback,
)
from brooks_backtest import Trade, load_bars, simulate_trade
from brooks_context import analyze_context, passes_gate, MarketState

DETECTORS_V7 = [
    detect_failed_bo_reversal,
    detect_wedge_reversal,
    detect_bo_pullback,
]
MAX_HOLD_BARS = 96
T1_PCT = 0


def _apply_cost(trade: Trade, risk_usdt: float, fee_pct: float,
                slippage_pct: float) -> float:
    """Subtract realistic round-trip cost from trade.pnl_usdt.

    Cost model (Binance U-M perp, taker-only, conservative):
      - Fee: fee_pct each side (entry + exit). Default 0.04% (VIP 0 taker).
      - Slippage: slippage_pct each side. Default 0.02% (market fill vs quoted).
      - Notional ≈ size × entry_price.

    T1_PCT=0 in V7 so we close full size once; cost = 2 × notional × (fee + slip).
    Returns cost (positive USDT).
    """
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


def run_backtest_v7(bars: List[Bar], tf: str, symbol: str, warmup: int = 60,
                    verbose: bool = False, detectors=None,
                    no_gate: bool = False,
                    fee_pct: float = 0.0, slippage_pct: float = 0.0) -> dict:
    if detectors is None:
        detectors = DETECTORS_V7
    trades: List[Trade] = []
    total_cost = 0.0
    skipped_quality = 0
    skipped_gate = 0
    detected = 0
    open_trade_until = -1
    gate_reasons: dict = defaultdict(int)
    state_counts: dict = defaultdict(int)

    for i in range(warmup, len(bars) - 1):
        if i < open_trade_until:
            continue

        ctx = analyze_context(bars[:i + 1])
        state_counts[ctx.state.value] += 1

        plans = []
        for fn in detectors:
            try:
                p = fn(bars[:i + 1], symbol, tf)
                if p:
                    plans.append(p)
            except Exception as e:
                print(f"[detector {fn.__name__} err] {e}", file=sys.stderr)

        for plan in plans:
            ok_q, _ = plan.is_swing_quality()
            if not ok_q:
                skipped_quality += 1
                continue
            if not no_gate:
                ok_g, reason = passes_gate(plan, ctx)
                if not ok_g:
                    skipped_gate += 1
                    gate_reasons[reason.split(',')[0]] += 1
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
            trades.append(t)
            open_trade_until = t.exit_idx + 1
            if verbose:
                print(t.render())
            break

    s = summarize(trades, bars, detected, skipped_quality,
                  skipped_gate, gate_reasons, state_counts)
    s['total_cost_usdt'] = round(total_cost, 2)
    s['fee_pct'] = fee_pct
    s['slippage_pct'] = slippage_pct
    return s


def summarize(trades, bars, detected, skipped_quality,
              skipped_gate, gate_reasons, state_counts) -> dict:
    n = len(trades)
    base = {
        'period_days': (bars[-1].ts - bars[0].ts) / 86400000 if bars else 0,
        'bars': len(bars),
        'detected': detected,
        'skipped_quality': skipped_quality,
        'skipped_gate': skipped_gate,
        'gate_reasons': dict(gate_reasons),
        'state_counts': dict(state_counts),
    }
    if n == 0:
        base['trades'] = 0
        return base

    wins = [t for t in trades if t.pnl_usdt > 0]
    losses = [t for t in trades if t.pnl_usdt < 0]
    bes = [t for t in trades if t.pnl_usdt == 0]
    total_pnl = sum(t.pnl_usdt for t in trades)
    avg_win = sum(t.pnl_usdt for t in wins) / len(wins) if wins else 0
    avg_loss = sum(t.pnl_usdt for t in losses) / len(losses) if losses else 0
    avg_R = total_pnl / RISK_PER_TRADE_USDT / n

    eq = [TOTAL_CAPITAL_USDT]
    for t in trades:
        eq.append(eq[-1] + t.pnl_usdt)
    peak = eq[0]
    max_dd = 0.0
    max_dd_pct = 0.0
    for v in eq:
        peak = max(peak, v)
        dd = peak - v
        if dd > max_dd:
            max_dd = dd
            max_dd_pct = dd / peak * 100

    per_setup = defaultdict(lambda: {'n': 0, 'wins': 0, 'pnl': 0.0})
    for t in trades:
        s = getattr(t.plan, 'setup_label', None) or t.plan.setup.value
        per_setup[s]['n'] += 1
        per_setup[s]['pnl'] += t.pnl_usdt
        if t.pnl_usdt > 0:
            per_setup[s]['wins'] += 1

    exit_reasons = defaultdict(int)
    for t in trades:
        exit_reasons[t.exit_reason] += 1

    base.update({
        'trades': n,
        'wins': len(wins),
        'losses': len(losses),
        'breakevens': len(bes),
        'win_rate_pct': len(wins) / n * 100,
        'total_pnl_usdt': total_pnl,
        'total_return_pct': total_pnl / TOTAL_CAPITAL_USDT * 100,
        'avg_R': avg_R,
        'avg_win_usdt': avg_win,
        'avg_loss_usdt': avg_loss,
        'profit_factor': abs(sum(t.pnl_usdt for t in wins) / sum(t.pnl_usdt for t in losses)) if losses else float('inf'),
        'max_dd_usdt': max_dd,
        'max_dd_pct': max_dd_pct,
        'per_setup': dict(per_setup),
        'exit_reasons': dict(exit_reasons),
        'trades_list': trades,
    })
    return base


def render_summary(s: dict, symbol: str) -> str:
    if s.get('trades', 0) == 0:
        return (f"[{symbol}] 无成交. bars={s.get('bars',0)} "
                f"days={s.get('period_days',0):.1f} "
                f"detected={s.get('detected',0)} "
                f"skipped_q={s.get('skipped_quality',0)} "
                f"skipped_g={s.get('skipped_gate',0)}")
    cost_pct = (s.get('fee_pct', 0) + s.get('slippage_pct', 0)) * 2 * 100
    lines = [
        f"════════ {symbol} V7 (ctx-gated) ════════",
        f"  跨度:         {s['period_days']:.1f} 天 ({s['bars']} bar)",
        f"  Cost model:   fee {s.get('fee_pct',0)*100:.3f}% + slip {s.get('slippage_pct',0)*100:.3f}% / side = {cost_pct:.3f}% round-trip",
        f"  总手续费:     {s.get('total_cost_usdt', 0):.2f} USDT",
        f"  检测 setup:   {s['detected']} (通过 gate)",
        f"  拒 (质量):    {s['skipped_quality']}",
        f"  拒 (gate):    {s['skipped_gate']}",
        f"  成交:         {s['trades']} 笔 (W{s['wins']} / L{s['losses']} / BE{s['breakevens']})",
        f"  胜率:         {s['win_rate_pct']:.1f}%",
        f"  总盈亏(净):   {s['total_pnl_usdt']:+.2f} USDT ({s['total_return_pct']:+.2f}%)",
        f"  平均 R/笔:    {s['avg_R']:+.3f}R",
        f"  平均盈/亏:    +{s['avg_win_usdt']:.2f} / {s['avg_loss_usdt']:.2f} USDT",
        f"  Profit Fct:   {s['profit_factor']:.2f}",
        f"  Max DD:       {s['max_dd_usdt']:.2f} USDT ({s['max_dd_pct']:.2f}%)",
        "  各 setup:",
    ]
    for k, v in sorted(s['per_setup'].items(), key=lambda x: -x[1]['pnl']):
        wr = v['wins'] / v['n'] * 100 if v['n'] else 0
        lines.append(f"    {k:<26} n={v['n']:>3}  win={wr:>5.1f}%  P&L={v['pnl']:+.2f}U")
    lines.append("  出场原因:")
    for k, v in sorted(s['exit_reasons'].items(), key=lambda x: -x[1]):
        lines.append(f"    {k:<14} {v:>3}")
    lines.append("  市场状态分布 (扫描 bar 数):")
    for k, v in sorted(s['state_counts'].items(), key=lambda x: -x[1]):
        lines.append(f"    {k:<16} {v:>5}")
    if s['gate_reasons']:
        lines.append("  Gate 拦截 top:")
        top = sorted(s['gate_reasons'].items(), key=lambda x: -x[1])[:6]
        for k, v in top:
            lines.append(f"    {v:>4}  {k}")
    lines.append("═" * 44)
    return '\n'.join(lines)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--csv', required=True)
    p.add_argument('--symbol', required=True)
    p.add_argument('--tf', default='15m')
    p.add_argument('--warmup', type=int, default=60)
    p.add_argument('--verbose', action='store_true')
    p.add_argument('--out-csv', help="导出交易明细")
    p.add_argument('--skip', action='append', default=[],
                   help="关闭 detector: failed_bo / wedge / bo_pullback")
    p.add_argument('--last-days', type=float, default=0)
    p.add_argument('--no-gate', action='store_true', help="禁用 context gate (基准对照)")
    p.add_argument('--fee-pct', type=float, default=0.0004,
                   help="单边手续费比例 (默认 0.0004 = 0.04%% Binance U-M taker)")
    p.add_argument('--slippage-pct', type=float, default=0.0001,
                   help="单边 slippage 比例 (默认 0.0001 = 0.01%%)")
    p.add_argument('--no-cost', action='store_true', help="禁用 fee+slippage (paper mode)")
    args = p.parse_args()
    if args.no_cost:
        args.fee_pct = 0.0
        args.slippage_pct = 0.0

    bars = load_bars(args.csv)
    if not bars:
        print("无数据", file=sys.stderr)
        sys.exit(1)
    if args.last_days > 0:
        cutoff_ms = bars[-1].ts - int(args.last_days * 86400 * 1000)
        bars = [b for b in bars if b.ts >= cutoff_ms]
        for i, b in enumerate(bars):
            b.idx = i

    skip_map = {
        'failed_bo': detect_failed_bo_reversal,
        'wedge': detect_wedge_reversal,
        'bo_pullback': detect_bo_pullback,
    }
    active = list(DETECTORS_V7)
    for s_ in args.skip:
        fn = skip_map.get(s_)
        if fn and fn in active:
            active.remove(fn)

    label = "/".join(fn.__name__.replace('detect_', '') for fn in active)
    gate_str = 'OFF' if args.no_gate else 'ON'
    print(f"[+] {args.symbol} {args.tf}  {len(bars)} bar  "
          f"({datetime.fromtimestamp(bars[0].ts/1000, tz=timezone.utc).strftime('%Y-%m-%d')} → "
          f"{datetime.fromtimestamp(bars[-1].ts/1000, tz=timezone.utc).strftime('%Y-%m-%d')})")
    print(f"[+] detectors: {label}   ctx-gate={gate_str}   T1=0   max_hold={MAX_HOLD_BARS}   risk={RISK_PER_TRADE_USDT}U")
    print()

    s = run_backtest_v7(bars, args.tf, args.symbol, warmup=args.warmup,
                        verbose=args.verbose, detectors=active,
                        no_gate=args.no_gate,
                        fee_pct=args.fee_pct, slippage_pct=args.slippage_pct)
    print(render_summary(s, args.symbol))

    if args.out_csv and s.get('trades_list'):
        with open(args.out_csv, 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['ts', 'setup', 'side', 'entry', 'stop', 't1', 't2',
                        'exit_price', 'exit_reason', 'bars_held', 'pnl_usdt'])
            for t in s['trades_list']:
                ts = datetime.fromtimestamp(t.plan.timestamp / 1000, tz=timezone.utc).isoformat()
                w.writerow([ts, t.plan.setup.value, t.plan.side, t.plan.entry,
                            t.plan.stop, t.plan.target1, t.plan.target2,
                            t.exit_price, t.exit_reason, t.bars_held,
                            f'{t.pnl_usdt:.4f}'])
        print(f"\n[✓] 导出 {args.out_csv}")


if __name__ == '__main__':
    main()

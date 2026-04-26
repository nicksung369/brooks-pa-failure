"""
brooks_backtest.py — Brooks PA Swing 策略回测

用法:
  python3 brooks_backtest.py --csv btc_15m_30d.csv --tf 15m
  python3 brooks_backtest.py --csv btc_15m_30d.csv --tf 15m --max-hold 96 --t1-pct 50

策略:
  - 每根 bar 跑 4 个 Brooks setup detector
  - 检测到合格 setup → 下根 bar 开盘价进场（更现实）
  - 同时只持有一笔仓位（避免 over-trading）
  - 出场逻辑:
      a) 触止损 → -40 USDT
      b) 触 T1 → 平 50% (--t1-pct), 剩余移止损到 entry (BE)
      c) 触 T2 → 平剩余
      d) 持仓超 max_hold bar → 按当前价平仓
  - 输出: 总收益, 胜率, 单 setup 胜率, max DD, 交易明细
"""
import argparse
import csv
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List, Optional

# 复用 brooks_swing.py 的检测逻辑
from brooks_swing import (
    Bar, TradePlan, SetupType, evaluate, ema, atr, detect_trend,
    RISK_PER_TRADE_USDT, TOTAL_CAPITAL_USDT, MIN_RR_T1, MIN_STOP_PCT, MAX_STOP_PCT,
)


@dataclass
class Trade:
    plan: TradePlan
    entry_idx: int           # 实际进场 bar
    entry_price: float       # 实际进场价 (= bars[entry_idx].o)
    exit_idx: int = 0
    exit_price: float = 0.0
    exit_reason: str = ''    # 'STOP', 'T1+T2', 'T1+TIMEOUT', 'T1+BE', 'TIMEOUT', 'NO_FILL'
    pnl_usdt: float = 0.0
    bars_held: int = 0
    hit_t1: bool = False

    def render(self) -> str:
        ts = datetime.fromtimestamp(self.plan.timestamp / 1000, tz=timezone.utc).strftime('%m-%d %H:%M')
        sign = '+' if self.pnl_usdt > 0 else ''
        return (f"{ts} {self.plan.setup.value[:18]:<18} {self.plan.side:<5} "
                f"E={self.entry_price:>9.2f} X={self.exit_price:>9.2f} "
                f"{self.exit_reason:<14} {self.bars_held:>3}b "
                f"{sign}{self.pnl_usdt:>7.2f}U")


def load_bars(csv_path: str) -> List[Bar]:
    bars = []
    with open(csv_path) as f:
        rdr = csv.reader(f)
        for i, row in enumerate(rdr):
            try:
                bars.append(Bar(ts=int(row[0]), o=float(row[1]), h=float(row[2]),
                                l=float(row[3]), c=float(row[4]), v=float(row[5]), idx=i))
            except (ValueError, IndexError):
                continue
    # reset idx to be sequential
    for i, b in enumerate(bars):
        b.idx = i
    return bars


def simulate_trade(plan: TradePlan, bars: List[Bar], entry_idx: int,
                   max_hold: int, t1_pct: float, risk_usdt: float = None) -> Trade:
    """
    在 entry_idx 这根 bar 的 open 进场, 跟踪 stop/T1/T2/timeout.
    risk_usdt: 本笔风险金额 (None = 用全局 RISK_PER_TRADE_USDT)
    """
    if risk_usdt is None:
        risk_usdt = RISK_PER_TRADE_USDT
    trade = Trade(plan=plan, entry_idx=entry_idx, entry_price=bars[entry_idx].o)
    side = plan.side
    entry = trade.entry_price
    stop = plan.stop
    t1 = plan.target1
    t2 = plan.target2
    size = risk_usdt / abs(entry - stop) if entry != stop else 0
    half = size * t1_pct / 100.0
    rest = size - half
    pnl_realized = 0.0
    in_be_mode = False  # T1 hit 后, stop 移到 entry
    cur_stop = stop

    end = min(entry_idx + max_hold + 1, len(bars))
    for j in range(entry_idx + 1, end):
        bar = bars[j]
        if side == 'LONG':
            # 检查 stop / T1 / T2
            # 重要: 如果同根 bar 既触 stop 又触 t1, 保守按先触 stop 计算
            if not trade.hit_t1:
                if bar.l <= cur_stop:
                    trade.exit_idx = j
                    trade.exit_price = cur_stop
                    trade.pnl_usdt = (cur_stop - entry) * size
                    trade.exit_reason = 'STOP'
                    trade.bars_held = j - entry_idx
                    return trade
                if bar.h >= t1:
                    # T1 hit
                    trade.hit_t1 = True
                    pnl_realized += (t1 - entry) * half
                    cur_stop = entry  # BE
                    in_be_mode = True
                    # 检查同根 bar 是否还触 T2
                    if bar.h >= t2:
                        pnl_realized += (t2 - entry) * rest
                        trade.exit_idx = j
                        trade.exit_price = t2
                        trade.pnl_usdt = pnl_realized
                        trade.exit_reason = 'T1+T2'
                        trade.bars_held = j - entry_idx
                        return trade
            else:
                # T1 已触, 跟踪剩余
                if bar.l <= cur_stop:
                    pnl_realized += (cur_stop - entry) * rest
                    trade.exit_idx = j
                    trade.exit_price = cur_stop
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1+BE' if in_be_mode and cur_stop == entry else 'T1+STOP'
                    trade.bars_held = j - entry_idx
                    return trade
                if bar.h >= t2:
                    pnl_realized += (t2 - entry) * rest
                    trade.exit_idx = j
                    trade.exit_price = t2
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1+T2'
                    trade.bars_held = j - entry_idx
                    return trade
        else:  # SHORT
            if not trade.hit_t1:
                if bar.h >= cur_stop:
                    trade.exit_idx = j
                    trade.exit_price = cur_stop
                    trade.pnl_usdt = (entry - cur_stop) * size
                    trade.exit_reason = 'STOP'
                    trade.bars_held = j - entry_idx
                    return trade
                if bar.l <= t1:
                    trade.hit_t1 = True
                    pnl_realized += (entry - t1) * half
                    cur_stop = entry
                    in_be_mode = True
                    if bar.l <= t2:
                        pnl_realized += (entry - t2) * rest
                        trade.exit_idx = j
                        trade.exit_price = t2
                        trade.pnl_usdt = pnl_realized
                        trade.exit_reason = 'T1+T2'
                        trade.bars_held = j - entry_idx
                        return trade
            else:
                if bar.h >= cur_stop:
                    pnl_realized += (entry - cur_stop) * rest
                    trade.exit_idx = j
                    trade.exit_price = cur_stop
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1+BE' if in_be_mode and cur_stop == entry else 'T1+STOP'
                    trade.bars_held = j - entry_idx
                    return trade
                if bar.l <= t2:
                    pnl_realized += (entry - t2) * rest
                    trade.exit_idx = j
                    trade.exit_price = t2
                    trade.pnl_usdt = pnl_realized
                    trade.exit_reason = 'T1+T2'
                    trade.bars_held = j - entry_idx
                    return trade
    # timeout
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


def run_backtest(bars: List[Bar], tf: str, symbol: str,
                 warmup: int = 60, max_hold: int = 96, t1_pct: float = 50,
                 verbose: bool = False, version: str = 'v1',
                 risk_mode: str = 'fixed', risk_pct: float = 0.01) -> dict:
    """
    risk_mode: 'fixed' = 每笔固定 RISK_PER_TRADE_USDT, 'percent' = 每笔按 risk_pct × 当前 equity
    risk_pct: percent 模式下的风险百分比 (0.01 = 1%)
    """
    trades: List[Trade] = []
    skipped_quality = 0
    skipped_inpos = 0
    detected = 0
    open_trade_until: int = -1
    equity = TOTAL_CAPITAL_USDT  # 动态账户余额 (复利)
    if version == 'v2':
        from brooks_swing_v2 import evaluate_v2 as _eval
    elif version == 'v3':
        from brooks_swing_v3 import evaluate_v3 as _eval
    elif version == 'v5':
        from brooks_swing_v5 import evaluate_v5 as _eval
    else:
        _eval = evaluate

    for i in range(warmup, len(bars) - 1):
        if i < open_trade_until:
            continue
        # 用 bars[:i+1] 模拟 i 时刻刚收的 bar 上做检测
        plans = _eval(bars[:i + 1], symbol, tf)
        for plan in plans:
            ok, _ = plan.is_swing_quality()
            if not ok:
                skipped_quality += 1
                continue
            detected += 1
            if i + 1 >= len(bars):
                continue
            entry_idx = i + 1
            # 计算本笔风险金额
            if risk_mode == 'percent':
                current_risk = equity * risk_pct
            else:
                current_risk = RISK_PER_TRADE_USDT
            t = simulate_trade(plan, bars, entry_idx, max_hold, t1_pct, risk_usdt=current_risk)
            trades.append(t)
            equity += t.pnl_usdt  # 更新 equity (复利)
            open_trade_until = t.exit_idx + 1
            if verbose:
                print(t.render())
            break  # 同一根 bar 只取最高优先级 setup

    return summarize(trades, bars, detected, skipped_quality)


def summarize(trades: List[Trade], bars: List[Bar], detected: int, skipped: int) -> dict:
    n = len(trades)
    if n == 0:
        return {'trades': 0, 'detected': detected, 'skipped_quality': skipped}
    wins = [t for t in trades if t.pnl_usdt > 0]
    losses = [t for t in trades if t.pnl_usdt < 0]
    breakevens = [t for t in trades if t.pnl_usdt == 0]
    total_pnl = sum(t.pnl_usdt for t in trades)
    avg_win = sum(t.pnl_usdt for t in wins) / len(wins) if wins else 0
    avg_loss = sum(t.pnl_usdt for t in losses) / len(losses) if losses else 0
    avg_R = total_pnl / RISK_PER_TRADE_USDT / n  # 平均每笔 R 倍数

    # max drawdown (按 equity curve)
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

    # per-setup breakdown (支持 v5 setup_label 自定义标签)
    per_setup = defaultdict(lambda: {'n': 0, 'wins': 0, 'pnl': 0.0})
    for t in trades:
        s = getattr(t.plan, 'setup_label', None) or t.plan.setup.value
        per_setup[s]['n'] += 1
        per_setup[s]['pnl'] += t.pnl_usdt
        if t.pnl_usdt > 0:
            per_setup[s]['wins'] += 1

    # exit reason breakdown
    exit_reasons = defaultdict(int)
    for t in trades:
        exit_reasons[t.exit_reason] += 1

    # 时间跨度
    days = (bars[-1].ts - bars[0].ts) / 86400000
    return {
        'period_days': days,
        'bars': len(bars),
        'detected': detected,
        'skipped_quality': skipped,
        'trades': n,
        'wins': len(wins),
        'losses': len(losses),
        'breakevens': len(breakevens),
        'win_rate_pct': len(wins) / n * 100 if n else 0,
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
    }


def render_summary(s: dict) -> str:
    if s['trades'] == 0:
        return f"无成交. 检测 {s['detected']} 个 setup, 拒绝 {s['skipped_quality']} 个."
    lines = [
        "════════════════════════ 回测报告 ════════════════════════",
        f"  时间跨度:    {s['period_days']:.1f} 天 ({s['bars']} bar)",
        f"  检测 setup:  {s['detected']}  (拒绝 {s['skipped_quality']} 不合质量)",
        f"  成交:        {s['trades']} 笔 (W{s['wins']} / L{s['losses']} / BE{s['breakevens']})",
        f"  胜率:        {s['win_rate_pct']:.1f}%",
        f"  总盈亏:      {s['total_pnl_usdt']:+.2f} USDT  ({s['total_return_pct']:+.2f}% on {TOTAL_CAPITAL_USDT:.0f} USDT)",
        f"  平均 R/笔:   {s['avg_R']:+.2f}R",
        f"  平均盈/亏:   +{s['avg_win_usdt']:.2f} / {s['avg_loss_usdt']:.2f} USDT",
        f"  Profit Fct:  {s['profit_factor']:.2f}",
        f"  Max DD:      {s['max_dd_usdt']:.2f} USDT ({s['max_dd_pct']:.2f}%)",
        "─" * 60,
        "  各 setup 表现:",
    ]
    for k, v in sorted(s['per_setup'].items(), key=lambda x: -x[1]['pnl']):
        wr = v['wins'] / v['n'] * 100 if v['n'] else 0
        lines.append(f"    {k:<28} n={v['n']:>3}  win={wr:>5.1f}%  P&L={v['pnl']:+.2f}U")
    lines.append("─" * 60)
    lines.append("  出场原因:")
    for k, v in sorted(s['exit_reasons'].items(), key=lambda x: -x[1]):
        lines.append(f"    {k:<14} {v:>3}")
    lines.append("═" * 60)
    return '\n'.join(lines)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--csv', required=True)
    p.add_argument('--tf', default='15m')
    p.add_argument('--symbol', default='BTC/USDT:USDT')
    p.add_argument('--warmup', type=int, default=60, help="预热 bar 数 (默认 60)")
    p.add_argument('--max-hold', type=int, default=96, help="最长持仓 bar 数 (15m × 96 = 24h)")
    p.add_argument('--t1-pct', type=float, default=50, help="T1 止盈仓位百分比")
    p.add_argument('--verbose', action='store_true', help="逐笔打印交易")
    p.add_argument('--out-csv', help="导出交易明细到 CSV")
    p.add_argument('--version', choices=['v1', 'v2', 'v3', 'v5'], default='v1', help="检测器版本 (v1=base, v2=filter, v3=dispatcher, v5=extended 7 setups)")
    p.add_argument('--risk-mode', choices=['fixed', 'percent'], default='fixed', help="fixed=40U固定, percent=1%×当前equity (复利)")
    p.add_argument('--risk-pct', type=float, default=0.01, help="percent 模式下的风险百分比 (默认 0.01=1%)")
    args = p.parse_args()

    print(f"[+] 读取 {args.csv}")
    bars = load_bars(args.csv)
    if not bars:
        print("无数据", file=sys.stderr)
        sys.exit(1)
    print(f"[+] {len(bars)} 根 bar  ({datetime.fromtimestamp(bars[0].ts/1000, tz=timezone.utc).strftime('%Y-%m-%d %H:%M')} → {datetime.fromtimestamp(bars[-1].ts/1000, tz=timezone.utc).strftime('%Y-%m-%d %H:%M')})")
    print(f"[+] 配置: 资金 {TOTAL_CAPITAL_USDT}U  风险/笔 {RISK_PER_TRADE_USDT}U  T1 平 {args.t1_pct}%  max_hold {args.max_hold} bar")
    print(f"[+] 开始回测...\n")

    s = run_backtest(bars, args.tf, args.symbol,
                     warmup=args.warmup, max_hold=args.max_hold,
                     t1_pct=args.t1_pct, verbose=args.verbose, version=args.version,
                     risk_mode=args.risk_mode, risk_pct=args.risk_pct)
    print()
    print(render_summary(s))

    if args.out_csv and s.get('trades_list'):
        with open(args.out_csv, 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['ts', 'setup', 'side', 'entry', 'stop', 't1', 't2', 'exit_price', 'exit_reason', 'bars_held', 'pnl_usdt'])
            for t in s['trades_list']:
                ts = datetime.fromtimestamp(t.plan.timestamp / 1000, tz=timezone.utc).isoformat()
                w.writerow([ts, t.plan.setup.value, t.plan.side, t.plan.entry, t.plan.stop,
                            t.plan.target1, t.plan.target2, t.exit_price, t.exit_reason,
                            t.bars_held, f'{t.pnl_usdt:.4f}'])
        print(f"\n[✓] 交易明细已导出 {args.out_csv}")


if __name__ == '__main__':
    main()

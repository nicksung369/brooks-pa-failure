# 完整回测结果 / Full Backtest Results

所有数据均来自 BTC/USDT 15m Binance 永续合约，risk = 40 USDT/笔，
total capital = 4000 USDT。

## 总览表

| 版本 | 入场形态数 | 区间 | Fee | 笔数 | 胜率 | 净 P&L | 平均 R | Max DD |
|---|---|---|---|---|---|---|---|---|
| V6 | 2 | 30d | ❌ | 15 | 33.3% | +111 USDT (+2.8%) | +0.186R | 4.2% |
| V6 | 2 | 360d | ❌ | 248 | 27.4% | **+1826 USDT (+45.7%)** | +0.184R | 11.5% |
| V7 | 3 | 360d | ❌ | 434 | 24.2% | **+2429 USDT (+60.7%)** | +0.140R | 15.3% |
| V7 | 3 | 360d | ✅ | 434 | 24.2% | **−2363 USDT (−59.1%)** | −0.136R | 61.9% |
| V8 strict | 3 | 360d USDT | ✅ | — | — | **+9%** | — | — |
| V8 strict | 3 | 360d USDC | ✅ | — | — | −6% | — | — |
| V8 strict | 3 | 2y | ✅ | — | — | **−37%** | — | — |
| V9.5 | 25 | 30d (+LLM) | ✅ | 7 | 14.3% | −91 USDT (−2.3%) | −0.327R | 3.2% |
| V9.5 | 25 | 180d | ✅ | 258 | 35.7% | **−905 USDT (−22.6%)** | −0.088R | 33.2% |
| V9.5 | 25 | 360d | ✅ | 499 | 33.7% | **−3521 USDT (−88.0%)** | −0.176R | 100.2% |
| V9.5 | 25 | 2y | ✅ | 1109 | 32.1% | **−8431 USDT (−210.8%)** | −0.190R | 216.9% |

## V9.5 2y 各 setup 拆分

完整 25 个入场形态在 2 年 BTC/USDT 上的表现（按笔数排序）:

### 亏损主力（合计 −9000 USDT）

| Setup | 触发 | 胜率 | P&L |
|---|---|---|---|
| Tight TR Fade | 340 | 30.0% | **−4167 USDT** |
| Failed BO + Reversal (V9) | 168 | 28.0% | **−2370** |
| H2 / L2 (PB count) | 151 | 30.5% | −802 |
| ii Reversal at Extreme | 52 | 28.8% | −350 |
| Trapped Traders → Reverse | 28 | 28.6% | −354 |
| MA Gap Bar Pullback | 12 | 25% | −257 |
| 2 Failed Attempts → Reversal | 179 | 40.2% | −226 |
| Breakout Pullback (V9) | 13 | 23.1% | −187 |
| Double Bottom Pullback | 7 | 28.6% | −137 |
| LL DB / HH DT (Failed Leg) | 3 | 0% | −122 |
| Double Top Bear Flag | 6 | 17% | −84 |
| Final Flag Reversal | 1 | 0% | −44 |
| Three Pushes Pullback | 4 | 25% | −36 |
| Wedge Reversal (V9) | 1 | 0% | −20 |
| Major Trend Reversal (V9) | 1 | 0% | 0 |

### 正贡献（合计 +725 USDT）

| Setup | 触发 | 胜率 | P&L |
|---|---|---|---|
| Outside Bar Continuation | 83 | 39.8% | **+411** |
| Climactic Reversal | 4 | 75% | +156 |
| HTF Final Reversal | 13 | 38.5% | +107 |
| Spike-Channel PB to EMA | 40 | 35% | +42 |
| HL DB / LH DT in Trend | 3 | 33% | +10 |

**最大正贡献只有 +411，最大负贡献 −4167。任何反向操作都不能解决问题（fee 对称）。**

## V7 对比 V9.5: 同 setup 命运

| Setup | V7 360d (有 fee) | V9.5 2y |
|---|---|---|
| **Wedge Reversal** | n=106 win 33% **+258 USDT** | n=1 win 0% −20 USDT |
| **Failed BO + Reversal** | n=36 win 25% **+457 USDT** | n=168 win 28% **−2370 USDT** |
| **Breakout Pullback** | n=292 win 20.9% **−3079 USDT** | n=13 win 23.1% −187 USDT |

V7 的"alpha"主力（Wedge Reversal）在 V9.5 几乎不触发了。
V9.5 的最大亏损（Failed BO + Reversal）在 V7 是赚钱的。
**说明同样名字的 setup，触发条件细节决定一切，没有形态本身的稳定 edge。**

## 完整原始日志

见 [`../results/`](../results/):

- [v9_btc_usdt_180d.log](../results/v9_btc_usdt_180d.log) — V9.5 180d
- [v9_btc_usdt_360d.log](../results/v9_btc_usdt_360d.log) — V9.5 360d
- [v9_btc_usdt_2y.log](../results/v9_btc_usdt_2y.log) — V9.5 2y（最长样本）
- [v9_btc_30d_llm.log](../results/v9_btc_30d_llm.log) — V9.5 + LLM judge
- [bt_v7_btc.log](../results/bt_v7_btc.log) — V7 360d (no fee)
- [bt_v7fee_btc.log](../results/bt_v7fee_btc.log) — V7 360d (with fee)
- [bt_lite360_btc.log](../results/bt_lite360_btc.log) — V6 360d (no fee, baseline)

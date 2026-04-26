# 5 Universal Lessons / 5 条普适教训

详细论证版本（thread 是浓缩版）。每条配代码 / 数据指引。

---

## 教训 1: 任何回测先看带不带手续费

### 证据

V7 系统（3 个入场形态: Wedge Reversal / Failed BO / Breakout Pullback），相同代码、相同 360 天 BTC/USDT 15m 数据:

| 配置 | 总盈亏 | 胜率 | 平均 R/笔 |
|---|---|---|---|
| **不带手续费** | **+2429 USDT (+60.7%)** | 24.2% | +0.140R |
| **0.04% maker + 0.01% slip = 0.10% 来回** | **−2363 USDT (−59.1%)** | 24.2% | −0.136R |

**差距 = 4792 USDT = 120 个百分点。**

### 为什么

V7 平均盈 +132 / 平均亏 −39 USDT，正向 R 约 +0.140R/笔。
单笔 fee = `0.10% × notional`，在 risk=40U 下 stop_dist 通常 0.5%-1.5%，
notional ≈ 2700-8000U，per-trade fee ≈ 2.7-8 USDT，
平均 ≈ 0.10R-0.20R per trade。

**Fee 占用 alpha 的 70-100%**。

### 复现

```bash
python3 src/brooks_backtest_v7.py --csv data/btc_15m_180d.csv --symbol BTC/USDT --no-cost
python3 src/brooks_backtest_v7.py --csv data/btc_15m_180d.csv --symbol BTC/USDT
# 第二次默认带 fee 0.04% + slip 0.01%
```

参考日志: [results/bt_v7_btc.log](../results/bt_v7_btc.log)（无 fee）vs [results/bt_v7fee_btc.log](../results/bt_v7fee_btc.log)（有 fee）。

---

## 教训 2: 加入场形态越多越要警觉

### 证据

| 版本 | 入场形态数 | 360d 带 fee P&L |
|---|---|---|
| V6 | 2 | **+45.7%** |
| V7 | 3 | **+60.7%（无 fee）** / **−59.1%（有 fee）** |
| V8 strict | 3 | +9% (BTC USDT) / −6% (BTC USDC) / −37% (2y) |
| V9.0 | 11 | 大幅下行 |
| V9.5 | 25 | **−88.0%** |

直觉是"多 setup = 多机会"，实际:
1. **更多 setup = 更多 false positive**，每个 setup 在某段历史看着好但在另一段就反向
2. **detector 之间互相抢触发**，priority 排序高的拿到机会，但 priority 是凭直觉拍的
3. **过滤器负载**：越多 filter 看似严格，实际是把幸存的几个信号都筛成噪声

### 为什么这是"看似改进的过拟合"

每加一个 setup，回测 P&L 通常会上升一点（过拟合到训练样本）。但 OOS 上崩。
V9.5 在 30d 只 −2.3%，180d −22.6%，360d −88.0%，2y −210.8%。
**单调下降 = 没有真信号，只有过拟合到尾部少量样本的噪声。**

### 复现

```bash
python3 src/brooks_backtest_v9.py --csv data/btc_15m_30d.csv  --symbol BTC/USDT --tf 15m
python3 src/brooks_backtest_v9.py --csv data/btc_15m_180d.csv --symbol BTC/USDT --tf 15m
# (跑更长样本需要自己下载 360d / 2y 数据)
```

参考日志: [results/v9_btc_usdt_180d.log](../results/v9_btc_usdt_180d.log) / [v9_btc_usdt_360d.log](../results/v9_btc_usdt_360d.log) / [v9_btc_usdt_2y.log](../results/v9_btc_usdt_2y.log)。

---

## 教训 3: 样本越大越亏 = 过拟合，不是运气

### 证据

V9.5 同一份代码、同 BTC/USDT 15m，不同样本长度:

```
30 天:   −2.3%
180 天:  −22.6%
360 天:  −88.0%
2 年:   −210.8%
```

**单调下降。** 如果 V9.5 真有 edge，至少应该有一段样本是正的（哪怕牛市/熊市偏好）。
全部为负且越长越糟 = 没有正期望值。

### 怎么诊断

跑你的策略在三个不重叠区间（如 2024H1 / 2024H2 / 2025H1），如果:
- 三段都正且分布相似 → 可能有 edge
- 一段正两段负 → 偶然
- 三段都负 → 过拟合 / 设计错

### 复现

跑长度递增的回测，画 P&L vs 样本长度:

```bash
for csv in data/btc_15m_30d.csv data/btc_15m_180d.csv; do
  python3 src/brooks_backtest_v9.py --csv $csv --symbol BTC/USDT --tf 15m \
    | grep "总盈亏"
done
```

---

## 教训 4: 同入场形态不同区间反向 = 抓的是噪声

### 证据

「楔形反转」这一个 setup:

| 版本 | 区间 | 触发次数 | 胜率 | 总盈亏 |
|---|---|---|---|---|
| V7 | 360 天 | **106 次** | 33% | **+1143 USDT** |
| V9.5 | 2 年 | **1 次** | 0% | **−20 USDT** |

V7 看似 alpha 主力，V9.5 同形态几乎不触发了。
原因: V9.5 给楔形反转加了"必须有 climax + TL break + 2nd entry"等硬条件，
把可触发样本从 106 → 1。

如果楔形反转是真信号，加严条件应该让胜率从 33% 上升（保留高质量的）。
实际是直接消失。**说明 V7 那 106 次里赢的 35 次是几何巧合，不是 PA 真信号。**

### 怎么诊断

如果你的策略一个 setup 在 A 区间巨赚 / B 区间巨亏，**先怀疑你抓的不是 setup 而是行情周期**。

### 复现

读 [results/bt_v7_btc.log](../results/bt_v7_btc.log) 的 `Wedge Reversal` 行，对比
[results/v9_btc_usdt_2y.log](../results/v9_btc_usdt_2y.log) 的同名 setup 行。

---

## 教训 5: 纯文字喂 LLM ≠ 价格行为

### 证据

V9.5 + LLM 嫁接（GPT-5.4-mini，输入 = 30 根 K 线 OHLCV 文本表 + setup 名 + day type + AI direction）:

- 30 天测试，71 个候选 → LLM 拒了 64 个（90% 拒绝率）
- 剩 7 笔 → 胜率 **14.3%**
- 比骰子（50%）还差

### 为什么

Brooks 实际工作方式:
1. 看完整 chart（不止 30 bar）
2. 看 HTF（高级别框架）
3. 读 wick / 影线 / bar overlap / climax
4. 综合 trend day type / 当前情绪
5. tape reading: 这个 H2 出现在拥挤 TR 里 vs 强势 trend 里 → 完全不同信号

文本 OHLCV 表只保留了 (1) 的简化版，丢掉 (2)(3)(4)(5)。
**信息损失 ≈ 80%**。LLM 在残缺信息上做不出 PA edge 不奇怪。

### 怎么救?

如果非要走 LLM 路线:
- 用 vision model（GPT-4V / Gemini Pro Vision）+ chart 截图
- 加 HTF context（比如 1h + 4h 同时给）
- 标注 swing high/low / EMA / ATR / climax 位置
- 用更大模型（不要省 cost 用 mini）

我没继续走这条路（estimated 1 周工作量 + 还是可能失败），所以本仓库到此为止。

### 复现

```bash
export LLM_BASE_URL="https://api.openai.com/v1"
export LLM_API_KEY="sk-..."
python3 src/brooks_backtest_v9.py --csv data/btc_15m_30d.csv --symbol BTC/USDT --tf 15m \
    --llm-judge --llm-model gpt-4o-mini --llm-cache .llm_cache.json
```

参考: [results/v9_btc_30d_llm.log](../results/v9_btc_30d_llm.log)（文本版，−2.3% / 14.3% win）。

---

## Bottom line

```
不能机械化的不是 Brooks。
不能机械化的是「看图判断」这件事本身。
机械化能做的是 1) 趋势跟随 2) 套利 3) 做市。
Brooks PA 不在这三类里。
```

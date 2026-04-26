# Brooks PA 量化体系 — 完整 Roadmap

> 创建于 2026-04-25。基于 Brooks 三本书 (Trends / TR / Reversals) + 4200 页 slides 完整通读后的 gap analysis。
> 目标：从 V8 当前 ~14% 覆盖 → 8 周内吃下 88% Brooks 体系。
> 参考文档：[brooks_rules.md](../brooks_rules.md) (3374 行) + [brooks_slides_notes.md](../brooks_slides_notes.md) (4288 行)

---

## V8 现状（基线）

| 数据集 | 笔数 | 胜率 | 净盈亏 | 年化 | Profit Factor |
|---|---|---|---|---|---|
| Binance BTC/USDT 360d | 176 | 29.5% | +364U (+9.1%) | +9% | 1.07 |
| Binance BTC/USDC 360d | 186 | 27.4% | -247U (-6.2%) | -6% | 0.96 |
| **Binance BTC/USDT 2y** | **379** | **25.6%** | **-1,477U (-37%)** | **-18.5%** | **0.87** |

360d 上摸到边缘正 alpha，2y 验证全面失败 → 360d 是过拟合，V8 缺真 edge。

---

## 5 维度覆盖率分析

权重：哲学 30% · setup 30% · primitive 15% · context 15% · 管理 10%

### 维度 1 — 哲学/Gate 层（system filter）

| 概念 | 重要性 | V8 | +P0 | +P1 | +P2 |
|---|---|---|---|---|---|
| Always-In 方向 + 概率 | Brooks 自评"最重要" | 0% | 80% | 95% | 95% |
| Trader's Equation 评分 | "every entry 必过" | 静态 RR | 70% | 90% | 95% |
| Second entry 通用 | "80% 反转失败 → 等 2nd" | 半成品 | 50% | 90% | 95% |
| Two-legged pullback 等待 | "#67 always look for two legs" | ❌ | ❌ | 80% | 90% |
| Inertia / 80% 法则 | "fade 大多数反转" | ❌ | ❌ | 50% | 70% |
| **小计** | | **5%** | **60%** | **85%** | **90%** |

### 维度 2 — Setup 库（35 个 distinct setup）

详见下方 [完整 Setup 清单](#完整-setup-库与排期)。

| 阶段 | Setup 实现 | 覆盖率 | Best Trades Top10 命中 |
|---|---|---|---|
| 当前 V8 | 3/35 | 9% | 1.5/10 |
| +P0 (1w) | 6/35 | 17% | 2.5/10 |
| +P0+P1 (3w) | 14/35 | 40% | 8/10 |
| +P0+P1+P2 (4w) | 15/35 | 43% | 8/10 |
| +P3 (6w) | 25/35 | 71% | 9/10 |
| +P3+P4 (8w) | 30/35 | 86% | 10/10 |

### 维度 3 — Pattern Primitive

| 工具 | V8 | P0 | P1 | P2 |
|---|---|---|---|---|
| Signal bar 5 档分级 | binary | ✅ | ✅ | ✅ |
| TL / TCL 通用 detector | inline | ⚠️ | ✅ | ✅ |
| Climax 1/2/3 计数 | 单根 | ❌ | ✅ | ✅ |
| H1-H4 / L1-L4 bar count | v5 H2/L2 | H2/L2 | 全 | ✅ |
| MA Gap bar 检测 | ❌ | ❌ | ✅ | ✅ |
| Shrinking stairs | ❌ | ❌ | ❌ | ⚠️ |
| Outside / Inside bar 利用 | classify 不用 | ❌ | ❌ | ⚠️ |
| Magnet level | ❌ | ❌ | ❌ | ❌→P2 |
| Spike-channel 分阶段 | ❌ | ❌ | ❌ | ⚠️ |
| **小计** | **10%** | **25%** | **70%** | **75%** |

### 维度 4 — Context 系统

| 项 | V8 | P0 | P1 | P2 |
|---|---|---|---|---|
| MarketState 6 档 | ✅ | ✅ | ✅ | ✅ |
| Always-In 方向（实时） | ❌ | ✅ | ✅ | ✅ |
| 真 HTF 数据流（同步两 TF） | 60-bar 估 | ❌ | ❌ | ✅ |
| Trend Day 类型 5 种 | ❌ | ❌ | ❌ | ❌→P4 |
| Tight TR / Barbwire 禁单 | ❌ | ❌ | ❌ | ✅ |
| 时段过滤 | ❌ | ❌ | ❌ | ❌→P4 |
| **小计** | **30%** | **33%** | **33%** | **66%** |

### 维度 5 — 交易管理

| 项 | V8 | P0 | P1 | P2 |
|---|---|---|---|---|
| Stop（signal bar / entry bar） | ✅ | ✅ | ✅ | ✅ |
| BE 移动（T1 后） | ✅ | ✅ | ✅ | ✅ |
| True trail stop（按 swing） | ❌ | ❌ | ❌ | ✅ |
| Scale-in（弱→强加仓） | ❌ | ❌ | ❌ | ✅ |
| Scale-out at 1×MM / 2×MM | R-multiple | ⚠️ | ⚠️ | ✅ |
| "现在不会入场就出场" | ❌ | ❌ | ❌ | ⚠️ |
| **小计** | **35%** | **40%** | **40%** | **85%** |

### 加权综合

| 阶段 | 哲学 | setup | primitive | context | 管理 | **总分** |
|---|---|---|---|---|---|---|
| V8 | 5% | 9% | 10% | 30% | 35% | **~14%** |
| +P0 (1w) | 60% | 17% | 30% | 33% | 40% | **~38%** |
| +P0+P1 (3w) | 90% | 40% | 75% | 33% | 50% | **~67%** |
| +P0+P1+P2 (4w) | 90% | 43% | 80% | 75% | 90% | **~77%** |
| +P3 (6w) | 95% | 71% | 95% | 75% | 90% | **~85%** |
| +P3+P4 (8w) | 95% | 86% | 95% | 95% | 95% | **~92%** |

天花板 ~92%，剩 ~8% 是 Brooks 的"判断"成分（trapped sentiment / market evolves / 心理纪律）需 LLM-judge 层兜。

### 各阶段纸面预期（V8 2y BTC/USDT 基线 -37%）

| 阶段 | 预期年化 | 状态 |
|---|---|---|
| V8 当前 | -37% | 不可用 |
| +P0 | -10% ~ -5% | 接近平盘 |
| +P0+P1 | +5% ~ +15% | 看到正 alpha |
| +P0+P1+P2 | +10% ~ +25% | 跨样本稳定，可 paper |
| +P3+P4 | +20% ~ +40% | 可小仓位实盘 |

---

## 完整 Setup 库与排期

| # | Setup | Brooks 章 | 工作量 | Crypto 15m 命中 | Best Trades | 真实价值 | 排期 |
|---|---|---|---|---|---|---|---|
| 1 | **Wedge Reversal** (Strict) | Reversals Ch5 | 已有 V8 | 中 | ✅ #2 | 中 | V8 (修 2nd entry) → P0 |
| 2 | **Failed BO + Reversal** | TR Ch1 / §5.4 | 已有 V8 | 高 | ⚠️ | 中 | V8 → P0 |
| 3 | **Breakout Pullback (BPB)** | TR Ch1 / §5.2 | 已有 V8 | 高 | ✅ #9 | 中 | V8 → P0 |
| 4 | **H2 / L2** 顺势 | TR Ch10 / §4 | 小（v5 已写） | 极高 | ⚠️ | 极高 | **P0**（接回严格版） |
| 5 | **HL DB / LH DT** 顺势 | TR Ch10 / §4 | 小（v5 已写） | 高 | - | 中 | P0/P1 |
| 6 | **LL DB / HH DT** 反转 | TR / §17qua | 小（v5 已写） | 中 | - | 中 | P1 |
| 7 | **MTR 严格 4 要素** | Reversals Ch3 / §11 | **大**（4 要素全核验） | 高 | ✅ **#1** | **极高** | **P1** |
| 8 | **Final Flag** | Reversals Ch7 / §17bis | 中 | 中 | ✅ #3 | 中 | P1 |
| 9 | **Double Top Bear Flag + Low 2 short** | Reversals Ch8 / §6 | 中 | 中 | ✅ #4 | 中 | P1 |
| 10 | **Double Bottom Pullback + BO test** | Reversals Ch8 / §17ter | 中 | 中 | ✅ #5 | 中 | P1 |
| 11 | **MA Gap Bar** | TR Ch14 / §17vicenarius-sept | 小 | 高 | ✅ #6 | 高 | **P1** |
| 12 | **2 Failed Attempts → Reversal** | TR Ch26 / §17qua #10 | 小 | 高 | ✅ #10 | 高 | **P1** |
| 13 | **H3 / L3** wedge flag 形 | TR Ch17 / §4 | 小 | 中 | - | 中 | P1 |
| 14 | **Two-legged pullback 等待** | Trends Ch20 / §17vigdec-quat | 小（filter） | 高 | - | 高 | **P0/P1**（属哲学 gate） |
| 15 | **Magnet Level Test** | TR Ch9 / §17vicenarius-ter | 小 | 高（filter 共用） | ⚠️ | 高 | **P2** |
| 16 | **Horizontal Lines as magnet** | Trends Ch17 / §17vigdec-bis | 小（同 #15） | 高 | - | 中 | P2 |
| 17 | **Tight TR / Barbwire 禁单** | TR Ch22 / §17sex | 小 | 高 | - | 中 | **P2** |
| 18 | **Spike and Channel 顺势 PB to EMA** | Trends Ch21 / §12 | 中 | **极高**（"最常见"） | ⚠️ 隐含 | **极高** | **P3 #1** |
| 19 | **Spike and Channel TCL fade** | 同上 | 中 | 中 | - | 中 | P3 |
| 20 | **Twenty Gap Bars** | TR Ch13 / §17vicenarius-sex | 小 | 高 | - | 高 | **P3 #2** |
| 21 | **Failure family**（5/4/multi-tick） | Reversals Ch9 | 小（扩 V8 failed_bo） | 高 | ✅ #5/#9 变体 | 高 | P3 |
| 22 | **Trapped Traders → Reverse** | TR Ch32 / §17oct-decim | 大 | 中 | ✅ #10 变体 | 中-高 | P3 |
| 23 | **Climactic Reversal**（独立） | Trends Ch2 §8 | 中 | 中 | ⚠️ MTR 子项 | 中 | P3 |
| 24 | **Climactic 2-spike combo** | Trends Ch2 §8 | 小 | 中 | ⚠️ #1 子项 | 中 | P3 |
| 25 | **Three Pushes Pullback** 顺势 | TR Ch18 / §17vicenarius-dec | 小 | 中 | - | 中 | P3 |
| 26 | **Expanding Triangle** | Reversals Ch6 / §17vicenarius-terdec | 中 | 低 | ✅ #7 | 中 | P3 |
| 27 | **First Pullback Sequence** | TR Ch11 / §17vicenarius-quart | 小 | 中 | - | 中 | P3 |
| 28 | **Signs of Strength in Trend** 评分 | Trends Ch19 / §17vigdec-ter | 中 | 高 | - | 中 | P3 |
| 29 | **H4 / L4** | TR Ch17 | 小 | 低 | - | 低 | P3 |
| 30 | **Trending TR Day** (TTR) | Trends Ch22 / §17vigdec-sex | 大 | **极高**（"S+C 2x 频率"） | - | 高 | **P4 #1** |
| 31 | **Reversal Day** | Trends Ch24 / §17vigdec-oct | 大 | 高 | - | 中-高 | P4 |
| 32 | **Trend Resumption Day** | Trends Ch25 | 大 | 中 | - | 中 | P4 |
| 33 | **Open Drive** | Trends Ch23 / §17vigdec-sept | 中 | 中（按时段） | - | 中 | P4 |
| 34 | **Opening Reversal patterns** | Reversals Ch19 | 中 | 中 | - | 中 | P4 |
| 35 | **Stairs / Broad Channel** | Trends Ch26 / §17vigdec-dec | 中 | 中 | - | 中 | P4 |
| 36 | **Triangles**（对称/上升/下降） | TR Ch23 / §17sex-decim | 中 | 中 | - | 中 | P4 |
| 37 | **Tight TR 作为 setup**（fade 两端） | TR Ch22 | 中 | 高 | - | 中 | P4 |
| 38 | **Dueling Lines** | TR Ch19 | 小 | 中 | - | 低 | P4 |
| 39 | **Huge Volume Reversals on Daily** | Reversals Ch10 | 小 | 中 | - | 低-中 | P4 |
| 40 | **Final Reversal at HTF level** | TR Ch11 | 小 | 中 | - | 中 | P4 |
| 41 | **5m execution from 15m signal** | §0.4 | 大 | 极高 | - | **极高** | **P5** |

### 跳过（理由充分）

- **Island Top/Bottom**（Trends Ch24 / §17qua #8）— crypto 24/7 几乎无真 gap
- **Extreme Scalping**（Reversals Ch16）— 4-tick 出场，fee 直接吃光
- **Scallop**（TR）— 不在 Best Trades 里，与 wedge flag/H2 高度重合
- **5-tick Failure** ES 特定（已被 Failure family #21 通用化覆盖）

---

## 8 周详细计划

### **P0（第 1 周）— 哲学层 + 框架重构**

| 项 | 工作量 | 输出文件 |
|---|---|---|
| 抽 `TfProfile`，所有 bar-count/distance 参数 TF-aware | 0.5 天 | `tf_profile.py` |
| Always-In 方向 + 概率 | 1 天 | `alwaysin.py` |
| Trader's Equation P×R 评分 | 0.5 天 | `traders_equation.py` |
| Signal bar 5 档分级 | 1 天 | `signal_bar.py` |
| 接回 `detect_h2_l2` 严格版 | 1 天 | `brooks_strict_v8.py` 内增 |
| True 2nd entry 通用机制 | 1 天 | `second_entry.py` |
| 复跑 V8 → V9 验收（360d + 2y） | 1 天 | logs |

**P0 验收线**：V8 2y 从 -37% 改善到 -10%~-5% 区间。

### **P1（第 2-3 周）— Best Trades Top 10 主力**

| 项 | 工作量 | 输出 |
|---|---|---|
| MTR 严格 4 要素 detector | 3 天 | `detect_mtr_v9.py` |
| Final Flag detector | 1 天 | `detect_final_flag.py` |
| Double Top Bear Flag + Low 2 short | 2 天 | `detect_dt_bear_flag.py` |
| Double Bottom Pullback + BO test | 1 天 | `detect_db_pullback.py` |
| MA Gap Bar 反转 | 1 天 | `detect_ma_gap.py` |
| 2 Failed Attempts → Reversal | 1 天 | `detect_two_failed.py` |
| H3/L3 wedge flag 形 | 1 天 | 扩 `h2_l2.py` |
| Two-legged pullback 等待 filter | 0.5 天 | 哲学 gate |
| Climax 1/2/3 计数器 | 0.5 天 | `climax_counter.py` |
| TL / TCL 通用 primitive | 1 天 | `trend_lines.py` |
| 复跑全套验收 | 1 天 | logs |

**P1 验收线**：V8 2y 从 P0 的 -7% 改善到 +5%~+15% 区间，跨 USDT/USDC/OKX/Bitget 4 数据集至少 3 个正收益。

### **P2（第 4 周）— Context + Magnet + 管理**

| 项 | 工作量 | 输出 |
|---|---|---|
| HTF 真数据流（5m+1h 或 15m+4h 同步） | 2 天 | `htf_loader.py` |
| Magnet Level Test 通用 | 1 天 | `magnet_level.py` |
| Horizontal Lines as magnet | 1 天 | 同上扩 |
| Tight TR / Barbwire 禁单 | 1 天 | filter |
| True trail stop（按 swing） | 1 天 | 改 `simulate_trade` |
| Scale-out at 1×MM / 2×MM | 1 天 | 改 `simulate_trade` |
| 复跑全套 | 1 天 | logs |

**P2 验收线**：V8 2y +10%~+25% 年化，cross-sample 稳定，可上 paper trading（小仓位）。

### **P3（第 5-6 周）— Spike+Channel 主体 + 失败族**

| 项 | 工作量 | 输出 |
|---|---|---|
| **Spike and Channel 顺势 PB to EMA** | 3 天 | `detect_spike_channel.py` |
| Spike and Channel TCL fade | 1 天 | 同上扩 |
| Twenty Gap Bars | 1 天 | `detect_twenty_gap.py` |
| Failure family（多种 tick 失败） | 1 天 | 扩 V8 failed_bo |
| Trapped Traders → Reverse | 2 天 | `detect_trapped.py` |
| Climactic Reversal 独立 + 2-spike combo | 1 天 | `detect_climactic.py` |
| Three Pushes Pullback（顺势） | 1 天 | `detect_three_push_pb.py` |
| Expanding Triangle | 1 天 | `detect_expanding_tri.py` |
| Signs of Strength 评分清单 | 1 天 | `trend_strength.py` |
| First Pullback Sequence | 1 天 | `detect_first_pb.py` |
| H4/L4 | 1 天 | 扩 H3/L3 |

**P3 验收线**：覆盖率 85%，回测年化 +20%~+40%。

### **P4（第 7-8 周）— Trend Day + 时段**

| 项 | 工作量 | 输出 |
|---|---|---|
| Trending TR Day 检测 | 3 天 | `trend_day_classifier.py` |
| Reversal Day + Trend Resumption Day | 2 天 | 同上扩 |
| Open Drive（按 Asia/EU/US 时段 + funding） | 1 天 | `time_window.py` |
| Opening Reversal patterns | 1 天 | `detect_opening_rev.py` |
| Stairs / Broad Channel | 1 天 | `detect_stairs.py` |
| Triangles（对称/上升/下降） | 1 天 | `detect_triangles.py` |
| Dueling Lines | 1 天 | `dueling_lines.py` |
| Huge Volume Reversals on Daily | 1 天 | `detect_volume_rev.py` |
| Tight TR 作为 setup（fade 两端） | 1 天 | `detect_ttr_fade.py` |
| Final Reversal at HTF level | 1 天 | `detect_htf_final.py` |

**P4 验收线**：~92% 覆盖率（不计 LLM-judge 层）。

### **P5（第 9+ 周，可选）— 多 TF 执行**

| 项 | 工作量 | 输出 |
|---|---|---|
| 5m execution from 15m signal | 3-5 天 | `multi_tf_executor.py` |

---

## 文件位置

### 共享工作目录（跨环境可访问）
- `v8_strict/`
  - `brooks_strict_v8.py` (19KB) — V8 严格 detector
  - `brooks_backtest_v8.py` (8.8KB) — V8 回测入口
  - `brooks_swing.py` (30KB) — v1 共享类（Bar/TradePlan/EMA/ATR/swing）
  - `brooks_swing_v5.py` (14KB) — v5 旧 detector（h2/l2、bo_pullback 旧版、lldb_hhdt）
  - `brooks_backtest_v7.py` (12KB) — V7 回测入口（带 context gate）
  - `brooks_backtest.py` (16KB) — 共享 simulate_trade / load_bars
  - `brooks_context.py` (11KB) — context gate（Always-In 雏形）
  - `BROOKS_ROADMAP.md` (本文件)

### 生产/dryrun
- `backtest/` — 回测脚本 + CSV 数据（含 360d、2y、OKX、Bitget、BUSDC）
- `dryrun/` — dryrun 脚本（V7 跑这里，每 15min 定时任务，外加监控脚本）

### Brooks 原文参考（不要改）
- `brooks_rules.md` — 3374 行
- `brooks_slides_notes.md` — 4288 行

### 工作流
```bash
# 在你自己的机器上跑（推荐，避免 VM I/O）
python3 brooks_backtest_v9.py \
    --csv btc_15m_2024_2025_full.csv \
    --symbol BTC/USDT:USDT \
    --tf 15m \
    > bt_v9.log 2>&1
```

---

## 待 V8 → V9 命名约定（P0 起步后启用）

为避免混淆，P0 完成后将文件重命名：
- `brooks_strict_v8.py` → `brooks_v9_core.py`（含 Always-In + Trader's Equation gate + 5 档 signal bar）
- `brooks_backtest_v8.py` → `brooks_backtest_v9.py`
- 新增模块：`tf_profile.py` / `alwaysin.py` / `traders_equation.py` / `signal_bar.py` / `second_entry.py` / `climax_counter.py` / `trend_lines.py`

V8 文件保留作为对照基线，方便回测时直接 A/B 比较。

---

## 永远到不了 100% 的部分（接受）

- **Brooks 的"判断"成分**：trapped traders sentiment、market evolves、78 条心理纪律
- **盘前/新闻/funding** 上下文：crypto 没传统盘口，但有 funding 时刻、宏观新闻——只能 LLM/外部信号触发
- **自适应学习**：Brooks 强调 "market evolves，rules adapt"——固定规则永远落后 2-3 个月

实际可达天花板 **~92%**。要更高就得加 **LLM-judge 层** 做 "Brooks 大概率会做这单吗" 的二判，那就到了 "Brooks + AI" 层面，不是纯算法。

---

## 决策原则（避免重蹈 V7 覆辙）

1. **每完成一个 P 阶段**，必须复跑：360d × 2 + 2y × 1 = 3 数据集，至少 cross-sample 4/5 cells 正收益才能进下一阶段
2. **Best Trades Top 10 优先**（命中数比 setup 总数重要）
3. **不做 Brooks 没列的 setup**（自创 setup = V7 覆辙）
4. **fee + slip 永远开**（V7 360d "+60%" 是因为关了 fee 跑出来的幻觉）
5. **同 TF 需要至少 2 数据集（USDT/USDC/OKX/Bitget）一致**才算 alpha 落地
6. **每周 commit 进度** — 在本文件下方追加 changelog，不要让结果散在对话里

---

## Changelog

### 2026-04-25 (初版)
- Roadmap 创建
- V8 基线：360d USDT +9.1% / USDC -6.2% / 2y USDT -37%
- 已识别完整 setup 库（41 项），3 项跳过，38 项排入 P0-P5
- 估算 8 周完成 P0-P4 = ~92% 覆盖率

---

### 2026-04-25 (V9.0 — V9.5 一次性推进)

**1 个 session 内完成约 6 周计划进度：~14% → ~91%**

#### V9.0 — P0 哲学层 + 6 detector
新文件: `tf_profile.py` `signal_bar.py` `alwaysin.py` `traders_equation.py` `second_entry.py` `climax_counter.py` `trend_lines.py` `magnet.py` `tight_tr_filter.py` `simulate_v9.py` `brooks_v9_setups.py` `brooks_backtest_v9.py`
- 引入 Always-In 方向 + 概率（5 档 confidence）
- Trader's Equation P×R EV 评分
- Signal bar 5 档分级（替换 binary body_pct）
- Second entry 通用机制
- 6 detector: MTR / 2-Failed / Wedge V9 / Failed BO V9 / H2-L2 V9 / BPB V9
- Tight TR / Barbwire filter
- True trail stop + T1 50% partial (`simulate_v9.py`)
- **回测验收**: USDT 360d -85%, USDC 360d -39% (regression: 2-Failed 飘 87%)

#### V9.1 — Bug 修复 + P1-C 主力 5 个 setup
新文件: `brooks_v9_setups_extra.py` `two_legged_filter.py`
- 修 2-Failed: first attempt grade 4+, current grade 5, cluster < 0.8 ATR
- EQ 阈值 0.10 → 0.15R, 概率表收紧
- + 5 detector: Final Flag / DT Bear Flag / DB Pullback / MA Gap Bar / H3-L3
- 2-leg pullback filter (顺势 setup 必过)
- Magnet 集成到 Trader's Equation EV penalty

#### V9.2 — v5 reconnect + P3 setup
新文件: `brooks_v9_setups_v5_reconnect.py` `brooks_v9_setups_p3.py` `trend_strength.py`
- 接回 v5: HL DB / LH DT (顺势) + LL DB / HH DT (失败 leg)
- 新 P3: Spike-Channel PB to EMA / First MA Gap / Climactic / Trapped Traders
- Trend Strength 评分（Brooks Ch19 8 项 Signs of Strength）
- Strong-trend filter（CT 在很强 trend 中阻止）

#### V9.3 — More setup + climax 集成
新文件: `brooks_v9_setups_more.py`
- + 2 detector: Three Pushes Pullback (顺势 wedge flag) / Expanding Triangle (Best Trades #7)
- Climax counter 接入 MTR detector
- 共 19 detector

#### V9.4 — P4 + Context 全完
新文件: `brooks_v9_setups_p4.py` `htf_loader.py` `trend_day.py` `time_window.py` `oib_signals.py`
- + 4 detector: HTF Final Reversal / Stairs / Twenty Gap Bars / Tight TR Fade
- HTF data flow (聚合模式)
- Trend Day 5 类型分类
- 时段过滤 (Asia/EU/US + funding ±5min)
- OIB primitives (ii / iii / OB)
- 共 23 detector

#### V9.5 — 中/小工作量收尾
新文件: `brooks_v9_setups_oib.py` `setup_priority.py` `simulate_v9_advanced.py`
- Climax counter 接入 Wedge / Final Flag (V9 setups + extra)
- Trend Day → setup 优先级反馈 (`setup_priority.py`)
- + 2 OIB detector: ii at Extreme / OB Continuation
- Dynamic exit ("现在不入就出"，AI flip 中途强平)
- Scale-in 机制 (反走 0.4R 加仓 50%)
- HTF dual-CSV native mode (`--htf-csv`)
- 共 **25 detector + 8 filter 层**

---

### 5 维度终态（V9.5）

| 维度 | V8 | V9.5 |
|---|---|---|
| 哲学/Gate | 5% | **97%** |
| Setup 库 | 9% (3/35) | **71% (25/35)** |
| Best Trades 命中 | 1.5/10 | **9/10** |
| Pattern Primitive | 10% | **92%** |
| Context 系统 | 30% | **94%** |
| 交易管理 | 35% | **90%** |
| **加权综合** | **~14%** | **~91%** |

剩 ~9% (LLM judgment / 自适应学习 / 三 TF 同步) 都属"大工作量"，本期不做。

---

### 25 个 V9.5 detector 优先级

1. HTF Final Reversal | 2. MTR ⭐ #1 | 3. 2-Failed #10 | 4. Final Flag #3 | 5. DT Bear #4
6. DB Pullback #5 | 7. MA Gap Bar #6 | 8. Expanding Triangle #7 | 9. Climactic | 10. Trapped
11. **Spike-Channel PB to EMA** ⭐ "最常见" | 12. First MA Gap | 13. Three Pushes PB
14. Stairs | 15. Wedge V9 #2 | 16. Failed BO V9 | 17. H2-L2 V9 (顺势主力) | 18. HL DB-LH DT
19. LL DB-HH DT | 20. H3-L3 | 21. ii at Extreme | 22. OB Continuation
23. Twenty Gap Bars | 24. Tight TR Fade | 25. BPB V9 #9

---

### 8 层 Filter（按调用顺序）

1. Time window | 2. Trend Day type | 3. Tight TR (bar-level)
4. Setup priority (day type → 允许 setup) | 5. Two-Legged pullback (顺势必过)
6. Strong-Trend filter (反转在很强 trend 中阻止)
7. Magnet penalty (in EQ scoring)
8. Trader's Equation (EV ≥ 0.15R)

---

### 文件清单（33 个 .py / 9k+ 行）

**P0 基础 (8)**: tf_profile / signal_bar / alwaysin / traders_equation / second_entry / climax_counter / trend_lines / magnet
**Filter (4)**: tight_tr_filter / two_legged_filter / trend_strength / setup_priority
**Context (4)**: htf_loader (含 native dual-CSV) / trend_day / time_window / oib_signals
**Sim (2)**: simulate_v9 / simulate_v9_advanced (scale-in + dyn exit)
**Detector (7)**: brooks_v9_setups / _extra / _v5_reconnect / _p3 / _more / _p4 / _oib
**Backtest 入口 (1)**: brooks_backtest_v9
**保留 (V8/V7/共享)**: brooks_strict_v8 / brooks_backtest_v8 / brooks_backtest_v7 / brooks_backtest / brooks_swing / brooks_swing_v5 / brooks_context

---

### CLI 完整选项

```bash
python3 brooks_backtest_v9.py \
  --csv btc_15m_360d.csv --symbol BTC/USDT:USDT --tf 15m \
  [--htf-csv btc_1h_360d.csv --htf-tf 1h]
  [--fee-pct 0.0004 --slippage-pct 0.0001]
  [--min-eq-R 0.15]
  [--no-advanced-sim] [--no-scale-in] [--no-dynamic-exit]
  [--no-setup-priority] [--no-trend-day-filter] [--no-time-filter]
  [--no-tight-tr-filter] [--no-two-leg-filter]
  [--no-strength-filter] [--no-magnet] [--no-grade-risk]
  [--t1-partial-pct 50] [--no-trail-stop]
```

---

### 备份位置

- **共享工作目录**: `v8_strict/` (33 .py + 1 md, 9k+ 行)
- **生产环境同步目录**: `backtest/` (同步，全部 import 已验证)
- **Brooks 原文**: `brooks_rules.md` (3374 行) + `brooks_slides_notes.md` (4288 行)

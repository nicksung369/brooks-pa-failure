# Brooks PA Failure — 三周机械化 Al Brooks 量化系统的复盘

> 9300 行 Python · 25 个入场形态 · 8 层过滤器 · 2 年回测 **−210%**
>
> 这不是炫成绩的仓库，是分享栽过的坑。

[English version below](#english-version) ·
[X thread 中文](X_THREAD_CN.md) ·
[X thread English](X_THREAD_EN.md)

---

## TL;DR

我用三周时间，把 Al Brooks 三本书 + 4200 页 PPT 里 78 条守则 + 35 个入场形态机械化，做成全自动 BTC 合约回测系统。结果一路演化到 V9.5（25 个入场形态 + 8 层过滤器 + LLM 判断闸门），在 BTC/USDT 15m 上 2 年回测 **−210%**。

**这个仓库公开全部代码、数据、回测日志、失败证据**，给同样在做量化的朋友避坑。

## 4 张图看完整个故事

| ![evo](figures/01_evolution.png) | ![fee](figures/02_fee_killer.png) |
|---|---|
| **加越多越差**：V6→V7→V9.5 | **fee 决定生死**：60% alpha 被 0.10% 成本吃光 |
| ![overfit](figures/03_overfitting.png) | ![wedge](figures/04_wedge_compare.png) |
| **过拟合曲线**：样本越大越亏 | **同形态两个版本两种命运** |

## 三个核心发现

### 1. 手续费杀手
| 配置 | V7 360 天 P&L |
|---|---|
| 不带手续费 | **+60.7%** ✨ |
| 加 0.04% maker + 0.01% slip | **−59.1%** 💀 |

同策略、同数据、同区间。0.10% 来回成本 = 120 个百分点的差距。
**网上 99% 的吹回测，连 fee 都没带。**

### 2. 过拟合的标准长相
V9.5 同一个策略在不同样本：
```
30 天:   −2.3%
180 天:  −22.6%
360 天:  −88.0%
2 年:   −210.8%
```
**样本越大、亏得越狠** = 抓的不是 alpha，是噪声。

### 3. 没有真正的 alpha
同一个「楔形反转」入场形态：
| 版本 | 触发次数 | 胜率 | 总盈亏 |
|---|---|---|---|
| V7 360 天 | 106 次 | 33% | **+1143U** |
| V9.5 2 年 | 1 次 | 0% | **−20U** |

不是策略变了，是入场条件变严了。
**真有赚钱机器的形态，应该跨区间稳定。**

## 5 条普适教训

1. 任何回测先看带不带手续费
2. 加入场形态越多越要警觉，金标准不在数量
3. 样本越大越亏 = 过拟合，不是运气
4. 同入场形态不同区间反向 = 抓的是噪声
5. 纯文字喂 LLM ≠ 价格行为，必须看图 + 上下文

详见 [docs/LESSONS.md](docs/LESSONS.md)。

## 仓库结构

```
brooks-pa-failure/
├── README.md            ← 你正在看的文件
├── X_THREAD_CN.md       ← 完整中文 thread
├── X_THREAD_EN.md       ← 完整英文 thread
├── LICENSE              ← MIT
├── CONTRIBUTING.md
│
├── src/                 ← 33 个 Python 模块
│   ├── brooks_backtest_v9.py       ← 主回测入口（V9.5）
│   ├── brooks_backtest_v8.py       ← V8 strict 入口
│   ├── brooks_backtest_v7.py       ← V7 入口
│   ├── brooks_v9_setups*.py        ← 25 个入场形态检测器
│   ├── tf_profile.py               ← 时间框架抽象
│   ├── alwaysin.py                 ← Always-In 方向
│   ├── traders_equation.py         ← Trader's Equation 闸门
│   ├── llm_judge.py                ← LLM 判断闸门
│   └── ...
│
├── data/                ← 公开 BTC OHLCV 数据
│   ├── btc_15m_30d.csv             ← 30 天（2026-03 到 2026-04）
│   └── btc_15m_180d.csv            ← 180 天
│
├── results/             ← 完整回测日志
│   ├── v9_btc_usdt_180d.log
│   ├── v9_btc_usdt_360d.log
│   ├── v9_btc_usdt_2y.log          ← 最有名的那个 −210%
│   ├── v9_btc_30d_llm.log          ← LLM 嫁接版
│   ├── bt_v7_btc.log               ← V7 360d 不带 fee（+60%）
│   └── bt_v7fee_btc.log            ← V7 360d 带 fee（−59%）
│
├── figures/             ← X thread 配图
│   ├── 01_evolution.png 02_fee_killer.png
│   ├── 03_overfitting.png 04_wedge_compare.png
│   └── gen_figs.py                 ← 生成脚本（matplotlib）
│
└── docs/
    ├── BROOKS_ROADMAP.md           ← V9.5 完整路线图
    ├── BROOKS_RULES.md             ← 3374 行 Brooks 三本书中文笔记
    └── BROOKS_SLIDES_NOTES.md      ← 4288 行 4200 页 PPT 中文笔记
```

## 复现回测

```bash
# Python 3.10+
git clone <this-repo>
cd brooks-pa-failure

# 跑 V9.5 完整 25-detector 回测，180d BTC/USDT，带默认 fee
python3 src/brooks_backtest_v9.py \
    --csv data/btc_15m_180d.csv \
    --symbol BTC/USDT \
    --tf 15m

# 跑 V7（只有 3 个原始 setup）做对比
python3 src/brooks_backtest_v7.py \
    --csv data/btc_15m_180d.csv \
    --symbol BTC/USDT

# LLM 嫁接版（需要 OpenAI 兼容端点）
export LLM_BASE_URL="https://api.openai.com/v1"
export LLM_API_KEY="sk-..."
python3 src/brooks_backtest_v9.py \
    --csv data/btc_15m_30d.csv --symbol BTC/USDT --tf 15m \
    --llm-judge --llm-model gpt-4o-mini
```

## 我下一步要做的

不再做全自动机械化。把 25 个入场条件当**信号筛选器**（每天给出 5–10 个 PA 候选），加 LLM 评估，加人工复核 — 这是 Brooks 实际工作方式。

如果你也对量化回测里的"骗局"和过拟合反面教材感兴趣，欢迎 star 这个仓库，后续类似项目也会继续公开整理。

## 引用

如果这份失败证据对你的研究 / 文章 / 教学材料有用：

```
@misc{brooks_pa_failure_2026,
  author = {Anonymous},
  title  = {Brooks PA Failure: A 3-week postmortem on mechanizing Al Brooks},
  year   = {2026},
  url    = {https://github.com/nicksung369/brooks-pa-failure}
}
```

## License

MIT — 拿去用，但别再投钱进同一个坑。

---

# English Version

## TL;DR

I spent 3 weeks mechanizing Al Brooks Price Action: 78 rules + 35 setups → 9,300 lines of Python (V9.5: 25 detectors + 8 filter layers + LLM judge gate). On BTC/USDT 15m, 2-year backtest = **−210%**.

This repo open-sources **everything** — code, data, backtest logs, failure evidence — to save fellow quants from the same trap.

## Key Findings

### 1. The Fee Killer
| Config | V7 360d P&L |
|---|---|
| No fees | **+60.7%** |
| 0.04% maker + 0.01% slip | **−59.1%** |

Same strategy, same data, same period. 0.10% round-trip cost = 120 percentage points.
**99% of viral backtests don't include fees. Always ask first.**

### 2. The Overfitting Curve
V9.5, same strategy, varying sample size:
- 30d: −2.3%
- 180d: −22.6%
- 360d: −88.0%
- **2y: −210.8%**

Larger sample → worse result. Textbook overfitting. The "alpha" was a data artifact.

### 3. No Real Alpha
Same "Wedge Reversal" setup:
- V7 360d: 106 hits, 33% win, **+$1143**
- V9.5 2y: 1 hit, 0% win, **−$20**

Not a strategy change — just tighter detector conditions. **Real edge survives regime shifts. Mine didn't.**

## 5 Universal Lessons

1. Always check if a backtest includes fees
2. More setups ≠ better, alpha isn't in quantity
3. Worse with larger sample = overfitting, not bad luck
4. Same setup reversing across periods = catching noise
5. Text OHLCV ≠ Price Action. Need vision + full context.

See [docs/LESSONS.md](docs/LESSONS.md) for the full breakdown.

## Reproduce

```bash
git clone <this-repo>
cd brooks-pa-failure

# V9.5 full backtest (25 detectors), 180d BTC/USDT, fees on by default
python3 src/brooks_backtest_v9.py \
    --csv data/btc_15m_180d.csv \
    --symbol BTC/USDT \
    --tf 15m

# Compare to V7 (only 3 original setups)
python3 src/brooks_backtest_v7.py \
    --csv data/btc_15m_180d.csv \
    --symbol BTC/USDT
```

## What's Next

Not full-auto. The 25 detectors become a **signal filter** (5–10 PA candidates/day), with LLM scoring + human review — Brooks's actual workflow.

If this failure evidence is useful, feel free to star the repo for future public write-ups in the same vein.

## License

MIT — use it freely, just don't burn money on the same path.

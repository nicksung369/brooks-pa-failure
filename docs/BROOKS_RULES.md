# Brooks 价格行为交易规则总集

> 来源：Al Brooks《Trading Price Action: Trends / Trading Ranges / Reversals》三部曲 + 中文《价格行为学》基础篇/进阶篇 slides
> 目的：把所有形态识别、入场、出场、风险管理规则落成**可追溯代码**的精确规范
> 编译中（2026-04-18 起）

---

## 0. 核心哲学（必先理解）

### 0.1 市场的本质
- 90%+ 成交量来自**机构**（基金、自营、HFT）。市场 = 机构的集合
- 每笔成交都有**机构在对手方**（没有机构愿意接单，你根本成交不了）
- **交易方向 = 机构累计买卖压力的方向**：上涨 = 机构在买；下跌 = 机构在卖
- **永远顺机构方向做**（Always trade with the majority of institutional dollars）

### 0.2 Always-In 概念
**定义**：如果强制你现在**必须持仓**（多或空任选其一），你有 60%+ 信心选哪边 → 那就是当前 Always-In 方向。
- 市场大部分时间都处于 Always-In 状态（只有区间震荡时才是 neutral）
- 几乎所有 Always-In 判断都需要**先出现一个 spike**（趋势 K 线）才能确认

### 0.3 Trader's Equation (交易者方程)
**触发交易的唯一标准**：
```
P(success) × Reward > P(failure) × Risk
```
- 不确定时默认 P=50%
- 有信心时默认 P=60%（likely）, P≥60% = usually / probably
- Brooks 的"概率词汇表"：
  - **likely / probably / usually** = ≥60%
  - **unlikely** = ≤40%
  - **risky** = trader's equation 模糊或不利

### 0.4 时间框架关系
- 每个形态在**更高周期**上是微缩版（micro pattern）
- 每个形态在**更低周期**上是标准版
- **HTF**（higher timeframe）= 覆盖同段时间但 bar 数更少（如 15m vs 5m）
- **STF**（smaller timeframe）= 覆盖同段时间但 bar 数更多（如 1m vs 5m）

---

## 1. K 线分类（Bar Types）—— 来自 Trends 书 Ch2

### 1.0 Brooks 原话（关键哲学）
> "Every bar is either a trend bar or a doji bar."
> "Close is close enough, perfection is rare."
> "Every trend bar is simultaneously: (1) a spike, (2) a breakout, (3) a gap, (4) part of a vacuum/climax."

**含义**：
- 不要纠结是不是"完美的 doji"
- 任何趋势 K 线都可以从 4 个角度解读（spike / breakout / gap / climax），根据上下文取**主导角色**

### 1.1 分类体系
**所有 K 线分为两类**（二元）：
- **趋势 K 线 (trend bar)**：有实体，收盘明显高于/低于开盘
- **非趋势 K 线 (doji)**：实体极小或无 = 一根的 trading range

### 1.2 Doji 定义
- 5min Emini：实体只有 1-2 tick 时
- 日线：实体可达 10 ticks 仍算 doji
- **本质**：多空均未控制此 bar

### 1.3 趋势 K 线子类
- **Bull trend bar（阳线）**：close > open
- **Bear trend bar（阴线）**：close < open
- **Strong bull trend bar（强阳）** — Brooks 原文 Ch2 的强势迹象：
  - Open 在/接近 low
  - Close 在/接近 high
  - **Close 高于过去几根 bar 的 closes AND highs**
  - High 高于前 1+ 根的 highs
  - Tails (影线) 都小
  - **实体尺寸 ≈ 过去 5-10 根 median body 或略大**
- **Strong bear trend bar**：镜像

### 1.3.1 Ideal vs Climactic trend bar（关键区分）
> "An extremely large body after a protracted move or a breakout can represent an exhaustive, climactic end of a trend. No trade should be taken until more price action unfolds."

- **Ideal**：moderate body（≈ median of past 5-10 bars 或稍大）
- **Climactic（疲劳）**：body 异常大（> 2-3x median），出现在已延伸的趋势末端 → **不做该方向交易**
- 规则：body 越大 → 越可能是 **exhaustion** 而不是 **strength** → 需要先等一根 pause/reversal bar

### 1.3.2 Reversal Bar（反转 K 线）
- Bull reversal bar = 在下跌末端出现的阳趋势 K 线，带下影 + 收盘接近顶部
- Bear reversal bar = 镜像
- **注意**：reversal bar 本身**不是**入场信号，**must be followed by follow-through bar**（下一根同方向趋势 K 线）

### 1.4 Outside Bar（外包 K 线）
- 定义：high ≥ 前 bar high **且** low ≤ 前 bar low
- **Outside up bar**：close > open（且外包）
- **Outside down bar**：close < open（且外包）
- Brooks 观点：外包是**双重 breakout**，**很少是好的入场信号**，更多是混乱讯号（trading range + 扩张）

### 1.5 Inside Bar（内包）
- 定义：high ≤ prior high **且** low ≥ prior low
- **ii**：连续 2 根内包（breakout mode setup，在 leg 末端）
- **iii**：连续 3 根内包（比 ii 更可靠）
- **ioi**：inside-outside-inside（breakout mode，两侧挂单）
- **oo**：outside-outside
- **oio**：outside-inside-outside

### 1.6 Shaved Body
- 无顶影（shaved top）或无底影（shaved bottom）
- 强信号：**买卖压在整根 bar 上持续**

---

## 2. 信号 K 线（Signal Bar）—— Trends 书 Ch4

### 2.0 关键 Brooks 原文
> "A signal bar is always labeled in hindsight, after the bar has closed and after a trade is entered."
> "Every bar is a setup because the next bar always can be the start of a strong move in either direction."

### 2.1 三个概念区分
| 术语 | 定义 |
|---|---|
| **Setup** | 形成入场信号的 bar 组合（1+ 根） |
| **Signal bar** | Setup 的最后一根 bar（stop 挂在它的 H/L 外） |
| **Entry bar** | stop 被触发、成交的那一根 |
| **Follow-through bar** | entry 之后同方向的下一根 trend bar（ideally），出现则提高成功概率 |

### 2.2 每根 bar 都可以是 signal bar
- 多头挂 buy stop 在该 bar high 上 1 tick
- 空头挂 sell stop 在该 bar low 下 1 tick
- 所以**每根 bar 同时是多头 AND 空头的 potential signal bar**

### 2.3 Brooks 明确列出的 signal bar 分类（Ch4）

**A. 强趋势中的延续信号 (Continuation signal in spike phase)**
- 强趋势中的 **strong bull/bear trend bar**
- 上级 trend 的 spike phase 中任何 pause/pullback bar

**B. 反转信号 (Reversal signals)**
- Reversal bar（标准反转 K 线）
- **Two-bar reversal**（两根反转组合）
- **Three-bar reversal**
- **Small bar**: inside bar / ii / iii / near big bar 高/低点的 small bar / ioi
- **Outside bar** 和 **oo** pattern
- **Double top / bottom**
- Failed reversal attempt（失败的反转 = BPB signal）

**C. Failed continuation attempt = Counter 信号**
- 例：bear trend 看似筑底时出现 low 1 bar → 失败则反向做多
- 例：bull trend 看似顶部时出现 high 1 bar → 失败则反向做空

**D. 特殊类型**
- **Shaved bar**（无影线）：强势信号
- **Trend bar as counter-trend signal**：
  - Strong bear rally 末端 + 接近 TR 顶部的 bull trend bar = 做空 signal
  - Strong bull pullback 末端 + 接近 TR 底部的 bear trend bar = 做多 signal
- **Channel 中所有 bar** = 反向 fade 的 potential signal（channel 都是 flag）
- **任何 HL bar（bull trend）** 或 **LH bar（bear trend）** = 延续信号

### 2.4 Signal bar 质量与趋势强度的关系（极重要）

> "As a general rule, the stronger the trend, the less important the appearance of the signal bar is, and the more countertrend that your entry is, the more important it is to see a strong signal bar."

| 场景 | signal bar 要求 |
|---|---|
| 强趋势 with-trend pullback | 可以**很丑**（例如 bear 回调中买点是 bear trend bar）仍然能赚 |
| 震荡中 second entry | **中等质量**即可 |
| Counter-trend / reversal | 必须**非常强**（strong reversal bar + follow-through） |

**推论**：
- 强趋势的 with-trend signal bar 如果看起来"好"，反而市场会快速修正 → 你做不上 → 信号越"差"你越能进场
- 反转信号如果不完美，**80% 失败变 flag**

### 2.5 Bull Signal Bar 质量阶梯
1. **最强**：Strong bull trend bar（大实体、shaved top、close 在高点）
2. **强**：Bull reversal bar（下影 + close 在高点）
3. **中**：Bull body + normal size
4. **弱**：Doji with bullish bias（带下影的 doji）
5. **最差**：Weak bull（小实体、大上影）→ 尽量避免

### 2.6 Bear signal bar：镜像

### 2.7 新手规则（Ch4）
> "A beginning trader should enter only when the signal bar is also a trend bar in the direction of the trade, and should trade only in the direction of the trend."

- 只在 signal bar **是同向 trend bar** 时入场
- 只做 **with-trend**
- 做多 → signal bar 必须有 **close > open**（bull body）
- 做空 → signal bar 必须有 **close < open**

### 2.8 Signal bar 成形中判断（实战窍门）
> "It is common to see a signal bar beginning to form in an area that is a good location for a trade..."

**问题**：bar 未收盘，5 分钟最后 10 秒 signal bar 突然变大 → 原本的 reversal bar 变成大 bull trend bar，close 接近前 bear flag 高点。
- **对新手 / 不在 with-trend 方向**：**等第二次入场**，不追
- **对有信心的 counter 交易者**：可以市价入，但仓位减半

### 2.9 反转 signal bar 的附加要求
- **Most successful reversal trades begin with a strong signal bar**
- 新手：只做"**所有条件都完美**"的 reversal
- 至少：等 trend line 被强力突破 + 出现 pullback + strong reversal bar

---

### 2.2 Bull Signal Bar 质量要件（从强到弱）
1. **强阳趋势 K 线**（close 顶部，shaved top 或极小上影）
2. **带下影的阳 bar**（显示下方有买盘）
3. **doji 但多头 always-in 强**（环境决定的 setup）
4. **弱阳**（实体小，上影大）→ 差，不建议

### 2.3 Bear Signal Bar 质量要件（镜像）
1. **强阴趋势 K 线**
2. **带上影的阴 bar**（显示上方有卖盘）
3. **doji + 空头 always-in**
4. **弱阴**

### 2.4 Early Longs / Early Shorts
- **Early longs**：不等 bar 收盘，在 bar 高于前 bar high 1 tick 时就买
- **Early shorts**：镜像
- 风险：bar 未收完可能反转 → 只适合极有信心+经验的 scalpers

### 2.5 Reversal Bar 作为 signal
- 回调末端的反转 bar = 高质量 signal
- 条件：
  - 趋势方向上的 strong trend bar
  - 长下影（bull reversal）或长上影（bear reversal）
  - 实体收于 bar 中段以上
  - **必须跟随 follow-through bar**（下一根同方向趋势 K 线），否则不入场

---

## 3. 趋势结构（Trend Structure）

### 3.1 Swing 定义
- **Swing high**：look like a spike up，高于**前后各 1 根** bar
- **Swing low**：look like a spike down
- **Higher high (HH)**：高于前一个 swing high
- **Higher low (HL)**：高于前一个 swing low
- **Lower high (LH)**：低于前一个 swing high
- **Lower low (LL)**：低于前一个 swing low

### 3.2 Bull Trend 定义（严格）
- 一系列 **HH + HL**（不断抬高）
- 大多 bar **收盘高于前 bar 收盘**（trending closes）
- 趋势 K 线为主（少 doji）
- 至少连续 4-5 根 bar **不触碰 EMA20**（20-bar moving average gap bar）= 强趋势

### 3.3 Bear Trend 镜像
- LL + LH
- trending closes 向下
- 趋势 K 线为主

### 3.4 Trading Range 定义
- 最小：1 根 bar 与前 bar 大量重叠（sideways）
- 双方未控制，但一方可能稍强
- **Barbwire**：3+ 根大量重叠 + 含 doji，tails 明显

### 3.5 Channel 定义
- Breakout → 动量减弱的延续段 = channel
- **Tight channel**：TL 和 TCL 很近，pullback 只有 1-3 根
- **Micro channel**：几乎所有 bar 都触 TL/TCL，**最紧的 channel**，几乎无 pullback
- **Broad channel**：pullback 较大，可包含 trading ranges

### 3.6 Spike and Channel
- **Spike** = 强烈、几乎无回调的突破（通常 3-10 根趋势 K 线）
- **Channel** = spike 后的延续段，动量减弱，双向交易
- Spike 高度 ÷ 2 = 可能的 measured move 目标（见 MM 规则）

### 3.7 Channel 详细规则（来自 Ch15）

**核心定义**（极重要）：
> "Bull channels are indistinguishable from bear flags, and bear channels should be thought of as bull flags."

- **任何 bull channel = 上级 bear flag**（无论是否有前置 bear trend）
- **任何 bear channel = 上级 bull flag**
- 这是为什么 channel 终究会**反向 breakout**

**Channel 的生命周期**：
1. First 2 legs 形成（up-down-up 或 down-up-down）
2. 交易者画出 TL + 平行 TCL → channel 确立
3. **通常至少 3 pushes** 后才结束
4. 最终 breakout 方向与 channel 方向相反（magnetic pull）

**为什么 channel 终会反向 breakout**：
- **Magnetic pull** 到中间
- Vacuum effect 把价格吸到两端
- 每次到端点 → 机构获利 → 反向
- Trend direction 的 breakout **95% 失败**

**Channel 内交易规则**：
| 阶段 | 策略 |
|---|---|
| Channel 开始（2 legs 完成） | with-trend only (buy pullbacks in bull channel) |
| Channel 中段 | with-trend or wait |
| Channel 接近 TCL（第 3 push） | 可考虑 counter scalp（fade TCL） |
| Channel 真正 breakout of TL | wait for breakout pullback, then trade reverse direction |

**Channel 反向 breakout 目标**：
- Minimum = channel 高度（MM target）
- 常延续到下一个 HTF 支撑/阻力

**Channel 中的 best setup**（Brooks 新手建议）：
> "The most reliable buy signal will be a high 2 with a bull signal bar at the moving average where the entry is not too close to the top of the channel."

- **H2 at EMA20** 在 bull channel 中段 = **最可靠 with-trend 入场**
- 接近 TCL 时不要再 with-trend 入场（风险回报不好）

**关键数学**：
- **Channel 内 trend-direction breakout 失败率 ~95%**
- **Channel TL breakout 后 two-legged pullback = 10+ bars** 标准修正

### 3.8 Micro Channel
- 最紧的 channel，所有 bar 几乎都触 TL/TCL
- 10+ bars with only 1-3 tick pullbacks
- 在 HTF 上往往是一根 spike bar
- **风险**：看似疯狂 trend，实际**大概率 climactic**，breakout 后会被扫损
- 规则：不要追 micro channel 中的 momentum entry，**等 breakout + pullback**

---

## 4. H1/H2/L1/L2 等第二入场（Second Entries）—— Trends 书 Ch10（极核心）

### 4.0 Brooks 最关键原话
> "A second entry is almost always more likely to result in a profitable trade than a first entry."
> "Most good second entries are at the SAME price or WORSE than the first."
> "If the second entry is letting you in at a BETTER price than the first, be suspicious that it might be a TRAP."

**推论**（极其重要）：
- **好的 fill = 坏的交易**（good fill = bad trade）
- **坏的 fill = 好的交易**（bad fill = good trade）
- 如果市场"让你以更好价位进场" → 大概率是陷阱，你漏看了什么

### 4.1 精确定义（Brooks 原版 Ch10）

**H 系列定义**（Bull flag 或 TR 底部的入场尝试）：
- **H1**：在 bull flag / TR 底部 / bull trend 的回调中，**第一根 high 超过前 bar high** 的 bar
- **H2**：在 H1 之后出现 **lower high (LH)**，再后面又出现 high 超过前 bar high 的 bar
- **H3**：在 H2 之后再来一次同样的结构（通常形成 **wedge bull flag**）
- **H4**：第 4 次，罕见

**L 系列**（Bear flag 或 TR 顶部的入场尝试）：镜像
- L1：第一根 low 低于前 bar low
- L2：出现 HL 后，再有 low 低于前 bar low
- L3：wedge bear flag

### 4.2 H2 / L2 的 Brooks 强制前置条件（Ch7 原文）

> "A high 2 alone is not a setup. There first has to be earlier strength, usually in the form of a high 1 leg that breaks a trend line, or at least an earlier strong bull trend bar."

**H2 不能单独使用！** 必须先有：
1. **H1 leg 突破了某条 bear TL**（显示多头有能力突破）
2. **或至少一根 earlier strong bull trend bar**

**镜像规则**：L2 必须先有 L1 leg 突破 bull TL 或 earlier strong bear trend bar。

**这是为什么我们之前的量化回测 H2/L2 信号太频繁**：我们没检查"前面有没有 strength"。

### 4.3 动量过滤（Counter-trend）— Ch10 关键规则

在做反向交易（比如 bear trend 中想做 H2 多）之前：

**禁止入场的条件**（太强动量）：
| 前置 bar 情况 | 判断 |
|---|---|
| 4+ 连续 bull trend bars | 多头动量太强，不做 L2（做空） |
| 2-3 个 LARGE bull trend bars | 同上 |
| 6+ bars 同向无反例 | 动量过强 |

**处理方法**：
- Wait for entry, **NOT take it**（等但不入）
- 等 trend resume 1-2 bars
- 然后等市场的**第二次**反转尝试 → 真 second entry

### 4.4 入场规则（bull H2 为例，严格版）
1. ✅ 前面有 H1 leg 突破 bear TL **或** strong bull trend bar
2. ✅ H1 之后出现 LH（H1 失败）
3. ✅ 无 4+ 连续 bear trend bars 的强空动量（否则等更多）
4. ✅ 新 bar high > 前 bar high → 这根是 signal bar
5. ✅ Signal bar **质量检验**：bull body 或 reversal bar（不能是 doji 或 bear bar in a bull signal context）
6. 挂 **buy stop = signal bar high + 1 tick**
7. 触发 = entry bar
8. **止损**：signal bar low - 1 tick（严格）或 entry bar low - 1 tick（紧）
9. **目标分级**（Trader's Equation 决定）：
   - Scalp：1R（TR 或弱 always-in）
   - Swing：2-4R（明确 trend with pullback）
   - Trend：5-10R（强 spike + channel，全 run）

### 4.5 H1 / L1 使用场景（少数情况）
- ✅ 仅在**明确强 trend + 无 climax 迹象** 时做 H1
- ❌ TR 中**绝对不要** H1，等 H2 或 H3
- ❌ 已经 climax 或 trend 疲劳时不做 H1（容易被 trap）

### 4.6 Second Entry 在其他形态中的体现（Ch4-7）
- **Micro double top**：2 根相邻/接近 bar 高点相同 → second attempt to break → 做空 second entry
- **Micro double bottom**：镜像
- **Failed high 1 followed by H2**：H1 失败后立即形成 H2 = 高质量 short 机会（not long！）
  - 反例：bar 6 is a great bull trap because it was a failed high 2
- **ii after failed reversal**：strong second signal

### 4.7 关键迷思破除
> "Beginners should avoid all but the absolute strongest countertrend trades."

**新手不应该做**（即使是 H2/L2 signal）：
- 第一次反转尝试（ALL）
- TR 中段的 H1/L1
- climax 后立即反方向（等 2nd）

**可以做**：
- 明确 trend 的 with-trend H2（延续）
- Trend line breakout + pullback + reversal bar + follow-through（完整 4 件套）

---

## 4bis. Tests / Breakouts / Reversals 总论 —— Trends 书 Ch3

### 4bis.1 Test 的精确定义
> "A test means that the market is returning to an area of support or resistance."

**可以 test 的东西**：
- Trend line（多根 bar 画的）
- Trend channel line (TCL)
- Measured move target
- Prior swing high/low
- **Bull entry bar low** / **bear entry bar high**
- **Bull signal bar high** / **bear signal bar low**
- **Yesterday's high/low/close/open**
- MA / round number / Fibonacci level

### 4bis.2 Test 的两种解读
同一个 test，多空看法相反：
- **多头**：test 成功（价格反弹） → 继续 breakout 方向入场
- **空头**：test 失败 → 反向入场（视为 reversal 信号）

判断哪个对：
- 看 test 处是否形成**反向 reversal bar**
- 看 breakout 最初**有没有跟随的 follow-through**

### 4bis.3 每个 sharp move = breakout of something
> "Every sharp move and every strong reversal should be thought of as a breakout of something."

- 可以是 breakout of: 小 bear TL / 大 bull signal bar high / yesterday's close / MA
- **不重要"破的是什么"，重要的是市场同意"这个价位不对"**

### 4bis.4 Channel 都是 Flag（极关键）
> "All bull channels are bear flags and all bear channels are bull flags."

- 任何 bull channel → 最终会 retrace（因为它是上级 bear flag）
- 任何 bear channel → 最终会 rally
- **少数例外**：强趋势 breakout of channel in trend direction 导致 trend 加速（5% 情况）
- **常态**：channel breakout 在 5 根内失败，市场反转 → channel 是 second entry with-trend 入场机会（在 channel 的反向边缘）

### 4bis.5 Reversal vs Trading Range 转变
> "Most reversals fail to lead to an opposite trend and instead become a temporary transition from a bull or bear trend into a trading range."

**重要统计**：
- 大多数"反转"只是 **trend → TR**（不是 trend → opposite trend）
- 市场有**惯性**，抵抗变化
- 强 bull trend 中：几乎每次 reversal attempt → bull flag → trend 恢复
- 经过 3-5 次 failed reversal attempts，bears 才真正能接管
- **每次 failed reversal 的 flag 会越来越大**，最后一次失败才成为真反转

**推论**：即使你觉得是 reversal，也**在第一个 reasonable target 先取利**（because usually 只是 TR，不是 opposite trend）

### 4bis.6 Reversal 在不同时间框上形态不同
- 月线 bear reversal bar
- 周线 two-bar reversal
- 日线 three-bar bull spike + 10-day TR + two-bar bear breakout
- **都是同一个 reversal**，只是 bar 数不同

---

## 5. Breakouts and Breakout Pullbacks

### 5.1 Breakout 定义
- 当前 bar high/low 突破某个"显著价位"：
  - Prior swing high/low
  - Trend line
  - Trend channel line
  - Prior session high/low
- **Breakout bar**：创造这次突破的 bar（通常是 strong trend bar）

### 5.2 Breakout Pullback (BPB)
- breakout 后 1-5 根 bar 出现回调，**未跌破 breakout 点**
- BPB 的 signal bar：回调末端的 reversal bar（bull reversal for bull BPB）
- 入场 = breakout 方向
- 止损 = BPB signal bar low/high 外

### 5.3 Breakout Test
- BPB 回到接近 breakout 入场价（±几 tick）测试 breakeven stop
- 成功 test = 再次反弹 → trend 恢复
- 可能发生在 breakout 后 1-2 bar 内 or 20+ bars 后

### 5.4 Failed Breakout
- breakout 后**同 bar 或下一根立即反转**穿回 breakout 点
- 是 **trap**（困住 breakout 方向的交易者）
- 常变成 opposite 方向的 trigger

### 5.5 Failed Failure = 新 BPB
- breakout 失败 → 再次 breakout → 失败的失败
- 这次突破 = **第二次 signal**，比首次更可靠
- 实际上就是一个 BPB

### 5.6 Five-tick Failure (Emini 特定)
- breakout 走了 5 ticks → 反转
- 大量 4-tick 止盈限价单在 5 tick 才能成交（需要多 1 tick 才填）
- 失败后常形成反方向入场

---

## 6. Double Top / Double Bottom

### 6.1 精确定义（Brooks 原版）
- **Double top**：当前 bar high ≈ 前一个 swing high
- **Double bottom**：当前 bar low ≈ 前一个 swing low
- **"≈" 容差**：Brooks 未给具体百分比，但要求"接近到多数交易者会视为同一价位"。实操上：
  - 日线：几美元内（股票）
  - Emini 5min：≤ 1-2 tick
  - **Crypto 15m 建议**：≤ 0.3-0.5%（比我们原来的 1.2% 紧 2-3 倍）
- 前一个 swing 可以是 **1 根之前** 到 **20+ 根之前**

### 6.2 Double Top Bear Flag / Double Bottom Bull Flag
- 在**趋势中**形成的 DT/DB = **旗形**（顺势延续，不是反转）
- Double top bear flag：
  - 熊市中两次反弹到相同高点 → 顺势做空信号
  - 入场 = 跌破颈线（两顶之间最低点）
- Double bottom bull flag：镜像

### 6.3 Double Top Pullback / Double Bottom Pullback
- DT 后一次**深度**回调，形成 **lower high**（不破双顶）
- 是更保险的 DT 入场（已经验证了顶部确实阻力）
- DB pullback 镜像

### 6.4 入场判断
- **DT 在 bear trend 中**：做空信号（bear flag）
- **DT 在 bull trend 或早期**：视为潜在 **MTR**（Major Trend Reversal）
- **DT 在震荡中**：可做区间上沿卖，但需 second entry 确认

---

## 7. Wedge / Three Pushes —— Reversals 书 Ch5

### 7.1 定义（Brooks 宽泛定义）
> "All three-push patterns are manifestations of the same underlying market behavior, regardless of the shape."

- **Wedge** = 三推（three pushes），带收敛 TL + TCL（形成楔形）
- **Three pushes** 是更宽泛的定义：任何 3 次向同方向的推进
- Brooks 等同视作同类，都当 wedge 交易：
  - 收敛 wedge (ascending/descending triangle)
  - 平行 channel (stairs pattern)
  - 扩张 wedge (expanding triangle)
  - Parabolic wedge（第二 TCL 斜率大于第一）

### 7.2 Wedge Variants
- **Wedge reversal**：在 bull/bear trend 末端三推后反转（countertrend setup）
- **Wedge flag / Wedge pullback**：趋势中的三推回调（with-trend setup）
  - Bull trend 中的 wedge bear pullback = bull flag（做多机会）
  - Bear trend 中的 wedge bull pullback = bear flag（做空机会）
- **H3 / L3**：三推其实等同 H3（bull flag wedge）和 L3（bear flag wedge）

### 7.3 Wedge Reversal vs Wedge Flag 关键区分
| 维度 | Wedge Reversal | Wedge Flag |
|---|---|---|
| 位置 | 趋势末端 | 趋势中部 |
| 方向 | 反方向（counter-trend setup） | 同方向（with-trend setup） |
| 最少 bar 数 | **20+ bar** 才能反转趋势 | 10-20 bar 即可 |
| TCL 要求 | **必须有清晰 TCL** | 可以不明显 |
| 入场策略 | **等 second signal**（countertrend 严格） | **first signal** 即可 |
| Bull trend 中方向 | 点向**上**（wedge top） | 点向**下**（wedge flag） |

### 7.4 入场规则（严格版）
1. **前置条件**：必须先有 **trend line break 或 trend channel line overshoot**
   > "Three pushes alone, especially when small, will rarely reverse a trend in the absence of a prior trend line break or a major trend channel overshoot and reversal."
2. 三推完成 + signal bar 在 TL 方向
3. 入场 = signal bar 反方向 breakout
4. 止损 = 第三推极值外 1 tick
5. 目标：wedge 起点（1x MM），然后 2x MM

### 7.5 Wedge 失败后的规则（重要！）
- Wedge 触发后若新高**超过 wedge 极值** → wedge **失败**
- **失败后**：
  - 通常快速到达 **1x MM**（wedge 高度）
  - 若立刻反向（2-bar reversal at new extreme）→ **second attempt** 更可靠
  - 2nd attempt 成功后，新趋势持续 10+ bar，双腿

### 7.6 数推规则（何时 reset count）
> "The stronger the momentum is on the second push, the more likely it is that most traders will reset the count and the more likely it is that there will be a fourth push."

- 第二推**momentum 极强** → trader 重置计数 → 看 4 推而非 3 推
- 只看 close after：在实时交易中不确定时，**两种可能都准备**

### 7.7 Shrinking Stairs（重要子类）
> "If the second breakout is smaller than the first, this is a sign of waning momentum."

- 第 2 次突破幅度 < 第 1 次 → momentum 衰竭
- 3 推且每次更小 → **2-leg pullback 可能性很高**
- 实战：Brooks 举例 19 cents → 12 cents 就够（约 37% shrinking）

### 7.8 Wedge 在强趋势中的陷阱
> "Most wedge tops that fail are very steep and tight and occur in strong bull trends."

- 强 bull trend 中会不停出现 TCL overshoot 和 3-push，**但 pullback 极小，pushes 极强**
- **不要在强趋势中找反转**，而是买 high 2 at MA
- wedge 侧向调整 2 leg 到 MA = 高概率 H2 买入

### 7.9 Opening Wedge（特例）
- 开盘第 1-2 小时可以有很陡的 wedge
- 虽然平常这种 wedge 不可信，但**开盘反转时**这种陡 wedge 可以交易

---

## 8. Climax（高潮 K 线）—— 来自 Trends 书 Ch2

### 8.0 Brooks 关键区分
> "A trend bar is a critical component of a climax, and a climax is a critical component of a reversal, but traders often incorrectly use the term *climax* as synonymous with *reversal*."

**极重要**：
- **Climax ≠ Reversal**
- Climax = 走得**太远太快**，市场从单边变成双向
- Reversal = 需要 **Climax + 反方向 breakout** 共同作用

### 8.1 Climax 的判定
> "Every trend bar is a climax or part of a climax."

- **每根趋势 K 线都是 climax 的一部分**（或自身是 climax）
- 一个 climax **ends with the first pause bar**（第一根 pause）
- Pause bar 可以是：
  - Small bull trend bar with prominent top tail
  - Inside bar
  - Doji
  - Bear trend bar (in a bull climax)

### 8.2 Climax 持续长度
- **单根大 trend bar** = 1-bar climax
- **连续 2-3 根大 trend bar** = multi-bar climax
- **3 根 bull trend bar + pause bar** = three-bar buy climax

### 8.3 Climactic Reversal（真正的反转）
Brooks 原文定义：
1. **Buy climax** = spike up
2. + **Bear breakout** = spike down 接续
3. 一起形成 **climactic reversal top**

对应镜像：**Sell climax + Bull breakout = climactic reversal bottom**

### 8.4 重要统计
> "80 percent of those reversal attempts fail and become bull flags."

- **80% 的反转尝试失败**，变成 flag（顺势延续）
- 这是为什么 Brooks 反复强调：**不要在第一次反转信号就入场**，等 second signal

### 8.5 Vacuum Effect（真空效应）
- Climax 后反转常由 **真空效应**导致：
  - 强空头**暂停卖出**（等更好价位）
  - 强多头**等离场**（直到某个阻力位）
  - 市场被"吸向"那个阻力位 → 到那里强空头 aggressive 卖出 → 反转
- **例子**：1987 和 2009 股灾都是 vacuum 效应（跌到月线 TL，强买出现，强空获利平仓）

### 8.6 Every top of bull market = climactic reversal
> "Every reversal at the top of a bull market is a climactic reversal, whether or not it looks like one on the chart in front of you."

- 如果 5min 上是 strong bear reversal bar，那在更低周期（1min / tick）上就能看到 perfect spike-up + spike-down 结构
- 反之如果 5min 上的 climactic top 跨多根 bar，在 15m 上就是一根大 reversal bar
- **不要追求"完美 bar"，理解结构即可**

### 8.7 做空 climactic top 的规则
1. 必须先看到 **buy climax**（大 bull trend bar 或连续多根）
2. 等 **first pause bar**（climax 结束标志）
3. 等 **bear breakout**（close below pause bar low 或破 micro TL）
4. 入场 = bear breakout 后的 breakout pullback（second signal）
5. 止损 = climax 最高点上方

做多 climactic bottom 镜像。

### 8.8 连续 Climax 规则（Reversals Ch4 关键！）
> "Consecutive climaxes increase the chances of a correction."

**计数定义**：pause bar 可以是任何非"另一根大 trend bar"的 bar（doji / 小 bear bar / 带 tail 的 bull bar / inside bar 都算）

| 连续 climax 数 | 后续行为 |
|---|---|
| 1 climax + pause | 通常趋势继续；小 pullback |
| **2 climax** | 等价 **double top**（两次 push）；concern level 上升 |
| **3 climax** | 等价 **wedge top**；**通常开始 2-leg + 10-bar correction**（无论第二顶比第一顶高多少）|

**关键实战**：
- 第 3 个 climax 常常只是 1-2 根大 trend bar
- 第 2 个 pause bar 可以略微新高（作为 1-bar final flag）但仍是反转信号
- 第 3 次 climax 后的反转 spike，**若比原 trend spike 更大 → 反转概率更高**

### 8.9 V-Top / V-Bottom（1-bar climactic reversal）
- 真正的 V 形反转（没有测试）极罕见，**不建议交易**
- 大多数 V-top 会被**测试**（即使看上去反转很强）
- 例外：V 形反转发生在**较大趋势的 pullback 中**（而非趋势顶/底）时可能不测试

### 8.10 Climax 后的两种延续模式
反转成功后最常见结构：**spike + channel**
- 反转 spike 方向成为新方向
- 之后 10 bar 左右形成 channel
- channel 中双向交易：
  - 多头买 pullback（相对新趋势）
  - 空头反弹高点入场

### 8.11 Trend Channel Line 突破与反转
Brooks Ch4 关键 **TCL-based 反转判断**：
- 趋势破 **TCL**（上方边界）通常就是 climactic reversal 开始
- TCL 突破 → 市场再次跑回 channel → 再次突破 TL（下方）→ **高概率反转**
- **若 TCL 被突破且突破持续 5+ bar 不回 channel** → 趋势更强（不是反转）
- **若 TCL 被穿但 1-5 bar 内反转** → 常形成反转

### 8.12 Inside Bar 的特殊含义
> "An inside bar after a breakout bar is often soon followed by a trend bar in the opposite direction, creating a climactic reversal setup."
- Breakout bar + Inside bar → 反向 trend bar 的概率高
- 这是 Brooks 认为实战中极重要的微信号

### 8.13 "Climactic reversal 本质 = failed breakout"
> "The key to understanding climactic reversals is to realize that they are just failed breakouts."

- 走得越远越快的 spike → **后续失败概率越高**
- 多头 trend 走 40+ bar 后出现最大 bull bar（大 body 小 tail 收高）→ **<30% follow-through 概率**
- 强 bull 和强 bear 都在**等这个 bar 出现**来做空（vacuum + fade）

---

## 9. Measured Move (MM)

### 9.1 基本 MM
- 任何 spike（或 leg）的高度 = 预期延续的最低目标
- 例：bull spike 从 $100 到 $110，pullback 到 $105 → MM 目标 = $115

### 9.2 Micro Measuring Gap
- 强趋势 K 线前后两根 bar **不重叠**（gap）→ 该 gap 的中点 = 可能 measured move 起点
- 例：bull spike bar 前一根 high = $100，spike 后一根 low = $102 → gap 中点 $101 是 measuring gap

### 9.3 双腿 MM（A-B-C-D 结构）
- **Bull MM**：A(low) → B(high) → C(pullback low) → D(目标 = C + (B-A))
- **Bear MM**：镜像
- 通常用于 spike + channel 或 flag 后的延续目标

### 9.4 交易中使用
- 作为**目标价**（TP），而非入场依据
- 配合其他入场信号，达到 MM 时平仓或减仓

---

## 10. EMA20 的角色

### 10.1 Brooks 的 MA 规则
- 本套书固定使用 **20 EMA**（exponential moving average）
- 不推荐 SMA
- 其他周期（50/200）基本不用

### 10.2 EMA20 作用
1. **动态支撑/阻力**：趋势中多次回踩 EMA20
2. **趋势定义**：
   - 多数最近 10-20 根 bar **在 EMA20 上方** → bull bias
   - 在下方 → bear bias
3. **Moving average gap bar (gap bar)**：bar 未触 EMA（在上方的bar低于EMA or 下方的bar高于EMA 也算）
4. **20 MA gap bars**：20+ 根连续未触 EMA → 下次回归 EMA 常是测试 trend extreme

### 10.3 Moving Average Pullback
- 强 bull trend 中，first pullback bar 出现 gap bar（low 高于 EMA20）= 常见买入 setup
- 入场：gap bar 后首次反弹的 H1/H2
- 止损：gap bar low 下 1 tick

---

## 11. Major Trend Reversal (MTR) —— Reversals 书 Ch3（核心！）

### 11.0 Brooks 严格定义（原话）
> "A major trend reversal means that there are two trends on the chart in front of you, with a reversal in between them."

- 不是 always-in 方向的小翻转（那种一天发生多次）
- 必须是 **bull 趋势 → bear 趋势**（或反之），屏幕上能看到两段趋势

### 11.1 四要素（MUST ALL HOLD）
> "Four things are needed for a major trend reversal:"

1. **A trend on the chart in front of you.** —— 图上有明确趋势
2. **A countertrend move strong enough to break the trend line and usually the moving average.** —— 反向动作足够强，破 TL 且通常破 EMA
3. **A test of the trend's extreme, and then a second reversal.** —— 测试老极值并再次反转（HH/DT/LH 在顶部，LL/DB/HL 在底部）
4. **The second reversal going far enough for there to be a consensus that the trend has reversed.** —— 第二次反转走得够远

### 11.2 关键概率统计（Brooks 明确给出）
- **平均 MTR setup**：40% swing profit + 30% small profit + 30% small loss = **70% 盈利概率**（含 scalp）
- **最佳 MTR setup**：60% 以上 swing profit 概率
- **~50% MTR 只变成 trading range**（而非真反转）——但 TR 仍有大两段可交易
- **80% 反转尝试失败**（变成 flag） —— 这是为什么要等 second entry
- **inertia（惯性）**：market 倾向继续做它刚在做的事

### 11.3 测试类型（都当作 double top 处理）
顶部测试的 3 种形态：
- **Higher High (HH)**：轻微穿越老高 → 失败反转 = 第 **1 段** 下跌起点
- **Double Top (DT)**：精准测试到 tick → 第 2 段起点（HH 之后）
- **Lower High (LH)**：未到老高就反转 → 第 **2 段** 下跌起点
> "Whether a top comes from a HH, a perfect DT, or a LH is irrelevant, because they all represent the same behavior."

底部测试镜像：LL / DB / HL

### 11.4 测试强度判断（决定是否真反转）
**反弹到测试老极值**时，判断 channel 强度：

| 特征 | **强反弹 = 趋势恢复** | **弱反弹 = 反转即将发生** |
|---|---|---|
| 斜率 | 陡峭，接近或超过原趋势斜率 | 明显低于原趋势斜率 |
| bar 重叠 | 重叠少，bar 紧密 | 重叠多（磕磕绊绊） |
| opposite trend bars | 无 | 多根反向 bar |
| tails | 小 tail | 大 tail（特别顶部） |
| 形态 | 直拉无暂停 | wedge 形状 |
| 突破后 | 5+ bar 强突破老高 | 失败或仅 1-2 bar 穿越 |

> "If the move to a higher high goes five or more bars above the old bull high, traders usually should begin the process from the beginning and wait for another break below a bull trend line."
>
> —— **HH 超过 5 bar 要重新计数**

### 11.5 入场时机（3 种策略，trader's equation 都是正）
**策略 A —— 激进（低 P 高 R）**
- 入场：第一次反转 bar 触发（step 3 触发）
- P ≈ 40%，R/Risk ≥ 3:1
- 适合已经稳定盈利的 trader

**策略 B —— 等 always-in 反转（稳健）**
- 入场：明确 always-in 翻转后的 pullback
- P ≈ 60%，R/Risk ≥ 1.5:1
- **推荐做法**（Brooks guideline #32/62）

**策略 C —— 等 second entry（保守）**
- 入场：第一次反转失败后的 LH（第二次机会）
- P ≈ 60%+，R/Risk ≥ 2:1
- 最适合新手

### 11.6 止损与目标
- **止损**：第二次反转的 extreme 之外（LH 高点上 1-2 tick / HL 低点下 1-2 tick）
- **第一目标**：测试老趋势开始处（wedge/flag 的起点）
- **swing 目标**：从测试反转处起 1x MM

### 11.7 时间周期关系
- MTR 的"段"在**更小周期**上是正常趋势
- 例：15m 的 MTR 两段各 10 bar → 在 5m 上是各 30 bar 的 mini-trend
- Brooks 原话："If the legs that break off the trend line and test the trend's extreme have only two bars on a 5 minute chart, traders will not see this as a major trend reversal."

### 11.8 Fibonacci 可选（Brooks 不太信）
> "Some traders like to see a Fibonacci 61.8 percent retracement on the rally to the lower high. However, a 61.8 percent retracement is never as precise as the number leads one to believe."
- 61.8% 和 60%/63%/67% 差别不大
- 建议看 50%（基础）、67%（2x risk）两条线即可

---

## 12. Spike and Channel

### 12.1 Spike 阶段
- Breakout 成强 spike：3-10 根几乎无回调的强趋势 K 线
- 其间交易高概率 with-trend（scalp pullback 即可）

### 12.2 Channel 阶段
- Spike 末端动量减弱 → 双向交易的 channel
- Channel 的 TL 斜率 < spike 斜率
- 此时：
  - **Pullback to EMA = 顺势再入场机会（风险高于 spike 阶段）**
  - **Reach TCL = 反向 scalp 机会**

### 12.3 典型 MM Target
- Spike 顶部 + (spike 高度) = 最终 channel top 目标
- 约 2/3 的 spike-channel 走到 1x MM，1/3 走到 2x

### 12.4 Channel 结束信号
- Break below channel TL（多头 channel）
- Wedge 在 channel 末端
- Climax + reversal bar

---

## 13. 趋势日分类（Trend Day Types）

### 13.1 Trend from the Open
- 开盘第 1-3 根就启动趋势
- 开盘价基本是全天高/低点
- 通常是 trend day（不会变成 TR）

### 13.2 Small Pullback Trend
- 全天 pullbacks 都很小（1-3 bar）
- EMA 几乎不被触碰
- 典型的 "melt-up / melt-down"

### 13.3 Trending Trading Range Day
- 连续的 TR，每个 TR 都向同方向移动
- 类似阶梯（stairs）形态
- **Stairs**：3+ 个 trending swings，每个包含在一个斜向 channel 内

### 13.4 Trend Resumption Day
- 开盘是昨日趋势的延续
- 通常是 spike and channel

### 13.5 Broad Channel Trend / Stairs
- 每个 stair 是独立 TR
- TR 之间有 breakout
- **Shrinking stairs**：每次 breakout 比前一次小 → 动量衰减 → 可能反转

### 13.6 Reversal Day
- 开盘朝一个方向，收盘反向
- 多在 open drive 后出现 MTR
- 典型 setup：opening reversal + test of opening high/low failed

---

## 14. Trading Range (区间) 交易

### 14.1 TR 识别
- 连续重叠 bar + 无明确趋势
- 形态：barbwire, ledge, bear/bull flag
- 20 根以上 bar 在同一区间 = 强 TR

### 14.2 TR 交易原则
1. **只在边缘交易**（卖顶部、买底部）
2. **至少等 second entry**（不做首次触边）
3. **目标**：对侧边缘（profit = range width / 2 到 full range）
4. **止损**：出边缘 2-3 tick 外（不给 failed breakout 空间）

### 14.3 TR 边缘识别
- Prior swing high/low
- Round numbers
- EMA20 or EMA50
- HTF 级别的 significant price

### 14.4 Endless Pullback
- Channel 持续 20+ 根 → channel 变成 TR
- 每次 "pullback" 可能不再 pullback 回趋势，而是延续成反向 breakout
- 此时 countertrend 概率 ≈ 50%，不如观望

---

## 15. Tight Trading Range & Barbwire

### 15.1 Barbwire
- 3+ 根大量重叠 + 包含 doji + 明显 tails
- 意义：**breakout mode setup**（双向挂单等待 breakout）
- **最危险区域**：多数 breakout 失败 → 变成 trap
- 策略：**不交易**，等明确 breakout + follow-through 再入场

### 15.2 Tight Trading Range (TTR)
- 2+ 根重叠，多 doji，逆转难以交易
- 同样是 breakout mode

### 15.3 Ledge
- **Bull ledge**：小 TR，底部由 2+ 根相同 low 组成（水平支撑）
- **Bear ledge**：镜像（水平阻力）
- Ledge 是 breakout 前的磨合 → 一旦 breakout 常延续

---

## 16. 入场 / 出场 / 仓位管理

### 16.1 入场方式
1. **Stop entry**（最常用）：在 signal bar H/L 外 1 tick 挂 stop
2. **Limit entry**（进阶）：回踩某位置时挂 limit（风险：miss entry）
3. **Market entry**（激进）：confirmed breakout 时 market 入

### 16.2 止损放置
- **Signal bar stop**：signal bar low (bull) / high (bear) - 1 tick
- **Beyond entry bar**：entry bar low/high - 1 tick（更紧）
- **Money stop**：固定美元/点数（Emini 常见 2 pts）
- **Price action stop**：前一个 swing low/high 外

### 16.3 目标分级
| 交易类型 | 目标 | 持仓时长 | 适用 |
|---|---|---|---|
| Scalp | 1R（Emini 4-tick） | 几 bar | TR、弱 always-in |
| Swing | 2-4R | 几小时 | 明确趋势 with pullback |
| Trend | 5-10R | 日内 to 跨日 | 强 trend 全程 |

### 16.4 Scale Out (分批出场)
- Brooks 推荐**大多数交易者**使用 2-3 份仓位
- 1/3 scalp（1R 出）
- 1/3 swing（2-4R 出）
- 1/3 runner（trail stop 直到破位）

### 16.5 Trailing Stop
- **Below swing low (bull)** / above swing high (bear)
- **Below EMA20**：激进 trail
- **Below prior pullback low**：中等 trail

### 16.6 Breakeven Stop
- 不是普适推荐！Brooks 观点：移到 BE 过早 → 经常被 BPB test 扫
- 只在**已盈 2R+** 且**出现 countertrend setup**时才移

---

## 17. Trader's Equation 计算

### 17.1 基本方程
```
P(success) × Reward - P(failure) × Risk > 0
```

### 17.2 Brooks 概率量化
| 词 | 概率 |
|---|---|
| likely / probably / usually | ≥ 60% |
| neutral / unclear | 50% |
| unlikely | ≤ 40% |
| about to / almost certain | ≥ 80% |

### 17.3 实操例子
- Setup：2R 风险 vs 4R 目标
- 需要：P(success) × 4 > P(fail) × 2
- 即 P(success) > 0.33
- 在 likely (60%) 环境下：0.6 × 4 = 2.4 > 0.4 × 2 = 0.8 → 好 trade

---

## 12bis. Trend Lines（趋势线）—— Trends 书 Ch13

### 12bis.1 定义与画法
- **Bull TL**：画过 bull trend 的 lows
- **Bear TL**：画过 bear trend 的 highs
- **TCL（Trend Channel Line）**：在 trend 同方向但画在 bar 的 opposite side（bull 的 TCL 在 highs 上方）
- **画法**：
  - 最常用：两个以上 swing lows/highs 连接
  - Linear regression / best fit
  - 基于 TCL 平行线拖拽（少用）
  - **Wedge 特殊**：忽略 tails，只用 candle bodies 画

### 12bis.2 TL 使用场景
1. **With-trend entry on pullback**：价格回到 TL 附近 + reversal bar → 顺势入场
2. **Counter entry after TL break**：TL 被破 + pullback 测试 old extreme → 反向入场
3. **Sign of momentum loss**：每次新 TL 都比前一条更平 → trend 衰减

### 12bis.3 TL 核心判断规则
- **Test of TL after break**：每次 TL 被破后，**大概率**会有 pullback 测试 old trend extreme
  - 结果：continuation / reversal / TR
- **Repeated tests of same TL**：
  - 大多数：最终 breakout 反转尝试
  - 少数：market 离开 TL，trend accelerates（约 20%）
- **Steeper TL = less reliable**：越陡的 TL 越短命，被 sideways 都能破

### 12bis.4 Major Trend Line
- 跨 10+ bars 的 TL
- Major TL break = 市场不再单方控制，双向交易增加
- **Major TL break 后**：必测试 old extreme（HH or LH）

### 12bis.5 新手坑（原文警示）
> "Most breakouts fail!"

- 新手看到强 bar 破 TL → 追空 → 结果 most breakouts 失败 → 被扫损
- 老手相反：TL 处挂 **limit 多单**（bull TL），等破 TL 再反弹
- **破 TL 只是 first sign 不再单方控制，不是 trend 已反转**

---

## 12ter. Pattern Evolution（形态演化）—— Trends 书 Ch12（关键实战）

### 12ter.1 核心认知
> "Reliable patterns fail about 40 percent of the time and often evolve into larger patterns."

- 40% 的"可靠形态"失败
- 失败不等于"反向" — 常演化成更大的形态
- **Brooks 哲学**：不要纠结标签，**持续读 price action** 并根据当下结构调整

### 12ter.2 常见演化链

| 起始形态 | 失败后演化 |
|---|---|
| Final bear flag 没能反转 | → Breakout pullback sell setup → Wedge reversal setup → 或 larger TR → larger final flag |
| Bull spike and channel | → TR → Double bottom bull flag |
| H2 short setup | → Fails → Wedge bull flag （给 LONG 机会）|
| Low 2 buy setup | → Fails → Spike and channel top |
| First-hour double top | → Often evolves into double bottom bull flag（双向都触发）|
| Failed high 1 | → High 2 setup |
| Failed high 2 | → High 3 = wedge bull flag |
| Expanding triangle 5-push | → Sometimes expands to 7-push |

### 12ter.3 实战规则
**当形态失败时**：
1. **不要**坚持原形态方向
2. 观察几根 bar：是 sideways 还是 immediate reversal？
3. 如果 immediate reversal → 前面 trapped traders 提供动能 → **反向做 scalper's profit at minimum**
4. 如果 sideways → 可能 morph 成更大形态 → **重新评估**，把新形态当独立信号看

**Aggressive traders**: 第一个形态入场 + 第二个（演化的）形态也入场。
**Conservative traders**: 只做第二个（更大/更明确）的形态。

### 12ter.4 永恒真理
> "It does not matter whether you label the larger pattern as an expanded version of the original pattern. Names are never important."

**不要死磕形态名**，看的是：
- 当前 always-in 方向
- 最近 bar 的质量（trend bar / doji / signal bar）
- 是否 second entry / trap
- Trader's equation 是否有利

---

## 17bis. Final Flags / Terminal Flags —— Reversals 书 Ch7

### 17bis.1 定义
> "Every reversal follows some kind of flag and therefore is a type of final flag reversal."

- **Final flag** = 趋势末端的 flag，其 breakout 失败后趋势反转
- 每次反转**必然**通过某种 flag 发生（因此"final flag"是普遍概念）

### 17bis.2 Final Flag 的 9 个特征
1. **位置**：已经走了数十根 bar 的长趋势中
2. **形态**：mostly horizontal；多根重叠 bar；反方向 trend bar；大 tail 多
3. **1-bar 版本**：单根 pause bar 在强 spike 之间也算 final flag
4. **Tight trading range** 常常成为 final flag（sideways 有磁力，breakout 往回被吸）
5. 可以是**连续两个水平 flag**，第二个更小
6. 可能在 climax 后形成，其 breakout 甚至不超过老极值
7. 可能**没有 breakout** —— 直接演化成新趋势
8. Breakout 反向后若 failed final flag，趋势重启
9. 交易者希望 **one more scalp**，所以 breakout 很快被卖（因为都想小幅获利）

### 17bis.3 Final Flag Breakout 的 3 种模式
**Bull trend 中的 final bull flag**：
- **A**：breakout 超过老 high → **HH 反转**（下跌）
- **B**：breakout 不到老 high → **LH 反转**（更弱）
- **C**：根本没有 upside breakout → 直接向下破 → flag 本身变 final flag

### 17bis.4 入场规则
1. 识别长趋势中的横盘 flag
2. 等 flag 的 breakout（方向对趋势 while）
3. Breakout 后 **1-3 bar 内出现反转信号** → 入场反向
4. 目标：flag 中部或 old flag 起点
5. 止损：breakout 极值外

### 17bis.5 Failed Final Flag（反向再反向）
- Final flag breakout → 触发反转 → 反转快速失败 → **breakout pullback** → 趋势恢复
- 这种情况下：breakout pullback 入场有效（原方向）

### 17bis.6 Magnetic Effect（磁力效应）
> "Two-sided trading exerts a magnetic pull that tends to draw the market back to that level after a breakout."

- 横盘区间对市场有磁力
- breakout 出去后经常被拉回
- 所以 final flag 的 breakout fade 策略有效

---

## 17ter. Double Top/Bottom Pullbacks —— Reversals 书 Ch8

### 17ter.1 定义
**Double Bottom Pullback (DBP)**：
1. 先有 sell-off 形成 double bottom（或 triple bottom / triangle / H&S bottom）
2. 从 DB 向上 breakout（哪怕只 couple bar）
3. **Higher low pullback** 测试 DB 附近（**略高于** DB 低点）
4. 这个 HL 就是 DBP 买入信号

**Double Top Pullback (DTP)**：镜像

### 17ter.2 关键：Brooks 说它可以叫 5 种名字
> "It does not matter if it is a triple bottom, a triangle, a head and shoulders bottom, a final flag, or a double bottom pullback — the significance is the same."

**所有 3-push 底部都当 DBP 处理**：
- Triple bottom
- Triangle
- Head and shoulders bottom
- Final flag reversal
- Double bottom pullback

### 17ter.3 强 DBP 的判定
- **强**：第二个 bottom **略低于** 第一个（防止被误当做弱的 HL）
- **弱**：第二个 bottom **明显高于** 第一个（可能只是 2-leg up correction）
- **signal bar 强**：bull reversal bar，body ≥ 50%，close 靠近高点

### 17ter.4 不可靠情况（Brooks 警告）
> "If the second bottom does not at least reach the first, there is a risk that the bottom is forming only a two-legged sideways to up correction, thereby making it better to look for a scalp long rather than a swing."

- 第二底没触及第一底 → 只做 **scalp**，不 swing
- **强 bear trend 中**不要找 DBP，即使图上出现（channel 能持续远超你想象）
- 必须**先有 trend line break** 或 MA 突破 → 才能考虑 DBP

### 17ter.5 入场规则
1. **signal bar**：HL 或 LH 的 bull/bear reversal bar
2. **入场**：signal bar 反方向 breakout + 1 tick
3. **止损**：signal bar 极值外 1 tick（激进）或 DB 低点下 1 tick（保守）
4. **目标**：测试原 breakout 高点 / MM 1x

### 17ter.6 DBP 同时存在 DT 的情形
- 如果 TR 既有 DB 又有 DT → **triangle 形态**
- breakout 方向不明 → 等 breakout 后决定

---

## 17qua. Best Trades —— Reversals 书 Ch24 核心清单

Brooks 在 Ch24 展示 18 张图，每张标注"最佳交易"，归纳出以下高频组合：

### 最可靠的 setup 组合（按出现频率）
1. **Higher high MTR + Lower high pullback short**（第二次机会）
2. **Wedge top + Second-entry short**
3. **Final flag reversal + Two-legged rally**
4. **Double top bear flag + Low 2 short at MA**
5. **Double bottom pullback + Breakout test**
6. **Moving average gap bar**（反向 pullback 到 MA）
7. **Expanding triangle top/bottom**（扩张三角末端）
8. **Island top/bottom**（与前后断开的孤岛反转）
9. **Breakout pullback（BPB）**：破 TR 后回测成功
10. **Two failed attempts + Reversal**（两次同方向失败 → 反向大概率成功）

### 判断"最佳交易"的 6 个维度
1. **Strong signal bar**（trend bar with small tail）
2. **Good context**（明确趋势或反转背景）
3. **Second entry**（更高概率）
4. **TL / TCL 配合**
5. **MA interaction**（gap bar 或 MA test）
6. **Trader's equation > 1**（至少 1:1 R:R + 60% 概率）

---

## 17quinque. Trading Guidelines —— Reversals 书 Ch25（Brooks 78 条原则精选）

### 交易哲学
**#2**: 一切都在"灰雾"中。没有完美清晰的形态。**Close is close enough**。
**#4**: 机构会消灭大优势。任何交易的 R/R + P 都不能同时极高。
**#15**: 60% 不总是 60%。在强趋势的 pullback 中，60% setup 可能变成 80%。
**#17**: **Market inertia**。趋势中 **80%** 反转尝试会失败；TR 中 **80%** breakout 会失败。
**#30**: 市场永远**不确定何时走够**，但**总是确定何时走过头**。**Excess is what stops inertia.**

### 仓位与 R:R
**#7**: 所有 setup 来自 4 种基本动作：
- Buy above bar on stop（stop entry）
- Sell above bar with limit（fade limit）
- Buy below bar with limit（fade limit）
- Sell below bar on stop（stop entry）

**#43**: 建议从 SPY 200-500 股开始，而非直接交易 Emini。
**#58**: 未稳定盈利前，**R:R ≥ 1:1**（否则 60% 胜率都赔）。
**#60**: 经验者可**scale in**，改善方程（初始低概率 + 加仓高概率）。

### Always-In 与方向
**#8**: 每根 bar 收盘后最重要判断：**下一根 bar 的 buyers 还是 sellers 更多？**
**#17 推论**: 趋势里 80% 反转失败 → **fade 大多数反转信号更赚**
**#54**: 每根 bar 要么 trend，要么 TR。必须选一边的 always-in 方向。
**#73**: 若上月亏损，**本月不做反转**。7/10 根 bar 在 MA 上方 → 只做多。

### 反转交易
**#32**: **从不做反向交易**，除非：
- 先有**明确 TL break**
- Signal 是 **always-in reversal** 的合理 setup
**#34**: **Too early is always worse than too late**。入早常失败，入晚仍获利。
**#62**: 做反转必须等：**significant TL break + strong reversal bar at test of extreme**。

### 趋势交易
**#56**: **Most countertrend setups fail, most with-trend setups succeed.**
**#61**: 除非你开始做 **with-trend pullbacks**，否则赚不到钱。
**#44**: 强趋势时，**买 high 2 / 卖 low 2** 即使在日内高/低点也可以做（"buy high, sell higher"）。

### 最忌讳
**#16**: 一天最重要的技能是**把自己从差 trade 里说服出来**
**#52-53**: **Tight TR 是最差环境**，stop entry 几乎必亏。**TR trumps everything**，不管有多少其他原因要交易。
**#68**: **Never cherry-pick**。要么 swing 前 2-3 个最佳 setup，要么 scalp 所有 valid setup。
**#74**: **新手只做最佳交易**。两三小时不开仓也没关系。

### 形态
**#33**: 80% 反转失败 → **把每个顶看作 bull flag 的开始，每个底看作 bear flag 的开始**
**#35**: 所有形态都会 fail，fail 后**通常再 fail** → 常成**高概率 breakout pullback**
**#67**: **Always look for two legs**。2 次尝试同方向失败后，反向大概率成功。

### 实操
**#24**: 始终有保护性 stop。危险不在市场，而在你自己。
**#40**: **Simple is better**。一个图 + 无指标。两个图会让你只接受同时信号（几乎不出现）。
**#48**: **Good fill, bad trade**。若市场让你比预期更好入场 → 怀疑。
**#70**: 仓位中的 trade 不如预期 → 假装自己空仓。**若现在不会入场，那就出场**。
**#75**: **纪律是赢家最重要的特征**。
**#76**: 第二重要特质：**能够几小时什么都不做**。
**#77**: 提高**仓位规模**而非交易数量。Emini 日均 2 pt × 50 手 = 7 figures/year。

---

## 17sex. Tight Trading Range (TTR) —— Trading Ranges 书 Ch22（最重要 TR 类别）

### 17sex.1 定义
> "A tight trading range is a common pattern that has been called many different things... a sideways channel of two or more bars with lots of overlap, multiple reversals, many dojis, prominent tails, and both bull and bear bodies."

**识别特征**：
- 至少 2 根 bar 横盘
- 大量重叠 bar
- 多次反转
- 多根 doji
- 明显 tail
- 同时有 bull 和 bear body

**规模基准**：Emini 日均 range 10-15 pt → TTR **≤ 3 pt**（有时 4-5 pt 若 bar 大）

### 17sex.2 "TTR Trumps Everything"（最高优先级规则）
> "A tight trading range trumps everything. That means that it is more important than every good reason that you have to buy or sell."
>
> "Entering and exiting on stops in a tight trading range is a losing strategy."

- 无论图上有多少"好信号"，**TTR 中的 stop entry 都是输策略**
- 只有顶级 trader 用 **limit order fade** 可以盈利
- **大多数 trader**：**完全不交易**，等 breakout

### 17sex.3 TTR 的统计
- 跟随 bull leg 的 TTR：breakout **向上的概率 = 51-55%**（非常接近 50%）
- 跟随 bear leg 的 TTR：breakout 向下 51-55%
- 气候反转后的 TTR：**任意方向 50-50%**

### 17sex.4 从 TTR 突破的交易法
**推荐流程**（Brooks 原话）：
1. **等** breakout（不预判方向）
2. breakout bar 完成
3. **等 1-3 bar 内**失败或 pullback
4. 若 breakout pullback → 顺 breakout 方向**入场**
5. 若 breakout 快速失败 → **反向**入场（即做 opposite side breakout）

### 17sex.5 如何知道自己在 TTR（信号）
在连续以下现象时立即停止 stop entry：
- 连续 5-6 根 bar 重叠 ≥ 50%
- EMA20 变平
- 多根 bar 有两侧大 tail
- 2 次以上"漂亮 setup"失败
- 连续 14 bar 在 3 pt range 内（Emini）

### 17sex.6 何时 TTR 延续
- TTR **通常是延续形态**（不是反转）
- 若 TTR 前是强 trend：常演化为 trend resumption day
- 第一小时强 trend → 几小时 TTR → 收盘段 breakout 同向（2x MM = 原 leg 大小）

---

## 17sept. Trader's Equation —— TR 书 Ch25（数学基础）

### 17sept.1 三变量
```
Expected Value (EV) = P(win) × Reward − P(loss) × Risk
```
**交易的唯一标准**：EV > 0

### 17sept.2 Brooks 的概率 × 回报表（黄金参考）
| P(win) | 最低 R:R 比 | 必要回报 |
|---|---|---|
| 70%+ | 0.5 | reward ≥ 0.5 × risk |
| 60%+ | 1.0 | reward ≥ 1 × risk |
| 50% | 1.5 | reward ≥ 1.5 × risk |
| 40% | 2.0 | reward ≥ 2 × risk |
| 30% | 3.0 | reward ≥ 3 × risk |

**关键**：
- 60% 胜率 + 1:1 R:R = 盈亏平衡线
- 要赚钱必须 EV 明显 > 0（比如 60% 胜率时 R:R ≥ 1.5）

### 17sept.3 Brooks 列出的 High Probability (60%+) Setups（**金牌清单**）
| 序号 | Setup | 说明 |
|---|---|---|
| 1 | **High 2 pullback to MA in bull trend** | 最经典做多 |
| 2 | **Low 2 pullback to MA in bear trend** | 最经典做空 |
| 3 | **Wedge bull flag pullback in bull trend** | 3-push 回调做多 |
| 4 | **Wedge bear flag pullback in bear trend** | 3-push 回调做空 |
| 5 | **Breakout pullback from bull flag** | BPB 做多 |
| 6 | **Breakout pullback from bear flag** | BPB 做空 |
| 7 | **High 1 in strong bull spike**（非 buy climax 后） | 强 spike H1 |
| 8 | **Low 1 in strong bear spike**（非 sell climax 后） | 强 spike L1 |
| 9 | **Short at top of TR, especially second entry** | TR 顶做空 |
| 10 | **Buy at bottom of TR, especially second entry** | TR 底做多 |
| 11 | **MTR after strong TL break + test of extreme + good signal bar** | 主反转 |
| 12 | **Strong final flag reversal** | 末端旗反转 |
| 13 | **3rd/4th push in stairs pattern** | 楼梯形态第 3-4 推 |

### 17sept.4 70% Probability Setups（scalp 级别）
- 所有上述 setup **若发生在明确趋势 + second entry 位置**

### 17sept.5 50% Probability Setups（需要 1.5:1 R:R）
- TR 中间做反向（trend reversal 位置）
- Scaling into TR 的第 1 次入场
- 买/卖 tight TR 期待 breakout

### 17sept.6 40% Probability Setups（需要 2:1 R:R）
- 强趋势末端做反向到 clear R/S（counter-trend）
- Fade magnet（向 MM 目标的 fade）
- Fade 过大 climax trend bar 在支撑/阻力位

### 17sept.7 Directional Probability 原则
> "If you are uncertain, assume that you have a 50 percent of winning or losing."
> "If you are confident that the signal looks good, assume that you have a 60 percent chance of winning."

- **不确定** → 默认 50%
- **setup 看起来好** → 假设 60%
- 不要比这更乐观（70%+ 只给顶级 scalper）

---

## 17oct. Need Two Reasons to Take a Trade —— TR 书 Ch26

### 17oct.1 核心规则
> "You need two reasons to take a trade, and any two reasons are good enough."

- 只有 1 个理由 → **不做**
- 2 个理由 → 可以入场
- 3+ 理由 → 高概率

### 17oct.2 例外：单理由可以做的情形
1. **强趋势 + pullback** 自带双理由（趋势 + pullback）
2. **TL overshoot + 好 reversal bar** 自带双理由
3. **Second entry** 本身就是第二个理由（因为已有第 1 次信号）

### 17oct.3 可接受的"理由"（Brooks 列出）
- Good signal bar pattern（reversal bar / 2-bar reversal / ii）
- MA pullback in trend（especially 2-legged H2/L2）
- Breakout pullback (BPB)
- Pullback in clear always-in market
- Test of support/resistance（TL / TCL / breakout test / MM target）
- Dueling lines（两条 TL 交会）
- H2 at bull trend / L2 at bear trend（或 TR 上下界）
- Micro DB / DB / final bear flag → bull reversal
- Micro DT / DT / final bull flag → bear reversal
- H3 wedge bull flag pullback
- L3 wedge bear flag pullback
- H4 / L4 flag
- Weak H1 / H2 signal bar at TR top（looking for short）
- Weak L1 / L2 signal bar at TR bottom（looking for long）
- **Failure of anything**（breakout 失败 / flag 失败 / TL overshoot reversal / 未达 target reverse）

### 17oct.4 计数方法
例：bar A 是一个 setup，要做它需要满足至少 2 条。
- H2 买入 + 在 MA 上 + 在 TL 上 + signal bar 强 + second entry → **5 reasons = 最强**
- H2 买入 + 在 MA 上 → **2 reasons = OK**
- 只看到一个 H2 形态 → **1 reason = 不做**

---

## 17nov. Entering on Stops —— TR 书 Ch27

### 17nov.1 核心原则
> "Entering on a stop is the single most reliable entry approach, and beginners should restrict themselves to it until they become consistently profitable."

- **Stop entry** = 顺着 momentum 入场（至少 1 tick 的 mini-trend 证实）
- 新手 = **只用 stop entry**
- 经验后加 limit entry

### 17nov.2 标准流程
1. Setup 完成 = signal bar
2. 下一根 bar 时：buy stop 1 tick 高于 signal bar high（bull）/ sell stop 1 tick 低于 signal bar low（bear）
3. 触发 = entry bar
4. **止损**：1 tick 超过 signal bar 极值
5. **Entry bar 关闭后**若强 → 收紧止损到 entry bar 极值 1 tick

### 17nov.3 Emini 的数字规则
- **要 4-tick scalp → 需要 6-tick 移动**（entry 1 tick + 4 tick 到限价 + 1 tick fill 确认）
- **要 8-tick scalp → 需要 10-tick 移动**
- **风险 2 pt → 需要 2 pt 以上目标**（不然 60% 胜率都亏）

---

## 17dec. Entering on Limits —— TR 书 Ch28

### 17dec.1 适用场景
- 强 trend 中 **spike phase** → stop entry
- **Channel phase**（10 bar+）→ 考虑 limit entry
- 长 channel（20 bar+）接近阻力 → 反向 limit entry

### 17dec.2 Limit Entry 的 12 种情境
1. 错过 stop entry 几秒 → limit 回原价
2. 强 bull spike 中 strong bull bar 的 close 处 buy limit
3. 强 bear spike 中 strong bear bar 的 close 处 sell limit
4. Bar 还没关闭前做 limit fade（如 2-tick 下低于当前 high）
5. Micro gap breakout：breakout bar 前一根的 high 处 buy limit
6. 强 bull spike 中 low of prior bar 处 buy limit
7. 强 bear spike 中 high of prior bar 处 sell limit
8. 强 bull 中 ii pattern 底部 1 tick 上 buy limit（~60% P）
9. Always-in flip bar 后的 measuring gap 水平 limit entry
10. Sell limit 在 bull flag 顶部（TR 内）
11. Buy limit 在 bear flag 底部（TR 内）
12. 强 trend + 弱 counter signal bar → fade 它的极值

### 17dec.3 Limit Entry 心理挑战
- Stop entry = 市场**向你走**时入场（舒服）
- Limit entry = 市场**远离你**时入场（痛苦）
- 因此 **仓位减半** 是常规（若错可 scale in）

---

## 17ter-decim. Protective & Trailing Stops —— TR 书 Ch29

### 17ter-decim.1 两种基本止损
- **Money management stop**：固定 $ 或 tick 数（Emini 常用 2 pt）
- **Price action stop**：signal bar / swing low / TL 外 1 tick

### 17ter-decim.2 Brooks 推荐组合
- **Signal bar 正常大小**：price action stop at signal bar 极值 - 1 tick
- **Signal bar 异常大**（>6 pt Emini）：money management stop（3 pt）+ 减仓位
- **Doji entry bar**：保留原 signal bar 止损（不收紧）
- **Strong trend entry bar**：entry bar close 后收紧到 entry bar 极值

### 17ter-decim.3 Trailing Stop 规则
**Swing trade 要 trail**：
1. 新 swing high 创建 → 止损移到**最近 swing low 下** 1 tick
2. 或直接 move to breakeven（若不想被测试第二次）
3. 进入 TR 后：**不要 trail 到 pullback low 下**（TR 常破 pullback low）
4. 应改为：close of bull trend bar 出场

### 17ter-decim.4 Break-Even Stop 风险
- Brooks 观点：BE stop **不是必须**
- 过早移到 BE 常被 BPB test 扫
- 规则：**已盈 2R+ 且出现 counter-trend signal** 才移 BE

### 17ter-decim.5 最大容忍 pullback 宽容度
- Emini 日均 range < 15 pt → 趋势中 pullback 很少超过 **7 pt**
- 可用规则：pullback 超过 **50-75% 日均 range** → 止损/退出

---

## 17quater-decim. Profit Taking —— TR 书 Ch30

### 17quater-decim.1 分档出场
**60% P + 2R reward 的 trade** = 一天难得 setup，每天 1-2 次

**基础方案**（多数 trader）：
- Scalp 部分：1R 出（50-100%）
- Swing 部分：2-4R 出
- Runner 部分：直到 opposite signal

### 17quater-decim.2 OCO 订单（强烈推荐）
- 入场同时设置 bracket order（stop + limit）
- 自动 one-cancels-the-other
- 避免手动操作失误 + 情绪干扰

### 17quater-decim.3 Scalp vs Swing 决策
**Scalp**（限利 1R）：
- TR 中
- Counter-trend
- 弱 setup
- 需要 ≥ 60% P

**Swing**（目标 2-4R）：
- 强 trend with-trend
- 明确 breakout
- second entry 方向
- 可接受 40-50% P 若 R/R 3:1+

### 17quater-decim.4 Brooks 实战 benchmarks
- **Emini**：日均 range 10-15 pt；好 setup 风险 2 pt 目标 2-4 pt
- **EUR/USD**：日均 100 ticks；pullback to MA 风险 10 ticks 目标 20 ticks
- **10Y Treasury futures**：日均 32 ticks；风险 6 目标 8 ticks

---

## 17quinque-decim. Scalp vs Swing vs Trade vs Invest —— TR 书 Ch24

### 17quinque-decim.1 Brooks 术语区分
| 类型 | 周期 | Reward/Risk | 胜率要求 | 行为 |
|---|---|---|---|---|
| **Investor** | 6 月 - 多年 | 不重要 | 基本面 | 愿意加仓输仓 |
| **Trader** | 1-几天 | 1.5-2x | 60%+ | 第一 pause 减仓 + BE stop |
| **Intraday Swing** | 15min-1天 | 2-4x | 40%+ | 持有 pullback，2-4 大波段 |
| **Scalper** | 1-15分钟 | 1:1（最低） | **70%+** | 不容忍任何 pullback |

### 17quinque-decim.2 Scalp 数学警告（Brooks 核心）
> "On one-point scalps, you have to win on over 67 percent of your trades just to break even."

- **Scalp 需要 70%+ 胜率**（新手 scalp 几乎必亏）
- Scalping 5m Emini：R = 2 pt，T = 1-3 pt
- 若无法让 T ≥ R → **不做 scalp**
- Brooks 强烈推荐：新手**只做 swing**，1 天 2-3 笔最佳 setup

### 17quinque-decim.3 两者的数学关系（同一市场）
> "Swing traders take the opposite side of all scalps."

- 如果 scalper 有 60% P + 1:1 R:R（期望 +0.2R）
- 对手 swing trader 只有 40% P → 他需要 **R:R ≥ 1.5:1** 才能盈利
- 因此 swing trader 必然用**更宽止损**、**更远目标**（2-4x）
- Scaling 可以把 swing P 从 40% 拉到 60%

### 17quinque-decim.4 "好 setup = scalp；超级好 setup = swing"
> "If you see a setup that you feel is a very high-probability trade, the trade will likely be a scalp instead of a large swing."
>
> "Whenever there is such an obvious imbalance, the market will correct it quickly."

- 高概率 setup → 市场快速消化不平衡 → 只有 scalp 空间
- 真正 swing 机会来自**不太明显**的 setup（机构未大举介入时）

---

## 17sex-decim. Triangles —— TR 书 Ch23

### 17sex-decim.1 定义（Brooks 宽泛）
> "The minimum requirement for a trading range to be called a triangle is that it has three pushes up or down."

- **三种类型**：
  - **对称 Triangle**：两条收敛线
  - **Ascending Triangle**：水平阻力上 + 上升支撑下
  - **Descending Triangle**：水平支撑下 + 下降阻力上
  - **Expanding Triangle**：两条发散线（rare）
- Brooks 合并处理，**交易方式一致**

### 17sex-decim.2 三角形 = 横盘 TR + Breakout Mode
- 突破通常**延续前趋势方向**（bull trend 中的 triangle 向上）
- 但：只有 **51-55% 偏向**，不足以作为唯一理由交易
- 高度 ≥ 5 bar 可以 fade 两端做 scalp

### 17sex-decim.3 MM 目标
- Breakout 后 MM = 三角形高度
- 超过 MM 后 → trend（而非小幅波动）

### 17sex-decim.4 ii / oo / iii 微型三角
- **ii** (inside-inside) = 2 bar 三角形 = 在更小周期看得到 triangle
- **oo** (outside-outside) = 2 bar 扩张三角
- **iii** (inside-inside-inside) = 3 bar triangle，极强 breakout 信号

### 17sex-decim.5 Expanding Triangle 特殊规则
> "Expanding triangles can be reversal patterns at the end of a trend or continuation patterns within a trend."

- Expanding 顶**常演化**成 expanding 底（反之亦然）
- 失败后的 trade：另一方向 trade

---

## 17sept-decim. Scaling Into & Out —— TR 书 Ch31

### 17sept-decim.1 定义
- **Scale in**：开仓后加仓
- **Scale out**：平仓时分批出（多数人的 default）

### 17sept-decim.2 三种 Scale In 场景
**场景 A —— 顺势加仓（Pressing）**：
- Bull channel 中每次 pullback 加仓
- Bull spike 中快速逐 bar 加仓
- 每次加仓**价格更高**，每次都盈利

**场景 B —— 逆势 fade 加仓**：
- Bear channel 中在每个新 swing high 做空加仓
- 初始亏损 → 等反转 → 总盈利
- **只有经验丰富的 trader 适合**

**场景 C —— Dollar Cost Averaging**：
- 基本面买入，多次定投
- 需要大图牛市背景

### 17sept-decim.3 Brooks 的关键规则
> "Never add to a losing position." —— 这是误导
>
> "The adage refers to countertrend trades. Institutions scale into with-trend trades all the time."

**允许 scale in 的情形**（必须**先有明确计划**）：
1. 强 bull spike 的 pullback
2. 强 bear spike 的 pullback
3. Bull channel 中逐级加仓
4. 任何强趋势的 pullback（在 moving average 下加）
5. TR 两端 fade
6. Breakout 后的 pullback

**不允许 scale in**：
- 反转 trade（盘中新反转，加仓 = 高风险）
- 趋势末 1 小时（时间不够）
- 强趋势**逆向**（Brooks 反复警告）

### 17sept-decim.4 Scaling 的 6 个变量
1. Scale 次数（1 次 or 多次）
2. 每次仓位大小（等量 or 金字塔 or 倒金字塔）
3. 价格间距（固定 tick / swing low / reversal signal）
4. Risk（整仓 stop 距离）
5. Reward（整仓目标距离）
6. Probability（随 scale-in 变化）

### 17sept-decim.5 防亏实操规则
- **初始仓位减半**（留空间给 scale in）
- **总 stop 必须在开仓前算清**
- 若"第二次反向动作"（逆 scale 方向）→ **立即出场**
- 若前提（premise）失效 → **无条件止损**
- 不要把原 trade 变成 investment

---

## 17oct-decim. Getting Trapped In/Out —— TR 书 Ch32

### 17oct-decim.1 定义
- **Trapped in a bad trade**：stop entry 把你拉进错 setup（然后被反向扫止损）
- **Trapped out of a good trade**：止损扫出正 trade（之后方向恢复）

### 17oct-decim.2 为什么会被 trap？
- 机构多种 agenda（hedging / 分批 / 其他周期）
- 多数机构不看 5m 图 → stop run 是副产物
- HFT 专门捕捉这些小反转

### 17oct-decim.3 如何**利用 trap**（反向做对手盘）
Brooks 举例（Figure 32.1）的典型 trap 信号：
- **gap up 日 bar 2 是 bear bar**：触发空单 → 立刻反向被扫 → 那里用 stop entry 做多
- **强趋势中的 countertrend signal**：触发后立刻失败 → 反向做回趋势方向
- **连续 climax 后的 low 2**：触发后失败 → 向上反向
- **ii pattern 的 false breakout**：1 tick 假破 → 反向入场
- **Doji bar 作为 signal bar**：通常质量低，触发后失败概率高

### 17oct-decim.4 Trap 检测的量化特征
1. Signal bar 后 entry 触发
2. **Entry bar 立刻反向**（entry bar 是 opposite reversal bar）
3. 反向 momentum 强（trend bar with body > 50%）
4. 反向 bar 穿越多个前 bar high/low（跨多个 tick）
5. 此时 **做对手盘**：stop entry 反向 / limit 在 trap 极值
6. 止损设在 trap 极值外

### 17oct-decim.5 专业技巧：**Limit Orders at Trap Levels**
- 识别可能 trap → 预放 limit 订单在 trap 极值
- 等 trap 触发 + 反向 → 被动成交
- 止损放在 signal bar 极值外（已经在那里了）

---

## 17nov-decim. Always-In Direction —— Reversals 书 Ch15（**可能是最重要概念**）

### 17nov-decim.1 Brooks 原话
> "This might be the single most important concept in trading."

### 17nov-decim.2 定义（严格）
**Always-In** = "如果强制你**现在**必须持仓（多或空任选其一），你会选哪边？"

- 市场 **任何时候** 都是 always-in long 或 always-in short（没有中性）
- 但 always-in 方向会**频繁翻转**（1 天 10-20 次）
- 普通 trader **不能也不应**每次反转都翻仓
- 只抓 3-10 个最强信号的翻转

### 17nov-decim.3 Always-In 最低阈值
- 新方向的概率 **> 51%** 即可宣称 always-in 翻转
- 但**好**的 always-in 信号通常 **60%+ 概率**
- 翻转 = 至少 1:1 R:R 机会
- 机构信号通常要 2 个 trend bar 确认

### 17nov-decim.4 如何判断当前 Always-In 方向
**快速清单**（按优先级）：
1. 最近 10-20 根 bar 的 close 大多在 EMA 上方 → long
2. close 大多在 EMA 下方 → short
3. 最近的大 spike 方向（bull/bear）
4. 你**心理倾向**想买 pullback → long bias
5. 你**想卖反弹** → short bias
6. **完全无法判断** → 在 TR，fade 两端

### 17nov-decim.5 Always-In 翻转的确认信号
Brooks 黄金标准：
1. **至少 2 根连续 trend bar** 在新方向
2. Follow-through bar **不能**反向收盘
   - Bear breakout 后 follow-through bar **不能有 bull close**
   - Bull breakout 后 follow-through bar **不能有 bear close**
3. 穿越多个前 bar 的 high/low（reversed highs/closes）
4. Momentum（body % > 50%，close 靠极值）

**弱 follow-through**（doji / small body）→ 翻转仍在，但弱
**强 follow-through** → 可立即 at-market 入场

### 17nov-decim.6 Always-In 的 3 种交易方式
**方式 A —— 连续反转（极难）**
- 每次 always-in 翻转都翻仓
- 需要全职盯盘 + 无 emotion
- Brooks 认为**极少 trader 能做到**

**方式 B —— 早盘 Always-In Trade + 离场**
- Brooks 的朋友：每天等第 1-2 小时的 always-in setup
- 入场 + bracket order（stop + 2x limit）
- 离开去做其他事
- 下午回来再找第 2 个 always-in setup

**方式 C —— 只抓最强 3-10 个翻转**（推荐）
- 忽略小反转
- 只在明确 always-in flip 时入场
- 目标 2-3x risk
- 部分仓位 BE stop
- 部分仓位等反向 always-in flip 才平

### 17nov-decim.7 Always-In 与 TR 的关系
> "Uncertainty is a hallmark of a trading range. Always in is an approach for trends."

- **TR 中不能用 always-in 逻辑**（否则 whipsaw）
- 强 trend → TR → always-in 方向**常常保持不变**（即使 market 横盘）
- TR 中 scalp **只做顺原 always-in 方向**
- TR 中 bull spike 到顶部 ≠ always-in 翻转（信号不够）

### 17nov-decim.8 强 Always-In 的判定
信号 **越多越强**：
- 3+ 连续 trend bar spike
- Bar 没有 tail（shaved body）
- close 靠近极值
- 穿越多个 prior swing
- 无明显 pullback
- 反向 bar 立即失败
- EMA 被强力突破
- 支撑/阻力位被穿破

### 17nov-decim.9 Always-In 与 Trader's Equation
> "Whenever the market is clearly always in and traders are assessing a trade using the trader's equation, they should assume that the probability is at least 60 percent."

- **明确 always-in** + 顺方向入场 = **P ≥ 60%**（默认）
- **不确定/TR** = P = 50%（默认）
- 这简化了所有 setup 评分

### 17nov-decim.10 Countertrend 规则（严格）
> "If you believe that there is an always-in direction, you should not take countertrend trades."

- Always-in 明确时 → **不做反向 trade**
- 反向 trade 需要 P ≥ 70%（几乎不可能）
- 等 pullback 到位再顺势入场

---

## 17dec-decim. Brooks Trading Course 关键定量规则（中文 slides）

从 Brooks Trading Course 基础篇 2818 页 + 进阶篇 1396 页提取的核心定量规则（与书内容相符，但更数字化）：

### 17dec-decim.1 市场结构的 90/10 法则
> "90% of bars on chart are within Trading Ranges. Only 10% of bars are in breakout."

- **90% 时间**：K 线在 TR 内
- **10% 时间**：K 线在 breakout
- **实操含义**：90% bar 的概率在 40-60%（主要 40-50%）
- **只有 10% 的 bar 明确 always-in 单向**

### 17dec-decim.2 80% 惯性法则（双向）
- **趋势中 80% 反转**失败 → 继续 trend
- **TR 中 80% breakout** 失败 → 继续 TR
- **市场惯性 = 继续做它正在做的事**

### 17dec-decim.3 Tight Channel 的量化定义
> "If average bar is about 10 pips tall, then PBs less than 20 pips means channel is tight."

- **Tight channel**：pullback < **2x 平均 bar 大小**
- Emini 平均 bar 2 pt → tight channel 的 PB < 4 pt
- Crypto 15m：平均 bar ATR × 1.5 → tight channel PB < ATR × 3

### 17dec-decim.4 Swing 的 bar 数量化
- **Swing leg**：通常持续 **5-10 bar**
- **Swing trade 持仓**：5-20 bar
- **TBTL = Ten Bars, Two Legs correction**（10 根 K 线 + 2 波走势段调整）
- 这是最常见的**pullback 规模**

### 17dec-decim.5 TR / Trend 判断流程图
```
市场在做什么？
├── 强 bull/bear spike (3+ strong trend bars) → 趋势
├── 反复反转 + 重叠 bar + 多 doji → TR
├── 无法判断 → 假设 TR（混淆 = TR 的标志）
├── 一直等 pullback 但没来 → 趋势
└── 等反弹但没到 → 趋势
```

### 17dec-decim.6 "Pain Trade" 概念
- **Pain trade** = 市场给你**最多痛苦**的方向
- 通常**与 common sense 相反**
- 强趋势继续 = 多数 trader 的 pain trade（他们等不来的 pullback）
- 机构设计了 market 去 punish 弱手

### 17dec-decim.7 High/Low Probability Setup 清单（slides 补充）
**高概率（≥60%）setup**：
- 强趋势 spike 中的 pullback 入场
- 5-10 bar leg 之后的 correction
- MA test + 2nd entry
- Strong bull bar 后的 close + small pullback

**低概率（<50%）setup**：
- TR 中 stop entry（无论方向）
- 强趋势末端反向单
- 单一 reversal bar 无 confirming context
- Doji signal bar
- 90% 的"看起来好"的 setup（在 TR 中）

### 17dec-decim.8 Brooks 心态箴言（slides 强调）
- **零和博弈**：对手是非常聪明的机构
- **所有交易都是主观的**，挑战就是乐趣
- **90% 的 bar 上，无论多空管理得当都能赚**
- **边际利润永远微小** —— 因为太大就会被机构消灭

---

## 17ter-decim-bis. Brooks Trading Course 进阶篇关键规则（slides 37-52 章）

### 17ter-decim-bis.1 Initial Move 大小法则（极实用！）
从 BTC 的进阶课程：**第一波初始上涨/下跌**的大小 **决定后续走势类型**

| 初始波占日均 range 比例 | 反转后走势 |
|---|---|
| **25-50%** | **常形成大趋势**（与初始波相反方向） |
| **50-100%** | **通常形成 TR 日**（即使反转后出现大波动） |

**实战推论**：
- 早盘 25-50% 幅度 spike → 准备**反转日**（做反向）
- 早盘 50-100% 幅度 spike → 准备**TR 日**（做 fade）
- 早盘 > 100% 幅度 → 通常**趋势日**（顺势）

### 17ter-decim-bis.2 Late Sell 更高概率
> "Sell close of follow-through bar after bear BO below High 2 Bull Flag. Strong bears are trapping bulls into loss."

- H2 下方空头突破后 → **第一根 follow-through bar close 附近做空**
- 不是 signal bar 入场，而是 **follow-through bar 的 close**
- 逻辑：强空头正把多头套在亏损中，他们会被迫平仓加速下跌

### 17ter-decim-bis.3 Final Bull Flag 识别
> "High 2 Bull Flag often becomes Final Bull Flag, especially if Moving Average Gap Bar (MAG), Failed BO above OT."

Final bull flag 的线索：
- H2 bull flag
- Moving Average Gap Bar 出现
- Failed breakout above old top
- 在 session 末段
→ 做空 HH MTR

### 17ter-decim-bis.4 Good Management Saves 90% Bad Trades
> "During 90% of bars, even buying at top or selling at bottom can be managed to avoid loss."

- **90% 的 bar 上**：即使入场方向错（顶部做多 / 底部做空）
- 通过**良好管理**（紧止损 + 分批 + BE stop）**可以避免亏损**
- 重点不在入场精准，而在**管理**

### 17ter-decim-bis.5 Broad Channels 在 5m 不常见
- **Broad channel** 需要 3+ 天横盘 + 清晰边界
- 5m 图上**罕见**（单日往往不够）
- 日线 / 4h 图上常见
- 在 **broad channel 中**的 HL/LH 信息不足，不适合做高概率 trade

### 17ter-decim-bis.6 Higher Time Frame Breakout
- **更高周期 breakout** > 当前周期 breakout
- 如 15m bar 突破 1h swing high → 强信号
- **优先考虑 HTF 结构**，STF 只作精细入场

### 17ter-decim-bis.7 "Good setups don't come often"
- **一天最佳 setup 只有 2-5 个**
- 其余 signals 都是干扰
- 新手应**只做这 2-5 个**，其他时间 flat
- 等 TR 突破 + follow-through 是最常见的优质 setup

---

## 17vicenarius. Breakouts —— TR 书 Ch1-6 完整（核心 Part I）

### 17vicenarius.1 定义与背景
- **Breakout** = 价格突破某个水平（swing high/low, TR 边界, TL）
- 所有 **trend bar 都是 breakout**（都是尝试突破某水平）
- **大多数 breakout 失败** —— 这是 Brooks 最核心定量观察
- 5min Emini：每天数次"breakout attempt"，但只有 **1-3 次**真正成功

### 17vicenarius.2 强 Bull Breakout 的 18 个征兆（Ch2 原文清单）

**强度征兆**：
1. Breakout bar 是**大 bull trend bar**，body 大，tail 小/无
2. Volume 是**10-20x** 平均 volume
3. Spike 走很远，持续多根 bar，**突破多个阻力**（MA / prior high / TL）
4. Breakout bar 形成过程中，**时间多在 high 附近**，pullback < 1/4 bar 高度
5. **有 urgency 感** —— 你想买但想等 pullback，但 pullback 不来
6. 接下来 2-3 根 bar **body > 平均 bar body 大小**
7. Spike 成长到 **5-10 bar 无 pullback**
8. 突破 prior swing high **足够多 tick 让 scalper 能获利**
9. Spike 中至少有一根 bar：low **≥ prior bar close** 或仅 1 tick 下
10. Spike 中至少有一根 bar：open **> prior bar close**
11. Spike 中至少有一根 bar：close **= high** 或仅 1 tick 下
12. **Micro gap**：bull bar 后的 bar low ≥ 之前 bar 的 high
13. Overall context 支持 breakout（趋势延续 / 趋势线破位后的测试）
14. 近期**有强 bull trend 日**
15. TR 中**积累买方压力**（很多大 bull bar，多于 bear bar）
16. **第一次 pullback** 在 breakout **3+ bar 之后**才出现
17. **第一次 pullback 只 1-2 bar**，跟随 non-strong-bear-reversal bar
18. **第一次 pullback 不达 breakout 点**，不击中 BE stop
19. Breakout **reversed 多根 bar 的 close 和 high**（穿越 5 或 20+ bar）

### 17vicenarius.3 弱/失败 Bull Breakout 的 17 个征兆

**失败征兆**：
1. Breakout bar **body 小或中等 + 顶部大 tail**
2. 下一根 bar 是 **bear reversal bar** 或 bear inside bar，close 近 low
3. Context 不利（测试 TR 顶部但带 bear bar、overlap、tail）
4. 市场已在 TR **几天**
5. Breakout 后的 bar 是**强 bear reversal bar**或 bear inside bar
6. Bull bar 后的 bar low **< 前 bar 的 high**（**无 micro gap**）
7. **第一次 pullback** 在 breakout **2 bar 后**出现
8. Pullback **持续多根 bar**
9. Trend resumption 后在**更低 high 处停滞**
10. Spike 仅破阻力 **1 tick** 就反转
11. Spike 仅破**单一**阻力，pullback 后才破其他
12. Scalper 无法在 prior swing high 上方获利
13. Breakout bar 形成过程中 **pullback > 2/3 bar 高度**
14. Breakout bar 形成过程中 pullback ≥ 1/3 bar 高度**两次以上**
15. Pullback **低于 breakout 点**
16. Pullback 低于 spike **第一根 bar 的 low**
17. Pullback **击中 BE stop**
18. **有 confusion 感** —— 你不确定 breakout 会成功还是失败

### 17vicenarius.4 Breakout 概率数字（Brooks 原文）
> "The odds of follow-through are usually about 60 to 70 percent."

- 一般 breakout follow-through：**60-70%**
- 非常强的 breakout：**70-80%**
- 即使最强 breakout **也有 20-30% 失败率**
- "All breakouts fail" 的朴素含义：**没有任何 breakout 100% 成功**

### 17vicenarius.5 Failed Breakout / Breakout Pullback / Breakout Test

**Sequence**（最常见 PA 过程）：
```
Breakout → pullback (apparent failure) → 2 options:
  A) failure succeeds → trend reversal
  B) failure fails → breakout pullback → trend resumes
```

**Breakout Pullback (BPB)** = **最可靠 with-trend setup 之一**
- 也叫 "cup and handle"
- Pullback 后 second entry = 高概率

**Breakout Test** = pullback 回到 breakout 点附近
- 可以在 **breakout 后 1 bar 到 20+ bar**
- 有时 pullback **略低于** breakout 点仍算成功测试
- 回到 entry price 附近 → 强 BPB setup
- **不同 stock 的 BE stop 宽容度不同**：AAPL / RIMM 常精准尊重 BE；GOOG 常扫 BE stop 10-30 cents

### 17vicenarius.6 BPB 常见测试目标
在 bull breakout 后，pullback 常测试到：
1. Breakout point（原 swing high）
2. Spike and channel 的 spike 顶
3. Final flag 的 swing high
4. Stairs pattern 的最近 swing high
5. Trending TR 日的下方 TR 顶
6. 第 3 push 的第 2 push 高点
7. Signal bar high
8. Entry bar low
9. Leg 起始 swing low
10. 任何支撑（MA / 前 swing low / TL / TCL）

### 17vicenarius.7 Gaps —— TR 书 Ch6

**传统 gap 分类**（日线常见）：
| 类型 | 位置 | 含义 |
|---|---|---|
| **Breakaway gap** | 趋势起点 | 新 trend 确立，最有力 |
| **Measuring gap** | 趋势中间 | 常是中点，可做 MM 计算 |
| **Exhaustion gap** | 趋势末尾 | 尾声 buy/sell climax，反转信号 |

**Intraday 等价**（所有 trend bar 都是 gap）：
- Bull trend bar 前后 bar 不重叠 → **micro gap**
- Micro gap 中点 → MM 目标
- **若 gap 形成后 > 5 bar 又出现另一个 gap** → **第 2 个可能是 measuring gap**
- **趋势 20+ bar 后的 gap** → 常是 **exhaustion gap**（climax）

### 17vicenarius.8 Island Top/Bottom
- **Island Top**：
  - Bull trend bar（breakout gap） + 若干 bar + bear trend bar（反向 breakout gap）
  - 中间的 bar 被上下 gap 隔绝，形成"岛"
  - 强反转信号
- Island Bottom 镜像

### 17vicenarius.9 Negative Gap
- 当 pullback **略低于** breakout 点 → gap 高度为负
- 仍可用 midpoint 做 MM 计算，但**可靠性降低**
- Stairs pattern 的每次新 breakout 后都有 negative gap

---

## 17vicenarius-bis. Measured Moves (MM) —— TR 书 Ch7-8 完整

### 17vicenarius-bis.1 为什么 MM 有效？
> "Since trading a trend is the most reliable form of trading, if there ever are strategies that work, then this has to be one. Is this the reason why measured moves work? The measured move target is hit about 60 percent of the time."

- **MM 是 60% P 的 setup**
- 如果 always-in 方向清楚 → MM 测试 P 常达 60%+

### 17vicenarius-bis.2 MM 的 3 种计算方法

**方法 A —— Spike-based（最常用）**
- Spike 开盘 → close 高点
- 投射到 spike close 上方同等点数
- 例：Emini spike 3 pt → MM = close + 3 pt

**方法 B —— Leg 1 = Leg 2（ABC / AB=CD）**
- Leg 1 结束 = A 到 B
- Pullback 到 C
- Leg 2 目标 = C + (B - A)

**方法 C —— Gap midpoint**
- Breakaway gap 中点 → 常是趋势中点
- 用 **开盘到 gap 中点** 的距离 → 投射到 gap 中点上方

### 17vicenarius-bis.3 不同情境下的 MM 选择
| 情境 | 选择 MM 方法 |
|---|---|
| 强 spike 趋势 | 方法 A（spike-based） |
| 两段确认的 trend | 方法 B（Leg 1 = Leg 2） |
| Breakaway gap 明确 | 方法 C（gap midpoint） |
| 长 TR 后 breakout | TR 高度 = MM 长度 |

### 17vicenarius-bis.4 MM 数学基础
> "The market is always searching for 50% directional probability."

- Spike 中 P(continuation) = 60-70%
- Channel 中段 P → 50-55%
- **MM 目标处 P 回到 50%**（平衡点）
- Overshoot → P 倾向反向
- 这就是为什么 MM 常成为 profit-taking 目标

### 17vicenarius-bis.5 实操建议
- **不要纯凭 MM 入场反向单**（需要其他 countertrend 证据）
- MM 是**profit-taking 区域**
- 若 overshoot + 强反转 setup → 可做小仓位反向 scalp
- **1x MM 常达到，2x 罕见**（约 1/3 概率）

---

## 17vicenarius-ter. Magnets & Prior Failed Reversal Signals —— TR 书 Ch9-10

### 17vicenarius-ter.1 Prior Failed Reversal 原理（Ch9 核心）
> "The entry price of an early reversal that failed is often a magnet for a later, successful reversal."

- Bear trend 中**多次失败**的 bull reversal 尝试
- 每次失败 signal bar 的 high = **磁力目标**
- 当 bear trend 最终反转 → market 常拉到**最早那次失败 signal bar 的 high** 才 pullback
- 同理：bull trend 中的失败 bear reversal signal 是反转后的下行目标

**实战含义**：**保留前 N 根失败 reversal 的 signal bar**
- 标注为支撑/阻力位
- 这些位置成为后续反转的**精确目标**

### 17vicenarius-ter.2 Magnet 完整清单（Ch10 列表）
任何时刻，price 被以下位置吸引：

**技术位**：
1. Trend lines
2. Trend channel lines
3. MM targets（leg1 = leg2）
4. Spike and channel 的 spike 起点
5. 昨日 high / low / open / close
6. 近期 swing high / low
7. Breakout points
8. 所有 gaps（含 MA gap）
9. 趋势极值（在各种 pullback 后）
10. 前日/早盘 TR（高/低/中）
11. TR 日的中点
12. Final flags（breakout 后回测 flag）
13. Barbwire
14. Entry bar 和 signal bar 的 stop 价
15. Entry price（breakout test）
16. 巨大 trend bar 的反侧极值
17. 常见 profit target 价位
18. 等于 stop 距离的 move（如 Emini 12-tick stop → 预期 12-tick 目标）
19. 日/周/月 swing / MA / gap / Fib / TL
20. **Round numbers**（AAPL $100 / Dow 12000）

### 17vicenarius-ter.3 Magnet 的实战应用
**顺趋势**：
- Magnet 是 profit-taking 点
- 不追过 magnet
- 到 magnet 前**只做顺势 trade**

**反趋势**：
- 接近 magnet 时才考虑反向 setup
- **必须先有 TL break**（prior countertrend strength）
- 否则 magnet 只是暂停，不是反转

### 17vicenarius-ter.4 Big Bar Extreme 磁力（Ch10 特殊）
- **巨大 trend bar** 的反侧（low of huge bull bar）
- Traders 的 stops 聚集在此
- 市场常**扫停**然后反向 → 可 fade 这个扫停

---

## 17vicenarius-quart. First Pullback Sequence —— TR 书 Ch11（极重要）

### 17vicenarius-quart.1 Bull Trend 弱化序列（按顺序出现）
Brooks 的 **21 个弱化信号**，按时间顺序：
1. Bull bodies 变小
2. 顶部开始有 tail，tail 越来越大
3. Bar 与前 bar 重叠增多
4. 出现 doji 或超小 body
5. 出现 bear body
6. 当前 bar high ≤ 前 bar high
7. 当前 bar low ≥ 前 bar low
8. 当前 bar low < 前 bar low
9. **1 腿 pullback（H1 setup）** —— bar high < 前 bar high
10. **2 腿 pullback（H2 setup）** —— 持续 5-10 bar
11. **3 腿 pullback（wedge bull flag / 三角）** —— 持续 5-15 bar
12. Minor TL 破位
13. **20 gap bar buy setup** —— 一根 bar 触 MA
14. 下一次新高有 bear bar 和 1-2 个 pullback
15. 一根 bar close 低于 MA
16. 一根 bar **high 低于 MA（moving average gap bar）**
17. **Major TL 破位**
18. MA gap bar 后，有第 2 腿下行再回到 MA 上
19. 下一次新高有 2+ pullback（每个 2-3 bar，bear body）
20. **2 腿 pullback 持续 > 10 bar**，第 2 腿跌破前 HL → LL
21. TR 发展：bull 和 bear bar 平衡
22. 突破 TR 后又回 TR → 形成更大 TR

### 17vicenarius-quart.2 First Pullback 的层级（必修）
每种 pullback 都是 "first pullback of that type"，每种都**预期后续新极值**：

**层级金字塔**（从小到大）：
| 层级 | 名称 | 持续 bar 数 | 后续行为 |
|---|---|---|---|
| L1 | 1-bar pullback / H1 | 1-2 | 新极值 |
| L2 | 2-bar / ABC / H2 | 5-10 | 新极值 |
| L3 | 3-leg / wedge flag | 5-15 | 新极值 |
| L4 | Minor TL break | 5-20 | 测试极值 |
| L5 | **20 gap bar**（触 MA） | 20+ | 测试极值 |
| L6 | **First MA gap bar**（low > MA） | 20-40 | 测试极值 + 可能反转开始 |
| L7 | **Major TL break** | 40+ | 测试极值后可能反转 |

### 17vicenarius-quart.3 实战序列
**理想进程**：H1 → H2 → wedge flag → MA touch → MA gap bar → Major TL break
- 每种 pullback 都是**第一次出现时**最强的 with-trend setup
- 层级越高 → 信号越重
- **Major TL break 后**才能开始考虑 **MTR**

---

## 17vicenarius-quint. Double Top/Bottom Bear/Bull Flags —— TR 书 Ch12

### 17vicenarius-quint.1 与 Reversal 的区别
- **Double Bottom Bull Flag** = bull trend 中的 H2 setup（两段下跌后）
- **Double Top Bear Flag** = bear trend 中的 L2 setup（两段上涨后）
- **vs Double Bottom (reversal)**：DBP 的第 2 底 **略高于** DT 为强（反转模式），而 DB Bull Flag 的第 2 底 **可以等于**第 1 底（延续模式）

### 17vicenarius-quint.2 DB Bull Flag 的优势
- 是 H2 的**最可靠变体**
- 2 次 push down 都没法破 → 强买方支撑
- 第 3 次向上 breakout 高概率

### 17vicenarius-quint.3 入场规则
1. 识别 2 个相近的 swing low（bear flag 形式）
2. Signal bar = 第 2 底的反转 bar
3. 入场 = signal bar 上方 1 tick
4. 止损 = signal bar 下方 1 tick
5. 目标：原 bull trend 的 swing high

---

## 17vicenarius-sex. Twenty Gap Bars —— TR 书 Ch13

### 17vicenarius-sex.1 定义
**20 Gap Bar setup** = 连续 **20+ bar 未触 MA**（趋势强劲但过度延伸）

### 17vicenarius-sex.2 关键统计
> "When the market stays on one side of the moving average for 20 consecutive bars, the trend is strong, but also overdone and will likely soon pullback to MA."

- 20 bar 未触 MA → pullback 即将
- **首次触 MA** = 高概率 scalp
- **不止盈**可挥棒 swing（目标为 trend extreme）

### 17vicenarius-sex.3 入场策略
**方法 A（激进）**：
- Limit order 在 MA 上下各放一单
- Risk 小但被扫概率高

**方法 B（保守，推荐）**：
- 等 price action 反转信号（pullback 转向 trend bar）
- Stop entry 在反转 bar 极值外
- 更安全但错过部分 move

### 17vicenarius-sex.4 特殊情形：20 gap bar 之前有 climax
- 若 20 bar 前已经出现 **climax reversal** → 20 gap bar buy 常**失败**
- 因为 trend 已经翻 → 这个 gap bar 是**旧 trend 的最后 setup**
- 需要先等**明确反转**才决定方向

### 17vicenarius-sex.5 数字化特征（Brooks 细节）
- "20" 只是**约定**，可以 15, 25, 30
- 15m / 4h / 日线都适用（相同逻辑）
- **2 小时未触 MA**（5m 上）= 20+ bar（等价）

---

## 17vicenarius-sept. First Moving Average Gap Bars —— TR 书 Ch14

### 17vicenarius-sept.1 定义
**MA Gap Bar** = bar 整体在 MA 一侧（有 gap）
- Bull trend：bar 的 high < MA → first bear MA gap bar
- Bear trend：bar 的 low > MA → first bull MA gap bar

### 17vicenarius-sept.2 与 20 Gap Bar 的区别
| 特征 | 20 Gap Bar | MA Gap Bar |
|---|---|---|
| 触发点 | Bar 触碰 MA | Bar 穿过 MA 形成 gap |
| 位置 | MA 上方（bull trend） | MA 下方（bull trend）—— 反方向 |
| 含义 | 趋势延续 | 趋势有衰弱迹象 |
| 入场方向 | With-trend | Against short-term move，但 still with-major-trend |

### 17vicenarius-sept.3 First MA Gap Bar 的特殊重要性
- 强 trend 中 **第一次**出现 MA gap bar → **通常测试 trend 极值**
- 测试后常形成 **2-leg correction** 或 **MTR**
- 这是 Brooks 的 "first opportunity to short a bull trend" 之一
- **Second MA gap bar** = 若第一次失败 → second entry 更可靠

### 17vicenarius-sept.4 入场规则
**Bull trend 中 first bear MA gap bar（bar 的 high < MA）**：
- 假设市场会回到 MA 上方（顺势）
- 入场：bar 上方 stop
- 目标：测试 trend 极值
- 止损：gap bar 低点下

**Bear trend 中 first bull MA gap bar（bar 的 low > MA）**：
镜像

---

## 17vicenarius-oct. Counting Legs —— TR 书 Ch16

### 17vicenarius-oct.1 "All moves are 2-legged" 原则
> "Every trend and every countertrend move has a good chance of breaking down into two legs, and every leg will try to subdivide into two smaller legs."

- **一切市场动作都趋向 2 腿**
- 每一段又可以细分为 2 段
- **Fractal structure**（分形）

### 17vicenarius-oct.2 Spike and Channel = 天然 2 腿
- Spike = 第 1 腿（高动量）
- Channel = 第 2 腿（低动量）
- 这是 Brooks 最基本的 trend 结构

### 17vicenarius-oct.3 何时要 "reset count"
- 第 2 推**明显比第 1 推强** → 重置为新的第 1 推
- Strong breakout after pullback → reset
- 这种情况下**等第 4 推**再做反向

### 17vicenarius-oct.4 Breakout Test 的数学基础
> "Whenever there is a perfect or near-perfect breakout test, the odds are high that the market will make about a measured move."

- 当 pullback **精确到 tick** 回测 breakout 点 → 后续 MM 高概率
- 这就是为什么 BPB 是最可靠 setup 之一

---

## 17vicenarius-nov. Bar Counting H1/H2/H3/H4 —— TR 书 Ch17（完整版）

### 17vicenarius-nov.1 严格定义
**High 1 (H1)**: bull trend 或 TR 中，**第一根 bar high > 前 bar high** 的 bar（发生在 pullback 中）
- 该 bar 是**出现 H1 的 signal bar**
- 入场 = 该 bar 的 high + 1 tick

**High 2 (H2)**: 第 2 次出现"bar high > 前 bar high"
- 需要 H1 和 H2 之间有**至少 minor TL break**
- 否则只是 complex 第 1 腿

**High 3 (H3) / Low 3 (L3)**: = **wedge flag**
- 3 次 pullback-and-recovery
- 入场逻辑同 wedge

**High 4 (H4) / Low 4 (L4)**: 很少见
- 4 次 pullback-and-recovery
- 常是**更大时间框架**的 H2

### 17vicenarius-nov.2 H2 的关键约束
> "There needs to be at least a tiny trend line break between the high 1 and the high 2."

- H1 和 H2 之间 **必须有** minor TL break
- 无 TL break → 只是连续第 1 腿（不是真 H2）
- **这是我们现有代码缺失的约束**（Section 19 diff 表已标注）

### 17vicenarius-nov.3 H2 在 Bull Trend vs TR 中的区别
| 维度 | Bull Trend 中的 H2 | TR 中的 H2 |
|---|---|---|
| 位置 | MA 上方，日高附近 | MA 下方，TR 底部 |
| 模式 | **Continuation**（继续） | **Reversal**（反转） |
| 入场 | Stop buy 上方（买高更高） | Stop buy 上方（买底部反转） |
| 信心 | 高（顺势） | 中（逆势小反转） |

**关键**：bull trend 中**不找 L2 short**；bear trend 中**不找 H2 long**
- L2 在 bull trend 中：低概率 scalp（多数会失败）
- **实操**：若在 bull trend，**甚至可以在 L2 高点做空**（fade 失败 L2）
- 这是 Brooks 的 **contrarian 陷阱** 交易

### 17vicenarius-nov.4 不同序数 Hn 的概率
| 序数 | Bull Trend 中 | TR 中 |
|---|---|---|
| H1 | 强趋势 60% | 40% |
| H2 | 强趋势 60% + | **最可靠的 TR 底部买入（60%+）** |
| H3 (wedge) | 强趋势减弱信号（仍 60%） | 3 推 TR 底 |
| H4 | 趋势几乎结束 | 罕见 |

### 17vicenarius-nov.5 TR 中同时见 H1/H2/L1/L2 的处理
> "In trading ranges, it is common to see a high 1, high 2, low 1, and low 2 all present in the course of 10 bars."

- TR 中同时出现 H1/H2/L1/L2 = **正常**
- 不要 over-trade
- **只做 TR 底部 H2 买 + TR 顶部 L2 空**
- **不**做 TR 中部的信号

---

## 17vicenarius-dec. Wedge and 3-Push Pullbacks —— TR 书 Ch18

### 17vicenarius-dec.1 与 Reversal Wedge 的区别（完整版）
| 维度 | Wedge Pullback | Wedge Reversal |
|---|---|---|
| 位置 | 趋势中段 | 趋势末端 |
| 方向 | With-trend | Counter-trend |
| 持续时间 | 10-20 bar | 20+ bar |
| 入场策略 | First signal OK | **等 second entry** |
| 形状要求 | 可以不像 wedge | 需要清晰 TCL |
| 概率 | 60%+ | 40-60%（大 R/R 补偿） |

### 17vicenarius-dec.2 Spike and Channel 本质
- Spike + Channel **就是 2-leg move**（天然 wedge）
- Channel 可以是收敛（标准 wedge）或平行
- Channel 斜率常 < spike 斜率
- Spike and channel pattern = **最常见的 wedge pullback 形式**

---

## 17vicenarius-undecim. Dueling Lines —— TR 书 Ch19

### 17vicenarius-undecim.1 核心概念
**Dueling Lines** = pullback **同时碰触**两条重要线
- 常见组合：
  - Pullback 到 bull TL + 一段 wedge 的 TCL（倾斜交会）
  - Pullback 到 MA + 前 swing low（水平 + MA）
  - Pullback 到 prior swing + 一段 channel 的 TCL
- 两线**同时**提供支撑 → 反转概率**显著提升**

### 17vicenarius-undecim.2 实战应用
- 识别：大趋势 TL + 一段 pullback channel 的 TCL
- 预测：两线**相交处**常是反转点
- 入场：signal bar 出现在相交点处 → 入场
- 止损：相交点外

### 17vicenarius-undecim.3 为什么可靠
- 多重支撑 = 多重 reason
- 对应 "Need Two Reasons" 规则
- 常有 institutional buy programs 设在这些交会点

---

## 17vicenarius-duodec. "Reversal" Patterns 真相 —— TR 书 Ch20

### 17vicenarius-duodec.1 Brooks 颠覆观点（极重要）
> "Since trends are constantly creating reversal patterns and they all fail except the final one, it is misleading to think of these commonly discussed patterns as reversal patterns. It is far more accurate to think of them as continuation patterns that rarely fail."

**颠覆性结论**：
- Head & Shoulders / Double Top / Double Bottom **不是**反转形态
- 它们是**延续形态**（trading ranges / flags）
- 大多数**反转失败** → 继续原趋势
- 只有**极少数**真正反转

### 17vicenarius-duodec.2 Head & Shoulders 真相
- **Bull trend 中的 H&S Top**：
  - 颈线下突破 = breakout below TR
  - **80% 失败** → 反转回 bull
  - 原 trend 继续，高过右肩
- **Bear trend 中的 H&S Bottom**：镜像

### 17vicenarius-duodec.3 实战规则（反直觉）
- **不要**交易 H&S、DT、DB 的"反转" breakout
- **等 breakout 失败**（failed pattern）
- 做**原趋势方向** trade
- 只有**前面有 major TL break** 且**明确 spike**时才考虑真反转

### 17vicenarius-duodec.4 Brooks 的视角
> "Every new high is a potential top, but most reversal attempts fail."

- 每个新高都是潜在 top
- 但 80% 反转失败
- 所以 **每个顶看作 bull flag 的起点**
- **每个底看作 bear flag 的起点**

---

## 17vicenarius-terdec. Expanding Triangles —— Reversals 书 Ch6

### 17vicenarius-terdec.1 定义
**Expanding Triangle (ET)** = 至少 5 段 swing，**每段比前段更大**（发散非收敛）
- 7 段偶见
- 9 段罕见

### 17vicenarius-terdec.2 ET Reversal 机制
> "Part of its strength comes from its trapping traders on each new breakout."

**ET Top（反转）**：
1. 第 1 高 → 第 1 低（陷多头进）
2. 第 2 高更高（陷空头退）
3. 第 2 低更低（陷多头退，空头进）
4. 第 3 高再突破（陷空头退）
5. 第 3 低 → **真反转**（双方都错，都被迫追市）

### 17vicenarius-terdec.3 ET Bull Flag（延续）
- ET Top 完成后常演化为 ET Bull Flag
- Reversal 失败 → 延续原趋势
- 反之亦然

### 17vicenarius-terdec.4 5 段数不确定时
- **优先假设 5 段**
- 若超过 5 段 → 延续到 7 段
- 超过 7 段 → **TR**（放弃 ET 判断）
- 形态过于不规则 → **降低信任**

### 17vicenarius-terdec.5 ET + MTR 关系
> "All expanding triangles are variants of major trend reversals."

- ET 本质是 MTR
- 最后的反转永远**follow 一段强 leg**
- 最后 leg **至少 breaks minor TL**

---

## 17vicenarius-quaterdec. Failures —— Reversals 书 Ch9

### 17vicenarius-quaterdec.1 定义
**Failure** = 任何没达到预期 target 的 trade
- 对 scalper：没到 scalp profit = 失败
- 对 swing：只到 scalp profit（期望 swing）= 失败
- 即使赚钱，**未达预期 = 失败**

### 17vicenarius-quaterdec.2 关键统计
> "Most common good setups have about a 60 percent success rate, they have about a 40 percent failure rate."

- 60% 胜率 setup = 40% 失败率
- 失败**不可避免**，要学会从失败中获利
- 失败后**常形成反向优质 setup**

### 17vicenarius-quaterdec.3 Failure 类型清单
**容易反向交易的失败**：
- Failed H1/H2/L1/L2
- Failed breakout（任何 swing/TL/TCL）
- Failed magnet（MM target / swing / TL / TCL 没到）
- Failed final flag
- Failed wedge
- Failed signal bar / entry bar
- Failed 1-tick breakout
- Failed reversal（failed DB/DT/H&S）
- Failed profit target（如 Emini 5-tick 失败、9-tick 失败、17-tick 失败）

**强趋势的失败（with-trend 信号）**：
- Failure 跌/破不了前 bar 极值（强趋势持续）
- Failure 触不到 MA（强 pullback 信号）
- Failure 到达 magnet（继续 trend）

### 17vicenarius-quaterdec.4 1-Tick Failure（Emini 特有）
> "A one-tick failure is a reliable sign that the market is going the other way."

- Emini 中**1-tick false breakout 极常见**
- H1 触发 → 立刻失败（1 tick 穿越后反转）
- **做反向**：进入下 1 tick 位置
- 逻辑：陷阱买家很快平仓 → 加速反向

### 17vicenarius-quaterdec.5 5-Tick Failure（Emini scalper 专用）
- Scalper 目标 4 ticks → 需要 6-tick move（1 stop entry + 4 profit + 1 limit fill）
- 若 market **只走 5 ticks** 就反转 → **loss of momentum**
- **加速 pullback 或 reversal 可能**
- 同理：9-tick / 17-tick 失败也是同类信号

### 17vicenarius-quaterdec.6 Breakout Test 的 Exact-Tick 现象
- 强趋势中 BPB **常精确 1 tick 躲过 BE stop**
- 或**差 1-2 tick** 就到 BE 然后反转
- 这是 institutional manipulation 的经典模式
- **识别信号**：pullback 低点 = 原 entry bar 的 low ± 1-2 tick
- **做法**：在 BE stop 附近放新入场单

---

## 17vicenarius-quindec. Huge Volume Reversals on Daily —— Reversals 书 Ch10

### 17vicenarius-quindec.1 日线 huge volume 的意义
**条件**：
- 强 bear trend 日线
- 出现一天 **volume = 5-10x 平均**
- 常 gap down
- 收盘**强 bull close**

**含义**：
- Bulls **投降**（capitulation）
- 底部可能形成
- **至少 2 腿反弹**到 MA 通常跟随

### 17vicenarius-quindec.2 反例（无反转的 huge volume）
- Volume 大但**无 bullish PA**（如 Bear Stearns）
- 没破 trend channel line
- 收盘**仍在低**
- → 继续跌（BSC 又跌 80%）

### 17vicenarius-quindec.3 **不要用日内 volume divergence**
> "You should rarely if ever look at volume on intraday charts because of its unreliable predictive value."

- 1m / 5m / 15m 上 volume **不可靠**
- HFT 扭曲 intraday volume
- Price action 本身足够
- **只在日线/周线用 volume**

---

## 17vicenarius-sexdec. Day Trading Overview —— Reversals 书 Ch11-14

### 17vicenarius-sexdec.1 一天三段（Ch11 Key Times of the Day）
| 时段 | 时间（PST） | 特征 |
|---|---|---|
| **Open 第 1 段** | 6:30-8:30 | 最容易赚钱；最强 R/R；强 spike；breakouts |
| **中段** | 8:30-11:30 | TR / channel / tight TR；最容易亏钱 |
| **Close 第 3 段** | 11:30-13:00 | Trend resumption / climactic moves |

**实操**：
- **新手**：只做第 1 段
- 中段若亏钱 → **停止交易**（"关掉赔钱的店"）
- 第 3 段 trend resumption 高概率

### 17vicenarius-sexdec.2 Trend Resumption 模式
- 开盘段强 trend（比如 bear）
- 中段反弹（up）
- 收盘段**恢复开盘方向**（bear 继续）
- 完整模式：down-up-down 或 up-down-up
- **最常见**的 trend 日结构

### 17vicenarius-sexdec.3 Markets（Ch12）
- **优先流动性强的市场**（Emini / SPY / AAPL）
- 避免 thinly traded 小股（specialist 操纵风险）
- 一篮 5-10 只好 stock > 大量 stock

### 17vicenarius-sexdec.4 Time Frame Selection（Ch13）
- **默认 5min candle**
- 3min：更多信号，更小 stop，但胜率低
- 15min：更少信号，更大 stop，适合错过 5m 信号的 trader
- Volume / tick 图：也可以，但 5m 最标准

### 17vicenarius-sexdec.5 Globex / 盘后（Ch14）
- Overnight market 开盘前**给你 overnight 方向线索**
- 但 **volume 小** → 不可靠
- 重要：标记 overnight high / low 作为 magnet

---

## 17vicenarius-septdec. Extreme Scalping —— Reversals 书 Ch16

### 17vicenarius-septdec.1 Brooks 的警告
> "Extreme scalping... most people should never attempt it."

- 1 天 25-40 笔 scalp + 2 ticks 目标
- 需要 **70%+ 胜率**
- 只有 **极少 HFT 量级** trader 能做
- **新手禁止**

### 17vicenarius-septdec.2 5m 图上的 scalp 机会
- **每天 30-40 个 scalp 信号**
- 约 1/3 是 stop entry，2/3 是 limit entry
- **多数 trader 不应尝试**（脑力消耗过大）
- 应专注 **2-4 点 swing trade**（每天 2-5 笔）

### 17vicenarius-septdec.3 Bulls 和 Bears 在同价位**都可以赚**
> "Both the bull and the bear scalpers could therefore make a scalper's profit by entering at exactly the same time, but in opposite directions. The key is money management."

- 同一大 trend bar 结尾：
  - Bulls 买（预期 follow-through）
  - Bears 卖（预期 exhaustion）
- **管理决定输赢**，不是入场精准
- Scaling / BE stops / 止盈纪律 > 判断方向

---

## 17vicenarius-octodec. Opening Patterns & Reversals —— Reversals 书 Ch19（极实用）

### 17vicenarius-octodec.1 开盘的 vacuum 机制
**Bull vacuum**：
- 机构有**买单堆**
- Gap down 开盘
- 他们**等**下跌到支撑位再买
- 等待制造 sell vacuum → market 暴跌
- 到支撑位后**一起买** → 强反转

**Bear vacuum**：镜像

### 17vicenarius-octodec.2 第一根 bar 的概率
> "The first bar of the day has about a 20 percent chance of being either the high or the low of the day."

- **普通第 1 bar**：20% 是全日 high/low
- **强 trend bar 第 1 bar**：30% 是全日极值
- 前 5 bar 内出现极值：50%
- **前 1-2 小时内出现极值：90%**

→ 意义：**开盘第 1-5 bar 的反转极值常是全日极值**

### 17vicenarius-octodec.3 开盘 range 大小预测全日
| Opening Range 大小 | 后续行为 |
|---|---|
| < 25% 日均 range | Breakout 后常 **trend from open** |
| 1/3 - 1/2 日均 range | 2/3 概率 **trend day**（通常 TR trend） |
| > 100% 日均 range | Spike and channel 或 climactic reversal |

### 17vicenarius-octodec.4 开盘反转的 Setup 清单
1. **失败的 trend from open**（第 1 bar 强但无 follow-through）
2. **Gap open 回补**
3. **Double top/bottom on open**（最常见）
4. **Break of open range**（breakout 模式）
5. **Fail to break yesterday's extreme**

### 17vicenarius-octodec.5 开盘 setup 概率
- 看起来好的开盘反转：**40% 做 swing**（Emini 4-pt）
- 强 setup：50-60%
- R/R 通常 2:1 → 即使 40% 也盈利

### 17vicenarius-octodec.6 Brooks 的开盘 swing 实战
> "Sixteen points of profit on 10 trades, averages 1.6 points of profit per trade."

- 选一个好开盘反转 swing
- Stop = 2 pt，target = 4 pt
- 10 trade：4 胜 × 4 pt + 3 平 + 3 输 = **+16 pt / 10 trade**
- 平均 **1.6 pt / trade**（加仓后显著放大）

---

## 17vicenarius-novemdec. Double Top / Bottom is Bull/Bear Flag Truth —— Reversals Ch20

（已在前面 Section 17vicenarius-duodec 覆盖 TR Ch20 类似主题；Reversals Ch20 是相同概念的复述）

**核心**：
- H&S / DT / DB 在趋势末端 **80% 变成 flag**（延续）
- 只有 20% 真的反转
- **把 top 看作 bull flag，bottom 看作 bear flag**

---

## 17vigdec. Micro Channels —— Trends 书 Ch16

### 17vigdec.1 定义
**Micro Channel** = 2-10 bar 紧贴 TL 的通道
- 多数 bar **触碰或贴近** TL
- TCL 可以画在对侧极值
- **无 pullback 或 pullback 极小**

### 17vigdec.2 强度判断
- **bar 数量越多越强**（5+ bar）
- **body 越大越强**
- **tail 越小越强**
- 可持续 10+ bar 才 pullback

### 17vigdec.3 Micro Channel 与 Tight Channel
- Micro Channel 是 **tight channel 的子集**
- 在**某周期是 spike** 的走势，在**更小周期上常是 micro channel**
- 换言之：所有 spike 在下一级周期看都是 micro channel

### 17vigdec.4 Bear Micro Channel in Bull Trend
- 通常是 **bull flag 的最后一段**
- 入场：signal bar 上方 buy stop（突破 flag）
- 高概率 with-trend setup

### 17vigdec.5 First Pullback 失败的陷阱
> "The first downside breakout (the first pullback) will usually not go far, and it will be bought aggressively."

- 强 bull micro channel 的**第一次 pullback** 通常**快速失败**
- 空头 1-2 bar 后被吃
- 这是**连续 H1 买入**的基础

### 17vigdec.6 Bull Micro Channel 中的 Aggressive 买
> "Many experienced traders... will buy every bull close, and place limit orders one or two ticks below the close of every bar."

经验 trader 的手法：
- **每根 bull close 买入**
- Limit 放在每根 bar close 下 1-2 tick
- Limit 放在 prior bar low 上 1-2 tick
- 最大 pullback 若是 5 tick → 放 3-4 tick limit

---

## 17vigdec-bis. Horizontal Lines —— Trends 书 Ch17

### 17vigdec-bis.1 Swing Highs/Lows 作为水平磁力
- 前 swing high/low 是**强磁力位**
- TR 日：swing breakout **80% 失败** → 反向 setup
- Trend 日：swing breakout **成功**率高 → 顺势追

### 17vigdec-bis.2 Second Higher High / Second Lower Low
- **Second attempt** 的 HH 或 LL 是高概率反转
- 尤其在 TR 日
- 等两次尝试都失败 → 反向

### 17vigdec-bis.3 规则
- **TR 日**：fade 所有 swing breakout
- **Trend 日**：BPB 在 swing breakout 后入场
- **混淆时**：假设 TR → fade

---

## 17vigdec-ter. Signs of Strength in a Trend —— Trends 书 Ch19（极重要清单）

### 17vigdec-ter.1 强趋势的 20 个征兆
Brooks 列出的完整清单（for bull trend，bear 镜像）：

1. **大 gap opening**
2. **Trending highs and lows**（HH+HL for bull）
3. **大多数 bar 是 trend bar**（同方向）
4. **bar body 几乎不重叠** —— bull bar low ≤ prior bar close
5. **bar 无 tail 或小 tail** —— urgency
6. 偶尔有 **gap between bodies**
7. **Breakout gap** 开始（strong trend bar）
8. **Measuring gap** 出现（breakout test 不重叠 breakout 点）
9. **Micro measuring gap**（trend bar 前后 bar 不重叠）
10. **无 big climax**
11. **Bar 都不太大**（no outlier bars）—— 反而反向 counter bar 常较大（陷阱！）
12. **无显著 TCL overshoot**
13. **TL break 后修正只是侧向**
14. **Failed wedges / failed reversals**
15. **20 gap bars 序列** —— 20+ bar 未触 MA
16. **几乎无反向盈利交易**
17. **Pullback 小且稀疏** —— Emini 日均 12 pt → pullback < 3-4 pt
18. **Urgency 感**
19. Pullback **signal bar 好**（H1 H2 强反转 bar）
20. **Trending anything**：closes, highs, lows, bodies 都 trending
21. **2 legs pullback 连续出现**
22. **连续 close 都未同方向穿过 MA**
23. **反向 spike 无 follow-through，失败，变成 flag**

### 17vigdec-ter.2 进入 Runaway Trend Mode
- 连续无 pullback 多 bar
- 所有 bar body 大，tail 小
- **Swing 持仓最佳**
- 可以 **3min 图找更多 with-trend 入场**

### 17vigdec-ter.3 强 Trend 中的 counter signal
> "The best reversal bars and the biggest trend bars tend to be countertrend, trapping traders into the wrong direction."

- 反向 signal bar 常看起来**最强**（陷阱！）
- 顺势 signal bar 常看起来**弱**（正确方向）
- **反直觉**：弱 signal bar = 高概率（因为强趋势 suppress 跟随者）

---

## 17vigdec-quat. Two Legs —— Trends 书 Ch20

### 17vigdec-quat.1 核心原则
> "The market regularly tries to do something twice."

- **所有 move 常 2 段**
- **所有 countertrend move 常 2 段**
- **所有 pullback 常 2 段**
- 这是 **ABC / AB=CD / Elliott Wave 3+4+5** 的基础

### 17vigdec-quat.2 两段之间的关系
- 强趋势中第 1 段 > 第 2 段
- 若 **第 2 段更强 → 重新计数**（new leg 1）
- 第 2 段失败 → **大反转概率上升**（两次同方向失败）

### 17vigdec-quat.3 2 段 vs 3 推
- **2 段**：正常 pullback（bull flag / bear flag）
- **3 推**：wedge reversal / final flag
- 两者常混合（一段内部有 2 个小段 → 看起来像 3 推）

### 17vigdec-quat.4 Fractal 分形
- 大段 = 小段的组合
- 每一段可再分 2 段
- **不同周期看同一 chart 都是 2 段**
- 这是 Brooks 为何**只看 5m** 的原因

---

## 17vigdec-quint. Spike and Channel Trend —— Trends 书 Ch21（最常见趋势类型）

### 17vigdec-quint.1 结构（完整）
**Spike + Channel** 是**最常见**的趋势形态：
1. **Spike phase**：1+ 根强 trend bar（high momentum + urgency）
2. **短 pullback**（1 bar 到 20+ bar）
3. **Channel phase**：斜率较低、双向交易（uncertainty）
4. 最终 **channel breakout** → 回测 channel 起点
5. 回测 channel 起点形成 **DB bull flag** 或 **DT bear flag**

### 17vigdec-quint.2 关键特征
- Spike **常在第 1 小时**出现（常从第 1 bar）
- 强 breakout → follow-through 高概率
- Spike 越大 → channel 越远
- Spike 高度 = **MM 目标基础**
- Channel 内**顺势**：趋势方向买低卖高（相对）
- Channel 内**逆势**：不做
- Channel **几乎不向 with-trend 方向 breakout** → 若 breakout 常 5 bar 内失败
- Channel 常在 **第 3 推**结束（3-push wedge pattern）

### 17vigdec-quint.3 Channel 结束后的处理
> "The market usually corrects to the start of the channel."

**典型序列**：
1. Channel 结束
2. 测试 channel **起点**（pullback/sideways）
3. 若形成 **DB/DT bull/bear flag** → 反弹 25% 回 channel 方向
4. 此时 **pattern 失效** → 转交其他形态

### 17vigdec-quint.4 Measured Move 计算
**Leg 1 = Leg 2**（spike = channel 高度）：
- MM1 = spike 起点 → spike 末尾的距离
- MM2 = leg 1 = leg 2（spike + channel 相等）
- 若超过 MM → **强** trend

### 17vigdec-quint.5 Spike and Channel 与其他趋势的关系
- 所有 trend 都是某种 spike and channel（在某个周期）
- 即使**单一 trend bar** 后的 channel 也算
- **不认识 S&C 就不理解 trend**

---

## 17vigdec-sex. Trending Trading Range Days —— Trends 书 Ch22（2x 频率于 S&C）

### 17vigdec-sex.1 主要特征
- **Opening range 约 1/3 - 1/2 日均 range**
- 1-2 小时后 breakout
- Breakout 后形成**第 2 个 TR**
- 两个 TR 之间常 **retrace test**
- 若 test **穿回**原 TR → **reversal day**
- **90% 的 reversal day 始于 trending TR day**
- 出现**频率 2x** 于 S&C trend day

### 17vigdec-sex.2 识别区分（vs S&C trend）
| 维度 | Spike and Channel | Trending TR |
|---|---|---|
| Spike | 3+ 大 bar | 1-3 小 bar |
| Pullback | 1 bar / 短 | 5-10 bar / 横盘 |
| Channel | 紧、有斜率 | 横、另一 TR |
| Swing 占比 | 全天 | 2 段之间 |

### 17vigdec-sex.3 交易规则（重要）
**测量目标** = TR 高度 × 2（breakout 后）
- Breakout 后到 MM → **获利了结**
- 不要 **trail stop 在 swing low 下**（会被扫）
- 改用 **close of bull trend bar 退出**
- **买低卖高**（两个 TR 内）

### 17vigdec-sex.4 Reversal Day 的形成
> "Most reversal days begin as trending trading range days."

- 早盘 trend → 中段 TR → 晚段反向 trend
- 最后一小时常反向趋势
- **交易员要准备**最后一小时的反向 swing

---

## 17vigdec-sept. Trend from the Open & Small Pullback —— Trends 书 Ch23

### 17vigdec-sept.1 Trend from the Open Day（TFO）
- 日高/低在**第 1-5 bar 形成**
- Opening range < 25% 日均 range
- 可以第 1 bar 就是全日极值
- **最强 trend 类型**，但**只 20% 概率**出现

### 17vigdec-sept.2 TFO 的 setup 特征
**强征兆**：
- Gap opening
- 第 1-3 bar 是强 trend bar
- Opening range 极小
- 第 1 bar 就在新日极值
- 报告时刻（7:00 PST）出现
- 反转自昨日最终 flag
- 20 gap bar / MA gap bar **后期**才出现（趋势已久）

### 17vigdec-sept.3 Small Pullback Trend Day
**最强 TFO 变体**：
- Pullback **全天都很小**（Emini 10-12 tick）
- 一个月只 1-2 次
- **66% 概率**下午出现 larger pullback（2x 之前的 pullback 大小）
- 之后 trend 恢复到收盘

### 17vigdec-sept.4 Trading TFO 的心理
**反直觉**：
- Signal bar 看起来**都不强**（<50% P）
- 反向 bar 看起来**大且诱人**（陷阱）
- Brooks：虽然看起来 50%，实际 **70%+ 概率**
- 因此 **每个 with-trend setup 都做**
- **Trail stop 在 swing low 下**（不要 BE 过早，会被扫）

---

## 17vigdec-oct. Reversal Day —— Trends 书 Ch24

### 17vigdec-oct.1 主要特征
- 一日内**两段反向 trend**
- 大多数始于 **trending TR day**
- 若反转**在最后 2 小时**开始 → **高概率 follow-through 到次日及以后**

### 17vigdec-oct.2 两种反转模式
**模式 A —— Runaway breakout**：
- 中/后段出现**强 spike**（新 trend 方向）
- 大 trend bar + 小 overlap + 小 tail
- 必须**快速入场**（即使看起来过度延伸）
- Swing 持仓 — move 可以走很远

**模式 B —— 长 pullback 变 trend**：
- 趋势中 pullback 持续很长
- 变成反向 channel
- 最后日内反向 trend
- **一旦识别** → 停止做原方向

### 17vigdec-oct.3 Reversal Day 的早期信号
- 首波 trend 后出现**不寻常的大反向 bar**
- Trending TR 中第 2 个 TR 穿破第 1 个
- **Wedge reversal at major resistance/support**
- **BPB 失败** in original trend direction

---

## 17vigdec-nov. Trend Resumption Day —— Trends 书 Ch25

### 17vigdec-nov.1 主要特征
- 早盘 trend
- 中段 TR（常 2-3 小时）
- **收盘段原方向 trend 恢复**（约 1:00 PST 后）
- 常见 up-down-up 或 down-up-down

### 17vigdec-nov.2 识别
- 第 1 段强 trend 日
- 中段 TR **保持 always-in 方向**（不翻转）
- **MA 仍在原趋势侧**
- TR 底部/顶部 signal bar 跟随原 trend 方向

### 17vigdec-nov.3 交易策略
- 中段：scalp TR（**只顺原 always-in 方向**）
- **不做反向 swing**
- 等 TR breakout → 顺势 swing
- 目标：**1x MM 基于第 1 段**

---

## 17vigdec-dec. Stairs / Broad Channel —— Trends 书 Ch26

### 17vigdec-dec.1 主要特征
- **3+ 个 TR** 的 trending TR day 变体
- **有斜率但宽**的 channel
- 每次 breakout **被 pullback 超越**（overlap）
- 两向交易机会

### 17vigdec-dec.2 Stairs Pattern 识别
- 3+ higher highs and higher lows（bull）
- 但**每次新高后 pullback 破前 swing high**（overlap）
- 相邻 swing 间有重叠 → **broad channel**

### 17vigdec-dec.3 Shrinking Stairs（极重要）
> "If each breakout gets a little smaller than the prior one, this is a shrinking stairs pattern and a sign of waning momentum."

- 每个 breakout **幅度**逐次减小
- 例：first 14 ticks → second 12 ticks → third 10 ticks
- **momentum 衰竭信号**
- 常导致 **2-leg 反转**

### 17vigdec-dec.4 Stairs Pattern 的 Scaling 策略
**实战例子**（Brooks Figure 26.1）：
- 前 swing 幅度 4 点
- 下一次 breakout → 在前 swing low 下 **3-4 点**放 limit 买单
- 若没填 → 再下 3-4 点放单
- 目标：breakout 后 pullback 回 MM 位（约 3 点）
- **仅限经验 trader**

---

## 18. 待补完章节（2026-04-18 全部完成 books + slides 扫描）

### 已完成 ✅
- [x] **Trends 书 Ch2-26** 完整（所有 26 章）
- [x] **Reversals 书 Ch1-25** 完整（所有 25 章）
- [x] **Trading Ranges 书 Ch1-32** 完整（所有 32 章）
- [x] **中文 slides 基础篇**（2818 页）扫描 + 定量规则提取
- [x] **中文 slides 进阶篇**（1396 页）扫描 + 进阶规则提取

### 仅剩：巨型参考书（晚点再说）
- [ ] **《阿布图表百科全书》8800页**（3GB，用户明确：晚点再看）

### 下一阶段：实施（最重要！）
- [ ] **Phase 1**：重写 `brooks_strict.py`（合并 patterns.py + mtf_brooks_strategy.py）
- [ ] **Phase 2**：实现 Section 19 MUST ADD 清单的所有 Brooks 概念
- [ ] **Phase 3**：重跑 6-cell matrix（BTC/ETH/SOL × bear/bull × 180d），目标 4/6 正 PF ≥ 1.2
- [ ] **Phase 4**：用 brooks_daily_visualizer.py 重新生成 30 天图（锚点逻辑全改）

---

## 19. 与我们现有量化代码的 diff（2026-04-18 读完 Reversals 书后重审）

### 需要收紧的阈值（确认）
| 形态 | 现阈值 | Brooks 正统（Reversals 书） | 改动 |
|---|---|---|---|
| Double top 容差 | 1.2% | ≤0.3-0.5% on crypto 15m（第 2 顶**略低于**第 1 顶更好） | 紧 2-3 倍 |
| Pivot strength | 2 | 2-3 视周期 | 保持 |
| Bull signal bar body% | ≥ 50% | ≥ 50% + close 在上 1/3 + small top tail | 加 shaved 判断 |
| Micro channel bars | ≥ 5 | 3-5 根都算 | 放松到 ≥3 |
| EMA period | 20 | 20 EMA | ✅ 一致 |
| Wedge 最小 bar 数 | 无 | Reversal ≥ 20 bar；Flag ≥ 10 bar | 分开判断 |
| MTR 反弹 bar 限制 | 无 | HH > 5 bar 且强 → 重启计数（非反转） | 新增 |

### MUST ADD（Reversals 书明示的关键判据）
- [ ] **MTR 4 要素核验器**：trend / TL-break / 测试 old extreme / second reversal
- [ ] **连续 climax 计数器**：1 climax（趋势继续）/ 2 climax（= double top 警戒）/ 3 climax（强制 10-bar 2-leg correction）
- [ ] **Final flag 识别**：趋势末端的 horizontal TR / 重叠 bar / 反向 trend bar / big tails
- [ ] **Second entry 判断**：任何 reversal signal 必须先看是否是 second attempt
- [ ] **Always-in 翻转监控**：连续 3+ trending close + body > 50% + 反向 bar 的 high/low 被反转
- [ ] **Moving average gap bar**：bar 离 EMA 有 gap（20-30 bar 未触常是 trend extreme 测试）
- [ ] **Shrinking stairs 检测**：连续 3 次 breakout 幅度逐次缩小（≥30% shrinking）
- [ ] **Measured move (1x / 2x)** 目标位：spike 高度投射
- [ ] **Trader's equation 评分**：P × Reward − (1−P) × Risk，实战阈值 > 0.2R
- [ ] **Trapped traders 识别**：signal bar 快速失败（stop run）→ 反向高概率

### 需要删除或降权的
- [x] 简化版 H2 无 H1 前置判断（Brooks 要求先有 H1 失败）
- [x] Wedge 不需要 TL 收敛（Brooks 把 3-push 等同 wedge）
- [ ] 所有"单次反转信号"入场 → 改为 "second entry 优先"

### 量化代码层面的重构计划
1. **`brooks_context.py`**（新）：always-in 方向、趋势/TR 分类、climax 计数、bar 质量评分
2. **`brooks_patterns.py`**（重写现有 patterns.py）：
   - MTR detector（严格 4 要素）
   - Wedge/3-push detector（区分 reversal vs flag）
   - Final flag detector（趋势末端 TR）
   - DBP/DTP detector（3-push 底/顶 + HL/LH 测试）
   - Climactic reversal detector（spike + opposite spike）
3. **`brooks_entry.py`**（新）：
   - 入场方式（stop entry vs limit fade）
   - Signal bar 质量打分
   - Second entry 判断
   - Trader's equation 评估
4. **`brooks_exit.py`**（重写）：
   - Signal bar stop / Beyond entry bar / Price action stop
   - MM 1x / MM 2x 目标
   - Trailing 策略
5. **回测框架更新**：
   - 加入 trader's equation 打分
   - 区分 scalp / swing / trend 三类目标
   - 统计 second entry 胜率 vs first entry

### 基准测试（重构后必做）
- 6-cell matrix：BTC/ETH/SOL × bear/bull × 180d
- **只交易 rank A setup**（Brooks Ch24 列出的 10 种 best trades）
- **比较**：原 patterns.py vs brooks_strict.py
- 目标：**cross-regime cross-symbol 4/6 cells 正收益** + PF ≥ 1.2

---

> 此文档正在编译中。每读完一个章节会更新相应 section + 在 diff 部分标注已修复项。

---

## Part 10: Slides 补充（基础篇 + 进阶篇 Video 1-52）

> 本章节整理自本地保存的 4,200 页中文幻灯片（基础篇 1-36 + 进阶篇 37-52）。
> 详细笔记见 brooks_slides_notes.md（4,288 行）。此处仅列入量化代码必须实现的独特规则。

### 10.1 基础篇核心补充规则（Video 1-36）

#### Trader's Equation 完整公式
```
(P_win × Reward) > (P_loss × Risk)
```
- **90% bars 在 channel/TR**：概率 40-60%（多数 40-50%），需 Reward ≥ 2x Risk
- **10% bars 在 strong BO**：概率 60%+，可 1x Risk 即正期望
- **"Likely" 定义**：至少 60% 概率
- **高概率陷阱**：接近 target 时看似 90%，但 risk/reward 变 10:1

#### Z-Score（系统可靠性）
- 公式：`Z = (N*(R-0.5) - X) / sqrt(X*(X-N)/(N-1))`，X = 2*W*L
- **Z = 2-3**（好交易者）每笔可承受 2% 账户风险
- **Z = 5**（罕见）最佳
- **低 Z = 靠单笔大赢盈利** → 错过即亏

#### Scalp vs Swing 精确定义
| 指标 | Scalp | Swing |
|------|-------|-------|
| Reward/Risk | < 2x | ≥ 2x |
| 持仓 bar | 1-5 | 10+ (理想 20+) |
| Emini 最小 | 4-8 ticks | 4 points (16 ticks) |
| Forex 60min | 20-50 pips | 40+ pips |
| PB 容忍 | 无 | 允许 1 次 |

#### 最小 Scalp 规模（关键！）
- **min_scalp = max(avg_recent_bar, 5-10% × avg_daily_range)**
- Emini 5min: 4-8 ticks
- EURUSD 5min: 10-20 pips
- 小于此值 = 亏损策略（需 90% 胜率 cover 佣金+滑点）

#### Actual Risk vs Initial Risk
- **Initial Risk** = 入场 → initial stop（每人不同）
- **Actual Risk** = 入场 → "完美止损"（交易后才知）
- **计算机用 Actual Risk 决定 target**：1x / 2x Actual Risk 处获利
- 小 Actual Risk（< min scalp） → 用其他支撑阻力找 target

#### 50% PB 规则（核心量化规则）
- **强趋势 50% PB**：60% 概率测试前高（先于触 stop）
- **入场点离目标和止损等距** → R:R ≈ 1:1
- **PB < 50%** → 概率有利趋势方向
- **底部 1/3 of selloff**：60% 多头新高概率

#### Bar 数计数（H1/H2/H3/H4 & L1/L2/L3/L4）
- PB 结束条件（bull）：current bar's high > prior bar's high
- 20+ bars 回调 → 变 TR
- **H1 = 第一次 PB 结束**（在 bull trend 中）
- **H2 = 第二次 PB**（ABC pattern）= 通常 Final Bull Flag
- **H3 = 第三次 PB** = Wedge 或 Triangle
- **H4 = 第四次 PB** = 通常突破失败

#### 突破点类型识别
- **Measuring Gap (MG)**：2-3 良好跟进，PB 未回补
- **Exhaustion Gap (EG)**：20+ bars 趋势后，biggest bar, climactic
- **Negative Gap**：PB 重叠 BO 点 → 失败概率高

#### Climax 识别要素（必须实现）
- 1-3 big bar 或 10+ small bar
- 末期 Micro Channel（5+ small bar）= HTF climax
- **70% 概率 climax 后 TBTL PB** 或 反转
- **Consecutive Climaxes**：无大 PB，通常 Wedge/Parabolic Wedge + MM
- 期权做空机构在 Sell Climax 贡献 50% 卖压（因 gamma 加速）
- **Sell Climax 比 Buy Climax 更极端**

### 10.2 进阶篇核心补充规则（Video 37-52）

#### Tight vs Broad Channel 精确判定
**Tight Channel 定义（必须同时满足多数）**：
- PB 大小 < 2x avg bar
- PB 大小 < 2-3x min scalp (Emini 1 pt)
- PB 持续 1-3 bars
- Stop-entry sell setups 基本都亏
- PB 与 BO 点有 gap

**Tight Channel = HTF Breakout**：5min Tight = 15/30/60min BO → **只做多**

#### Broad Channel 策略
- 双向交易（主做趋势方向 swing，逆势 scalp）
- 深度 PB（可达 50%+）
- 比 Tight 更多反转和重叠

#### TR 是 Limit Order Market (LOM)
- **Stop entries 80% 失败** → 用 limit orders
- TR 顶 limit sell、TR 底 limit buy
- Tight TR → 大多数不交易

#### Day Structure（3 Parts of Day）⭐
```python
def day_part(bar_index):
    """Emini 5min 全天约 81 bars"""
    if bar_index < 12:     return "open"     # 最高 BO/swing 概率
    if bar_index < 66:     return "middle"   # 常 channel/TR
    else:                  return "close"    # 反转+profit taking
```
- **Bar 1**: 20% 机会成当日高/低
- **Bar 7** (07:00 报告): 50%
- **Bar 12** (first hour): 70%
- **Bar 18** (90 min): **90%**
- Swing trade 概率：前 2h 90%、中间 50%、最后 2h 80%

#### Opening Reversal（开盘反转）
- 50% 机会任何开盘 BO 反转（无论多强）
- 初始 selloff 25-50% avg range → 反转后大 bull trend 常见
- 初始 selloff 50-100% avg range → **TR day likely**（即使大反弹）
- 早期反转通常创 daily tail（90% 规则）

#### BOM (Breakout Mode)
- 开盘后早期 TR（bar 6-18）
- 18-bar range 的 BO 常用（非魔法数字 — 16-23 类似）
- 期待 MM after BO

#### 开盘 3 种常见模式
1. **Trend from the open**（从 Bar 1 趋势）
2. **BO Mode (BOM)**（TR 中 2 次反转）
3. **Opening Reversal (OR)** 从 MA 反转

#### Buy The Close / Sell The Close Trend 行为
- 强 BO 中每根强趋势 bar 收盘做多/空
- 弱势交易者被震出（怕 wide stop）
- 强势交易者 依赖 stop 持仓
- 一旦出现 **tail 或反向 body** → goal 改变，3 bars 内可能 PB
- Loss of momentum → scalp more + wider stop + scale in

#### Final Trend Bar / Give-up Bar
- 不大的 trend bar（非 strong BO）= 反转信号
- 多头迅速 sell、空头入场
- Bear BO → 剩余多头放弃 = strong bear reversal bar

#### Context: How Yesterday Ended
- Buy Climax yesterday → 50% 1-2h 跟进，25% 早反转，75% 2h 横盘/下跌
- Sell Climax yesterday → 镜像
- HTF TR → 今天 TR 概率高
- Daily bull bars → 今天早低+下影线（90%）

#### 最重要规则（Most Important Rule）
- **Be Prepared for Anything!**
- Never have an opinion about what market SHOULD do
- **Trade what IS there**（即使不理解为什么）
- 市场告诉你正在做什么 — 你只需倾听

### 10.3 brooks_strict.py 必须新增的检测器

基于 slides 补充的规则，以下检测器**必须实现**：

```python
# --- 新增 / 必改 detectors (slides 级别) ---

def detect_bar_count(bars, idx, direction='bull'):
    """识别 H1/H2/H3/H4 或 L1/L2/L3/L4，PB 终止条件严格"""
    # bull PB 终止: current.high > prior.high
    # 20+ bars PB → 变 TR
    pass

def detect_climax(bars, idx, min_consecutive=3):
    """
    Climax = 
        - 1-3 big bar with big body (> 2x avg body) OR
        - Micro Channel (5-10 consecutive small bars in trend direction)
        - Late in trend (20+ bars)
    Returns: climax_type ('major', 'minor'), position_in_trend
    """
    pass

def detect_exhaustion_gap_vs_measuring_gap(bars, idx):
    """
    Measuring Gap: 2-3 良好跟进 + PB 未回补
    Exhaustion Gap: 20+ bars 趋势末期, biggest bar, climactic reversal
    """
    pass

def detect_tight_vs_broad_channel(bars, start_idx, end_idx):
    """
    Tight Channel:
        - PB size < 2x avg bar
        - PB size < 2-3x min_scalp
        - PB duration 1-3 bars
        - PBs and BO points have gaps
    Broad Channel: opposite + deep PBs (up to 50%)
    """
    pass

def detect_opening_reversal(bars, session_bars):
    """
    开盘反转条件:
        - 发生在 first 12 bars (first hour)
        - 失败 BO 方向 + 反转
        - 常在 daily support/resistance 或 MA
    """
    pass

def detect_bom_breakout_mode(bars, session_bars):
    """
    BOM:
        - 开盘后 TR (bar 6-18)
        - 等待 range BO (18-bar range)
        - 期待 MM after BO
    """
    pass

def detect_buy_the_close_trend(bars, idx, window=10):
    """
    BTC Bull Trend 识别:
        - 连续 strong bull bar close near high
        - 止损很远 (wide stop)
        - PB < 2 bars
        - loss of momentum signal: tail 或 bear body 出现
    """
    pass

def detect_final_trend_bar(bars, idx):
    """
    Final Trend Bar / Give-up Bar:
        - 不大的 trend bar (非 strong BO)
        - 在 minor reversal 前的最后一根
        - Bear BO 后空头突破 = 多头最终放弃
    """
    pass

def actual_risk_calculator(entry_bar, subsequent_bars):
    """
    Actual Risk = 入场价 到 "完美止损"
    = max(drawdown) 从入场到当前（在趋势方向有利时）
    """
    pass

def trader_equation_score(probability, reward, risk):
    """
    TES = P_win × Reward - P_loss × Risk
    实战阈值 > 0.2 R
    Returns: score, recommendation ('take', 'skip', 'reduce_size')
    """
    pass
```

### 10.4 交易管理升级（Rank A/B/C setup 分类）

Brooks 实际给出的 Setup 排名系统（综合 Section 2 + slides）：

**Rank A（必交易）**：
- MTR 四要素齐全（strong trend → deep PB → TL break → tested LH/HL）
- EMA 位置正确（HL MTR 在 EMA 附近或上方）
- 2nd entry reversal（比 1st 更可靠）
- Strong signal bar（近高/低收盘、长度 > avg）
- 在 higher TF support/resistance

**Rank B（谨慎交易）**：
- 主要 MTR 缺 1 个要素
- 1st entry 但有 strong BO confirmation
- Wedge 3-push（3 touches channel line）
- 在 Broad Channel 中

**Rank C（只刮头皮，且只 1x Initial Risk）**：
- Climax 后 L1/H1（降档）
- Tight TR 中的 limit order 设置
- Minor reversal setups
- 小信号 bar + wide stop 替代

**完全不交易**：
- TTR 中部（50/50 概率）
- 强 Micro Channel 逆势（10+ bars 无 PB）
- Final Flag 前提不完全
- Dead Skunk Stop 位置

### 10.5 与 brooks_rules.md 现有 Part 1-9 的关系

- **Part 1-5**（Brooks 第一本书）：Bar 基础 + MTR + 4-part cycle
- **Part 6-8**（第二/三本书）：高级 patterns + trade management
- **Part 9**：现有 brooks_strict.py 重构计划
- **Part 10 (本节)**：Slides 补充的实战量化规则 — **直接喂给 brooks_strict.py 实现**

---

> 2026-04-19 更新：slides 阅读完成（185K 行），规则补充完毕。下一步：重写 brooks_strict.py 实现以上 detectors。

# X Thread — English

Archive copy of the 10-post thread and 4 supporting figures.

---

## 1/

> 3 weeks. 9,300 lines of Python. 25 Brooks setups. 8 filter layers.
> Final 2y backtest: **−210%**.
>
> Not a brag — sharing the holes I fell into.
> Probably more useful than another success story 🧵

## 2/

> Al Brooks is a Wall Street veteran — 3 thick books, 4,200 slides on tape reading.
> Followers post 70%+ win rate screenshots daily.
>
> I thought: just code his 78 rules + 35 setups, run a BTC futures bot.
>
> Couldn't be more wrong.

## 3/

> 9 iterations:
> V6 (2 setups) 360d: **+45%**
> V7 (3 setups) 360d: **+60%**
> V9.5 (25 setups) 360d: **−88%**
>
> You think more setups = better.
> I did too.

📷 [01_evolution.png](figures/01_evolution.png)

## 4/

> Killer #1: Fees.
>
> V7 360d **without** fees: **+60.7%**
> V7 360d **with** 0.04% maker + 0.01% slip: **−59.1%**
>
> Same strategy. Same data. Same period.
> 0.10% round-trip cost ate 120 percentage points.
>
> Next time someone posts a backtest, first ask:
> "Did you include fees?"

📷 [02_fee_killer.png](figures/02_fee_killer.png)

## 5/

> Killer #2: Overfitting.
>
> Sample size vs P&L:
> 30d: −2.3%
> 180d: −22.6%
> 360d: −88.0%
> 2y: **−210.8%**
>
> Bigger sample → worse result.
> Textbook overfitting. The "alpha" was a data artifact, not a real edge.

📷 [03_overfitting.png](figures/03_overfitting.png)

## 6/

> Killer #3: No real alpha.
>
> Same "Wedge Reversal" setup:
> V7 360d: triggered 106×, 33% win, **+$1143**
> V9.5 2y: triggered 1×, 0% win, **−$20**
>
> Not a strategy change. Just tightened detector conditions.
> A real edge should survive regime shifts.
> Mine didn't.

📷 [04_wedge_compare.png](figures/04_wedge_compare.png)

## 7/

> Hail Mary: bolt on an LLM.
>
> Let GPT-mini read 30 bars + context for each setup, decide pass/skip.
> 30d test: 71 candidates → LLM rejected 64.
> Remaining 7 trades: **14.3%** win rate.
>
> Worse than a coin flip.
>
> Reason: text OHLCV ≠ chart. 30 bars ≠ full context.
> Brooks reads the full chart. A table of numbers can't capture that.

## 8/

> 3 weeks of burning before it clicked:
>
> Brooks teaches **tape reading**, not **pattern matching**.
> Full chart, HTF, climax, current sentiment — he uses all of it.
> My 25 detectors look at 3–5 bars of geometry.
>
> Throwing away 80% of the info, no edge is possible.
> It's not that Brooks is wrong. Mechanizing it is.

## 9/

> 5 universal lessons for fellow quants:
>
> 1. Always check if a backtest includes fees
> 2. More setups ≠ better — alpha isn't in quantity
> 3. Worse with larger sample = overfitting, not bad luck
> 4. Same setup reversing across periods = catching noise
> 5. Text OHLCV ≠ Price Action — vision + full context needed

## 10/

> Not wasted:
> 9,300 lines of Python (25 detectors + 8 filters)
> 7,600 lines of Brooks notes (Chinese)
> Full backtest data + failure evidence
>
> Open-sourced on GitHub → (repo link)
>
> Next: not full-auto. 25 detectors as a signal filter + LLM scoring + human review.
> Brooks's actual workflow.
>
> Follow for the next build-in-public project.

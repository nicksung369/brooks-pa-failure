# Contributing

This repo is a **frozen postmortem**, not an active trading project. I'm not
planning to fix the strategy or chase alpha here. But these are welcome:

## Welcome contributions

- 🐛 **Bug fixes in code logic** — if you spot a real implementation bug
  (not a "your strategy doesn't work" complaint), open a PR.
- 📊 **Additional negative evidence** — backtests on other symbols / TFs that
  reproduce the same conclusions ("加 setup 越多越差" / "fee 杀手") with concrete
  numbers.
- 📚 **Counterexamples with data** — if you can show one of the 5 lessons is
  wrong on a different sample / regime, please share data + code.
- ✏️ **Translation / typo fixes** in `docs/`, `README.md`, `X_THREAD_*.md`.
- 🎨 **Better figures** — `figures/gen_figs.py` is matplotlib; PRs that
  improve readability welcome.

## Not welcome

- "I tightened parameter X and now it's profitable" — this is exactly the
  overfitting trap the repo documents.
- "Add my favorite setup" — the point of the project is *fewer*, not *more*.
- Live trading wrappers / signing key handling. Use at your own risk and
  please don't push such code here.

## How to PR

1. Fork
2. Branch off `main`
3. Keep changes small & focused
4. Cite data sources in commit messages
5. Open PR, describe what + why

That's it.

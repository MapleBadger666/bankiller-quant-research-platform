# Bankiller Quant Research Platform

A Python example of cross-sectional factor evaluation on deterministic synthetic equity data. The repository illustrates data alignment, coverage, and rank-based diagnostics.

## Two entry points

- `examples/pit_fixture.py` shows point-in-time selection on a small synthetic fixture. It uses timezone-aware observation, publication, and decision timestamps and compares UTC instants. Delayed observations and revisions become visible at publication. Forward outcomes have their own label availability, with separate cutoffs for training and evaluation.
- `examples/synthetic_factor_research.py` evaluates a daily synthetic panel for Spearman Rank IC, coverage, and quantile spread. This legacy daily example aligns by date, while the PIT fixture demonstrates explicit availability filtering.

For an asset with close $P_{i,t}$ at aligned observation $t$, the daily example computes

$$
r_{i,t}^{(h)} = \frac{P_{i,t+h}}{P_{i,t}} - 1.
$$

Rank IC is the correlation of the factor and return ranks across available assets on each date. Rank ICIR in this example is the mean daily IC divided by its sample standard deviation. The Q1-minus-bottom spread is an ordering diagnostic. Adjacent five-observation return windows overlap, making daily observations dependent. The compounded diagnostic, its drawdown, and any legacy square-root annualization cannot be interpreted as a tradable portfolio or its risk-adjusted performance.

## Reproduce locally

Use Python 3.10+ with the [declared dependencies](requirements.txt). From the checkout:

```sh
python -m pip install -r requirements.txt
python examples/pit_fixture.py --output /tmp/pit-fixture.json
python examples/synthetic_factor_research.py --seed 2026 --output-dir /tmp/bankiller-demo
python -m pytest
```

The examples also accept explicit output paths when called from another working directory. See [architecture](docs/architecture.md), [methodology](docs/methodology.md), and [reproducibility](docs/reproducibility.md).

**All results and figures use synthetic data.** The diagnostics omit execution, turnover, transaction costs, and real holdings. This repository contains no real investment performance.

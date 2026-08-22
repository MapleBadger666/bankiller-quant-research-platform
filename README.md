# Bankiller Quant Research Platform

Bankiller is a Python-based quantitative research platform for constructing and
empirically evaluating cross-sectional equity factors. The research workflow
combines standardized market-data handling, forward-return construction,
Spearman Rank IC analysis, quantile-based evaluation, long-short diagnostics,
and reproducible validation.

This public repository presents the statistical research components of Bankiller, with emphasis on cross-sectional signal evaluation, temporal data integrity, and reproducible empirical modeling. Financial markets are the application
domain; the core identity is statistical signal evaluation, temporal data
integrity, and reproducible empirical modeling.

## Overview

The public code demonstrates the core workflow on deterministic synthetic data:

Market Data -> Point-in-Time Alignment -> Factor Construction ->
Cross-Sectional Evaluation -> Forward Returns -> Spearman Rank IC ->
Quantile Analysis -> Long-Short Diagnostics -> Performance Metrics -> Validation

The public repository focuses on empirical factor research and statistical evaluation rather than trading execution or investment recommendations.

## Statistical Methodology

### Forward Returns

For close prices \(P_{t,i}\), the horizon-\(h\) subsequent return is:

\[
r_{t,i}^{(h)} = P_{t+h,i}/P_{t,i} - 1.
\]

The implementation computes an \(h\)-period percentage change and shifts it
back by \(h\) rows so each factor date is paired with its later outcome.

### Spearman Rank IC

For each date \(t\):

\[
\rho_t =
\operatorname{Corr}(
  \operatorname{rank}(f_{t,i}),
  \operatorname{rank}(r_{t,i}^{(h)})
).
\]

The calculation uses only valid paired factor and return observations. Dates
with insufficient cross-sectional depth or constant values are omitted.

### IC Stability / ICIR

The RankICIR-style statistic is:

\[
\operatorname{RankICIR} = \operatorname{mean}(\rho_t) / \operatorname{sd}(\rho_t).
\]

It measures stability of cross-sectional rank association. It is not a proof of
predictability and not an out-of-sample guarantee.

### Quantile Analysis

Assets are sorted cross-sectionally by factor exposure. This repository uses the
verified convention that Q1 is the highest factor bucket and the bottom quantile
is QK.

### Long-Short Evaluation

The long-short diagnostic return is:

\[
r_t^{LS} = r_t^{Q1} - r_t^{QK}.
\]

It is a statistical diagnostic for factor ordering. It is not a complete
portfolio implementation.

### Performance Diagnostics

The public demo includes only verified diagnostics:

- cumulative return / NAV-style compounding
- annualized Sharpe ratio with zero risk-free rate
- maximum drawdown

It does not include transaction costs, turnover, Sortino ratio, alpha, beta, or
portfolio optimization.

## Point-in-Time Data Discipline

Empirical factor research depends on temporal alignment. Observations must only
be used when available; factor exposures and future returns must be aligned
explicitly; and missing or non-finite values must be handled transparently. The
synthetic panel includes an `available_at` field to make this principle visible.

## Reproducible Synthetic Example

Install dependencies and run:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python examples/synthetic_factor_research.py --output-dir .
pytest
```

The generated data is labeled `SYNTHETIC / DEMONSTRATION DATA`. Synthetic
outputs demonstrate the pipeline only; they are not investment-performance
results.

## Example Outputs

All figures below are illustrative output using synthetic data; not an
investment-performance result.

![Rank IC time series](figures/rank_ic_timeseries.png)

![Quantile cumulative returns](figures/quantile_cumulative_returns.png)

![Long-short cumulative return](figures/long_short_cumulative_return.png)

![Long-short drawdown](figures/drawdown.png)

![Factor coverage](figures/factor_coverage.png)

## Architecture

See [docs/architecture.md](docs/architecture.md) for the research-layer view:
data panel, point-in-time alignment, factors, forward returns, cross-sectional
evaluation, diagnostics, artifacts, and tests.

## Testing and Research Integrity

The public tests cover deterministic synthetic data, schema validation,
forward-return alignment, Rank IC correctness, missing-data handling, quantile
direction, Q1-minus-bottom long-short construction, Sharpe ratio, maximum
drawdown, and an end-to-end synthetic run.

## Repository Structure

```text
src/bankiller_research/       Public research modules
examples/                     Synthetic demonstration script
data/synthetic/               Generated synthetic demo data
results/synthetic/            Generated synthetic diagnostic tables
figures/                      Generated synthetic demo figures
docs/                         Methodology, architecture, reproducibility
tests/                        Compact public test suite
```

## Data Policy

Raw A-share market data are not distributed. Raw private datasets, licensed
market data, credentials, private reports, and internal development artifacts
are excluded. See [data/README.md](data/README.md).

## Limitations

- The public example uses synthetic data and is not representative of real
  investment performance.
- Full-sample diagnostics are not out-of-sample evidence.
- The public repository is a curated research showcase, not the complete private
  Bankiller system.
- Transaction costs, turnover, borrowing constraints, and live execution are not
  modeled here.

## Tools

The public code uses Python, NumPy, pandas, SciPy, Matplotlib, and pytest.

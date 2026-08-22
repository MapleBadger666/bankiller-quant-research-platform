# Architecture

The public repository is intentionally compact. It is not a mirror of the
private Bankiller system. It presents the research layers needed to understand
cross-sectional factor evaluation.

```mermaid
flowchart LR
    A[Market-data panel] --> B[Point-in-time alignment]
    B --> C[Factor construction]
    C --> D[Forward returns]
    D --> E[Spearman Rank IC]
    D --> F[Quantile analysis]
    F --> G[Q1-minus-bottom long-short]
    E --> H[Research artifacts]
    G --> H
    H --> I[Validation tests]
```

## Data Layer

`bankiller_research.returns` provides deterministic synthetic data generation,
long-to-wide panel conversion, schema checks, and forward returns. The private
project uses a richer data-contract and data-access component. The public
repository does not require that private component.

## Factor Layer

`bankiller_research.factors` contains a small set of transparent demonstration
factor formulas. The purpose is to show the empirical workflow, not to publish
the full private factor catalogue.

## Evaluation Layer

`bankiller_research.rank_ic` and `bankiller_research.quantiles` compute the
core cross-sectional diagnostics: Rank IC, ICIR-style summaries, quantile
returns, and cumulative quantile returns.

## Backtest Layer

`bankiller_research.backtest` builds the Q1-minus-bottom-quantile long-short
diagnostic from quantile returns. This layer deliberately avoids unverified
features such as transaction-cost modeling, turnover, or portfolio optimization.

## Research Artifacts

`examples/synthetic_factor_research.py` generates CSV summaries and figures
from synthetic data. Every public figure is labeled as synthetic demonstration
output.

## Validation Layer

The tests cover deterministic data generation, forward-return alignment,
Rank IC correctness, missing-data behavior, quantile direction, long-short
compounding, Sharpe ratio, drawdown, and end-to-end reproducibility.

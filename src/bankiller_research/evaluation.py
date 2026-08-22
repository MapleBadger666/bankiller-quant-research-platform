"""End-to-end single-factor evaluation."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from bankiller_research.backtest import LongShortResult, long_short_from_quantiles
from bankiller_research.quantiles import cumulative_quantile_returns, quantile_returns
from bankiller_research.rank_ic import ic_summary, rank_ic_series
from bankiller_research.returns import forward_returns


@dataclass(frozen=True)
class FactorEvaluation:
    """All public diagnostics for one factor."""

    factor_name: str
    horizon: int
    rank_ic: pd.Series
    ic_summary: dict[str, float]
    coverage: float
    quantile_returns: pd.DataFrame
    quantile_cumulative_returns: pd.DataFrame
    long_short: LongShortResult


def paired_coverage(factor: pd.DataFrame, subsequent_returns: pd.DataFrame) -> float:
    """Fraction of aligned date-asset cells with valid factor and return values."""

    dates = factor.index.intersection(subsequent_returns.index)
    assets = factor.columns.intersection(subsequent_returns.columns)
    if len(dates) == 0 or len(assets) == 0:
        return 0.0
    f = factor.loc[dates, assets]
    r = subsequent_returns.loc[dates, assets]
    valid = f.notna() & r.notna()
    return float(valid.sum().sum() / valid.size) if valid.size else 0.0


def evaluate_factor(
    factor_name: str,
    factor: pd.DataFrame,
    close: pd.DataFrame,
    *,
    horizon: int = 5,
    n_quantiles: int = 5,
    min_assets: int = 5,
) -> FactorEvaluation:
    """Run the public single-factor research workflow."""

    fwd = forward_returns(close, horizon)
    ric = rank_ic_series(factor, fwd, min_assets=min_assets)
    qret = quantile_returns(factor, fwd, n_quantiles=n_quantiles)
    return FactorEvaluation(
        factor_name=factor_name,
        horizon=horizon,
        rank_ic=ric,
        ic_summary=ic_summary(ric),
        coverage=paired_coverage(factor, fwd),
        quantile_returns=qret,
        quantile_cumulative_returns=cumulative_quantile_returns(qret),
        long_short=long_short_from_quantiles(qret),
    )

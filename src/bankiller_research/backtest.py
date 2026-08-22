"""Research-level long-short diagnostics."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from bankiller_research.metrics import cumulative_nav, summarize_returns


@dataclass(frozen=True)
class LongShortResult:
    """Q1-minus-bottom-quantile long-short diagnostic."""

    returns: pd.Series
    nav: pd.Series
    metrics: dict[str, float]


def long_short_from_quantiles(quantile_return_frame: pd.DataFrame) -> LongShortResult:
    """Build long-short returns, NAV, and metrics from quantile returns."""

    if "LS" not in quantile_return_frame.columns:
        raise ValueError("quantile_return_frame must contain an LS column")
    returns = quantile_return_frame["LS"].dropna().rename("long_short_return")
    nav = cumulative_nav(returns).rename("long_short_nav")
    return LongShortResult(returns=returns, nav=nav, metrics=summarize_returns(returns))

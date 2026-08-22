"""Cross-sectional quantile portfolio diagnostics."""

from __future__ import annotations

import numpy as np
import pandas as pd


def quantile_returns(
    factor: pd.DataFrame,
    subsequent_returns: pd.DataFrame,
    *,
    n_quantiles: int = 5,
) -> pd.DataFrame:
    """Return mean subsequent returns by factor quantile.

    Convention: Q1 is the highest factor-exposure bucket, and QK is the lowest
    bucket for ``K = n_quantiles``. ``LS`` is Q1 minus QK.
    """

    if n_quantiles < 2:
        raise ValueError("n_quantiles must be at least 2")

    labels = [f"Q{n_quantiles - idx}" for idx in range(n_quantiles)]
    rows: list[dict[str, object]] = []
    for date in factor.index.intersection(subsequent_returns.index):
        paired = pd.concat(
            [
                factor.loc[date].rename("factor"),
                subsequent_returns.loc[date].rename("return"),
            ],
            axis=1,
        ).replace([np.inf, -np.inf], np.nan).dropna()
        if len(paired) < n_quantiles * 2:
            continue
        try:
            groups = pd.qcut(paired["factor"], n_quantiles, labels=labels, duplicates="drop")
        except ValueError:
            continue

        row: dict[str, object] = {"date": pd.Timestamp(date)}
        for label in labels:
            row[label] = float(paired.loc[groups == label, "return"].mean())
        row["LS"] = float(row.get("Q1", np.nan) - row.get(f"Q{n_quantiles}", np.nan))
        rows.append(row)

    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows).set_index("date").sort_index()


def cumulative_quantile_returns(returns_by_quantile: pd.DataFrame) -> pd.DataFrame:
    """Compound quantile return columns into cumulative-return form."""

    if returns_by_quantile.empty:
        return pd.DataFrame()
    return (1.0 + returns_by_quantile).cumprod() - 1.0

"""Spearman Rank IC calculations."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def rank_ic_series(
    factor: pd.DataFrame,
    subsequent_returns: pd.DataFrame,
    *,
    min_assets: int = 5,
) -> pd.Series:
    """Compute per-date Spearman Rank IC from valid cross-sectional pairs."""

    records: dict[pd.Timestamp, float] = {}
    for date in factor.index.intersection(subsequent_returns.index):
        paired = pd.concat(
            [
                factor.loc[date].rename("factor"),
                subsequent_returns.loc[date].rename("return"),
            ],
            axis=1,
        ).replace([np.inf, -np.inf], np.nan).dropna()
        if len(paired) < min_assets:
            continue
        if paired["factor"].nunique() <= 1 or paired["return"].nunique() <= 1:
            continue
        value = stats.spearmanr(paired["factor"], paired["return"]).correlation
        if np.isfinite(value):
            records[pd.Timestamp(date)] = float(value)
    return pd.Series(records, name="rank_ic", dtype=float).sort_index()


def ic_summary(rank_ic: pd.Series) -> dict[str, float]:
    """Return mean, sample standard deviation, and RankICIR."""

    clean = rank_ic.replace([np.inf, -np.inf], np.nan).dropna()
    if clean.empty:
        return {"rank_ic_mean": float("nan"), "rank_ic_std": float("nan"), "rank_icir": float("nan"), "n_periods": 0.0}
    mean = float(clean.mean())
    std = float(clean.std(ddof=1)) if len(clean) > 1 else float("nan")
    icir = float(mean / std) if np.isfinite(std) and std > 0 else float("nan")
    return {
        "rank_ic_mean": mean,
        "rank_ic_std": std,
        "rank_icir": icir,
        "n_periods": float(len(clean)),
    }

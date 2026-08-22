"""Representative public factor formulas.

These formulas are intentionally small and interpretable. They demonstrate the
research workflow without publishing the private factor library.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def momentum(close: pd.DataFrame, window: int = 20) -> pd.DataFrame:
    """Trailing simple return over ``window`` periods."""

    return close.pct_change(window)


def reversal(close: pd.DataFrame, window: int = 5) -> pd.DataFrame:
    """Negative trailing return, a short-horizon reversal-style exposure."""

    return -close.pct_change(window)


def realized_volatility(close: pd.DataFrame, window: int = 20) -> pd.DataFrame:
    """Rolling standard deviation of daily simple returns."""

    return close.pct_change().rolling(window=window, min_periods=window).std()


def volume_price_interaction(
    close: pd.DataFrame,
    volume: pd.DataFrame,
    window: int = 20,
) -> pd.DataFrame:
    """Rolling mean of absolute return scaled by cross-sectional volume rank."""

    ret_abs = close.pct_change().abs()
    volume_rank = volume.rank(axis=1, pct=True)
    return (ret_abs * np.log1p(volume_rank)).rolling(window=window, min_periods=window).mean()


def representative_factors(close: pd.DataFrame, volume: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Compute a compact set of demonstration factor panels."""

    return {
        "momentum_20d": momentum(close, 20),
        "reversal_5d": reversal(close, 5),
        "realized_volatility_20d": realized_volatility(close, 20),
        "volume_price_interaction_20d": volume_price_interaction(close, volume, 20),
    }

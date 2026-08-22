"""Performance diagnostics used by the public showcase."""

from __future__ import annotations

import numpy as np
import pandas as pd

TRADING_DAYS = 252


def cumulative_nav(returns: pd.Series) -> pd.Series:
    """Compound returns into NAV form starting after the first period return."""

    return (1.0 + returns.dropna()).cumprod().rename("nav")


def sharpe_ratio(returns: pd.Series, *, periods_per_year: int = TRADING_DAYS) -> float:
    """Annualized Sharpe ratio with zero risk-free rate in this public demo."""

    clean = returns.dropna()
    if len(clean) < 2:
        return float("nan")
    volatility = clean.std(ddof=1)
    if volatility <= 0 or not np.isfinite(volatility):
        return float("nan")
    return float(clean.mean() / volatility * np.sqrt(periods_per_year))


def max_drawdown(returns: pd.Series) -> float:
    """Maximum drawdown of the compounded NAV path."""

    nav = cumulative_nav(returns)
    if nav.empty:
        return float("nan")
    drawdown = nav / nav.cummax() - 1.0
    return float(drawdown.min())


def summarize_returns(returns: pd.Series) -> dict[str, float]:
    """Summarize a return series using the verified public metric set."""

    clean = returns.dropna()
    if clean.empty:
        return {
            "mean_return": float("nan"),
            "volatility": float("nan"),
            "sharpe": float("nan"),
            "max_drawdown": float("nan"),
            "total_return": float("nan"),
            "n_periods": 0.0,
        }
    return {
        "mean_return": float(clean.mean()),
        "volatility": float(clean.std(ddof=1)) if len(clean) > 1 else float("nan"),
        "sharpe": sharpe_ratio(clean),
        "max_drawdown": max_drawdown(clean),
        "total_return": float((1.0 + clean).prod() - 1.0),
        "n_periods": float(len(clean)),
    }

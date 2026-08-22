from __future__ import annotations

import pandas as pd
import pytest

from bankiller_research.backtest import long_short_from_quantiles
from bankiller_research.metrics import max_drawdown, sharpe_ratio
from bankiller_research.quantiles import cumulative_quantile_returns, quantile_returns


def test_quantile_convention_q1_is_highest_factor() -> None:
    idx = pd.date_range("2023-01-02", periods=1)
    factor = pd.DataFrame([[1, 2, 3, 4, 5, 6]], index=idx)
    returns = pd.DataFrame([[0.00, 0.01, 0.02, 0.03, 0.04, 0.05]], index=idx)
    qret = quantile_returns(factor, returns, n_quantiles=3)
    assert qret["Q1"].iloc[0] > qret["Q3"].iloc[0]
    assert qret["LS"].iloc[0] == pytest.approx(qret["Q1"].iloc[0] - qret["Q3"].iloc[0])


def test_cumulative_quantile_returns_compounds() -> None:
    qret = pd.DataFrame({"Q1": [0.10, -0.10], "Q2": [0.0, 0.0], "LS": [0.10, -0.10]})
    cumulative = cumulative_quantile_returns(qret)
    assert cumulative["Q1"].iloc[-1] == pytest.approx(-0.01)


def test_long_short_nav_and_metrics() -> None:
    qret = pd.DataFrame({"Q1": [0.02, 0.01], "Q2": [0.0, -0.01], "LS": [0.02, 0.02]})
    result = long_short_from_quantiles(qret)
    assert result.nav.iloc[-1] == pytest.approx(1.0404)
    assert result.metrics["total_return"] == pytest.approx(0.0404)


def test_sharpe_and_drawdown() -> None:
    returns = pd.Series([0.01, 0.02, -0.005, 0.015, 0.0])
    assert sharpe_ratio(returns) > 0
    assert max_drawdown(pd.Series([0.1, -0.2, 0.05])) == pytest.approx(-0.2)

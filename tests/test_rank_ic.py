from __future__ import annotations

import pandas as pd
import pytest

from bankiller_research.rank_ic import ic_summary, rank_ic_series


def test_rank_ic_perfect_positive() -> None:
    idx = pd.date_range("2023-01-02", periods=2)
    factor = pd.DataFrame([[1, 2, 3, 4, 5], [5, 4, 3, 2, 1]], index=idx)
    returns = pd.DataFrame([[10, 20, 30, 40, 50], [50, 40, 30, 20, 10]], index=idx)
    result = rank_ic_series(factor, returns, min_assets=5)
    assert result.tolist() == pytest.approx([1.0, 1.0])


def test_rank_ic_drops_missing_pairs() -> None:
    idx = pd.date_range("2023-01-02", periods=1)
    factor = pd.DataFrame([[1, 2, None, 4, 5, 6]], index=idx)
    returns = pd.DataFrame([[1, 2, 3, 4, 5, 6]], index=idx)
    result = rank_ic_series(factor, returns, min_assets=5)
    assert result.iloc[0] == pytest.approx(1.0)


def test_ic_summary_uses_mean_over_sample_std() -> None:
    series = pd.Series([0.1, 0.2, 0.3], name="rank_ic")
    summary = ic_summary(series)
    assert summary["rank_ic_mean"] == pytest.approx(0.2)
    assert summary["rank_icir"] == pytest.approx(series.mean() / series.std(ddof=1))

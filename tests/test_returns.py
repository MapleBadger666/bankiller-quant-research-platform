from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from bankiller_research.returns import (
    forward_returns,
    generate_synthetic_panel,
    panel_to_wide,
    validate_ohlcv_panel,
)


def test_synthetic_generation_is_deterministic() -> None:
    left = generate_synthetic_panel(n_assets=4, n_days=8, seed=7)
    right = generate_synthetic_panel(n_assets=4, n_days=8, seed=7)
    assert left.equals(right)


def test_synthetic_schema_validates() -> None:
    panel = generate_synthetic_panel(n_assets=5, n_days=12, seed=11)
    result = validate_ohlcv_panel(panel)
    assert result["passed"] is True
    assert result["n_assets"] == 5
    assert result["n_dates"] == 12


def test_panel_to_wide_shape() -> None:
    panel = generate_synthetic_panel(n_assets=3, n_days=6, seed=5)
    close = panel_to_wide(panel, "close")
    assert close.shape == (6, 3)


def test_forward_return_alignment() -> None:
    close = pd.DataFrame({"A": [100.0, 110.0, 121.0, 133.1]})
    fwd = forward_returns(close, horizon=2)
    assert fwd["A"].iloc[0] == pytest.approx(0.21)
    assert np.isnan(fwd["A"].iloc[-1])

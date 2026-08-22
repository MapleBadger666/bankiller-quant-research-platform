"""Return construction and synthetic data helpers."""

from __future__ import annotations

import numpy as np
import pandas as pd


REQUIRED_OHLCV_COLUMNS = {
    "date",
    "asset",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "vwap",
    "available_at",
}


def generate_synthetic_panel(
    *,
    n_assets: int = 40,
    n_days: int = 260,
    seed: int = 2026,
    start: str = "2021-01-04",
) -> pd.DataFrame:
    """Return a deterministic synthetic OHLCV panel in long format.

    The panel is synthetic demonstration data only. ``available_at`` is the next
    business day, representing that close-derived observations become usable
    after the session has completed.
    """

    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(start=start, periods=n_days)
    assets = [f"BK{idx:03d}" for idx in range(n_assets)]
    sectors = np.array(["growth", "quality", "cyclical", "defensive", "liquidity"])
    market = rng.normal(0.00025, 0.0075, size=n_days)
    latent_style = rng.normal(0.0, 1.0, size=n_assets)
    rows: list[dict[str, object]] = []

    for asset_idx, asset in enumerate(assets):
        beta = rng.normal(0.9, 0.18)
        idiosyncratic = rng.normal(0.0, 0.012, size=n_days)
        mild_style_component = 0.00025 * latent_style[asset_idx]
        log_returns = mild_style_component + beta * market + idiosyncratic
        close = 50.0 * np.exp(np.cumsum(log_returns))
        open_ = close * np.exp(rng.normal(0.0, 0.003, size=n_days))
        spread = np.abs(rng.normal(0.008, 0.003, size=n_days))
        high = np.maximum(open_, close) * (1.0 + spread)
        low = np.minimum(open_, close) * (1.0 - spread)
        volume_base = np.exp(rng.normal(12.0, 0.45))
        volume = volume_base * (1.0 + rng.lognormal(0.0, 0.35, size=n_days))
        vwap = (open_ + high + low + close) / 4.0

        for row_idx, date in enumerate(dates):
            rows.append(
                {
                    "date": date,
                    "asset": asset,
                    "open": float(open_[row_idx]),
                    "high": float(high[row_idx]),
                    "low": float(low[row_idx]),
                    "close": float(close[row_idx]),
                    "volume": float(volume[row_idx]),
                    "vwap": float(vwap[row_idx]),
                    "sector": str(sectors[asset_idx % len(sectors)]),
                    "available_at": date + pd.offsets.BDay(1),
                    "data_label": "SYNTHETIC / DEMONSTRATION DATA",
                }
            )

    return pd.DataFrame(rows)


def validate_ohlcv_panel(df: pd.DataFrame) -> dict[str, object]:
    """Validate schema, numeric sanity, key uniqueness, and availability order."""

    missing = sorted(REQUIRED_OHLCV_COLUMNS.difference(df.columns))
    if missing:
        raise ValueError(f"missing required columns: {missing}")

    work = df.copy()
    work["date"] = pd.to_datetime(work["date"])
    work["available_at"] = pd.to_datetime(work["available_at"])
    numeric_cols = ["open", "high", "low", "close", "volume", "vwap"]
    for column in numeric_cols:
        work[column] = pd.to_numeric(work[column], errors="coerce")

    errors = {
        "invalid_numeric": int(work[numeric_cols].isna().sum().sum()),
        "duplicate_keys": int(work.duplicated(["date", "asset"]).sum()),
        "non_positive_price": int((work[["open", "high", "low", "close", "vwap"]] <= 0).sum().sum()),
        "non_positive_volume": int((work["volume"] <= 0).sum()),
        "high_low_violations": int(
            (
                (work["high"] < work[["open", "close"]].max(axis=1))
                | (work["low"] > work[["open", "close"]].min(axis=1))
            ).sum()
        ),
        "availability_violations": int((work["available_at"] < work["date"]).sum()),
    }
    return {
        "passed": all(value == 0 for value in errors.values()),
        "n_rows": int(len(work)),
        "n_assets": int(work["asset"].nunique()),
        "n_dates": int(work["date"].nunique()),
        **errors,
    }


def panel_to_wide(df: pd.DataFrame, field: str) -> pd.DataFrame:
    """Pivot a long panel field to date-by-asset form."""

    return (
        df.pivot(index="date", columns="asset", values=field)
        .sort_index()
        .sort_index(axis=1)
    )


def forward_returns(close: pd.DataFrame, horizon: int = 5) -> pd.DataFrame:
    """Compute ``close[t + horizon] / close[t] - 1`` at each date ``t``."""

    if horizon <= 0:
        raise ValueError("horizon must be positive")
    return close.pct_change(horizon).shift(-horizon)

"""Synthetic demonstration of the public Bankiller research workflow."""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "bankiller_research_mpl"))

import matplotlib.pyplot as plt
import pandas as pd

from bankiller_research.evaluation import evaluate_factor
from bankiller_research.factors import representative_factors
from bankiller_research.returns import (
    generate_synthetic_panel,
    panel_to_wide,
    validate_ohlcv_panel,
)

FIGURE_CAPTION = "Illustrative output using synthetic data; not an investment-performance result."


def _save_figure(fig: plt.Figure, path: Path) -> Path:
    fig.text(0.5, 0.01, FIGURE_CAPTION, ha="center", fontsize=8)
    fig.tight_layout(rect=[0.0, 0.04, 1.0, 1.0])
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def write_figures(result, factor: pd.DataFrame, output_dir: Path) -> list[Path]:
    """Write the synthetic demonstration figures."""

    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    fig, ax = plt.subplots(figsize=(9, 4))
    result.rank_ic.plot(ax=ax, color="#1f77b4", linewidth=1.6)
    ax.axhline(0.0, color="black", linewidth=0.8)
    ax.set_title("Spearman Rank IC Time Series")
    ax.set_ylabel("Rank IC")
    ax.set_xlabel("")
    written.append(_save_figure(fig, output_dir / "rank_ic_timeseries.png"))

    fig, ax = plt.subplots(figsize=(9, 4))
    q_cols = [column for column in result.quantile_cumulative_returns.columns if column.startswith("Q")]
    result.quantile_cumulative_returns[q_cols].plot(ax=ax, linewidth=1.4)
    ax.set_title("Cumulative Returns by Factor Quantile")
    ax.set_ylabel("Cumulative return")
    ax.set_xlabel("")
    written.append(_save_figure(fig, output_dir / "quantile_cumulative_returns.png"))

    fig, ax = plt.subplots(figsize=(9, 4))
    (result.long_short.nav - 1.0).plot(ax=ax, color="#2ca02c", linewidth=1.8)
    ax.axhline(0.0, color="black", linewidth=0.8)
    ax.set_title("Q1 Minus Bottom-Quantile Long-Short Cumulative Return")
    ax.set_ylabel("Cumulative return")
    ax.set_xlabel("")
    written.append(_save_figure(fig, output_dir / "long_short_cumulative_return.png"))

    fig, ax = plt.subplots(figsize=(9, 4))
    nav = result.long_short.nav
    drawdown = nav / nav.cummax() - 1.0
    drawdown.plot(ax=ax, color="#d62728", linewidth=1.6)
    ax.set_title("Long-Short Drawdown")
    ax.set_ylabel("Drawdown")
    ax.set_xlabel("")
    written.append(_save_figure(fig, output_dir / "drawdown.png"))

    fig, ax = plt.subplots(figsize=(9, 4))
    factor.notna().mean(axis=1).plot(ax=ax, color="#9467bd", linewidth=1.6)
    ax.set_ylim(0.0, 1.05)
    ax.set_title("Factor Coverage by Date")
    ax.set_ylabel("Valid asset fraction")
    ax.set_xlabel("")
    written.append(_save_figure(fig, output_dir / "factor_coverage.png"))

    return written


def run_demo(output_dir: Path, *, seed: int = 2026) -> dict[str, Path]:
    """Run the full synthetic public demonstration and return key paths."""

    data_dir = output_dir / "data" / "synthetic"
    results_dir = output_dir / "results" / "synthetic"
    figure_dir = output_dir / "figures"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)
    figure_dir.mkdir(parents=True, exist_ok=True)

    panel = generate_synthetic_panel(n_assets=30, n_days=180, seed=seed)
    validation = validate_ohlcv_panel(panel)
    if not validation["passed"]:
        raise RuntimeError(f"synthetic panel failed validation: {validation}")

    close = panel_to_wide(panel, "close")
    volume = panel_to_wide(panel, "volume")
    factors = representative_factors(close, volume)
    factor_name = "momentum_20d"
    result = evaluate_factor(factor_name, factors[factor_name], close, horizon=5, n_quantiles=5)

    synthetic_path = data_dir / "synthetic_ohlcv.csv"
    panel.to_csv(synthetic_path, index=False)
    rank_ic_path = results_dir / "rank_ic_series.csv"
    quantile_path = results_dir / "quantile_returns.csv"
    long_short_path = results_dir / "long_short_returns.csv"
    result.rank_ic.to_frame().to_csv(rank_ic_path)
    result.quantile_returns.to_csv(quantile_path)
    result.long_short.returns.to_frame().to_csv(long_short_path)
    summary = pd.DataFrame(
        [
            {
                "data": "SYNTHETIC / DEMONSTRATION DATA",
                "factor": result.factor_name,
                "horizon": result.horizon,
                "coverage": result.coverage,
                **result.ic_summary,
                **result.long_short.metrics,
            }
        ]
    )
    summary_path = results_dir / "summary_metrics.csv"
    summary.to_csv(summary_path, index=False)
    figures = write_figures(result, factors[factor_name], figure_dir)

    return {
        "synthetic_data": synthetic_path,
        "rank_ic_series": rank_ic_path,
        "quantile_returns": quantile_path,
        "long_short_returns": long_short_path,
        "summary_metrics": summary_path,
        "figures_dir": figure_dir,
        "first_figure": figures[0],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the synthetic factor-research demonstration.")
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    parser.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args()
    paths = run_demo(args.output_dir, seed=args.seed)
    for label, path in paths.items():
        print(f"{label}: {path}")


if __name__ == "__main__":
    main()

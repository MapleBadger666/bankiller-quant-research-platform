from __future__ import annotations

from examples.synthetic_factor_research import run_demo


def test_synthetic_demo_runs_end_to_end(tmp_path) -> None:
    paths = run_demo(tmp_path, seed=13)
    assert paths["synthetic_data"].exists()
    assert paths["summary_metrics"].exists()
    assert paths["first_figure"].exists()

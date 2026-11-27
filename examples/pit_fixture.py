"""Synthetic example for delayed observations, revisions and forward labels."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from bankiller_research.pit import Observation, as_of, forward_label


def at(day: int, hour: int) -> datetime:
    return datetime(2026, 1, day, hour, tzinfo=timezone.utc)


def fixture() -> list[Observation]:
    return [
        Observation("ALPHA", at(5, 16), at(5, 17), 1, 100.0),
        Observation("ALPHA", at(5, 16), at(7, 12), 2, 105.0),
        Observation("BETA", at(5, 16), at(6, 13), 1, 200.0),
        Observation("ALPHA", at(8, 16), at(9, 9), 1, 110.0),
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = fixture()
    decision = at(6, 12)
    selected = as_of(rows, decision)
    start = selected[("ALPHA", at(5, 16))]
    label = forward_label(rows, start, decision, at(8, 16), at(9, 12))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({
        "dataset": "synthetic",
        "decision_at": decision.isoformat(),
        "feature": {"asset": start.asset, "observed_at": start.observed_at.isoformat(),
                    "available_at": start.available_at.isoformat(), "vintage": start.vintage,
                    "close": start.close},
        "label": {"end_observed_at": label.end_observed_at.isoformat(),
                  "available_at": label.available_at.isoformat(), "forward_return": label.value},
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()

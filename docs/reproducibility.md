# Reproducibility

The public example is deterministic by default.

```bash
python examples/pit_fixture.py --output /tmp/pit-fixture.json
python examples/synthetic_factor_research.py --output-dir /tmp/bankiller-demo
pytest
```

The synthetic panel is generated with a deterministic random seed. Re-running
the demo with the same seed should reproduce `data/synthetic/synthetic_ohlcv.csv`
and the diagnostic tables under `results/synthetic/`. Figure rendering may vary
slightly across Matplotlib versions, but the underlying data and metrics are
deterministic.

The repository is designed to run without private datasets, private services, or
network access once dependencies are installed.

The PIT JSON records the original visible vintage and the forward label availability. Tests exercise the UTC event keys, the Vancouver repeated and skipped hours, and the separate training and evaluation cutoffs. The daily-panel output retains its legacy diagnostic schema. Interpret overlapping returns as described in [Methodology](methodology.md).

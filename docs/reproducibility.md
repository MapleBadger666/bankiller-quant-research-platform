# Reproducibility

The public example is deterministic by default.

```bash
python examples/synthetic_factor_research.py --output-dir .
pytest
```

The synthetic panel is generated with a deterministic random seed. Re-running
the demo with the same seed should reproduce `data/synthetic/synthetic_ohlcv.csv`
and the diagnostic tables under `results/synthetic/`. Figure rendering may vary
slightly across Matplotlib versions, but the underlying data and metrics are
deterministic.

The repository is designed to run without private datasets, private services, or
network access once dependencies are installed.

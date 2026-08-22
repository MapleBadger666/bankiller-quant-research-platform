# Data Policy

This public repository contains only deterministic synthetic demonstration data.

Private Bankiller research uses market-data panels with explicit date, instrument,
price, volume, and availability fields. Raw private or licensed market datasets
are intentionally excluded from this repository.

The public synthetic schema is:

- `date`
- `asset`
- `open`, `high`, `low`, `close`
- `volume`
- `vwap`
- `sector`
- `available_at`
- `data_label`

`available_at` is included because point-in-time availability matters for valid
statistical inference. Factor values must be computed only from observations
available at evaluation time, and forward returns must be aligned after the
factor exposure date.

The generated CSV in `data/synthetic/` and diagnostic tables in
`results/synthetic/` are labeled or derived from:

`SYNTHETIC / DEMONSTRATION DATA`

It is not market history and is not evidence of investment performance.

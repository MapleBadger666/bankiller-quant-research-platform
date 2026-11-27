# Architecture

The synthetic factor example creates a deterministic OHLCV panel, builds representative scores, aligns their subsequent return labels, and computes cross-sectional Rank IC and quantiles. `returns.py`, `factors.py`, and `evaluation.py` expose those stages. The CLI writes diagnostics into the requested output directory.

The separate PIT example passes event records through `pit.as_of` before emitting a decision snapshot. Event keys use the asset and UTC observation instant. Observation records retain the supplied timezone and fold for inspection. `pit.training_label` and `pit.forward_label` use the same UTC event key with their own training and evaluation cutoffs. The date-aligned daily demo illustrates the statistical pipeline separately.

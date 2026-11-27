# Methodology

This document defines the public research workflow used in the synthetic
Bankiller demonstration. It explains the statistical diagnostics in this public synthetic example.

## Notation

Let $P_{t,i}$ be the close price for asset $i$ on date $t$, and let
$f_{t,i}$ be a factor exposure computed from the panel through date $t$. The daily example has no as-of cutoff.

## Forward Returns

For horizon $h$, the subsequent simple return is

$$
r_{t,i}^{(h)} = \frac{P_{t+h,i}}{P_{t,i}} - 1.
$$

The final $h$ rows are missing because their future prices are not available.
This convention mirrors the verified implementation: compute an $h$-period
percentage change and shift it backward by $h$ rows.

## Factor Exposure

The public demo includes representative demonstration factors:

- momentum: $P_{t,i}/P_{t-w,i} - 1$
- reversal: negative trailing return
- realized volatility: rolling standard deviation of one-period returns
- volume-price interaction: rolling mean of absolute return scaled by
  cross-sectional volume rank

These formulas are intentionally interpretable. They are not a publication of
the full private factor library.

## Spearman Rank IC

For each date $t$, the Rank Information Coefficient is the Spearman
correlation across the valid cross-section:

$$
\rho_t =
\operatorname{Corr}\left(
    \operatorname{rank}(f_{t,i}),
    \operatorname{rank}(r_{t,i}^{(h)})
\right).
$$

Rows with missing values, non-finite values, too few assets, constant factor
exposures, or constant subsequent returns are omitted.

## IC Aggregation and ICIR

The public summary reports:

$$
\bar{\rho} = \frac{1}{T}\sum_t \rho_t,
\quad
s_\rho = \operatorname{sd}(\rho_t),
\quad
\operatorname{RankICIR} = \frac{\bar{\rho}}{s_\rho}.
$$

The denominator is the sample standard deviation. If the standard deviation is
zero or unavailable, RankICIR is reported as missing.

## Quantile Assignment

On each date, assets are sorted by factor exposure into $K$ cross-sectional
quantiles. This repository uses the verified convention:

- Q1 is the highest factor-exposure bucket.
- QK is the lowest factor-exposure bucket.
- Dates with fewer than $2K$ valid paired observations are skipped.

The return for quantile $q$ is the mean subsequent return of assets assigned
to that bucket.

## Long-Short Diagnostic

The long-short return is

$$
r_t^{LS} = r_t^{Q1} - r_t^{QK}.
$$

This is a diagnostic spread used to study factor ordering. It is not a complete
tradable portfolio model and does not include transaction costs, borrow costs,
slippage, or position constraints.

## Cumulative NAV

The diagnostic NAV is compounded as

$$
\operatorname{NAV}_t = \prod_{\tau \le t} (1 + r_\tau^{LS}).
$$

For horizons greater than one, adjacent forward returns overlap. The NAV curve
is therefore a screening diagnostic, not a precise executable backtest.

## Sharpe Ratio

The legacy diagnostics apply a square-root-of-252 scaling to the sample mean-to-standard-deviation ratio:

$$
\operatorname{Sharpe} =
\frac{\operatorname{mean}(r^{LS})}{\operatorname{sd}(r^{LS})}\sqrt{252}.
$$

With overlapping five-observation outcomes, shared prices induce serial dependence and prohibit a naive annualized Sharpe interpretation. The legacy field is a mechanical diagnostic. For inference, pre-specify non-overlapping evaluation windows or a dependence-aware estimator for overlapping outcomes, such as a suitable HAC covariance or block bootstrap. For tradable performance, define a capital allocation and observable execution prices, then evaluate realized portfolio P&L and costs.

## Maximum Drawdown

Maximum drawdown is the minimum percentage drop from the running NAV maximum:

$$
\min_t \left(\frac{\operatorname{NAV}_t}{\max_{\tau \le t}\operatorname{NAV}_\tau} - 1\right).
$$

## Missing and Non-Finite Data

- **Synthetic daily price panel.** The synthetic daily example uses a complete
  price panel.
- **Forward-return construction.** The inherited daily calculation calls pandas
  `pct_change` without specifying `fill_method`. Some supported pandas 2.x
  versions can forward-fill missing prices before calculating returns. Missing
  prices can therefore produce different results across pandas versions.
- **Rank IC and quantile pairing.** These calculations exclude factor–return
  pairs with missing or non-finite values at the pairing stage. A finite return
  calculated from a forward-filled price can still enter these calculations.

The separate synthetic point-in-time example uses the timestamp and availability
contract below.

## Point-in-Time Constraints

The separate synthetic PIT fixture accepts timezone-aware datetimes and compares,
sorts, and joins on UTC instants. A repeated local hour uses the supplied
`fold` value (default `0` for the earlier instant and `1` for the later instant).
Nonexistent local times, invalid fold values, and naive datetimes raise an
error. The observation and availability datetimes retain their original
timezone and fold for inspection.

An event is keyed by asset and UTC observation instant. A vintage is a positive
integer identifying a version of that event. Its availability timestamp records
when that version was published, including when a revision becomes available.
At the inclusive decision cutoff, the fixture selects the highest visible
vintage per event. A duplicate visible asset/event/vintage is an error, including
when the same instant is written with different offsets. Later publications do
not change the snapshot at an earlier cutoff.

For a forward outcome, the denominator is the vintage selected at decision
time. The requested endpoint must be strictly later than the decision. Use
`training_label(..., training_cutoff)` for training and
`forward_label(..., evaluate_at)` for evaluation. Each call selects the endpoint
vintage visible at its own inclusive cutoff and records that vintage's UTC
publication time as the label maturity. A future endpoint without a visible
publication returns `None`; omit that example from the corresponding labeled
sample. Fix the decision and label cutoffs to reproduce an earlier analysis.

The daily panel example aligns by date and treats the following as research design requirements:

- factor exposures must use only observations available at the factor date
- close-derived observations are not available before the close
- forward returns are outcomes, not inputs to factor construction
- date and asset alignment must be explicit before inference

## Limitations

The public repository uses synthetic demonstration data. The generated figures
show that the pipeline runs; they do not show investment performance. Raw
private market datasets and private empirical results are intentionally omitted.

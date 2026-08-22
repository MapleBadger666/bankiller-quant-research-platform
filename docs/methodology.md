# Methodology

This document defines the public research workflow used in the synthetic
Bankiller demonstration. It is a compact, public-safe presentation of verified
statistical diagnostics from the private research system.

## Notation

Let \(P_{t,i}\) be the close price for asset \(i\) on date \(t\), and let
\(f_{t,i}\) be a factor exposure computed from information available no later
than date \(t\).

## Forward Returns

For horizon \(h\), the subsequent simple return is

\[
r_{t,i}^{(h)} = \frac{P_{t+h,i}}{P_{t,i}} - 1.
\]

The final \(h\) rows are missing because their future prices are not available.
This convention mirrors the verified implementation: compute an \(h\)-period
percentage change and shift it backward by \(h\) rows.

## Factor Exposure

The public demo includes representative demonstration factors:

- momentum: \(P_{t,i}/P_{t-w,i} - 1\)
- reversal: negative trailing return
- realized volatility: rolling standard deviation of one-period returns
- volume-price interaction: rolling mean of absolute return scaled by
  cross-sectional volume rank

These formulas are intentionally interpretable. They are not a publication of
the full private factor library.

## Spearman Rank IC

For each date \(t\), the Rank Information Coefficient is the Spearman
correlation across the valid cross-section:

\[
\rho_t =
\operatorname{Corr}\left(
    \operatorname{rank}(f_{t,i}),
    \operatorname{rank}(r_{t,i}^{(h)})
\right).
\]

Rows with missing values, non-finite values, too few assets, constant factor
exposures, or constant subsequent returns are omitted.

## IC Aggregation and ICIR

The public summary reports:

\[
\bar{\rho} = \frac{1}{T}\sum_t \rho_t,
\quad
s_\rho = \operatorname{sd}(\rho_t),
\quad
\operatorname{RankICIR} = \frac{\bar{\rho}}{s_\rho}.
\]

The denominator is the sample standard deviation. If the standard deviation is
zero or unavailable, RankICIR is reported as missing.

## Quantile Assignment

On each date, assets are sorted by factor exposure into \(K\) cross-sectional
quantiles. This repository uses the verified convention:

- Q1 is the highest factor-exposure bucket.
- QK is the lowest factor-exposure bucket.
- Dates with fewer than \(2K\) valid paired observations are skipped.

The return for quantile \(q\) is the mean subsequent return of assets assigned
to that bucket.

## Long-Short Diagnostic

The long-short return is

\[
r_t^{LS} = r_t^{Q1} - r_t^{QK}.
\]

This is a diagnostic spread used to study factor ordering. It is not a complete
tradable portfolio model and does not include transaction costs, borrow costs,
slippage, or position constraints.

## Cumulative NAV

The diagnostic NAV is compounded as

\[
\operatorname{NAV}_t = \prod_{\tau \le t} (1 + r_\tau^{LS}).
\]

For horizons greater than one, adjacent forward returns overlap. The NAV curve
is therefore a screening diagnostic, not a precise executable backtest.

## Sharpe Ratio

The public demo uses a zero risk-free rate and annualizes by 252 trading days:

\[
\operatorname{Sharpe} =
\frac{\operatorname{mean}(r^{LS})}{\operatorname{sd}(r^{LS})}\sqrt{252}.
\]

## Maximum Drawdown

Maximum drawdown is the minimum percentage drop from the running NAV maximum:

\[
\min_t \left(\frac{\operatorname{NAV}_t}{\max_{\tau \le t}\operatorname{NAV}_\tau} - 1\right).
\]

## Missing and Non-Finite Data

All cross-sectional diagnostics use valid paired factor and subsequent-return
observations. Missing data reduces coverage and is not filled. Non-finite values
are treated as missing.

## Point-in-Time Constraints

Temporal alignment is central to the methodology:

- factor exposures must use only observations available at the factor date
- close-derived observations are not available before the close
- forward returns are outcomes, not inputs to factor construction
- date and asset alignment must be explicit before inference

## Limitations

The public repository uses synthetic demonstration data. The generated figures
show that the pipeline runs; they do not show investment performance. Raw
private market datasets and private empirical results are intentionally omitted.

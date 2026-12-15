# Adani Power research audit · 11 December 2026

Yahoo Finance via yfinance provided 1,235 completed Adani Power sessions from 13 December 2021 through 10 December 2026. Retrieval was on 11 December at 14:55 IST. The still-forming December 11 row was excluded from fitting, scoring, and the starting price. The completed close of ₹189.50 sets the projection anchor and values two shares at ₹379 before charges. An independent December 10 quote from [NDTV Profit](https://www.ndtvprofit.com/stocks/adani-power-share-price-ADANIPOWER) also reported ₹189.50. The Yahoo snapshot remains the source for the calculations.

## What has been done

| Area | Delivered |
|---|---|
| Acquisition | Daily OHLCV, adjusted close, dividends and splits, with raw and processed Parquet, cache and retrieval manifests. Comparisons cover Nifty 50, Nifty Energy, NTPC, Tata Power and JSW Energy. |
| Validation | Missing values, duplicate dates, OHLC consistency, corporate action and volume flags. One partial session per refreshed symbol was excluded from the dashboard history. |
| Historical analysis | Simple and log returns, weekly and monthly returns in the original report outputs, annualized return and volatility, rolling volatility, moving averages, drawdown, normality, skewness, kurtosis, autocorrelation, peer and benchmark comparisons. |
| Forecasts | Historical bootstrap, 5/10/20-session block bootstrap and GBM with historical, zero and Nifty-informed drift. The original report also includes a simulation-count sensitivity experiment. The dashboard refresh uses 10,000 paths per scenario. |
| Risk | Terminal percentiles, gain and loss threshold frequencies, VaR, Expected Shortfall, maximum path drawdown and position P&L under a configurable fixed charge. |
| Walk-forward | 30/60/90-session horizons and 126/252/504-session fit windows. Scores include MAE, RMSE, direction, coverage, width, Brier score and CRPS. Historical filings are absent from model inputs. |
| Company research | Selected October 2026 NSE filing figures, trailing EPS estimate and a P/E sensitivity input. Full point-in-time fundamentals, normalized earnings and peer valuation remain open. |
| Frontend | Offline dashboard of refreshed results with selectors, forecast fan, past forecast intervals, realized outcomes, metrics and data audit. The earlier Markdown report remains an archival run. |

## Corrections applied

- **Session provenance.** A cached candle's completeness follows its original retrieval time. The dashboard also checks that timestamp when loading existing snapshots.
- **Benchmark matching.** Daily correlation and beta use pairwise price alignment and drop any return missing either endpoint. This avoids comparing moves measured over different periods and avoids dropping dates because an unrelated peer is absent.
- **Comparable forecast dates.** Each lookback window now uses the same dates within a dashboard horizon. These forecast windows do not overlap within a horizon. Different horizons still reuse some evidence.
- **Direction.** A flat prediction counts as correct only when the outcome is flat. Brier score continues to evaluate the binary event of a positive return.
- **Expected Shortfall.** Average the worst 5% of losses by empirical probability mass, including fractional boundary weight when needed. Ties no longer expand the tail beyond the selected probability.
- **Baseline coverage.** Added a point forecast from compounded historical mean daily returns and a distribution from historical returns of the target horizon. The latter uses only returns available at the origin.

## Recalculated results

Annualized adjusted-price return was **57.1%**, annualized volatility **48.8%**, and maximum drawdown **67.8%** from 22 August 2022 to 27 February 2023. Daily Nifty 50 correlation was **0.365**, and beta was **1.286** across **1,232** paired returns. On dates common to those two instruments, Adani Power adjusted prices rose **813.3%** and the Nifty 50 price index rose **48.1%**. The index series excludes dividends.

| 90-session model | Median | 5th–95th percentile | Paths ending above ₹189.50 |
|---|---:|---:|---:|
| GBM with zero drift | ₹181.31 | ₹113.86–₹290.54 | 43.9% |
| GBM with Nifty-informed drift | ₹189.01 | ₹118.65–₹302.98 | 49.6% |
| Historical bootstrap | ₹220.55 | ₹138.29–₹357.29 | 70.6% |

The zero-drift 5th-percentile endpoint implies about **₹151.28 of loss on two shares** before fees. The models produce a wide range because assumptions about growth differ.

For the 252-session fit and 90-session horizon, Nifty-informed GBM had CRPS **₹22.18**, versus **₹29.86** for no change, but RMSE was **₹39.32** versus **₹38.33** for no change. Each result used eight origins. This evidence is exploratory and does not establish model superiority or a positive after-cost trading return. At ₹189.50, reported trailing EPS of approximately ₹9.44 gives a simple P/E of **20.07×**, before adjusting earnings for prior-period items.

## Open work

Verify complete session coverage against the exchange calendar and cross-check corporate actions. Establish a separate chronological test period and enough forecast dates to compare calibration. Price actual broker charges for two shares, and normalize recurring earnings and cash flow before drawing a valuation conclusion. A forecast backtest evaluates distributions and therefore does not measure the profit of a trading strategy.

## Calibration and stress follow-up

The dashboard build now exports [probability calibration](../reports/ADANIPOWER.NS/probability_calibration.csv) and [forecast regime scores](../reports/ADANIPOWER.NS/forecast_regimes.csv). Calibration uses fixed 20-point probability bins and shows the observation count, average forecast probability, and observed fraction of gains in each bin. Balanced accuracy averages recall for gains and for flat or falling outcomes. The predicted outcome is a gain when its estimated probability exceeds 50%.

For the 90-session horizon with a 252-session fit, five historical bootstrap forecasts fell in the >60–80% gain bin. The mean predicted probability was 72.8% and two of the five outcomes rose. Balanced accuracy was 30% for the bootstrap and 66.7% for Nifty-informed GBM across eight origins. Three origins followed a negative 60-session Adani Power return and two followed high volatility. High volatility means the trailing 60-session standard deviation exceeded the 75th percentile of its values observed before that origin. Those counts are too small for stable regime comparisons. Both groups describe Adani Power conditions.

The next fundamentals experiment needs dated historical filings and peer observations. Store the period end, public release timestamp, units, and source for each observation. Join each forecast origin to the latest figures published by that time. Predefine how to normalize EBITDA, calculate free cash flow and net debt, measure earnings growth, and compare peer valuation. Then compare a fundamentals model with the price-only forecasts on a separate chronological test set. The October 2026 filing used for the valuation discussion supplies a single snapshot. Actual transaction costs remain an input to a separate net-return analysis.

# Research Results and Execution Log

The [11 December data and metric audit](docs/adani-audit-2026-12-11.md)
covers the refreshed completed-session snapshot and interactive dashboard.
The earlier intraday experiment is recorded below.

## Phase 1 — data acquisition and initial quantitative research (2026-12-10)

- Environment: macOS, Python 3.13.5; NumPy, pandas, yfinance, PyArrow, and PyYAML import successfully.
- Synthetic unit tests: initial run found that a volume spike was included in its own rolling baseline. The detector now compares each observation with the preceding 60 sessions.
- Real retrieval: succeeded after retrying with network access. Yahoo Finance via yfinance returned five years for ADANIPOWER.NS (1,236 rows), ^NSEI (1,235), NTPC.NS (1,235), TATAPOWER.NS (1,236), JSWENERGY.NS (1,235), and ^CNXENERGY (1,229). The first sector symbol `NIFTYENERGY.NS` was invalid; it was replaced with `^CNXENERGY`, confirmed in Yahoo symbol lookup. Raw and validated Parquet files and manifests are local under ignored `data/` paths.
- OpenBB investigation: V4 equity history is a provider router and supports yfinance; V5 docs state the shared equity router and `openbb-yfinance` were removed. OpenBB V4 therefore does not provide an independent route around Yahoo DNS. The V4 provider FAQ documents `.NS` use with other vendors such as FMP, which require their own data-source access/credentials. No second source has been silently substituted.
- Dependency management: `uv lock` completed and resolved 50 packages. The sandbox run first hit a macOS system-configuration panic; the approved escalated `uv lock` succeeded. OpenBB was not added because current V5 lacks the yfinance extension and V4 would wrap the same Yahoo source while adding a large legacy dependency tree.
- EDA, Monte Carlo, and walk-forward run: generated under `reports/ADANIPOWER.NS/`. The 2026-12-10 bar was still forming at retrieval (11:42 IST), so it is flagged and excluded from return estimation and forecast scoring; its ₹191.29 close is retained only as the last observed simulation spot.
- Five-year completed-session results: annualized adjusted-price return 56.4%, annualized volatility 48.8%, maximum drawdown -67.8%; Nifty 50 return +48.1%, target/index correlation 0.368 and beta 1.295. Daily log returns have skew 0.721, excess kurtosis 5.710, and a normality-test p-value 4.75e-54.
- Drift sensitivity is material. At 90 sessions, the historical-bootstrap median is about ₹223, zero-drift GBM median about ₹183, and benchmark-drift GBM median about ₹191. The zero-drift model's 5th percentile is about ₹115. For two shares from ₹191.29, that 5th-percentile endpoint is about ₹230 total versus ₹382.58 invested, before charges.
- Walk-forward contains 8–36 origins per model/window/horizon group. The 90-session groups have only 8–12 forecasts; observed 90% interval coverage varies and is not enough to establish dependable calibration or model superiority.
- Latest filing (NSE result approved 2026-10-23): H1 FY27 operating capacity 18,150 MW, PLF 74.1%; total debt ₹61,860 crore and net debt ₹45,846 crore at Sep 30, 2026. H1 continuing EBITDA increased 20.1%, fuel costs 36%, and prior-period revenue recognition was ₹3,809 crore. A rough trailing EPS of ₹9.44 implies about 20.3x earnings at the observed intraday quote; peer valuation and normalized earnings remain unresolved.
- Test/quality checks: 9 synthetic-only tests pass; Ruff passes; `git diff --check` passes. The real-data run does not use synthetic test inputs.
- Decision view: **wait / inconclusive**, not a data-supported buy. Two shares cost about ₹383 before charges, but this low notional does not make the forecast reliable. Monte Carlo probabilities are model-conditional; no transaction-cost strategy backtest, full point-in-time fundamental module, governance assessment, or composite score is complete.

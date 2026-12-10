# Implementation Plan

## Scope and architecture

Build a reusable, CPU-friendly research engine. Keep acquisition, validation, analytics, simulation, evaluation, and decision support separate. Historical data and experiment outputs must retain provenance and must never mix synthetic test inputs with market research.

## Milestones and acceptance criteria

### 1. Market data foundation (current)
- [x] Add configurable instruments, date range, cache, retry, and output paths.
- [x] Download OHLCV, adjusted close, dividends, and splits from yfinance.
- [x] Validate dates, duplicates, required columns, OHLC relationships, missing values, and flag unusual returns/volume for review.
- [x] Persist raw provider data and validated processed data separately in Parquet, with a retrieval manifest.
- [x] Test validation with explicitly synthetic fixtures; do not label them as market data.
- [x] Complete a real provider retrieval for target, Nifty 50, Nifty Energy, and three peers; flag the current partial session.

### 2. Historical features and exploratory analysis
- [x] Returns, rolling risk, drawdowns, benchmark/peer comparison, distribution diagnostics, and charts. Report data coverage.

### 3. Simulation and risk
- [x] Independent historical bootstrap, GBM drift variants, and block bootstrap models; reproducible vectorized paths and risk summaries.
- [x] Test dimensions, seed behavior, zero volatility, loss convention, path drawdown, and chronological scoring with synthetic fixtures.
- [x] Extend test coverage and report model sensitivity on real data.

### 4. Walk-forward forecast evaluation
- [x] Chronological forecast origins and 126/252/504 day window support; avoid future leakage; provide no-change baseline, calibration, and proper scoring fields.
- [x] Run out-of-sample comparisons on validated real data; evidence is too small to establish model superiority.

### 5. Strategy research
- Optional transparent signal strategy, next-session execution, costs and slippage; compare with buy-and-hold and cash.

### 6. Fundamentals, valuation, scoring, and reporting
- Add only after the price forecasting/evaluation pipeline is working. Use point-in-time data where available and mark missing coverage rather than inventing values.

## Phase 1 acceptance criteria

- A YAML config can specify ticker universe, date range, retries, cache, and storage paths.
- CLI fetches target, benchmark, sector (optional), and peers.
- Successful retrieval writes separate raw and processed Parquet plus a JSON manifest including provider, timestamps, and price adjustment notes.
- Invalid or incomplete data fails visibly; suspicious but valid observations are flagged, not silently removed.
- Unit tests use synthetic data only and cover duplicates, OHLC validation, missing data, and suspicious return/volume flags.

## Current limitations

- Yahoo Finance is the initial provider, not an exchange-authoritative source. Its availability and adjusted-price conventions can change. Acquisition must record the provider response and fail clearly when unavailable.
- A current session bar can be incomplete; the pipeline flags and excludes it from historical estimates while retaining its latest observed close as the simulation spot.
- Strategy backtesting, point-in-time fundamentals, comparable-company valuation, governance diligence, and composite scoring remain future milestones.

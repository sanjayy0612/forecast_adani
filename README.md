# Quantitative Investment Research Engine

An interpretable, reproducible research system for listed equities. It is for
investment analysis and historical evaluation, not automated trading.

## Phase 1: market data

The initial configuration is `configs/adani_power.yaml`. Install the locked
environment with `uv sync --locked --extra dev`, then run:

```sh
uv run --locked quant-engine --config configs/adani_power.yaml
```

The acquisition layer uses yfinance with `auto_adjust: false`, preserving
Yahoo's `Close` and `Adj Close` fields, volume, dividends, and stock splits.
Use `Adj Close` for historical returns and `Close` as an unadjusted spot price.
The pipeline stores the provider response under `data/raw/`, validated bars
under `data/processed/`, a JSON provenance manifest beside each processed
file, and a local Parquet cache under `data/cache/`. `--force` bypasses cache.
Suspicious returns, volume spikes, and corporate actions are flagged for
review; they are not deleted or explained without evidence.

Yahoo Finance is not an exchange-authoritative source. Do not interpret
provider availability as evidence that a security has complete or correct
market data. Phase details and acceptance criteria are in `PLAN.md`.

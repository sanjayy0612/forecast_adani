# Adani Power Investment Analysis

A reproducible Python research project to assess whether buying two shares of
Adani Power is reasonable. It combines historical price and risk metrics,
Monte Carlo scenarios, walk-forward checks, and selected company disclosures.
The code supports this investment question; it is not a finished, general-
purpose investment platform or an automated trading system.

## Run the Adani Power research

Install the locked environment once:

```sh
uv sync --locked --extra dev
```

Download and validate five years of daily prices for Adani Power, Nifty 50,
Nifty Energy, and the configured peer companies:

```sh
uv run --locked quant-engine --config configs/adani_power.yaml
```

To bypass the local cache and request fresh provider data, add `--force`:

```sh
uv run --locked quant-engine --config configs/adani_power.yaml --force
```

Run Monte Carlo forecasts and walk-forward evaluation on the validated files:

```sh
uv run --locked quant-research --config configs/adani_power.yaml
```

The report, CSV summaries, and charts are written to `reports/ADANIPOWER.NS/`.
To rerun analysis from cached/processed data, run `quant-research`; it does not
download data itself.

## Change the research parameters

Edit `configs/adani_power.yaml`, then pass that file to both commands. For
example, these settings control the number of shares, forecast horizons,
simulation count, walk-forward windows, and random seed:

```yaml
research:
  quantity: 2
  horizons: [30, 60, 90]
  simulation_count: 10000
  walk_forward_simulations: 500
  estimation_windows: [126, 252, 504]
  block_lengths: [5, 10, 20]
  random_seed: 42
```

To research another NSE-listed equity, change `instruments.target` to its
Yahoo Finance symbol (for example, `TCS.NS`). Change `benchmark`, `sector`,
and `peers` as needed. Keep the target and benchmark aligned with the research
question. Use a separate config filename when you want to preserve the Adani
Power settings, then pass it with `--config path/to/your_config.yaml`.

## Run checks

```sh
uv run --locked python -m pytest
uv run --locked ruff check .
```

The tests use synthetic fixtures for controlled checks; they do not produce
or replace market research results.

## Data handling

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
market data. An unfinished current-session candle is flagged and excluded
from historical estimation and walk-forward scoring. See `PLAN.md` for
milestones and `RESULTS.md` for the latest recorded research run and its
limitations.

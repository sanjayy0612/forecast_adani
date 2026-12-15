# Adani Power Investment Analysis

A reproducible Python research project to assess whether buying two shares of
Adani Power is reasonable. It combines historical price and risk metrics,
Monte Carlo scenarios, walk-forward checks, and selected company disclosures.

## Open the dashboard

Clone or download this repository and open
[`dashboard/index.html`](dashboard/index.html) in your browser. The bundled
snapshot works offline. Choose a model and a 30-, 60-, or 90-session horizon,
then inspect how historical forecasts compared with actual outcomes. The data
audit also includes drawdown, benchmark comparisons, and an EPS sensitivity
calculator.

The December 11 audit used **1,235 completed sessions** through December 10,
2026 and a **₹189.50** starting close. The three 90-session scenarios featured
in the audit had median prices of **₹181.31 to ₹220.55**. The small backtest
sample and sensitivity to model assumptions left the buy case inconclusive.
See the [second-pass audit](docs/adani-audit-2026-12-11.md) for the results
and calculation fixes.

## Calibration and market stress

The dashboard build exports [probability calibration](reports/ADANIPOWER.NS/probability_calibration.csv)
and [forecast regime scores](reports/ADANIPOWER.NS/forecast_regimes.csv).
Calibration compares predicted gain probabilities with observed gain rates.
Regime scores show directional accuracy, Brier score, interval coverage, and
CRPS for all forecast dates and for dates following price declines or high
volatility. Regimes use data available at each forecast date.

In the 90-session backtest with a 252-session fit window, five historical
bootstrap forecasts in the 60–80% gain-probability bin averaged **72.8%**.
Two of the five outcomes rose. The same backtest had three dates after a
decline and two after high volatility, which limits what can be inferred
about performance under stress.

## Refresh the dashboard

Install the locked Python environment once:

```sh
uv sync --locked --extra dev
```

Run these commands from the repository root to refresh the offline dashboard
after installing the locked environment:

```sh
uv run --locked quant-engine --config configs/adani_power.yaml --force
uv run --locked python dashboard/build.py
```

Open `dashboard/index.html` again after rebuilding. The frontend reads the
generated `dashboard/snapshot.js` and works locally without a server. Its
controls select precomputed results. The Markdown report under
`reports/ADANIPOWER.NS/` preserves the earlier December 10 run.

## Generate the research report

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

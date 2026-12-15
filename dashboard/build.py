"""Export an offline Adani Power dashboard from validated Parquet snapshots."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy import stats

from quant_engine.backtesting.diagnostics import forecast_diagnostics
from quant_engine.backtesting.walk_forward import summarize_walk_forward, walk_forward
from quant_engine.risk.metrics import summarize_paths
from quant_engine.simulation.models import (
    block_bootstrap,
    geometric_brownian_motion,
    historical_bootstrap,
)

ROOT = Path(__file__).resolve().parents[1]
QUANTILES = [.05, .25, .50, .75, .95]


def read_snapshot(ticker, directory):
    stem = directory / ticker.lstrip("^")
    manifest = json.loads(stem.with_suffix(stem.suffix + ".manifest.json").read_text())
    bars = pd.read_parquet(stem.with_suffix(stem.suffix + ".parquet")).sort_index()
    retrieval = pd.Timestamp(manifest["retrieved_at_utc"]).tz_convert("Asia/Kolkata")
    # Also apply the timestamp rule to snapshots produced before the ingestion fix.
    incomplete = bars["flag_incomplete_session"] | (
        (bars.index.date == retrieval.date()) & (retrieval.strftime("%H:%M") < "15:30")
    )
    return bars.loc[~incomplete], retrieval.isoformat(), int(incomplete.sum())


def records(frame):
    return json.loads(frame.to_json(orient="records", date_format="iso"))


def build():
    config = yaml.safe_load((ROOT / "configs/adani_power.yaml").read_text())
    settings = config["research"]
    instruments = config["instruments"]
    ticker = instruments["target"]
    if ticker != "ADANIPOWER.NS":
        raise ValueError("This dashboard is for ADANIPOWER.NS")
    directory = ROOT / config["data"]["processed_dir"]
    bars, timestamp, excluded = read_snapshot(ticker, directory)
    price = bars["Adj Close"]
    spot = float(bars["Close"].iloc[-1])
    returns = price.pct_change().dropna()
    log_returns = np.log1p(returns)
    peak = price.cummax()
    drawdown = price / peak - 1
    trough = drawdown.idxmin()
    references = []
    benchmark = None
    for name in [instruments["benchmark"], instruments["sector"], *instruments["peers"]]:
        reference, _, _ = read_snapshot(name, directory)
        series = reference["Adj Close"]
        aligned = pd.concat([price.rename("stock"), series.rename("reference")], axis=1)
        daily = aligned.pct_change(fill_method=None).dropna()
        common = aligned.dropna()
        references.append({
            "ticker": name, "start": common.index[0].date().isoformat(),
            "end": common.index[-1].date().isoformat(), "pairs": len(daily),
            "stock_return": common.stock.iloc[-1] / common.stock.iloc[0] - 1,
            "reference_return": common.reference.iloc[-1] / common.reference.iloc[0] - 1,
            "correlation": daily.stock.corr(daily.reference),
            "beta": daily.stock.cov(daily.reference) / daily.reference.var(),
        })
        if name == instruments["benchmark"]:
            benchmark = series.reindex(price.index)
    paired = pd.concat([returns.rename("stock"), benchmark.pct_change(fill_method=None)
                        .rename("benchmark")], axis=1, sort=False).dropna()

    forecasts = []
    n = settings["simulation_count"]
    seed = settings["random_seed"]
    for horizon in settings["horizons"]:
        args = (spot, horizon, n, seed)
        models = {
            "historical_bootstrap": historical_bootstrap(returns.to_numpy(), *args),
            "gbm_historical": geometric_brownian_motion(log_returns.to_numpy(), *args),
            "gbm_zero": geometric_brownian_motion(log_returns.to_numpy(), *args, drift="zero"),
            "gbm_benchmark_drift": geometric_brownian_motion(
                np.log1p(paired.stock.to_numpy()), *args, drift="benchmark",
                benchmark_returns=paired.benchmark.to_numpy(),
            ),
        }
        for length in settings["block_lengths"]:
            models[f"block_bootstrap_{length}d"] = block_bootstrap(
                returns.to_numpy(), spot, horizon, length, n, seed,
            )
        for model, paths in models.items():
            forecasts.append({
                "model": model, "horizon": horizon,
                "bands": np.quantile(paths, QUANTILES, axis=0).round(3).tolist(),
                **summarize_paths(paths, quantity=settings["quantity"],
                                  transaction_cost_per_share=settings["transaction_cost_per_share_per_side_inr"]),
            })

    scored = walk_forward(
        price, horizons=tuple(settings["horizons"]), windows=tuple(settings["estimation_windows"]),
        n_sims=settings["walk_forward_simulations"], seed=seed,
        block_lengths=tuple(settings["block_lengths"]), benchmark_adjusted_close=benchmark,
        common_origins=True,
    )
    calibration, regimes = forecast_diagnostics(scored, price)
    report_dir = ROOT / "reports" / "ADANIPOWER.NS"
    report_dir.mkdir(parents=True, exist_ok=True)
    calibration.to_csv(report_dir / "probability_calibration.csv", index=False)
    regimes.to_csv(report_dir / "forecast_regimes.csv", index=False)
    history = pd.DataFrame({
        "date": price.index, "price": price, "drawdown": drawdown, "daily": returns,
        "volume_z": bars.volume_zscore.replace([np.inf, -np.inf], np.nan),
        "volume": bars.Volume,
    })
    for window in (20, 50, 200):
        history[f"sma{window}"] = price.rolling(window).mean()
    for window in (20, 60, 252):
        history[f"vol{window}"] = returns.rolling(window).std() * np.sqrt(252)

    payload = {
        "start": price.index[0].date().isoformat(), "end": price.index[-1].date().isoformat(),
        "retrieved": timestamp, "spot": spot, "excluded": excluded,
        "settings": settings, "sessions": len(price),
        "annual_return": (price.iloc[-1] / price.iloc[0]) ** (252 / len(returns)) - 1,
        "volatility": returns.std() * np.sqrt(252), "drawdown": drawdown.min(),
        "peak": price.loc[:trough].idxmax().date().isoformat(),
        "trough": trough.date().isoformat(),
        "skew": stats.skew(log_returns, bias=False),
        "kurtosis": stats.kurtosis(log_returns, bias=False),
        "autocorrelation": log_returns.autocorr(),
        "normality_p": stats.normaltest(log_returns).pvalue,
        "events": records(bars.loc[bars.flag_abnormal_return | bars.flag_volume_spike
                                    | bars.flag_corporate_action].reset_index().replace(
                                        [np.inf, -np.inf], np.nan)),
        "references": references, "history": records(history),
        "forecasts": forecasts, "scores": records(summarize_walk_forward(scored)),
        "origins": records(scored[["origin", "target_date", "window", "horizon", "model",
                                   "median_forecast", "observed_price", "interval_low",
                                   "interval_high", "prob_positive_forecast"]]),
    }
    output = ROOT / "dashboard" / "snapshot.js"
    output.write_text("window.snapshot = " + json.dumps(payload, allow_nan=False) + ";\n")
    print(f"{output.relative_to(ROOT)} | completed through {payload['end']} | ₹{spot:.2f}")


if __name__ == "__main__":
    build()

"""Run simulations and walk-forward scoring on previously validated Parquet data."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from scipy import stats

from .backtesting.walk_forward import summarize_walk_forward, walk_forward
from .risk.metrics import summarize_paths
from .simulation.models import block_bootstrap, geometric_brownian_motion, historical_bootstrap


def run(config_path: str = "configs/adani_power.yaml") -> Path:
    cfg = yaml.safe_load(Path(config_path).read_text())
    ticker = cfg["instruments"]["target"]
    safe = ticker.replace("^", "")
    processed = Path(cfg["data"]["processed_dir"]) / f"{safe}.parquet"
    if not processed.exists():
        raise FileNotFoundError(f"Validated dataset missing: {processed}; run quant-engine first")
    data = pd.read_parquet(processed).sort_index()
    manifest_path = processed.with_suffix(".manifest.json")
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    benchmark_ticker = cfg["instruments"]["benchmark"]
    benchmark_path = Path(cfg["data"]["processed_dir"]) / f"{benchmark_ticker.replace('^', '')}.parquet"
    benchmark = pd.read_parquet(benchmark_path).sort_index() if benchmark_path.exists() else None
    peers = {}
    for peer in cfg["instruments"].get("peers", []):
        peer_path = Path(cfg["data"]["processed_dir"]) / f"{peer.replace('^', '')}.parquet"
        if peer_path.exists():
            peers[peer] = pd.read_parquet(peer_path).sort_index()
    sector_ticker = cfg["instruments"].get("sector")
    sector_path = Path(cfg["data"]["processed_dir"]) / f"{sector_ticker.replace('^', '')}.parquet" if sector_ticker else None
    sector = pd.read_parquet(sector_path).sort_index() if sector_path and sector_path.exists() else None
    close = data["Close"].dropna()
    complete = data.loc[~data.get("flag_incomplete_session", pd.Series(False, index=data.index)).astype(bool)]
    adj = complete["Adj Close"].dropna()
    returns = adj.pct_change().dropna()
    log_returns = np.log1p(returns)
    settings = cfg["research"]
    seed, n_sims = settings["random_seed"], settings["simulation_count"]
    quantity = settings["quantity"]
    report_dir = Path("reports") / safe
    report_dir.mkdir(parents=True, exist_ok=True)
    weekly_returns = adj.resample("W-FRI").last().pct_change().dropna()
    monthly_returns = adj.resample("ME").last().pct_change().dropna()
    weekly_returns.rename("weekly_simple_return").to_csv(report_dir / "weekly_returns.csv")
    monthly_returns.rename("monthly_simple_return").to_csv(report_dir / "monthly_returns.csv")
    vol_frame = pd.DataFrame(index=returns.index)
    for window in (20, 60, 252):
        vol_frame[f"volatility_{window}d_annualized"] = returns.rolling(window).std() * np.sqrt(252)
    vol_frame["sma_20"] = adj.rolling(20).mean()
    vol_frame["sma_50"] = adj.rolling(50).mean()
    vol_frame["sma_200"] = adj.rolling(200).mean()
    vol_frame["drawdown"] = adj / adj.cummax() - 1
    vol_frame.to_csv(report_dir / "historical_features.csv")

    reference_series = {benchmark_ticker: benchmark["Adj Close"] if benchmark is not None else None}
    reference_series.update({name: frame["Adj Close"] for name, frame in peers.items()})
    if sector is not None:
        reference_series[sector_ticker] = sector["Adj Close"]
    relative = pd.DataFrame({ticker: adj})
    for name, series in reference_series.items():
        if series is not None:
            relative[name] = series
    relative = relative.dropna()
    relative_returns = relative.pct_change().dropna()
    relative_metrics = []
    for name in relative.columns:
        total_return = float(relative[name].dropna().iloc[-1] / relative[name].dropna().iloc[0] - 1)
        row = {"ticker": name, "five_year_total_return": total_return}
        if name != ticker and name in relative_returns:
            paired = relative_returns[[ticker, name]].dropna()
            row["correlation_with_target"] = float(paired[ticker].corr(paired[name]))
            variance = float(paired[name].var(ddof=1))
            row["beta_target_on_reference"] = float(paired.cov().loc[ticker, name] / variance) if variance > 0 else float("nan")
        relative_metrics.append(row)
    pd.DataFrame(relative_metrics).to_csv(report_dir / "relative_performance.csv", index=False)
    normality = stats.normaltest(log_returns.to_numpy())
    return_skew = float(stats.skew(log_returns.to_numpy(), bias=False))
    return_kurtosis = float(stats.kurtosis(log_returns.to_numpy(), fisher=True, bias=False))
    autocorrelation_1 = float(log_returns.autocorr(1))
    rows = []
    for horizon in settings["horizons"]:
        models = {
            "historical_bootstrap": historical_bootstrap(returns.to_numpy(), close.iloc[-1], horizon, n_sims, seed),
            "gbm_historical_drift": geometric_brownian_motion(np.log1p(returns.to_numpy()), close.iloc[-1], horizon, n_sims, seed, "historical"),
            "gbm_zero_drift": geometric_brownian_motion(np.log1p(returns.to_numpy()), close.iloc[-1], horizon, n_sims, seed, "zero"),
        }
        if benchmark is not None:
            aligned = pd.concat([returns.rename("target"), benchmark["Adj Close"].pct_change().rename("benchmark")], axis=1).dropna()
            if len(aligned) > 1:
                models["gbm_benchmark_drift"] = geometric_brownian_motion(
                    np.log1p(aligned["target"].to_numpy()), close.iloc[-1], horizon, n_sims,
                    seed, "benchmark", aligned["benchmark"].to_numpy(),
                )
        for length in settings["block_lengths"]:
            models[f"block_bootstrap_{length}d"] = block_bootstrap(returns.to_numpy(), close.iloc[-1], horizon, length, n_sims, seed)
        for name, paths in models.items():
            row = {"horizon_trading_days": horizon, "model": name, **summarize_paths(
                paths, quantity=quantity,
                transaction_cost_per_share=settings["transaction_cost_per_share_per_side_inr"],
            )}
            rows.append(row)
    forecast = pd.DataFrame(rows)
    forecast.to_json(report_dir / "forecast_summary.json", orient="records", indent=2)
    forecast.to_csv(report_dir / "forecast_summary.csv", index=False)

    sensitivity_rows = []
    for horizon in settings["horizons"]:
        for count in (1_000, 10_000, 50_000):
            simulations = {
                "historical_bootstrap": historical_bootstrap(returns.to_numpy(), close.iloc[-1], horizon, count, seed),
                "gbm_zero_drift": geometric_brownian_motion(np.log1p(returns.to_numpy()), close.iloc[-1], horizon, count, seed, "zero"),
            }
            for model_name, paths in simulations.items():
                ending = paths[:, -1]
                sensitivity_rows.append({"horizon": horizon, "model": model_name, "simulations": count,
                                         "median_terminal_price": float(np.median(ending)),
                                         "probability_positive": float(np.mean(ending > close.iloc[-1]))})
    pd.DataFrame(sensitivity_rows).to_csv(report_dir / "simulation_count_sensitivity.csv", index=False)

    benchmark_adj = benchmark["Adj Close"] if benchmark is not None else None
    wf = walk_forward(adj, horizons=tuple(settings["horizons"]),
                      windows=tuple(settings["estimation_windows"]),
                      n_sims=settings["walk_forward_simulations"], seed=seed,
                      benchmark_adjusted_close=benchmark_adj)
    wf.to_csv(report_dir / "walk_forward_forecasts.csv", index=False)
    wf_summary = summarize_walk_forward(wf)
    wf_summary.to_csv(report_dir / "walk_forward_summary.csv", index=False)

    daily = returns
    annual_return = float((adj.iloc[-1] / adj.iloc[0]) ** (252 / len(daily)) - 1)
    annual_vol = float(daily.std(ddof=1) * np.sqrt(252))
    drawdown = adj / adj.cummax() - 1
    relative_by_name = {row["ticker"]: row for row in relative_metrics}
    target_total = relative_by_name.get(ticker, {}).get("five_year_total_return", float("nan"))
    benchmark_total = relative_by_name.get(benchmark_ticker, {}).get("five_year_total_return", float("nan"))
    benchmark_corr = relative_by_name.get(benchmark_ticker, {}).get("correlation_with_target", float("nan"))
    benchmark_beta = relative_by_name.get(benchmark_ticker, {}).get("beta_target_on_reference", float("nan"))
    retrieved_local = pd.Timestamp(manifest["retrieved_at_utc"]).tz_convert("Asia/Kolkata") if manifest.get("retrieved_at_utc") else None
    _write_charts(report_dir, adj, returns, vol_frame, relative, forecast, wf_summary,
                  close.iloc[-1], settings)
    lines = [
        f"# Adani Power investment analysis: {ticker}", "",
        "## Data and historical observations", "",
        f"- Provider: Yahoo Finance via yfinance; observations: {len(data)}.",
        f"- Completed-session period: {complete.index.min().date()} to {complete.index.max().date()}; source retrieval: {manifest.get('retrieved_at_utc', 'not recorded')} UTC.",
        f"- Latest unadjusted observation: ₹{close.iloc[-1]:,.2f} on {data.index[-1].date()} at {retrieved_local.strftime('%H:%M IST') if retrieved_local is not None else 'unknown retrieval time'} (intraday; verify with broker before trading).",
        f"- Adjusted-price annualized historical return: {annual_return:.1%}; annualized volatility: {annual_vol:.1%}.",
        f"- Historical maximum drawdown: {drawdown.min():.1%}.",
        f"- Data quality flags: {int(complete['flag_abnormal_return'].sum())} large returns; {int(complete['flag_volume_spike'].sum())} volume spikes; {int(complete['flag_corporate_action'].sum())} action dates.",
        f"- Incomplete session rows excluded from estimation and walk-forward scoring: {len(data) - len(complete)}.",
        f"- Log-return skewness {return_skew:.3f}; excess kurtosis {return_kurtosis:.3f}; lag-1 autocorrelation {autocorrelation_1:.3f}.",
        f"- D’Agostino-Pearson normality test statistic {normality.statistic:.3f}, p={normality.pvalue:.3g}; this tests distribution shape, not predictability.",
        "- Relative performance, correlation, and beta outputs are in `relative_performance.csv`; association is not causation.",
        f"- Five-year total return on common dates: ADANIPOWER {target_total:.1%}; Nifty 50 {benchmark_total:.1%}.",
        f"- Nifty 50 daily-return correlation: {benchmark_corr:.3f}; beta: {benchmark_beta:.3f}.",
        "- Peer and Nifty Energy comparisons are in `relative_performance.csv`; common-date returns are descriptive, not causal.",
        "- Historical observations are descriptive and do not establish future returns or undervaluation.",
        "", "## Simulation estimates", "",
        "Probabilities below are conditional on each model and its assumptions; they are not guaranteed real-world probabilities.", "",
        _markdown_table(forecast[["horizon_trading_days", "model", "mean_terminal_price", "median_terminal_price", "expected_return", "prob_positive", "prob_loss_gt_10pct", "price_percentiles", "var_95_terminal_return_loss", "es_95_terminal_return_loss", "prob_path_drawdown_gt_10pct", "two_share_median_pnl_after_fixed_cost_inr"]]),
        "", "Simulation-count stability checks (1,000 / 10,000 / 50,000 paths) are in `simulation_count_sensitivity.csv`.",
        "", "## Walk-forward forecast evaluation", "",
        f"Walk-forward forecasts scored: {len(wf)}. Forecast origins use only data available at the origin; default windows do not overlap within each horizon.", "",
        _markdown_table(wf_summary) if not wf_summary.empty else "Not enough observations to score.",
        "", "## Decision status", "",
        "The quantitative evidence does not justify a confident buy recommendation. Historical upside is strong, but the model has high drawdown risk, probabilities change materially with drift assumptions, and walk-forward samples are too small to establish reliable calibration. For a two-share learning position (about ₹383 at this observed price), a buyer who can accept a near-total loss may view the rupee exposure as small; the analysis supports waiting rather than buying on the simulation alone. This is a conditional research view, not a guarantee.",
        "", "## Evidence supporting and opposing the purchase", "",
        "**Supports:** strong five-year price appreciation versus the Nifty 50; H1 FY27 PLF and continuing EBITDA improved; two shares are a small cash exposure at the observed quote.",
        "**Opposes / unresolved:** historical maximum drawdown was 67.8% and annualized volatility 48.8%; returns strongly reject a normal distribution; 90-session scenario downside varies from roughly ₹100 to ₹153 on two shares at the 5th percentile; small walk-forward samples cannot select a reliable model; debt rose and earnings include material prior-period revenue recognition. Peer-relative valuation, governance review, taxes/fees, and a strategy backtest are incomplete.",
        "", "## Cost assumptions", "",
        f"Configured fixed cost: ₹{settings['transaction_cost_per_share_per_side_inr']:.2f} per share per side. This currently excludes broker charges, STT, exchange charges, GST, stamp duty, and sell-side DP charges; reported monetary outcomes must therefore be treated as gross/incomplete.",
        "", "## Current fundamental evidence (exchange filing)", "",
        "The company’s unaudited consolidated H1 FY27 filing (approved 23 Oct 2026) reports 18,150 MW operating capacity and 74.1% PLF versus 64.8% in H1 FY26. It reports total debt of ₹61,860 crore and net debt of ₹45,846 crore at 30 Sep 2026, up from ₹53,556 crore and ₹45,022 crore at 31 Mar 2026. H1 FY27 continuing EBITDA rose 20.1%, but fuel costs also rose 36%; H1 includes ₹3,809 crore of prior-period revenue recognition, so reported growth is not all recurring. Q2 power sales under PPAs rose 29.7% and tariff realization was ₹6.4/kWh; merchant/short-term realization rose 33.1% to ₹7.2/kWh while supplied volumes fell 43% as open capacity shifted to medium-term contracts.",
        "Using FY26 EPS ₹6.62, subtracting H1 FY26 EPS ₹3.26, and adding H1 FY27 EPS ₹6.08 gives a simple trailing EPS estimate of ₹9.44. At the observed ₹191.45 price, that implies about 20.3x trailing earnings. This is a rough calculation from unaudited interim EPS and a partial intraday price, and EPS may reflect one-time items; it is not a full valuation. Peer multiples and historical valuation ranges remain incomplete.",
        "Source: [NSE-filed Q2 FY27 results and investor presentation](https://archives.nseindia.com/corporate/ADANIPOWER_23102026143517_APLoutcomeBM23102026final.pdf). These are company disclosures; coal-price exposure, PPA recovery, tariff regulation, expansion execution, and governance risks need further diligence.",
    ]
    report_path = report_dir / "research_report.md"
    report_path.write_text("\n".join(lines) + "\n")
    return report_path


def _markdown_table(frame: pd.DataFrame) -> str:
    if frame.empty:
        return "(no rows)"
    columns = list(frame.columns)
    def cell(value: object) -> str:
        if isinstance(value, (float, np.floating)):
            return f"{value:.4g}"
        return str(value).replace("|", "\\|").replace("\n", " ")
    head = "| " + " | ".join(columns) + " |"
    rule = "| " + " | ".join("---" for _ in columns) + " |"
    body = ["| " + " | ".join(cell(v) for v in row) + " |" for row in frame.itertuples(index=False, name=None)]
    return "\n".join([head, rule, *body])


def _write_charts(report_dir: Path, prices: pd.Series, returns: pd.Series,
                  features: pd.DataFrame, relative: pd.DataFrame,
                  forecast: pd.DataFrame, wf_summary: pd.DataFrame,
                  spot: float, settings: dict) -> None:
    """Write compact diagnostic charts from the same validated inputs."""
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(prices.index, prices, label="Adjusted close", linewidth=1)
    for col in ("sma_20", "sma_50", "sma_200"):
        ax.plot(features.index, features[col], label=col.upper(), linewidth=.8)
    ax.set(title="ADANIPOWER historical adjusted price", ylabel="INR")
    ax.legend(); fig.tight_layout(); fig.savefig(report_dir / "historical_price.png", dpi=140); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(returns, bins=60, density=True, alpha=.75)
    ax.set(title="Daily simple return distribution", xlabel="Return", ylabel="Density")
    fig.tight_layout(); fig.savefig(report_dir / "daily_returns.png", dpi=140); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 6))
    stats.probplot(np.log1p(returns.to_numpy()), dist="norm", plot=ax)
    ax.set_title("Normal Q-Q plot of daily log returns")
    fig.tight_layout(); fig.savefig(report_dir / "return_qq.png", dpi=140); plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4))
    for window in (20, 60, 252):
        col = f"volatility_{window}d_annualized"
        ax.plot(features.index, features[col], label=f"{window} sessions")
    ax.set(title="Rolling annualized volatility", ylabel="Volatility")
    ax.legend(); fig.tight_layout(); fig.savefig(report_dir / "rolling_volatility.png", dpi=140); plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 3.5))
    ax.fill_between(features.index, features["drawdown"], 0, alpha=.45)
    ax.set(title="Historical drawdown", ylabel="From running high")
    fig.tight_layout(); fig.savefig(report_dir / "historical_drawdown.png", dpi=140); plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5))
    rebased = relative / relative.iloc[0]
    for col in rebased.columns:
        ax.plot(rebased.index, rebased[col], label=col)
    ax.set(title="Five-year relative performance (common dates)", ylabel="Growth of 1")
    ax.legend(); fig.tight_layout(); fig.savefig(report_dir / "relative_performance.png", dpi=140); plt.close(fig)

    horizon = max(settings["horizons"])
    paths = block_bootstrap(returns.to_numpy(), spot, horizon, 10,
                            settings["simulation_count"], settings["random_seed"])
    pct = np.quantile(paths, [.05, .25, .50, .75, .95], axis=0)
    x = np.arange(horizon + 1)
    fig, ax = plt.subplots(figsize=(10, 5))
    for path in paths[:50]:
        ax.plot(x, path, color="steelblue", alpha=.08, linewidth=.5)
    ax.fill_between(x, pct[0], pct[4], color="steelblue", alpha=.18, label="5th–95th percentile")
    ax.fill_between(x, pct[1], pct[3], color="steelblue", alpha=.3, label="25th–75th percentile")
    ax.plot(x, pct[2], color="navy", label="Median")
    ax.set(title=f"{horizon}-session block-bootstrap fan", xlabel="Trading sessions ahead", ylabel="INR")
    ax.legend(); fig.tight_layout(); fig.savefig(report_dir / "forecast_fan.png", dpi=140); plt.close(fig)

    terminals = paths[:, -1]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(terminals, bins=60, color="steelblue", alpha=.8)
    ax.axvline(spot, color="black", linestyle="--", label="Starting observation")
    ax.set(title=f"{horizon}-session terminal-price distribution", xlabel="INR", ylabel="Simulations")
    ax.legend(); fig.tight_layout(); fig.savefig(report_dir / "terminal_distribution.png", dpi=140); plt.close(fig)

    if not wf_summary.empty:
        subset = wf_summary[wf_summary["model"] != "no_change"]
        fig, ax = plt.subplots(figsize=(10, 5))
        for model, group in subset.groupby("model"):
            ax.plot(group["horizon"], group["prediction_interval_90_coverage"], marker="o", label=model)
        ax.axhline(.90, color="black", linestyle="--", linewidth=1, label="Nominal 90%")
        ax.set(title="Walk-forward 90% interval coverage", xlabel="Forecast horizon (sessions)", ylabel="Observed coverage", ylim=(0, 1.05))
        ax.legend(fontsize=7, ncol=2); fig.tight_layout()
        fig.savefig(report_dir / "interval_calibration.png", dpi=140); plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run equity simulation and walk-forward research")
    parser.add_argument("--config", default="configs/adani_power.yaml")
    args = parser.parse_args()
    print(run(args.config))


if __name__ == "__main__":
    main()

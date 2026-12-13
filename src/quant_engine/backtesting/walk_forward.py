"""Walk-forward evaluation of predictive distributions without future leakage."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..simulation.models import block_bootstrap, geometric_brownian_motion, historical_bootstrap


def _crps(samples: np.ndarray, observation: float) -> float:
    """Empirical CRPS in price units, computed in O(n log n) after sorting."""
    x = np.sort(np.asarray(samples, dtype=float))
    n = len(x)
    first = np.mean(np.abs(x - observation))
    coeff = 2 * np.arange(1, n + 1) - n - 1
    pair_half = np.sum(coeff * x) / (n * n)
    return float(first - pair_half)


def walk_forward(adjusted_close: pd.Series, *, horizons: tuple[int, ...] = (30, 60, 90),
                 windows: tuple[int, ...] = (126, 252, 504), n_sims: int = 2000,
                 seed: int = 42, stride: int | None = None,
                 block_lengths: tuple[int, ...] = (5, 10, 20),
                 benchmark_adjusted_close: pd.Series | None = None,
                 common_origins: bool = False) -> pd.DataFrame:
    """Evaluate models at chronological origins using only prior observations.

    Defaults to non-overlapping forecasts per horizon. If stride is supplied,
    windows may overlap; their dependence must then be considered in inference.
    """
    prices = pd.Series(adjusted_close, dtype=float).dropna()
    if not prices.index.is_monotonic_increasing or prices.index.has_duplicates:
        raise ValueError("price observations must be chronological with unique dates")
    if (prices <= 0).any():
        raise ValueError("prices must be positive")
    returns = prices.pct_change().dropna().to_numpy()
    benchmark_returns = None
    if benchmark_adjusted_close is not None:
        benchmark_returns = pd.Series(benchmark_adjusted_close, dtype=float).reindex(prices.index).pct_change(fill_method=None)
    output = []
    for window in windows:
        for horizon in horizons:
            step = stride or horizon
            first_origin = max(windows) if common_origins else window
            for origin in range(first_origin, len(prices) - horizon, step):
                # Price index k has k prior returns (returns[k-1] is latest).
                train = returns[max(0, origin - window):origin]
                if len(train) < window:
                    continue
                spot = float(prices.iloc[origin])
                observed = float(prices.iloc[origin + horizon])
                origin_seed = seed + origin * 1009 + horizon * 9176 + window
                forecasts = {
                    "no_change": np.full(n_sims, spot),
                    "historical_mean": np.array([spot * (1 + train.mean()) ** horizon]),
                    "historical_bootstrap": historical_bootstrap(train, spot, horizon, n_sims, origin_seed)[:, -1],
                    "gbm_historical": geometric_brownian_motion(np.log1p(train), spot, horizon, n_sims, origin_seed, "historical")[:, -1],
                    "gbm_zero": geometric_brownian_motion(np.log1p(train), spot, horizon, n_sims, origin_seed, "zero")[:, -1],
                }
                past_prices = prices.iloc[origin - window:origin + 1].to_numpy()
                if horizon <= window:
                    forecasts["historical_empirical"] = spot * past_prices[horizon:] / past_prices[:-horizon]
                for block_length in block_lengths:
                    forecasts[f"block_bootstrap_{block_length}d"] = block_bootstrap(
                        train, spot, horizon, block_length, n_sims, origin_seed
                    )[:, -1]
                if benchmark_returns is not None:
                    btrain = benchmark_returns.iloc[origin - window + 1:origin + 1].to_numpy()
                    paired = np.isfinite(btrain) & np.isfinite(train)
                    if paired.sum() >= 2:
                        forecasts["gbm_benchmark_drift"] = geometric_brownian_motion(
                            np.log1p(train[paired]), spot, horizon, n_sims, origin_seed,
                            "benchmark", btrain[paired],
                        )[:, -1]
                actual_positive = float(observed > spot)
                for model, sample in forecasts.items():
                    median = float(np.median(sample))
                    lo, hi = np.quantile(sample, [.05, .95])
                    p_positive = float(np.mean(sample > spot))
                    output.append({
                        "origin": prices.index[origin], "target_date": prices.index[origin + horizon],
                        "window": window, "horizon": horizon, "model": model,
                        "observed_price": observed, "median_forecast": median,
                        "absolute_error": abs(median - observed),
                        "squared_error": (median - observed) ** 2,
                        "direction_correct": bool(np.sign(median - spot) == np.sign(observed - spot)),
                        "origin_price": spot, "interval_low": float(lo), "interval_high": float(hi),
                        "actual_positive": bool(actual_positive),
                        "interval_90_covered": bool(lo <= observed <= hi),
                        "interval_90_width": float(hi - lo),
                        "brier_positive": (p_positive - actual_positive) ** 2,
                        "crps_price_units": _crps(sample, observed),
                        "prob_positive_forecast": p_positive,
                    })
    return pd.DataFrame(output)


def summarize_walk_forward(results: pd.DataFrame) -> pd.DataFrame:
    """Aggregate model scores by estimation window, horizon, and model."""
    if results.empty:
        return pd.DataFrame()
    keys = ["window", "horizon", "model"]
    return results.groupby(keys, as_index=False).agg(
        forecasts=("observed_price", "size"), mae=("absolute_error", "mean"),
        rmse=("squared_error", lambda x: float(np.sqrt(x.mean()))),
        directional_accuracy=("direction_correct", "mean"),
        prediction_interval_90_coverage=("interval_90_covered", "mean"),
        prediction_interval_90_width=("interval_90_width", "mean"),
        brier_score=("brier_positive", "mean"), crps=("crps_price_units", "mean"),
    )

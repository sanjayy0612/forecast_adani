"""Probability reliability and stress diagnostics for walk-forward forecasts."""

import numpy as np
import pandas as pd


def forecast_diagnostics(scored: pd.DataFrame, prices: pd.Series) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Group forecasts by fixed probability bins and conditions known at the origin."""
    keys = ["window", "horizon", "model"]
    forecasts = scored.copy()
    forecasts["probability_bin"] = pd.cut(
        forecasts["prob_positive_forecast"], np.linspace(0, 1, 6), include_lowest=True,
        labels=["0–20%", ">20–40%", ">40–60%", ">60–80%", ">80–100%"],
    )
    calibration = forecasts.groupby([*keys, "probability_bin"], observed=True).agg(
        origins=("origin", "size"),
        mean_probability=("prob_positive_forecast", "mean"),
        observed_positive_rate=("actual_positive", "mean"),
    ).reset_index()

    trailing_return = prices.pct_change(60)
    volatility = prices.pct_change().rolling(60).std()
    prior_upper_quartile = volatility.expanding(min_periods=60).quantile(.75).shift()
    regimes = {
        "all": pd.Series(True, index=prices.index),
        "negative trailing 60-session return": trailing_return < 0,
        "high trailing 60-session volatility": volatility > prior_upper_quartile,
    }
    forecasts["predicted_positive"] = forecasts["prob_positive_forecast"] > .5
    forecasts["correct_positive"] = forecasts["predicted_positive"] & forecasts["actual_positive"]
    forecasts["correct_nonpositive"] = ~forecasts["predicted_positive"] & ~forecasts["actual_positive"]
    forecasts["actual_nonpositive"] = ~forecasts["actual_positive"]
    rows = []
    for regime, mask in regimes.items():
        subset = forecasts[forecasts["origin"].map(mask).eq(True)]
        scores = subset.groupby(keys).agg(
            origins=("origin", "size"), positive_origins=("actual_positive", "sum"),
            nonpositive_origins=("actual_nonpositive", "sum"),
            true_positive=("correct_positive", "sum"), true_nonpositive=("correct_nonpositive", "sum"),
            brier=("brier_positive", "mean"), coverage=("interval_90_covered", "mean"),
            crps=("crps_price_units", "mean"),
        ).reset_index()
        scores["balanced_accuracy"] = .5 * (
            scores["true_positive"] / scores["positive_origins"].replace(0, np.nan)
            + scores["true_nonpositive"] / scores["nonpositive_origins"].replace(0, np.nan)
        )
        rows.append(scores.assign(regime=regime))
    return calibration, pd.concat(rows, ignore_index=True)

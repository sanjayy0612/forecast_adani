"""Synthetic-only tests for simulation and risk functions."""

import numpy as np
import pandas as pd

from quant_engine.backtesting.walk_forward import walk_forward
from quant_engine.risk.metrics import summarize_paths
from quant_engine.simulation.models import (
    block_bootstrap,
    geometric_brownian_motion,
    historical_bootstrap,
)


def test_bootstrap_reproducible_dimensions_and_compounding():
    returns = np.array([.01, -.01, 0.0])
    a = historical_bootstrap(returns, 100, 4, 20, 42)
    b = historical_bootstrap(returns, 100, 4, 20, 42)
    assert a.shape == (20, 5)
    np.testing.assert_array_equal(a, b)
    assert np.all(a[:, 0] == 100)


def test_zero_volatility_gbm_and_block_paths():
    gbm = geometric_brownian_motion(np.zeros(30), 100, 10, 12, drift="zero")
    np.testing.assert_allclose(gbm, 100)
    blocks = block_bootstrap(np.zeros(30), 100, 10, 5, 12)
    np.testing.assert_allclose(blocks, 100)


def test_risk_loss_convention_and_drawdown():
    paths = np.array([[100, 80, 90], [100, 110, 120], [100, 95, 90]], dtype=float)
    metrics = summarize_paths(paths)
    assert metrics["var_95_terminal_return_loss"] > 0
    assert metrics["prob_path_drawdown_gt_10pct"] == 1 / 3


def test_walk_forward_never_uses_future_prices_for_fit():
    close = pd.Series(np.linspace(100, 140, 220), index=pd.date_range("2020-01-01", periods=220, freq="B"))
    scored = walk_forward(close, horizons=(5,), windows=(30,), n_sims=25)
    assert len(scored) > 0
    assert (scored["target_date"] > scored["origin"]).all()
    assert (scored["target_date"] <= close.index[-1]).all()


def test_expected_shortfall_uses_fractional_tail_mass_when_losses_tie():
    paths = np.array([[100, 60], [100, 80], [100, 80], [100, 100]])
    metrics = summarize_paths(paths, confidence=0.625)
    assert np.isclose(metrics["var_95_terminal_return_loss"], 0.2)
    assert np.isclose(metrics["es_95_terminal_return_loss"], (0.4 + 0.5 * 0.2) / 1.5)


def test_common_origins_and_flat_direction_baseline():
    dates = pd.date_range("2025-01-01", periods=61)
    price = pd.Series(np.linspace(100, 40, len(dates)), index=dates)
    rows = walk_forward(price, horizons=(5,), windows=(6, 10), n_sims=20,
                        block_lengths=(2,), common_origins=True)
    flat = rows[rows.model == "no_change"]
    assert not flat.direction_correct.any()
    assert flat[flat.window == 6].origin.tolist() == flat[flat.window == 10].origin.tolist()
    assert {"historical_mean", "historical_empirical"} <= set(rows.model)

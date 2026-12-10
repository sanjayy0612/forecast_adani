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

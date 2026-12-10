"""CPU-friendly Monte Carlo models. Paths include the initial spot at column 0."""

from __future__ import annotations

import numpy as np


def _validate(returns: np.ndarray, spot: float, horizon: int, n_sims: int) -> np.ndarray:
    r = np.asarray(returns, dtype=float)
    r = r[np.isfinite(r)]
    if len(r) == 0 or np.any(r <= -1):
        raise ValueError("returns must contain finite observations greater than -100%")
    if not np.isfinite(spot) or spot <= 0 or horizon < 1 or n_sims < 1:
        raise ValueError("spot, horizon, and simulation count must be positive")
    return r


def historical_bootstrap(returns: np.ndarray, spot: float, horizon: int,
                         n_sims: int = 10_000, seed: int = 42) -> np.ndarray:
    """Sample observed daily simple returns independently with replacement."""
    r = _validate(returns, spot, horizon, n_sims)
    rng = np.random.default_rng(seed)
    sampled = rng.choice(r, size=(n_sims, horizon), replace=True)
    paths = np.empty((n_sims, horizon + 1), dtype=float)
    paths[:, 0] = spot
    paths[:, 1:] = spot * np.cumprod(1 + sampled, axis=1)
    return paths


def geometric_brownian_motion(log_returns: np.ndarray, spot: float, horizon: int,
                              n_sims: int = 10_000, seed: int = 42,
                              drift: str = "historical",
                              benchmark_returns: np.ndarray | None = None) -> np.ndarray:
    """Simulate GBM; drift is annualized price drift, volatility annualized."""
    lr = _validate(np.expm1(np.asarray(log_returns, dtype=float)), spot, horizon, n_sims)
    lr = np.log1p(lr)
    daily_sigma = float(np.std(lr, ddof=1)) if len(lr) > 1 else 0.0
    daily_log_mean = float(np.mean(lr))
    if drift == "historical":
        # Convert log-return mean to price drift: μ = E[log return] + σ²/2.
        mu = 252 * (daily_log_mean + 0.5 * daily_sigma**2)
    elif drift == "zero":
        mu = 0.0
    elif drift == "benchmark":
        if benchmark_returns is None:
            raise ValueError("benchmark_returns required for benchmark drift")
        b = np.asarray(benchmark_returns, dtype=float)
        b = b[np.isfinite(b)]
        if len(b) != len(lr) or len(b) < 2:
            raise ValueError("benchmark returns must align with estimation returns")
        b_log = np.log1p(b)
        beta = np.cov(lr, b_log, ddof=1)[0, 1] / np.var(b_log, ddof=1) if np.var(b_log, ddof=1) else 0.0
        mu = beta * 252 * (float(np.mean(b_log)) + 0.5 * float(np.var(b_log, ddof=1)))
    else:
        raise ValueError("drift must be historical, zero, or benchmark")
    rng = np.random.default_rng(seed)
    z = rng.standard_normal((n_sims, horizon))
    dt = 1 / 252
    increments = (mu - 0.5 * (daily_sigma * np.sqrt(252))**2) * dt + daily_sigma * z
    paths = np.empty((n_sims, horizon + 1), dtype=float)
    paths[:, 0] = spot
    paths[:, 1:] = spot * np.exp(np.cumsum(increments, axis=1))
    return paths


def block_bootstrap(returns: np.ndarray, spot: float, horizon: int,
                    block_length: int = 5, n_sims: int = 10_000,
                    seed: int = 42) -> np.ndarray:
    """Moving-block bootstrap that preserves adjacent returns within blocks."""
    r = _validate(returns, spot, horizon, n_sims)
    if block_length < 1:
        raise ValueError("block_length must be at least 1")
    rng = np.random.default_rng(seed)
    n_blocks = (horizon + block_length - 1) // block_length
    starts = rng.integers(0, max(1, len(r) - block_length + 1), size=(n_sims, n_blocks))
    offsets = np.arange(block_length)
    indices = (starts[:, :, None] + offsets[None, None, :]) % len(r)
    sampled = r[indices].reshape(n_sims, -1)[:, :horizon]
    paths = np.empty((n_sims, horizon + 1), dtype=float)
    paths[:, 0] = spot
    paths[:, 1:] = spot * np.cumprod(1 + sampled, axis=1)
    return paths

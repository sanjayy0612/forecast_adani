"""Terminal and path-dependent simulation risk measures."""

from __future__ import annotations

import numpy as np


def summarize_paths(paths: np.ndarray, *, quantity: int = 2, confidence: float = 0.95,
                    transaction_cost_per_share: float = 0.0) -> dict:
    """Summarize prices, return probabilities, terminal-loss ES, and drawdowns.

    VaR and ES use loss = -terminal return. ES is the mean loss in the
    empirical worst (1-confidence) tail. Max drawdown is path-dependent.
    """
    p = np.asarray(paths, dtype=float)
    if p.ndim != 2 or not len(p) or p.shape[1] < 2 or not np.isfinite(p).all() or np.any(p <= 0):
        raise ValueError("paths must be a positive (simulations, time) array")
    if not 0 < confidence < 1:
        raise ValueError("confidence must be between zero and one")
    spot, end = p[0, 0], p[:, -1]
    ret = end / spot - 1
    loss = -ret
    var = float(np.quantile(loss, confidence))
    # Average exactly the requested tail mass, including fractional boundary weight.
    tail_size = min(len(loss), (1 - confidence) * len(loss))
    whole = int(tail_size)
    ordered = np.sort(loss)[::-1]
    tail_sum = ordered[:whole].sum()
    if whole < len(loss):
        tail_sum += (tail_size - whole) * ordered[whole]
    es = float(tail_sum / tail_size)
    running_max = np.maximum.accumulate(p, axis=1)
    drawdown = p / running_max - 1
    max_dd = -drawdown.min(axis=1)
    cost = 2 * quantity * transaction_cost_per_share
    return {
        "mean_terminal_price": float(end.mean()), "median_terminal_price": float(np.median(end)),
        "expected_return": float(ret.mean()), "prob_positive": float((ret > 0).mean()),
        "prob_negative": float((ret < 0).mean()),
        "prob_gain_gt_5pct": float((ret > .05).mean()), "prob_gain_gt_10pct": float((ret > .10).mean()),
        "prob_gain_gt_20pct": float((ret > .20).mean()), "prob_loss_gt_5pct": float((ret < -.05).mean()),
        "prob_loss_gt_10pct": float((ret < -.10).mean()), "prob_loss_gt_20pct": float((ret < -.20).mean()),
        "price_percentiles": {str(q): float(np.quantile(end, q / 100)) for q in (5, 25, 50, 75, 95)},
        "prediction_interval_90": [float(np.quantile(end, .05)), float(np.quantile(end, .95))],
        "var_95_terminal_return_loss": var, "es_95_terminal_return_loss": es,
        "max_drawdown_percentiles": {str(q): float(np.quantile(max_dd, q / 100)) for q in (50, 90, 95)},
        "prob_path_drawdown_gt_10pct": float((max_dd > .10).mean()),
        "two_share_median_value_inr": float(np.median(end) * quantity),
        "two_share_median_pnl_after_fixed_cost_inr": float((np.median(end) - spot) * quantity - cost),
        "fixed_cost_assumption_inr_per_share_per_side": transaction_cost_per_share,
    }

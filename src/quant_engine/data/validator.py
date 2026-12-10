"""Validation and quality flags for daily market bars."""

from __future__ import annotations

import pandas as pd

PRICE_COLUMNS = ("Open", "High", "Low", "Close", "Adj Close")
REQUIRED_COLUMNS = (*PRICE_COLUMNS, "Volume", "Dividends", "Stock Splits")


class DataValidationError(ValueError):
    """Raised when market data cannot safely be processed."""


def validate_bars(frame: pd.DataFrame, *, return_threshold: float = 0.25,
                  volume_z_threshold: float = 8.0) -> tuple[pd.DataFrame, dict]:
    """Validate bars and add review flags without deleting suspicious rows.

    Missing values in price/action fields and impossible OHLC bars are fatal.
    Missing volume is allowed only when the provider represents it as zero;
    actual null values fail so missing data is not silently imputed.
    """
    if not isinstance(frame.index, pd.DatetimeIndex):
        raise DataValidationError("Market data index must be a DatetimeIndex")
    if frame.empty:
        raise DataValidationError("Market data is empty")
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(frame.columns))
    if missing_columns:
        raise DataValidationError(f"Missing required columns: {missing_columns}")

    result = frame.copy().sort_index()
    if result.index.has_duplicates:
        dupes = result.index[result.index.duplicated()].unique().astype(str).tolist()
        raise DataValidationError(f"Duplicate timestamps: {dupes[:5]}")
    if result[list(REQUIRED_COLUMNS)].isna().any().any():
        nulls = result[list(REQUIRED_COLUMNS)].isna().sum()
        raise DataValidationError(f"Missing required values: {nulls[nulls > 0].to_dict()}")
    if not result.index.is_monotonic_increasing:
        raise DataValidationError("Timestamps must be increasing")
    if result.index.tz is not None:
        result.index = result.index.tz_convert("Asia/Kolkata").tz_localize(None)

    prices = result[list(PRICE_COLUMNS)]
    if (prices <= 0).any().any():
        raise DataValidationError("Prices must be positive")
    invalid_ohlc = (result["High"] < result[["Open", "Close", "Low"]].max(axis=1)) | (
        result["Low"] > result[["Open", "Close", "High"]].min(axis=1)
    )
    if invalid_ohlc.any():
        raise DataValidationError(f"Invalid OHLC relationships on {int(invalid_ohlc.sum())} rows")
    if (result["Volume"] < 0).any() or (result["Dividends"] < 0).any() or (result["Stock Splits"] < 0).any():
        raise DataValidationError("Volume, dividends, and split values cannot be negative")

    # Adjusted-close returns are appropriate for historical return diagnostics.
    daily_return = result["Adj Close"].pct_change()
    result["flag_abnormal_return"] = daily_return.abs() > return_threshold
    # Exclude the current observation from its baseline to avoid masking a spike.
    prior_volume = result["Volume"].shift(1)
    vol_mean = prior_volume.rolling(60, min_periods=20).mean()
    vol_std = prior_volume.rolling(60, min_periods=20).std(ddof=0)
    zscore = (result["Volume"] - vol_mean) / vol_std.where(vol_std > 0)
    # A constant prior volume baseline has zero standard deviation. Any
    # increase is then an infinite z-score; unchanged volume is zero.
    zero_variance = vol_std.eq(0) & vol_mean.notna()
    zscore = zscore.mask(zero_variance & (result["Volume"] > vol_mean), float("inf"))
    zscore = zscore.mask(zero_variance & (result["Volume"] == vol_mean), 0.0)
    result["volume_zscore"] = zscore
    result["flag_volume_spike"] = result["volume_zscore"] > volume_z_threshold
    result["flag_corporate_action"] = (result["Dividends"] != 0) | (result["Stock Splits"] != 0)
    report = {
        "rows": len(result),
        "start": result.index.min().isoformat(),
        "end": result.index.max().isoformat(),
        "abnormal_return_count": int(result["flag_abnormal_return"].sum()),
        "volume_spike_count": int(result["flag_volume_spike"].sum()),
        "corporate_action_count": int(result["flag_corporate_action"].sum()),
    }
    return result, report

"""Synthetic-only tests for market-data validation."""

import json

import pandas as pd
import pytest

from quant_engine.data.storage import write_dataset
from quant_engine.data.validator import DataValidationError, validate_bars


def sample() -> pd.DataFrame:
    idx = pd.date_range("2024-01-01", periods=65, freq="B", name="Date")
    close = pd.Series(100.0, index=idx)
    return pd.DataFrame({"Open": close, "High": close + 1, "Low": close - 1,
                         "Close": close, "Adj Close": close, "Volume": 1000.0,
                         "Dividends": 0.0, "Stock Splits": 0.0}, index=idx)


def test_flags_abnormal_return_volume_and_actions():
    frame = sample()
    frame.iloc[30, frame.columns.get_loc("Adj Close")] = 140
    frame.iloc[40, frame.columns.get_loc("Volume")] = 100000
    frame.iloc[50, frame.columns.get_loc("Dividends")] = 2
    validated, report = validate_bars(frame)
    assert validated["flag_abnormal_return"].sum() >= 1
    assert validated["flag_volume_spike"].sum() == 1
    assert validated["flag_corporate_action"].sum() == 1
    assert report["rows"] == 65


def test_rejects_duplicate_timestamps():
    frame = sample()
    frame.index = frame.index.where(frame.index != frame.index[1], frame.index[0])
    with pytest.raises(DataValidationError, match="Duplicate"):
        validate_bars(frame)


def test_rejects_missing_price():
    frame = sample()
    frame.iloc[2, frame.columns.get_loc("Close")] = float("nan")
    with pytest.raises(DataValidationError, match="Missing required"):
        validate_bars(frame)


def test_rejects_invalid_ohlc():
    frame = sample()
    frame.iloc[3, frame.columns.get_loc("High")] = 99
    with pytest.raises(DataValidationError, match="Invalid OHLC"):
        validate_bars(frame)


def test_parquet_storage_keeps_raw_and_processed_separate(tmp_path):
    frame = sample()
    raw_path, processed_path, manifest_path = write_dataset(
        frame, ticker="TEST.NS", raw_dir=tmp_path / "raw",
        processed_dir=tmp_path / "processed", manifest={"provider": "synthetic-test"},
    )
    assert raw_path != processed_path
    assert pd.read_parquet(raw_path).equals(frame)
    assert pd.read_parquet(processed_path).equals(frame)
    assert json.loads(manifest_path.read_text())["provider"] == "synthetic-test"

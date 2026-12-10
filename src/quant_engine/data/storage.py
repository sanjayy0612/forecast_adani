"""Local cache and provenance-aware Parquet storage."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def write_dataset(frame: pd.DataFrame, *, ticker: str, raw_dir: str | Path,
                  processed_dir: str | Path, manifest: dict[str, Any]) -> tuple[Path, Path, Path]:
    """Write raw and processed Parquet and an adjacent JSON manifest."""
    safe_ticker = ticker.replace("^", "")
    raw_path = Path(raw_dir) / f"{safe_ticker}.parquet"
    processed_path = Path(processed_dir) / f"{safe_ticker}.parquet"
    manifest_path = Path(processed_dir) / f"{safe_ticker}.manifest.json"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    processed_path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(raw_path, index=True)
    frame.to_parquet(processed_path, index=True)
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True, default=str) + "\n")
    return raw_path, processed_path, manifest_path


def cache_path(cache_dir: str | Path, ticker: str, period: str, interval: str) -> Path:
    safe_ticker = ticker.replace("^", "")
    return Path(cache_dir) / f"{safe_ticker}_{period}_{interval}.parquet"

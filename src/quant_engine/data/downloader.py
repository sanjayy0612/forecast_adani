"""Yahoo Finance acquisition with bounded retries and local cache."""

from __future__ import annotations

import json
import time
from datetime import UTC, datetime
from datetime import time as datetime_time
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import yfinance as yf

from .storage import cache_path, write_dataset
from .validator import validate_bars


class DownloadError(RuntimeError):
    """Raised when provider data cannot be retrieved."""


def fetch_ticker(ticker: str, *, period: str = "5y", interval: str = "1d",
                 auto_adjust: bool = False, actions: bool = True,
                 retry_count: int = 3, retry_delay_seconds: float = 2,
                 cache_dir: str | Path = "data/cache", raw_dir: str | Path = "data/raw",
                 processed_dir: str | Path = "data/processed", force: bool = False) -> dict:
    """Fetch one ticker, validate it, and persist raw/processed data.

    Yahoo's `auto_adjust=False` response includes Close and Adj Close. The
    processed data retains both; downstream return calculations should use
    Adj Close while the latest simulation spot should use Close.
    """
    cache = cache_path(cache_dir, ticker, period, interval)
    cache.parent.mkdir(parents=True, exist_ok=True)
    source = "yfinance"
    retrieved_at = datetime.now(UTC).isoformat()
    cache_metadata = cache.with_suffix(".json")
    cache_used = cache.exists() and cache_metadata.exists() and not force
    if cache_used:
        raw = pd.read_parquet(cache)
        retrieved_at = json.loads(cache_metadata.read_text())["retrieved_at_utc"]
    else:
        last_error = None
        raw = pd.DataFrame()
        for attempt in range(max(1, retry_count)):
            try:
                raw = yf.Ticker(ticker).history(period=period, interval=interval,
                                                auto_adjust=auto_adjust, actions=actions,
                                                raise_errors=True)
                if not raw.empty:
                    break
                last_error = "provider returned no rows"
            except Exception as exc:  # provider exceptions vary across yfinance versions  # noqa: BLE001
                last_error = f"{type(exc).__name__}: {exc}"
            if attempt + 1 < max(1, retry_count):
                time.sleep(retry_delay_seconds * (attempt + 1))
        if raw.empty:
            raise DownloadError(f"Yahoo Finance retrieval failed for {ticker}: {last_error}")
        raw.to_parquet(cache, index=True)
        cache_metadata.write_text(json.dumps({"retrieved_at_utc": retrieved_at, "provider": source}, indent=2) + "\n")

    # Do not infer an empty action history when a provider omits the fields.
    # Validation fails so incomplete corporate-action coverage is visible.
    processed, quality = validate_bars(raw)
    # Yahoo may expose today's still-forming daily candle. Mark it explicitly.
    # Judge the bar at retrieval time, including when a cached snapshot is replayed.
    now_ist = datetime.fromisoformat(retrieved_at).astimezone(ZoneInfo("Asia/Kolkata"))
    processed["flag_incomplete_session"] = False
    if interval == "1d" and processed.index[-1].date() == now_ist.date() and now_ist.time() < datetime_time(15, 30):
        processed.iloc[-1, processed.columns.get_loc("flag_incomplete_session")] = True
    quality["incomplete_session_count"] = int(processed["flag_incomplete_session"].sum())
    quality["latest_observation_is_incomplete"] = bool(processed["flag_incomplete_session"].iloc[-1])
    manifest = {
        "ticker": ticker,
        "provider": source,
        "cache_used": cache_used,
        "retrieved_at_utc": retrieved_at,
        "period": period,
        "interval": interval,
        "auto_adjust": auto_adjust,
        "adjustment_methodology": "Yahoo Finance Adj Close retained; use for historical returns. Close retained as unadjusted spot when auto_adjust=false.",
        "timezone_normalization": "Index converted to Asia/Kolkata then made timezone-naive for consistent daily storage.",
        "quality": quality,
    }
    paths = write_dataset(raw, ticker=ticker, raw_dir=raw_dir,
                          processed_dir=processed_dir, manifest=manifest)
    # Preserve validation and session-completion flags in processed output.
    processed.to_parquet(paths[1], index=True)
    return {"ticker": ticker, "quality": quality, "raw_path": str(paths[0]),
            "processed_path": str(paths[1]), "manifest_path": str(paths[2]),
            "source": "local_cache" if cache_used else source}

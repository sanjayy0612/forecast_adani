"""Command-line entry point for market data acquisition."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

from .data.downloader import fetch_ticker


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch and validate equity market data")
    parser.add_argument("--config", default="configs/adani_power.yaml")
    parser.add_argument("--force", action="store_true", help="Ignore local cache and retrieve again")
    args = parser.parse_args()
    cfg = yaml.safe_load(Path(args.config).read_text())
    data = cfg["data"]
    instruments = cfg["instruments"]
    tickers = [instruments["target"], instruments["benchmark"], *instruments.get("peers", [])]
    if instruments.get("sector"):
        tickers.append(instruments["sector"])
    failed = []
    for ticker in dict.fromkeys(tickers):
        try:
            result = fetch_ticker(ticker, period=data["period"], interval=data["interval"],
                                  auto_adjust=data["auto_adjust"], actions=data["actions"],
                                  retry_count=data["retry_count"],
                                  retry_delay_seconds=data["retry_delay_seconds"],
                                  cache_dir=data["cache_dir"], raw_dir=data["raw_dir"],
                                  processed_dir=data["processed_dir"], force=args.force)
            print(result)
        except Exception as exc:  # keep processing the remaining independent tickers  # noqa: BLE001
            failed.append((ticker, str(exc)))
            print(f"FAILED {ticker}: {exc}", file=sys.stderr)
    if failed:
        raise SystemExit(f"{len(failed)} ticker(s) failed; no data was fabricated.")


if __name__ == "__main__":
    main()

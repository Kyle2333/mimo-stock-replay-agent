from __future__ import annotations

import argparse
from pathlib import Path

from .agents import StockReplayAgent


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a MiMo-powered stock replay agent.")
    parser.add_argument("--csv", required=True, help="Path to OHLCV CSV file.")
    parser.add_argument("--symbol", required=True, help="Stock symbol, for example 000001.SZ or AAPL.")
    parser.add_argument("--horizon", choices=["daily", "weekly"], default="daily")
    parser.add_argument("--output", default="reports/latest_report.md", help="Markdown output path.")
    parser.add_argument("--dry-run", action="store_true", help="Do not call MiMo API; generate deterministic demo report.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    result = StockReplayAgent().run(
        csv_path=args.csv,
        symbol=args.symbol,
        horizon=args.horizon,
        output_path=Path(args.output),
        dry_run=args.dry_run,
    )
    print(f"Report saved to: {result.report_path}")
    if result.llm_result and result.llm_result.total_tokens is not None:
        print(f"MiMo model: {result.llm_result.model}; total tokens: {result.llm_result.total_tokens}")
    elif args.dry_run:
        print("Dry-run mode: MiMo API was not called.")


if __name__ == "__main__":
    main()

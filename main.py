"""Run source-to-target customer migration validation."""

import argparse
import os
from pathlib import Path
from typing import Sequence

from src.fetch_api import fetch_api_data
from src.load_data import load_csv_data
from src.report import generate_report
from src.validator import (
    find_duplicate_records,
    find_missing_records,
    find_name_mismatches,
)


def build_argument_parser() -> argparse.ArgumentParser:
    """Build CLI options, with environment variables taking precedence over defaults."""
    parser = argparse.ArgumentParser(
        description="Compare source customer records with a target-system API."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=Path(os.getenv("SOURCE_CSV_PATH", "data/source_customers.csv")),
        help="Source CSV path (or set SOURCE_CSV_PATH).",
    )
    parser.add_argument(
        "--target-api-url",
        default=os.getenv(
            "TARGET_API_URL",
            "https://jsonplaceholder.typicode.com/users",
        ),
        help="Target API endpoint (or set TARGET_API_URL).",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path(os.getenv("REPORT_OUTPUT_PATH", "reports/validation_report.xlsx")),
        help="Excel report output path (or set REPORT_OUTPUT_PATH).",
    )
    return parser


def run_validation(source_path: Path, target_api_url: str, report_path: Path) -> Path:
    """Execute the validation pipeline with explicit input and output locations."""
    source_df = load_csv_data(source_path)
    target_df = fetch_api_data(target_api_url)

    missing = find_missing_records(source_df, target_df)
    duplicates = find_duplicate_records(source_df)
    mismatches = find_name_mismatches(source_df, target_df)

    return generate_report(missing, duplicates, mismatches, report_path)


def main(argv: Sequence[str] | None = None) -> Path:
    args = build_argument_parser().parse_args(argv)
    return run_validation(args.source, args.target_api_url, args.report)


if __name__ == "__main__":
    main()

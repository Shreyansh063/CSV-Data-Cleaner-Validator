"""Command-line interface for cleaning and validating CSV files."""

import argparse
import csv
import sys
from collections.abc import Sequence
from pathlib import Path

from cleaner import clean_records
from csv_handler import read_csv, write_csv
from reporter import generate_report
from validator import validate_records


def _build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Clean and validate a CSV file."
    )
    parser.add_argument("input", help="Path to the source CSV file.")
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Write cleaned CSV and validation report files.",
    )
    return parser


def _write_outputs(
    cleaned_path: Path,
    report_path: Path,
    headers: list[str],
    records: list[dict[str, str | None]],
    report: str,
) -> None:
    """Create both output files, rolling back files created if the pair fails."""
    existing_paths = [path for path in (cleaned_path, report_path) if path.exists()]
    if existing_paths:
        paths = ", ".join(str(path) for path in existing_paths)
        raise FileExistsError(f"Output file already exists: {paths}")

    created_paths: list[Path] = []
    try:
        write_csv(cleaned_path, headers, records)
        created_paths.append(cleaned_path)

        with open(report_path, mode="x", encoding="utf-8", newline="") as report_file:
            created_paths.append(report_path)
            report_file.write(report)
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        cleanup_errors: list[str] = []
        for path in reversed(created_paths):
            try:
                path.unlink()
            except FileNotFoundError:
                pass
            except OSError as cleanup_error:
                cleanup_errors.append(f"{path}: {cleanup_error}")

        if cleanup_errors:
            cleanup_detail = "; ".join(cleanup_errors)
            raise OSError(
                f"{error}; additionally, failed to remove created output(s): "
                f"{cleanup_detail}"
            ) from error
        raise


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CSV cleaner CLI and return its process exit status."""
    arguments = _build_parser().parse_args(argv)
    input_path = Path(arguments.input)

    try:
        headers, records = read_csv(input_path)
        cleaned_records = clean_records(records)
        validation = validate_records(cleaned_records, expected_columns=headers)
        report = generate_report(validation)
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        print(f"Error processing input file {input_path}: {error}", file=sys.stderr)
        return 1

    print(report)
    if not arguments.execute:
        print("\nDry run: no output files were created. Use --execute to write outputs.")
        return 0

    cleaned_path = input_path.with_name(f"{input_path.stem}_cleaned.csv")
    report_path = input_path.with_name(f"{input_path.stem}_report.txt")
    try:
        _write_outputs(
            cleaned_path,
            report_path,
            headers,
            cleaned_records,
            report,
        )
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        print(f"Error creating output files: {error}", file=sys.stderr)
        return 1

    print(f"\nCleaned CSV written to: {cleaned_path}")
    print(f"Validation report written to: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

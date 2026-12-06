"""CSV file input and output helpers."""

import csv
import os
from collections.abc import Iterable, Mapping, Sequence
from os import PathLike


def read_csv(
    file_path: str | PathLike[str],
) -> tuple[list[str], list[dict[str, str | None]]]:
    """Read CSV headers and records, preserving header order and capitalization.

    An empty file returns empty headers and records. A non-empty file without
    a usable header row raises ``ValueError``.
    """
    with open(file_path, encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.reader(csv_file)
        headers = next(reader, None)
        if headers is None:
            return [], []
        if not headers:
            raise ValueError(f"CSV file has no headers: {file_path}")
        if any(not header.strip() for header in headers):
            raise ValueError(f"CSV file contains a blank header name: {file_path}")
        if len(set(headers)) != len(headers):
            raise ValueError(f"CSV file contains duplicate header names: {file_path}")

        records: list[dict[str, str | None]] = []
        for row in reader:
            if len(row) > len(headers):
                raise csv.Error(
                    f"CSV row {reader.line_num} has more fields than its header."
                )
            records.append(
                {
                    header: row[index] if index < len(row) else None
                    for index, header in enumerate(headers)
                }
            )

    return headers, records


def write_csv(
    file_path: str | PathLike[str],
    headers: Sequence[str],
    records: Iterable[Mapping[str, str | None]],
) -> None:
    """Write CSV headers and records without overwriting an existing file."""
    created_identity: tuple[int, int] | None = None
    try:
        with open(file_path, mode="x", encoding="utf-8", newline="") as csv_file:
            file_stat = os.fstat(csv_file.fileno())
            created_identity = (file_stat.st_dev, file_stat.st_ino)
            writer = csv.DictWriter(csv_file, fieldnames=headers)
            writer.writeheader()
            writer.writerows(records)
    except BaseException as error:
        if created_identity is not None:
            try:
                current_stat = os.stat(file_path, follow_symlinks=False)
                current_identity = (current_stat.st_dev, current_stat.st_ino)
                if current_identity == created_identity:
                    os.unlink(file_path)
            except FileNotFoundError:
                pass
            except OSError as cleanup_error:
                error.add_note(f"Failed to remove partial CSV output: {cleanup_error}")
        raise

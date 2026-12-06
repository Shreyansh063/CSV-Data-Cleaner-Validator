"""Cleaning helpers for CSV records."""

from collections.abc import Iterable, Mapping


def clean_records(
    records: Iterable[Mapping[str, str | None]],
) -> list[dict[str, str | None]]:
    """Return fresh CSV records with string values trimmed and emails lowercased.

    Missing keys and ``None`` or empty values are preserved. Every input record,
    including duplicate records, is represented in the returned list.
    """
    cleaned_records: list[dict[str, str | None]] = []
    for record in records:
        cleaned_record: dict[str, str | None] = {}
        for column, value in record.items():
            cleaned_value = value.strip() if isinstance(value, str) else value
            if column.casefold() == "email" and isinstance(cleaned_value, str):
                cleaned_value = cleaned_value.lower()
            cleaned_record[column] = cleaned_value
        cleaned_records.append(cleaned_record)
    return cleaned_records

"""Validation helpers for CSV records."""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from email.errors import HeaderParseError, InvalidHeaderDefect
from email.headerregistry import Address


@dataclass(frozen=True)
class ValidationIssue:
    """A single validation finding."""

    row_number: int | None
    column: str | None
    code: str
    message: str


@dataclass(frozen=True)
class ValidationResult:
    """Structured results for a collection of CSV records."""

    records_checked: int
    issues: tuple[ValidationIssue, ...]
    duplicate_rows: tuple[int, ...]
    missing_columns: tuple[str, ...]

    @property
    def is_valid(self) -> bool:
        """Return whether validation found no issues."""
        return not self.issues


def validate_email(value: str) -> bool:
    """Return whether value is a plausible addr-spec email address."""
    if not value:
        return False

    try:
        address = Address(addr_spec=value)
    except (ValueError, HeaderParseError, InvalidHeaderDefect):
        return False

    if address.addr_spec != value or not address.username or not address.domain:
        return False

    try:
        domain = address.domain.encode("idna").decode("ascii")
    except UnicodeError:
        return False

    labels = domain.split(".")
    if len(labels) < 2:
        return False

    return all(
        label
        and label[0].isalnum()
        and label[-1].isalnum()
        and all(character.isalnum() or character == "-" for character in label)
        for label in labels
    )


def validate_records(
    records: Iterable[Mapping[str, str | None]],
    expected_columns: Sequence[str] = (),
) -> ValidationResult:
    """Validate records without changing or removing any rows.

    Row numbers are one-based positions in ``records``. Repeated copies are
    reported by their later row numbers, leaving the first occurrence unflagged.
    """
    rows = list(records)
    columns = set().union(*(row.keys() for row in rows)) if rows else set()
    missing_columns = tuple(column for column in expected_columns if column not in columns)
    issues: list[ValidationIssue] = [
        ValidationIssue(
            row_number=None,
            column=column,
            code="missing_column",
            message=f"Expected column {column!r} is missing.",
        )
        for column in missing_columns
    ]
    duplicate_rows: list[int] = []
    seen_rows: set[tuple[tuple[str, str | None], ...]] = set()

    for row_number, row in enumerate(rows, start=1):
        signature = tuple(sorted(row.items(), key=lambda item: item[0]))
        if signature in seen_rows:
            duplicate_rows.append(row_number)
            issues.append(
                ValidationIssue(
                    row_number=row_number,
                    column=None,
                    code="duplicate_row",
                    message="This row exactly duplicates an earlier row.",
                )
            )
        else:
            seen_rows.add(signature)

        row_columns = list(row) + [
            column
            for column in expected_columns
            if column in columns and column not in row
        ]
        for column in row_columns:
            value = row.get(column)
            if value is None or not value.strip():
                issues.append(
                    ValidationIssue(
                        row_number=row_number,
                        column=column,
                        code="missing_value",
                        message=f"Value in column {column!r} is missing or empty.",
                    )
                )
            elif column.casefold() == "email" and not validate_email(value):
                issues.append(
                    ValidationIssue(
                        row_number=row_number,
                        column=column,
                        code="invalid_email",
                        message=f"Value in column {column!r} is not a valid email address.",
                    )
                )

    return ValidationResult(
        records_checked=len(rows),
        issues=tuple(issues),
        duplicate_rows=tuple(duplicate_rows),
        missing_columns=missing_columns,
    )

from reporter import generate_report
from validator import ValidationIssue, ValidationResult


def test_generate_report_handles_valid_dataset() -> None:
    result = ValidationResult(
        records_checked=3,
        issues=(),
        duplicate_rows=(),
        missing_columns=(),
    )

    report = generate_report(result)

    assert "Total records checked: 3" in report
    assert "Total validation issues: 0" in report
    assert "Overall status: VALID" in report
    assert "Missing columns: None" in report
    assert "Duplicate row numbers: None" in report
    assert "Issues by code:\n  None" in report


def test_generate_report_handles_empty_dataset() -> None:
    result = ValidationResult(
        records_checked=0,
        issues=(),
        duplicate_rows=(),
        missing_columns=(),
    )

    report = generate_report(result)

    assert "Total records checked: 0" in report
    assert "Overall status: VALID" in report


def test_generate_report_lists_grouped_issues_and_locations() -> None:
    result = ValidationResult(
        records_checked=2,
        issues=(
            ValidationIssue(1, "name", "missing_value", "Name is empty."),
            ValidationIssue(2, "email", "invalid_email", "Email is invalid."),
            ValidationIssue(2, "name", "missing_value", "Name is empty."),
            ValidationIssue(None, "email", "missing_column", "Email column is missing."),
        ),
        duplicate_rows=(2,),
        missing_columns=("email",),
    )

    report = generate_report(result)

    assert "Total validation issues: 4" in report
    assert "Overall status: INVALID" in report
    assert "Missing columns: email" in report
    assert "Duplicate row numbers: 2" in report
    assert "invalid_email (1)" in report
    assert "missing_column (1)" in report
    assert "missing_value (2)" in report
    assert "row 1, column 'name': Name is empty." in report
    assert "row 2, column 'email': Email is invalid." in report
    assert "column 'email': Email column is missing." in report

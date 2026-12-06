import pytest

from validator import validate_email, validate_records


def test_validate_email_accepts_standard_address() -> None:
    assert validate_email("alex.smith+csv@example.com")


def test_validate_email_rejects_malformed_addresses() -> None:
    for value in ("", "missing-at.example.com", "name@@example.com", "name@example"):
        assert not validate_email(value)


@pytest.mark.parametrize(
    "value",
    [" alex@example.com", "alex@example.com "],
)
def test_validate_email_rejects_surrounding_whitespace(value: str) -> None:
    assert not validate_email(value)


def test_validate_records_reports_missing_values() -> None:
    result = validate_records(
        [{"name": "Alex", "email": "alex@example.com"}, {"name": " ", "email": None}]
    )

    assert [(issue.row_number, issue.column, issue.code) for issue in result.issues] == [
        (2, "name", "missing_value"),
        (2, "email", "missing_value"),
    ]


def test_validate_records_flags_duplicates_without_changing_rows() -> None:
    first = {"name": "Alex", "email": "alex@example.com"}
    duplicate = {"name": "Alex", "email": "alex@example.com"}
    records = [first, duplicate]
    original_records = [dict(record) for record in records]
    original_ids = [id(record) for record in records]

    result = validate_records(records)

    assert result.duplicate_rows == (2,)
    assert records == original_records
    assert [id(record) for record in records] == original_ids
    assert [issue.code for issue in result.issues] == ["duplicate_row"]


def test_validate_records_detects_duplicates_independent_of_key_order() -> None:
    first = {"name": "Alex", "email": "alex@example.com"}
    reordered_duplicate = {"email": "alex@example.com", "name": "Alex"}
    records = [first, reordered_duplicate]
    original_records = [dict(record) for record in records]

    result = validate_records(records)

    assert result.duplicate_rows == (2,)
    assert records == original_records
    assert [issue.code for issue in result.issues] == ["duplicate_row"]


def test_validate_records_handles_empty_input() -> None:
    result = validate_records([])

    assert result.records_checked == 0
    assert result.issues == ()
    assert result.duplicate_rows == ()
    assert result.missing_columns == ()
    assert result.is_valid


def test_validate_records_reports_missing_expected_columns() -> None:
    result = validate_records([{"name": "Alex"}], expected_columns=("name", "email"))

    assert result.missing_columns == ("email",)
    assert [(issue.row_number, issue.column, issue.code) for issue in result.issues] == [
        (None, "email", "missing_column")
    ]


def test_validate_records_reports_value_missing_from_a_record() -> None:
    result = validate_records(
        [{"name": "Alex", "email": "alex@example.com"}, {"name": "Sam"}],
        expected_columns=("name", "email"),
    )

    assert [(issue.row_number, issue.column, issue.code) for issue in result.issues] == [
        (2, "email", "missing_value")
    ]
    assert result.missing_columns == ()


def test_validate_records_distinguishes_absent_column_from_missing_record_value() -> None:
    missing_column = validate_records(
        [{"name": "Alex"}],
        expected_columns=("name", "email"),
    )
    missing_record_value = validate_records(
        [{"name": "Alex", "email": "alex@example.com"}, {"name": "Sam"}],
        expected_columns=("name", "email"),
    )

    assert missing_column.missing_columns == ("email",)
    assert [(issue.row_number, issue.column, issue.code) for issue in missing_column.issues] == [
        (None, "email", "missing_column")
    ]
    assert missing_record_value.missing_columns == ()
    assert [
        (issue.row_number, issue.column, issue.code)
        for issue in missing_record_value.issues
    ] == [(2, "email", "missing_value")]


def test_validate_records_checks_email_column() -> None:
    result = validate_records([{"email": "not-an-email"}])

    assert [(issue.column, issue.code) for issue in result.issues] == [
        ("email", "invalid_email")
    ]

from cleaner import clean_records


def test_clean_records_trims_string_values() -> None:
    assert clean_records([{"name": "  Alex  ", "city": "\tLondon\n"}]) == [
        {"name": "Alex", "city": "London"}
    ]


def test_clean_records_trims_and_lowercases_email() -> None:
    assert clean_records([{"email": "  Alex.Smith@Example.COM  "}]) == [
        {"email": "alex.smith@example.com"}
    ]


def test_clean_records_normalizes_mixed_case_email_column() -> None:
    assert clean_records([{"EmAiL": "  Alex.Smith@Example.COM  "}]) == [
        {"EmAiL": "alex.smith@example.com"}
    ]


def test_clean_records_preserves_missing_and_empty_values() -> None:
    cleaned = clean_records([{"name": None, "email": "  "}, {"name": "Sam"}])

    assert cleaned == [{"name": None, "email": ""}, {"name": "Sam"}]
    assert "email" not in cleaned[1]


def test_clean_records_preserves_duplicate_records() -> None:
    records = [
        {"name": " Alex ", "email": "ALEX@example.com"},
        {"name": " Alex ", "email": "ALEX@example.com"},
    ]

    cleaned = clean_records(records)

    assert cleaned == [
        {"name": "Alex", "email": "alex@example.com"},
        {"name": "Alex", "email": "alex@example.com"},
    ]
    assert len(cleaned) == len(records)


def test_clean_records_does_not_mutate_input_records() -> None:
    first = {"name": " Alex ", "email": "ALEX@example.com"}
    records = [first]
    original = [dict(record) for record in records]

    cleaned = clean_records(records)

    assert records == original
    assert cleaned[0] is not first


def test_clean_records_handles_empty_input() -> None:
    assert clean_records([]) == []

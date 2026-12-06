import csv

import pytest

from csv_handler import read_csv, write_csv


def test_read_csv_returns_headers_and_records(tmp_path) -> None:
    file_path = tmp_path / "input.csv"
    file_path.write_text("name,email\nAlex,alex@example.com\n", encoding="utf-8")

    headers, records = read_csv(file_path)

    assert headers == ["name", "email"]
    assert records == [{"name": "Alex", "email": "alex@example.com"}]


def test_read_csv_preserves_header_order_and_capitalization(tmp_path) -> None:
    file_path = tmp_path / "input.csv"
    file_path.write_text("LastName,Email,FirstName\nSmith,a@example.com,Alex\n")

    headers, records = read_csv(file_path)

    assert headers == ["LastName", "Email", "FirstName"]
    assert list(records[0]) == ["LastName", "Email", "FirstName"]


def test_read_csv_handles_utf8_bom(tmp_path) -> None:
    file_path = tmp_path / "input.csv"
    file_path.write_bytes("\ufeffname,email\nAlex,alex@example.com\n".encode("utf-8"))

    headers, records = read_csv(file_path)

    assert headers == ["name", "email"]
    assert records == [{"name": "Alex", "email": "alex@example.com"}]


def test_read_csv_handles_empty_file(tmp_path) -> None:
    file_path = tmp_path / "empty.csv"
    file_path.write_bytes(b"")

    assert read_csv(file_path) == ([], [])


def test_read_csv_handles_headers_only(tmp_path) -> None:
    file_path = tmp_path / "headers.csv"
    file_path.write_text("name,email\n", encoding="utf-8")

    assert read_csv(file_path) == (["name", "email"], [])


def test_read_csv_raises_for_missing_file(tmp_path) -> None:
    with pytest.raises(FileNotFoundError):
        read_csv(tmp_path / "missing.csv")


def test_read_csv_raises_when_file_has_no_headers(tmp_path) -> None:
    file_path = tmp_path / "no_headers.csv"
    file_path.write_text("\n", encoding="utf-8")

    with pytest.raises(ValueError, match="no headers"):
        read_csv(file_path)


def test_read_csv_rejects_duplicate_headers(tmp_path) -> None:
    file_path = tmp_path / "duplicate_headers.csv"
    file_path.write_text("name,email,email\n", encoding="utf-8")

    with pytest.raises(ValueError, match="duplicate header"):
        read_csv(file_path)


def test_read_csv_rejects_blank_header(tmp_path) -> None:
    file_path = tmp_path / "blank_header.csv"
    file_path.write_text("name,,email\n", encoding="utf-8")

    with pytest.raises(ValueError, match="blank header"):
        read_csv(file_path)


def test_read_csv_rejects_whitespace_only_header(tmp_path) -> None:
    file_path = tmp_path / "whitespace_header.csv"
    file_path.write_text("name,   ,email\n", encoding="utf-8")

    with pytest.raises(ValueError, match="blank header"):
        read_csv(file_path)


def test_write_csv_writes_headers_and_records(tmp_path) -> None:
    file_path = tmp_path / "output.csv"

    write_csv(
        file_path,
        ["LastName", "Email"],
        [{"LastName": "Smith", "Email": "a@example.com"}],
    )

    with file_path.open(encoding="utf-8", newline="") as csv_file:
        assert list(csv.reader(csv_file)) == [
            ["LastName", "Email"],
            ["Smith", "a@example.com"],
        ]


def test_write_csv_writes_headers_for_empty_records(tmp_path) -> None:
    file_path = tmp_path / "output.csv"

    write_csv(file_path, ["name", "email"], [])

    assert file_path.read_text(encoding="utf-8") == "name,email\n"


def test_write_csv_does_not_overwrite_existing_destination(tmp_path) -> None:
    file_path = tmp_path / "output.csv"
    file_path.write_text("original content", encoding="utf-8")

    with pytest.raises(FileExistsError):
        write_csv(file_path, ["name"], [{"name": "Alex"}])

    assert file_path.read_text(encoding="utf-8") == "original content"


def test_write_csv_removes_partial_file_after_write_failure(
    tmp_path, monkeypatch
) -> None:
    file_path = tmp_path / "output.csv"

    class FailingWriter:
        def __init__(self, csv_file, fieldnames) -> None:
            self.csv_file = csv_file

        def writeheader(self) -> None:
            self.csv_file.write("partial output")
            raise OSError("simulated write failure")

        def writerows(self, records) -> None:
            raise AssertionError("writerows should not be called")

    monkeypatch.setattr(csv, "DictWriter", FailingWriter)

    with pytest.raises(OSError, match="simulated write failure"):
        write_csv(file_path, ["name"], [{"name": "Alex"}])

    assert not file_path.exists()


def test_write_csv_does_not_mutate_headers_or_records(tmp_path) -> None:
    file_path = tmp_path / "output.csv"
    headers = ["name", "email"]
    first_record = {"name": "Alex", "email": "alex@example.com"}
    records = [first_record]
    original_headers = list(headers)
    original_records = [dict(record) for record in records]

    write_csv(file_path, headers, records)

    assert headers == original_headers
    assert records == original_records
    assert records[0] is first_record


def test_write_csv_does_not_create_output_directories(tmp_path) -> None:
    file_path = tmp_path / "missing" / "output.csv"

    with pytest.raises(FileNotFoundError):
        write_csv(file_path, ["name"], [])

    assert not file_path.parent.exists()

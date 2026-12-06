import csv
from pathlib import Path

import pytest

import main as cli


def _write_input(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def test_dry_run_displays_report_and_creates_no_outputs(
    tmp_path, capsys
) -> None:
    input_path = tmp_path / "customers.csv"
    original_content = "name,email\n  Alex  ,ALEX@example.com\n"
    _write_input(input_path, original_content)

    exit_code = cli.main([str(input_path)])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "CSV Validation Report" in captured.out
    assert "Total records checked: 1" in captured.out
    assert "Dry run" in captured.out
    assert input_path.read_text(encoding="utf-8") == original_content
    assert not (tmp_path / "customers_cleaned.csv").exists()
    assert not (tmp_path / "customers_report.txt").exists()


def test_execute_creates_cleaned_csv_and_report(tmp_path) -> None:
    input_path = tmp_path / "customers.csv"
    _write_input(input_path, "name,email\n Alex ,ALEX@example.com\n")

    exit_code = cli.main([str(input_path), "--execute"])

    cleaned_path = tmp_path / "customers_cleaned.csv"
    report_path = tmp_path / "customers_report.txt"
    assert exit_code == 0
    assert cleaned_path.exists()
    assert report_path.exists()
    with cleaned_path.open(encoding="utf-8", newline="") as cleaned_file:
        assert list(csv.reader(cleaned_file)) == [
            ["name", "email"],
            ["Alex", "alex@example.com"],
        ]
    assert "Total records checked: 1" in report_path.read_text(encoding="utf-8")


def test_execute_preserves_input_file(tmp_path) -> None:
    input_path = tmp_path / "customers.csv"
    original_content = "name,email\n Alex ,ALEX@example.com\n"
    _write_input(input_path, original_content)

    assert cli.main([str(input_path), "--execute"]) == 0

    assert input_path.read_text(encoding="utf-8") == original_content


def test_execute_preserves_duplicate_records(tmp_path) -> None:
    input_path = tmp_path / "customers.csv"
    _write_input(
        input_path,
        "name,email\nAlex,ALEX@example.com\nAlex,ALEX@example.com\n",
    )

    assert cli.main([str(input_path), "--execute"]) == 0

    with (tmp_path / "customers_cleaned.csv").open(
        encoding="utf-8", newline=""
    ) as cleaned_file:
        assert list(csv.reader(cleaned_file)) == [
            ["name", "email"],
            ["Alex", "alex@example.com"],
            ["Alex", "alex@example.com"],
        ]


def test_execute_preserves_header_order_and_capitalization(tmp_path) -> None:
    input_path = tmp_path / "customers.csv"
    _write_input(input_path, "LastName,Email,FirstName\nSmith,A@EXAMPLE.COM,Alex\n")

    assert cli.main([str(input_path), "--execute"]) == 0

    with (tmp_path / "customers_cleaned.csv").open(
        encoding="utf-8", newline=""
    ) as cleaned_file:
        assert next(csv.reader(cleaned_file)) == ["LastName", "Email", "FirstName"]


@pytest.mark.parametrize(
    "existing_name",
    ["customers_cleaned.csv", "customers_report.txt"],
)
def test_execute_protects_existing_output_files(tmp_path, capsys, existing_name) -> None:
    input_path = tmp_path / "customers.csv"
    _write_input(input_path, "name,email\nAlex,alex@example.com\n")
    existing_path = tmp_path / existing_name
    existing_path.write_text("keep this file", encoding="utf-8")

    exit_code = cli.main([str(input_path), "--execute"])

    captured = capsys.readouterr()
    assert exit_code != 0
    assert "already exists" in captured.err
    assert existing_path.read_text(encoding="utf-8") == "keep this file"
    other_name = (
        "customers_report.txt"
        if existing_name == "customers_cleaned.csv"
        else "customers_cleaned.csv"
    )
    assert not (tmp_path / other_name).exists()


def test_execute_removes_new_cleaned_file_if_report_creation_fails(
    tmp_path, capsys, monkeypatch
) -> None:
    input_path = tmp_path / "customers.csv"
    _write_input(input_path, "name,email\nAlex,alex@example.com\n")
    report_path = tmp_path / "customers_report.txt"
    real_open = open

    def fail_report_open(file, *args, **kwargs):
        if Path(file) == report_path:
            raise PermissionError("report destination is unavailable")
        return real_open(file, *args, **kwargs)

    monkeypatch.setattr(cli, "open", fail_report_open, raising=False)

    exit_code = cli.main([str(input_path), "--execute"])

    captured = capsys.readouterr()
    assert exit_code != 0
    assert "Error creating output files" in captured.err
    assert not (tmp_path / "customers_cleaned.csv").exists()
    assert not report_path.exists()


def test_missing_input_file_returns_error_without_traceback(tmp_path, capsys) -> None:
    exit_code = cli.main([str(tmp_path / "missing.csv")])

    captured = capsys.readouterr()
    assert exit_code != 0
    assert "Error processing input file" in captured.err
    assert "Traceback" not in captured.err


def test_invalid_csv_returns_error_without_traceback(tmp_path, capsys) -> None:
    input_path = tmp_path / "invalid.csv"
    _write_input(input_path, "name,,email\nAlex,ignored,alex@example.com\n")

    exit_code = cli.main([str(input_path)])

    captured = capsys.readouterr()
    assert exit_code != 0
    assert "blank header" in captured.err
    assert "Traceback" not in captured.err


def test_cli_requires_input_argument(capsys) -> None:
    with pytest.raises(SystemExit) as error:
        cli.main([])

    captured = capsys.readouterr()
    assert error.value.code == 2
    assert "usage:" in captured.err

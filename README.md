# CSV Data Cleaner & Validator

A lightweight Python command-line tool for cleaning and validating messy CSV files using Python's standard library.

The tool trims unnecessary whitespace, normalizes email addresses, identifies missing values, detects duplicate records, and validates basic email syntax. It generates a cleaned CSV file and a human-readable validation report without modifying the original input.

## Features

- **Whitespace cleaning:** Removes leading and trailing whitespace from string values.
- **Email normalization:** Trims and converts email addresses to lowercase.
- **Missing-value detection:** Identifies missing and empty values.
- **Email validation:** Checks basic email syntax without verifying whether an address actually exists.
- **Duplicate detection:** Identifies exact duplicate records in the cleaned data while preserving them in the output.
- **Validation report:** Summarizes detected issues by category and location.
- **Safe file handling:** Never modifies the original input or overwrites existing output files.
- **Dry-run by default:** Preview the validation results before creating output files.
- **Standard library only:** No third-party runtime dependencies.

## Project Structure

```text
CSV Data Cleaner & Validator/
├── tests/
│   ├── test_cleaner.py
│   ├── test_csv_handler.py
│   ├── test_main.py
│   ├── test_reporter.py
│   └── test_validator.py
├── sample_data/
│   └── messy_customers.csv
├── cleaner.py
├── csv_handler.py
├── main.py
├── reporter.py
├── validator.py
├── .gitignore
└── README.md
```

## Requirements

- Python 3.13 or newer
- Windows, macOS, or Linux

The application uses only Python's standard library at runtime.

## Usage

Clone the repository:

```bash
git clone <[CSV-Data-Cleaner-Validator](https://github.com/Shreyansh063/CSV-Data-Cleaner-Validator.git)>
cd <CSV-Data-Cleaner-Validator>
```

### 1. Preview validation results

Run the application without `--execute`:

```bash
python main.py "sample_data/messy_customers.csv"
```

This performs cleaning and validation in memory and displays the report without creating output files.

### 2. Generate output files

Run:

```bash
python main.py "sample_data/messy_customers.csv" --execute
```

This generates two files alongside the input CSV:

- `messy_customers_cleaned.csv`
- `messy_customers_report.txt`

Existing output files are not overwritten.

## Example Validation Report

```text
CSV Validation Report
Total records checked: 13
Total validation issues: 6
Overall status: INVALID
Missing columns: None
Duplicate row numbers: 13
Issues by code:
  duplicate_row (1)
    - row 13: This row exactly duplicates an earlier row.
  invalid_email (1)
    - row 5, column 'email': Value in column 'email' is not a valid email address.
  missing_value (4)
    - row 3, column 'phone': Value in column 'phone' is missing or empty.
    - row 6, column 'email': Value in column 'email' is missing or empty.
    - row 7, column 'city': Value in column 'city' is missing or empty.
    - row 7, column 'phone': Value in column 'phone' is missing or empty.
```

## Running Tests

Install the development dependencies:

```bash
python -m pip install pytest ruff
```

Run the test suite:

```bash
python -m pytest -q
```

Run Ruff:

```bash
ruff check .
```

## Important Notes

- The original CSV file is never modified.
- Missing values are reported, not automatically filled.
- Invalid email addresses are reported, not removed.
- Duplicate records are reported, not deleted.
- Email validation checks syntax only; it does not verify mailbox existence.
- The tool does not use pandas or other third-party runtime libraries.

## Technology

- Python
- CSV module
- argparse
- pathlib
- pytest
- Ruff

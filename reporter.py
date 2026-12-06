"""Text reporting helpers for CSV validation results."""

from validator import ValidationIssue, ValidationResult


def generate_report(result: ValidationResult) -> str:
    """Return a readable text summary of a CSV validation result."""
    issues_by_code: dict[str, list[ValidationIssue]] = {}
    for issue in result.issues:
        issues_by_code.setdefault(issue.code, []).append(issue)

    missing_columns = ", ".join(result.missing_columns) or "None"
    duplicate_rows = ", ".join(map(str, result.duplicate_rows)) or "None"
    lines = [
        "CSV Validation Report",
        f"Total records checked: {result.records_checked}",
        f"Total validation issues: {len(result.issues)}",
        f"Overall status: {'VALID' if result.is_valid else 'INVALID'}",
        f"Missing columns: {missing_columns}",
        f"Duplicate row numbers: {duplicate_rows}",
        "Issues by code:",
    ]

    if not issues_by_code:
        lines.append("  None")
    else:
        for code in sorted(issues_by_code):
            code_issues = issues_by_code[code]
            lines.append(f"  {code} ({len(code_issues)})")
            for issue in code_issues:
                location: list[str] = []
                if issue.row_number is not None:
                    location.append(f"row {issue.row_number}")
                if issue.column is not None:
                    location.append(f"column {issue.column!r}")
                prefix = f"{', '.join(location)}: " if location else ""
                lines.append(f"    - {prefix}{issue.message}")

    return "\n".join(lines)

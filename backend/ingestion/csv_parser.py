from __future__ import annotations

import csv
import io
from pathlib import Path


# Column order from the schema (section 6). Every record has all of these keys.
# This module does not import anything from the validation package, so the parser
# works on its own, wherever it is run from.
COLUMNS: tuple[str, ...] = (
    "transaction_id",
    "transaction_date",
    "type",
    "amount",
    "currency",
    "category",
    "description",
    "counterparty",
    "payment_method",
)

# Required columns from the schema (section 4). A test checks that this list stays
# the same as REQUIRED_FIELDS in validation/required_fields.py (OFL-019).
REQUIRED_COLUMNS: tuple[str, ...] = (
    "transaction_id",
    "transaction_date",
    "type",
    "amount",
    "currency",
    "category",
)
OPTIONAL_COLUMNS: tuple[str, ...] = tuple(c for c in COLUMNS if c not in REQUIRED_COLUMNS)

Record = dict  # one parsed row: column name -> text, or None for empty optional values


class CsvParseError(Exception):
    """Raised when a file cannot be read or is structurally invalid."""


def parse_csv(path) -> list[Record]:
    """Read the CSV file at `path` and return its records."""
    try:
        data = Path(path).read_bytes()
    except OSError as error:
        raise CsvParseError(f"Could not read the file {str(path)!r}: {error.strerror or error}") from error
    return parse_csv_bytes(data)


def parse_csv_bytes(data: bytes) -> list[Record]:
    """Parse CSV content that is already in memory (for example an uploaded file)."""
    try:
        # utf-8-sig also accepts files saved by Excel, which start with a BOM mark
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise CsvParseError("The file is not valid UTF-8 text.") from error
    return _parse_text(text)


def _parse_text(text: str) -> list[Record]:
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    header = None
    records: list[Record] = []

    try:
        for row in reader:
            # skip blank lines
            if not row or (len(row) == 1 and not row[0].strip()):
                continue
            if header is None:
                header = _check_header(row)
                continue
            records.append(_make_record(row, header, reader.line_num))
    except csv.Error as error:
        raise CsvParseError(
            f"The file is not valid CSV (near line {reader.line_num}): {error}"
        ) from error

    if header is None:
        raise CsvParseError("The file is empty: no header row was found.")
    return records


def _check_header(row: list[str]) -> list[str]:
    """Check the header row and return the trimmed column names."""
    header = [name.strip() for name in row]

    repeated = sorted({name for name in header if header.count(name) > 1})
    if repeated:
        raise CsvParseError(f"The header repeats these columns: {', '.join(map(repr, repeated))}.")

    missing = [name for name in REQUIRED_COLUMNS if name not in header]
    if missing:
        raise CsvParseError(f"The file is missing required columns: {', '.join(missing)}.")

    unknown = [name for name in header if name not in COLUMNS]
    if unknown:
        raise CsvParseError(f"The file has unknown columns: {', '.join(map(repr, unknown))}.")

    return header


def _make_record(row: list[str], header: list[str], line_number: int) -> Record:
    """Turn one row of text into a record with every schema column."""
    if len(row) != len(header):
        raise CsvParseError(
            f"Line {line_number}: expected {len(header)} values but found {len(row)}."
        )

    values = {name: value.strip() for name, value in zip(header, row)}
    record: Record = {}
    for column in COLUMNS:
        value = values.get(column)  # None if an optional column is not in the file
        if column in OPTIONAL_COLUMNS and not value:
            value = None
        record[column] = value
    return record

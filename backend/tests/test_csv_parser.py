"""Tests for the CSV parser (OFL-018)."""

from pathlib import Path

import pytest

from ingestion.csv_parser import COLUMNS, REQUIRED_COLUMNS, CsvParseError, parse_csv, parse_csv_bytes
from validation.required_fields import REQUIRED_FIELDS, MissingFieldError, validate_required_fields

SAMPLE_FILE = Path(__file__).resolve().parents[2] / "docs" / "OFL-010" / "sample_transactions.csv"

HEADER = ",".join(COLUMNS)
ROW = "EXP-000001,2026-03-15,expense,89.99,USD,software,Monthly SaaS license,Notion,card"


def write(tmp_path, text, name="transactions.csv"):
    path = tmp_path / name
    path.write_bytes(text.encode("utf-8") if isinstance(text, str) else text)
    return path


# ---------- the sample file (acceptance criterion) ----------

def test_sample_file_is_parsed_into_records_with_expected_fields():
    records = parse_csv(SAMPLE_FILE)
    assert len(records) == 24
    assert all(list(record) == list(COLUMNS) for record in records)
    assert records[0]["transaction_id"] == "REV0001"
    assert records[0]["transaction_date"] == "2022-02-21"
    assert records[0]["type"] == "revenue"
    assert records[0]["amount"] == "1968.93"
    assert records[0]["currency"] == "USD"
    assert records[0]["category"] == "product_sales"


def test_sample_file_passes_the_required_field_validator():
    assert validate_required_fields(parse_csv(SAMPLE_FILE)) == []


def test_parse_csv_bytes_matches_parse_csv():
    assert parse_csv_bytes(SAMPLE_FILE.read_bytes()) == parse_csv(SAMPLE_FILE)


def test_required_columns_match_the_validator():
    # the parser keeps its own copy of the list, so check it stays in sync
    assert tuple(REQUIRED_COLUMNS) == tuple(REQUIRED_FIELDS)


# ---------- values ----------

def test_values_stay_as_text():
    record = parse_csv_bytes(f"{HEADER}\n{ROW}\n".encode())[0]
    assert record["amount"] == "89.99"
    assert isinstance(record["amount"], str)


def test_whitespace_is_trimmed_from_header_and_values():
    text = (
        "transaction_id, transaction_date, type, amount, currency, category, "
        "description, counterparty, payment_method\n"
        "REV-000001, 2026-03-14, revenue, 1250.00, USD, services, "
        "Consulting invoice, Acme Corp, bank_transfer\n"
    )
    record = parse_csv_bytes(text.encode())[0]
    assert record["transaction_date"] == "2026-03-14"
    assert record["counterparty"] == "Acme Corp"
    assert record["payment_method"] == "bank_transfer"


def test_empty_optional_values_become_none():
    row = "EXP-000001,2026-03-15,expense,89.99,USD,software,,  ,"
    record = parse_csv_bytes(f"{HEADER}\n{row}\n".encode())[0]
    assert record["description"] is None
    assert record["counterparty"] is None
    assert record["payment_method"] is None


def test_empty_required_value_stays_empty_so_the_validator_reports_it():
    row = "EXP-000001,2026-03-15,expense,,USD,software,,,"
    records = parse_csv_bytes(f"{HEADER}\n{row}\n".encode())
    assert records[0]["amount"] == ""
    assert validate_required_fields(records) == [MissingFieldError(row=1, field="amount")]


def test_missing_optional_column_is_allowed_and_filled_with_none():
    text = "transaction_id,transaction_date,type,amount,currency,category\nEXP-1,2026-03-15,expense,5.00,USD,rent\n"
    record = parse_csv_bytes(text.encode())[0]
    assert list(record) == list(COLUMNS)
    assert record["description"] is None


def test_columns_are_matched_by_name_not_position():
    text = "category,amount,currency,type,transaction_date,transaction_id\nrent,5.00,USD,expense,2026-03-15,EXP-1\n"
    record = parse_csv_bytes(text.encode())[0]
    assert record["transaction_id"] == "EXP-1"
    assert record["category"] == "rent"
    assert list(record) == list(COLUMNS)


# ---------- file layout ----------

@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_unix_and_windows_line_endings(newline):
    text = newline.join([HEADER, ROW, ROW.replace("000001", "000002")]) + newline
    assert len(parse_csv_bytes(text.encode())) == 2


def test_last_row_without_trailing_newline():
    assert len(parse_csv_bytes(f"{HEADER}\n{ROW}".encode())) == 1


def test_utf8_bom_from_excel_is_accepted():
    data = b"\xef\xbb\xbf" + f"{HEADER}\n{ROW}\n".encode()
    assert parse_csv_bytes(data)[0]["transaction_id"] == "EXP-000001"


def test_blank_lines_are_skipped():
    assert len(parse_csv_bytes(f"{HEADER}\n\n{ROW}\n   \n".encode())) == 1


def test_quoted_value_with_comma_and_line_break():
    row = 'EXP-1,2026-03-15,expense,5.00,USD,rent,"Rent, March\nsecond line",,'
    record = parse_csv_bytes(f"{HEADER}\n{row}\n".encode())[0]
    assert record["description"] == "Rent, March\nsecond line"


def test_header_only_file_gives_no_records():
    assert parse_csv_bytes(f"{HEADER}\n".encode()) == []


# ---------- unreadable or invalid input ----------

def test_missing_file_is_reported(tmp_path):
    with pytest.raises(CsvParseError, match="Could not read the file"):
        parse_csv(tmp_path / "does_not_exist.csv")


def test_directory_instead_of_file_is_reported(tmp_path):
    with pytest.raises(CsvParseError, match="Could not read the file"):
        parse_csv(tmp_path)


def test_file_that_is_not_utf8_is_reported():
    with pytest.raises(CsvParseError, match="UTF-8"):
        parse_csv_bytes(b"\xff\xfe\x00\x01 not text")


@pytest.mark.parametrize("content", [b"", b"\n\n", b"   \n"])
def test_empty_file_is_reported(content):
    with pytest.raises(CsvParseError, match="empty"):
        parse_csv_bytes(content)


def test_missing_required_column_rejects_the_file():
    text = "transaction_id,transaction_date,type,amount,currency\nEXP-1,2026-03-15,expense,5.00,USD\n"
    with pytest.raises(CsvParseError, match="missing required columns: category"):
        parse_csv_bytes(text.encode())


def test_unknown_column_rejects_the_file():
    with pytest.raises(CsvParseError, match="unknown columns: 'notes'"):
        parse_csv_bytes(f"{HEADER},notes\n{ROW},hello\n".encode())


def test_repeated_column_rejects_the_file():
    with pytest.raises(CsvParseError, match="repeats"):
        parse_csv_bytes(f"{HEADER},amount\n{ROW},1.00\n".encode())


def test_row_with_too_few_values_names_the_line():
    short = "EXP-2,2026-03-16,expense,5.00"
    with pytest.raises(CsvParseError, match=r"Line 3: expected 9 values but found 4"):
        parse_csv_bytes(f"{HEADER}\n{ROW}\n{short}\n".encode())


def test_row_with_too_many_values_names_the_line():
    with pytest.raises(CsvParseError, match=r"Line 2: expected 9 values but found 10"):
        parse_csv_bytes(f"{HEADER}\n{ROW},extra\n".encode())


def test_unterminated_quote_is_reported():
    bad = 'EXP-1,2026-03-15,expense,5.00,USD,rent,"never closed,,'
    with pytest.raises(CsvParseError, match="not valid CSV"):
        parse_csv_bytes(f"{HEADER}\n{bad}\n".encode())

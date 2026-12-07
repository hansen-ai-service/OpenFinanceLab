"""Tests for required-field validation (OFL-019)."""

import copy

import pytest

from validation.required_fields import (
    REQUIRED_FIELDS,
    MissingFieldError,
    validate_required_fields,
)


def _valid_record() -> dict[str, object]:
    """Return a complete, valid transaction record."""
    return {
        "transaction_id": "REV-000001",
        "transaction_date": "2026-03-14",
        "type": "revenue",
        "amount": "1250.00",
        "currency": "USD",
        "category": "services",
        "description": "Consulting invoice",
        "counterparty": "Acme Corp",
        "payment_method": "bank_transfer",
    }


def test_valid_record_returns_no_errors() -> None:
    record = _valid_record()

    assert validate_required_fields([record]) == []


def test_empty_records_list_returns_empty_list() -> None:
    assert validate_required_fields([]) == []


@pytest.mark.parametrize("field", REQUIRED_FIELDS)
def test_empty_string_required_field_is_reported(field: str) -> None:
    record = _valid_record()
    record[field] = ""

    assert validate_required_fields([record]) == [
        MissingFieldError(row=1, field=field)
    ]


@pytest.mark.parametrize("field", REQUIRED_FIELDS)
def test_whitespace_only_required_field_is_reported(field: str) -> None:
    record = _valid_record()
    record[field] = "   "

    assert validate_required_fields([record]) == [
        MissingFieldError(row=1, field=field)
    ]


@pytest.mark.parametrize("field", REQUIRED_FIELDS)
def test_none_required_field_is_reported(field: str) -> None:
    record = _valid_record()
    record[field] = None

    assert validate_required_fields([record]) == [
        MissingFieldError(row=1, field=field)
    ]


@pytest.mark.parametrize("field", REQUIRED_FIELDS)
def test_absent_required_key_is_reported(field: str) -> None:
    record = _valid_record()
    del record[field]

    assert validate_required_fields([record]) == [
        MissingFieldError(row=1, field=field)
    ]


def test_multiple_missing_fields_in_row_reported_in_required_order() -> None:
    record = {
        "category": "",
        "transaction_id": "REV-000001",
        "currency": None,
        "amount": "   ",
    }

    assert validate_required_fields([record]) == [
        MissingFieldError(row=1, field="transaction_date"),
        MissingFieldError(row=1, field="type"),
        MissingFieldError(row=1, field="amount"),
        MissingFieldError(row=1, field="currency"),
        MissingFieldError(row=1, field="category"),
    ]


def test_multiple_rows_report_one_based_row_numbers_for_invalid_rows_only() -> None:
    row_1 = _valid_record()
    row_2 = _valid_record()
    row_2["amount"] = ""
    row_3 = _valid_record()
    row_4 = _valid_record()
    row_4["currency"] = None
    del row_4["transaction_id"]

    assert validate_required_fields([row_1, row_2, row_3, row_4]) == [
        MissingFieldError(row=2, field="amount"),
        MissingFieldError(row=4, field="transaction_id"),
        MissingFieldError(row=4, field="currency"),
    ]


def test_non_string_value_like_zero_counts_as_present() -> None:
    record = _valid_record()
    record["amount"] = 0

    assert validate_required_fields([record]) == []


def test_empty_optional_fields_do_not_produce_errors() -> None:
    record = _valid_record()
    record["description"] = ""
    record["counterparty"] = "   "
    record["payment_method"] = None

    assert validate_required_fields([record]) == []


def test_validator_does_not_modify_input_records() -> None:
    records = [
        {
            "transaction_id": " REV-000001 ",
            "transaction_date": " 2026-03-14 ",
            "type": "revenue",
            "amount": "  ",
            "currency": None,
            "category": "services",
        }
    ]
    snapshot = copy.deepcopy(records)

    validate_required_fields(records)

    assert records == snapshot

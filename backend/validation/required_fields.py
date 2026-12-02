"""Required-field validation for transaction records (OFL-019)."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

REQUIRED_FIELDS: tuple[str, ...] = (
    "transaction_id",
    "transaction_date",
    "type",
    "amount",
    "currency",
    "category",
)


@dataclass(frozen=True)
class MissingFieldError:
    """Represents a single missing required field on a given 1-based row."""

    row: int
    field: str


def _is_missing(record: Mapping[str, Any], field: str) -> bool:
    """Return True if field is absent, None, or empty/whitespace-only text."""
    if field not in record:
        return True
    value = record[field]
    if value is None:
        return True
    if isinstance(value, str) and not value.strip():
        return True
    return False


def validate_required_fields(
    records: Iterable[Mapping[str, Any]],
) -> list[MissingFieldError]:
    """Check all records for missing required fields.

    Returns errors ordered by 1-based row index and then by REQUIRED_FIELDS.
    Input records are not modified.
    """
    errors: list[MissingFieldError] = []
    for row, record in enumerate(records, start=1):
        for field in REQUIRED_FIELDS:
            if _is_missing(record, field):
                errors.append(MissingFieldError(row=row, field=field))
    return errors

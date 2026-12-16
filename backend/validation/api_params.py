from __future__ import annotations

import re
from dataclasses import dataclass

MIN_YEAR = 2000
MAX_YEAR = 2100
MAX_RANGE_MONTHS = 120

# [0-9] and fullmatch are used on purpose: \d would also accept digits from other
# alphabets, and $ would accept a trailing newline.
_MONTH_PATTERN = re.compile(r"([0-9]{4})-(0[1-9]|1[0-2])")

MONTHLY_METRICS_PARAMS = ("start_month", "end_month")
SUMMARY_PARAMS: tuple[str, ...] = ()


class ApiValidationError(Exception):
    """A request cannot be processed. Maps to an HTTP 400 response."""

    status_code = 400

    def __init__(self, code: str, message: str, field: str | None = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.field = field

    def to_dict(self) -> dict:
        """The error body in the format from the API response specification."""
        return {"error": {"code": self.code, "message": self.message, "field": self.field}}


@dataclass(frozen=True)
class MonthlyMetricsParams:
    """Checked parameters of the monthly metrics endpoint (None means not given)."""

    start_month: str | None
    end_month: str | None


def reject_unknown_params(items, allowed) -> None:
    """Reject any parameter name that is not in `allowed`."""
    for name, _ in items:
        if name not in allowed:
            shown = name if len(name) <= 40 else name[:40] + "..."
            if allowed:
                message = f"{shown} is not a supported parameter. Supported parameters: {', '.join(allowed)}."
            else:
                message = f"{shown} is not a supported parameter. This endpoint does not accept parameters."
            raise ApiValidationError("unknown_parameter", message, shown)


def single_value(items, name: str) -> str | None:
    """Return the value of a parameter, or None if it was not given."""
    values = [value for key, value in items if key == name]
    if len(values) > 1:
        raise ApiValidationError("invalid_parameter", f"{name} must be given only once.", name)
    return values[0] if values else None


def parse_month(value: str, field: str) -> str:
    """Check one month value and return it unchanged."""
    if value == "":
        raise ApiValidationError("invalid_parameter", f"{field} must not be empty.", field)
    match = _MONTH_PATTERN.fullmatch(value)
    if not match:
        raise ApiValidationError(
            "invalid_parameter", f"{field} must be in YYYY-MM format (for example 2026-01).", field
        )
    if not MIN_YEAR <= int(match.group(1)) <= MAX_YEAR:
        raise ApiValidationError(
            "invalid_parameter", f"{field} must be a year from {MIN_YEAR} to {MAX_YEAR}.", field
        )
    return value


def month_number(month: str) -> int:
    """Count months from year 0, so two months can be compared and subtracted."""
    return int(month[:4]) * 12 + int(month[5:7]) - 1


def parse_monthly_metrics_params(items) -> MonthlyMetricsParams:
    """Check the query parameters of GET /api/v1/metrics/monthly.

    `items` is a list of (name, value) pairs, such as request.query_params.multi_items().
    """
    items = list(items)
    reject_unknown_params(items, MONTHLY_METRICS_PARAMS)

    start = single_value(items, "start_month")
    end = single_value(items, "end_month")
    if start is not None:
        parse_month(start, "start_month")
    if end is not None:
        parse_month(end, "end_month")

    if start is not None and end is not None:
        months = month_number(end) - month_number(start) + 1
        if months < 1:
            raise ApiValidationError(
                "invalid_range", "start_month must not be later than end_month.", "start_month"
            )
        if months > MAX_RANGE_MONTHS:
            raise ApiValidationError(
                "invalid_range",
                f"The requested range must not be longer than {MAX_RANGE_MONTHS} months.",
                "end_month",
            )
    return MonthlyMetricsParams(start_month=start, end_month=end)


def parse_summary_params(items) -> None:
    """Check GET /api/v1/summary, which accepts no parameters."""
    reject_unknown_params(list(items), SUMMARY_PARAMS)

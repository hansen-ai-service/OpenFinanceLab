"""Tests for the API parameter validation (OFL-046), without a web framework."""

import pytest

from validation.api_params import (MAX_RANGE_MONTHS, ApiValidationError,
                                   MonthlyMetricsParams, month_number,
                                   parse_month, parse_monthly_metrics_params,
                                   parse_summary_params)


def check(items):
    return parse_monthly_metrics_params(items)


def error_of(items, parser=check):
    with pytest.raises(ApiValidationError) as info:
        parser(items)
    return info.value


# ---------- valid requests ----------

def test_no_parameters_is_valid():
    assert check([]) == MonthlyMetricsParams(None, None)


def test_only_start_month_is_valid():
    assert check([("start_month", "2026-01")]) == MonthlyMetricsParams("2026-01", None)


def test_only_end_month_is_valid():
    assert check([("end_month", "2026-03")]) == MonthlyMetricsParams(None, "2026-03")


def test_both_months_in_any_order_are_valid():
    expected = MonthlyMetricsParams("2026-01", "2026-03")
    assert check([("start_month", "2026-01"), ("end_month", "2026-03")]) == expected
    assert check([("end_month", "2026-03"), ("start_month", "2026-01")]) == expected


def test_start_and_end_in_the_same_month_is_valid():
    assert check([("start_month", "2026-05"), ("end_month", "2026-05")]).start_month == "2026-05"


def test_range_of_exactly_the_maximum_length_is_valid():
    # 120 months: 2020-01 to 2029-12
    assert month_number("2029-12") - month_number("2020-01") + 1 == MAX_RANGE_MONTHS
    check([("start_month", "2020-01"), ("end_month", "2029-12")])


@pytest.mark.parametrize("month", ["2000-01", "2100-12", "2026-01", "2026-12"])
def test_month_boundaries_are_valid(month):
    assert parse_month(month, "start_month") == month


def test_summary_without_parameters_is_valid():
    assert parse_summary_params([]) is None


# ---------- malformed months ----------

@pytest.mark.parametrize("value", [
    "2026-1", "2026-13", "2026-00", "26-01", "2026/01", "202601", "2026-01-15",
    " 2026-01", "2026-01 ", "2026-01\n", "January", "2026-1a", "+2026-01", "-2026-01",
    "2026-001", "20260-1", "٢٠٢٦-٠١",  # the last one uses Arabic-Indic digits
])
def test_badly_formatted_month_is_rejected(value):
    error = error_of([("start_month", value)])
    assert error.code == "invalid_parameter"
    assert error.field == "start_month"
    assert "YYYY-MM" in error.message


def test_empty_value_has_its_own_message():
    error = error_of([("end_month", "")])
    assert (error.code, error.field) == ("invalid_parameter", "end_month")
    assert error.message == "end_month must not be empty."


@pytest.mark.parametrize("value", ["1999-12", "2101-01", "0001-01", "9999-12"])
def test_year_outside_the_allowed_range_is_rejected(value):
    error = error_of([("start_month", value)])
    assert error.code == "invalid_parameter"
    assert "2000 to 2100" in error.message


def test_error_names_the_field_that_is_wrong():
    error = error_of([("start_month", "2026-01"), ("end_month", "bad")])
    assert error.field == "end_month"


def test_start_month_is_checked_before_end_month():
    error = error_of([("end_month", "bad"), ("start_month", "also-bad")])
    assert error.field == "start_month"


# ---------- repeated and unsupported parameters ----------

def test_repeated_parameter_is_rejected():
    error = error_of([("start_month", "2026-01"), ("start_month", "2026-02")])
    assert (error.code, error.field) == ("invalid_parameter", "start_month")
    assert "only once" in error.message


def test_unknown_parameter_is_rejected_and_named():
    error = error_of([("start_month", "2026-01"), ("limit", "10")])
    assert (error.code, error.field) == ("unknown_parameter", "limit")
    assert "start_month, end_month" in error.message


def test_parameter_names_are_case_sensitive():
    assert error_of([("Start_Month", "2026-01")]).code == "unknown_parameter"


def test_unknown_parameter_is_reported_before_value_errors():
    assert error_of([("start_month", "bad"), ("x", "1")]).code == "unknown_parameter"


def test_very_long_unknown_parameter_name_is_shortened_in_the_message():
    error = error_of([("a" * 500, "1")])
    assert len(error.message) < 200


def test_summary_rejects_any_parameter():
    error = error_of([("start_month", "2026-01")], parser=parse_summary_params)
    assert (error.code, error.field) == ("unknown_parameter", "start_month")
    assert "does not accept parameters" in error.message


# ---------- ranges ----------

def test_start_after_end_is_rejected():
    error = error_of([("start_month", "2026-06"), ("end_month", "2026-01")])
    assert error.code == "invalid_range"
    assert error.field == "start_month"
    assert error.message == "start_month must not be later than end_month."


def test_start_after_end_across_years_is_rejected():
    assert error_of([("start_month", "2027-01"), ("end_month", "2026-12")]).code == "invalid_range"


def test_range_longer_than_the_maximum_is_rejected():
    error = error_of([("start_month", "2020-01"), ("end_month", "2030-01")])  # 121 months
    assert error.code == "invalid_range"
    assert error.field == "end_month"
    assert str(MAX_RANGE_MONTHS) in error.message


def test_widest_possible_request_is_rejected_instead_of_building_a_huge_response():
    error = error_of([("start_month", "2000-01"), ("end_month", "2100-12")])
    assert error.code == "invalid_range"


# ---------- error format ----------

def test_error_body_matches_the_api_specification():
    error = error_of([("start_month", "2026-1")])
    assert error.to_dict() == {
        "error": {
            "code": "invalid_parameter",
            "message": "start_month must be in YYYY-MM format (for example 2026-01).",
            "field": "start_month",
        }
    }
    assert error.status_code == 400


def test_valid_input_is_never_modified():
    items = [("start_month", "2026-01"), ("end_month", "2026-03")]
    before = list(items)
    check(items)
    assert items == before

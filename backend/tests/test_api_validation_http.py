"""HTTP-level tests for the API input validation (OFL-046).

A small throwaway app is built here to show what a client receives. The real
endpoints (OFL-044 and OFL-045) will use the same dependencies.
"""

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from validation.api_params import MonthlyMetricsParams
from validation.fastapi_support import (monthly_metrics_params,
                                        register_error_handlers, summary_params)


@pytest.fixture()
def client():
    app = FastAPI()
    register_error_handlers(app)

    @app.get("/api/v1/metrics/monthly")
    def monthly(params: MonthlyMetricsParams = Depends(monthly_metrics_params)):
        return {"start_month": params.start_month, "end_month": params.end_month}

    @app.get("/api/v1/summary", dependencies=[Depends(summary_params)])
    def summary():
        return {"ok": True}

    return TestClient(app)


def assert_error(response, code, field):
    assert response.status_code == 400
    assert response.headers["content-type"] == "application/json"
    body = response.json()
    assert list(body) == ["error"]
    assert set(body["error"]) == {"code", "message", "field"}
    assert body["error"]["code"] == code
    assert body["error"]["field"] == field
    assert body["error"]["message"]


def test_valid_request_reaches_the_endpoint(client):
    response = client.get("/api/v1/metrics/monthly?start_month=2026-01&end_month=2026-03")
    assert response.status_code == 200
    assert response.json() == {"start_month": "2026-01", "end_month": "2026-03"}


def test_request_without_parameters_reaches_the_endpoint(client):
    assert client.get("/api/v1/metrics/monthly").json() == {"start_month": None, "end_month": None}
    assert client.get("/api/v1/summary").json() == {"ok": True}


def test_bad_month_format_gets_a_400_with_the_documented_body(client):
    response = client.get("/api/v1/metrics/monthly?start_month=2026-1")
    assert_error(response, "invalid_parameter", "start_month")
    assert response.json()["error"]["message"] == "start_month must be in YYYY-MM format (for example 2026-01)."


def test_start_after_end_gets_a_400(client):
    response = client.get("/api/v1/metrics/monthly?start_month=2026-06&end_month=2026-01")
    assert_error(response, "invalid_range", "start_month")


def test_empty_value_gets_a_400(client):
    assert_error(client.get("/api/v1/metrics/monthly?end_month="), "invalid_parameter", "end_month")


def test_repeated_parameter_gets_a_400(client):
    response = client.get("/api/v1/metrics/monthly?start_month=2026-01&start_month=2026-02")
    assert_error(response, "invalid_parameter", "start_month")


def test_unknown_parameter_gets_a_400(client):
    assert_error(client.get("/api/v1/metrics/monthly?limit=10"), "unknown_parameter", "limit")


def test_summary_rejects_parameters(client):
    assert_error(client.get("/api/v1/summary?start_month=2026-01"), "unknown_parameter", "start_month")


def test_encoded_space_in_a_month_is_rejected(client):
    assert_error(client.get("/api/v1/metrics/monthly?start_month=%202026-01"), "invalid_parameter", "start_month")


def test_oversized_range_gets_a_400(client):
    response = client.get("/api/v1/metrics/monthly?start_month=2000-01&end_month=2100-12")
    assert_error(response, "invalid_range", "end_month")

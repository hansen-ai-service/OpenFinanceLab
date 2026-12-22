"""FastAPI glue for the API input validation (OFL-046).

How an endpoint uses it:

    app = FastAPI()
    register_error_handlers(app)

    @app.get("/api/v1/metrics/monthly")
    def monthly_metrics(params: MonthlyMetricsParams = Depends(monthly_metrics_params)):
        ...  # params.start_month and params.end_month are already checked

    @app.get("/api/v1/summary", dependencies=[Depends(summary_params)])
    def summary():
        ...

A request that fails validation gets HTTP 400 and the error body from the API
response specification, and the endpoint code is not run.
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from validation.api_params import (ApiValidationError, MonthlyMetricsParams,
                                   parse_monthly_metrics_params, parse_summary_params)


def monthly_metrics_params(request: Request) -> MonthlyMetricsParams:
    """FastAPI dependency for GET /api/v1/metrics/monthly."""
    return parse_monthly_metrics_params(request.query_params.multi_items())


def summary_params(request: Request) -> None:
    """FastAPI dependency for GET /api/v1/summary."""
    parse_summary_params(request.query_params.multi_items())


async def api_validation_error_handler(request: Request, error: ApiValidationError) -> JSONResponse:
    return JSONResponse(status_code=error.status_code, content=error.to_dict())


def register_error_handlers(app: FastAPI) -> None:
    """Make the app answer validation errors with the documented error body."""
    app.add_exception_handler(ApiValidationError, api_validation_error_handler)

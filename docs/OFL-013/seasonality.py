"""Date and seasonality helpers (OFL-013).

Makes transaction dates and amounts follow a configurable time period and
simple seasonal patterns. Everything is driven by a seeded random generator
that the caller passes in, so the same seed always gives the same output.
"""

from datetime import date, timedelta
from decimal import Decimal
from itertools import accumulate

# Monthly factors: the first number is January and the last is December.
# A factor above 1 means a busier month, and below 1 means a quieter month.
# Assumption: a small retail-style business with a holiday peak in Nov/Dec.
# Expenses stay close to flat, because rent and payroll do not follow the season.
MONTHLY_FACTORS = {
    "revenue": [0.85, 0.85, 0.95, 1.0, 1.0, 1.0, 0.95, 0.95, 1.0, 1.1, 1.3, 1.4],
    "expense": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.05, 1.1],
}


def parse_date(text, name):
    """Turn YYYY-MM-DD text into a date. Raises ValueError with a clear message."""
    try:
        day = date.fromisoformat(text)
    except ValueError:
        raise ValueError(f"{name} must be a valid date in the YYYY-MM-DD format")
    if len(text) != 10:
        raise ValueError(f"{name} must be a valid date in the YYYY-MM-DD format")
    return day


def parse_period(start_text, end_text, today=None):
    """Check the requested period and return (start, end) as dates."""
    today = today or date.today()
    start = parse_date(start_text, "start date")
    end = parse_date(end_text, "end date")
    if start > end:
        raise ValueError("start date must not be after the end date")
    if end > today:
        raise ValueError("end date must not be in the future")
    return start, end


def build_calendar(start, end, kind):
    """List every day in the period and give each day a weight.

    A day's weight is the factor of its month, so busier months get more
    transactions. The weights are accumulated so picking a date is fast.
    """
    days = [start + timedelta(days=i) for i in range((end - start).days + 1)]
    factors = MONTHLY_FACTORS[kind]
    weights = [factors[day.month - 1] for day in days]
    return days, list(accumulate(weights))


def pick_date(rng, days, cum_weights):
    """Pick one day from the calendar (busier months are more likely)."""
    return rng.choices(days, cum_weights=cum_weights)[0].isoformat()


def amount_factor(kind, month):
    """How much to scale amounts in a month.

    This is half as strong as the monthly factor. Busy months already get more
    transactions, so using the full factor again would exaggerate the effect.
    """
    factor = Decimal(str(MONTHLY_FACTORS[kind][month - 1]))
    return 1 + (factor - 1) / 2


def scale_amount(amount_text, day_text, kind):
    """Scale an amount for the month of its date, keeping exactly 2 decimals.

    The result can end up slightly outside a category's normal range. That is
    intended, so the seasonal peaks are not flattened.
    """
    month = int(day_text[5:7])
    scaled = Decimal(amount_text) * amount_factor(kind, month)
    scaled = max(scaled, Decimal("0.01")).quantize(Decimal("0.01"))
    return str(scaled)

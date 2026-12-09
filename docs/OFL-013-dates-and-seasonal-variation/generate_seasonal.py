"""Generate synthetic revenue and expense transactions with dates and
seasonal variation (OFL-013).

Builds on the revenue generator (OFL-011) and the expense generator (OFL-012):
it reuses their categories, amount ranges, and the shared helpers in common.py,
and adds a configurable period and simple monthly seasonality.

Example:
    python generate_seasonal.py --seed 42 --count 300 --start-date 2024-01-01 --end-date 2026-10-31
"""

import argparse
import os
import random
import sys

# Make the other OFL folders importable, wherever the script is run from
HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
for folder in (HERE, os.path.join(DOCS, "OFL-012"), os.path.join(DOCS, "OFL-011")):
    if folder not in sys.path:
        sys.path.insert(0, folder)

import generate_expenses as expenses
import generate_revenue as revenue
from common import (CURRENCY, END_DATE, START_DATE, assign_ids, duplicate_key,
                    random_amount, validate_rows, write_csv)
from seasonality import build_calendar, parse_period, pick_date, scale_amount

# How many tries each record gets before the generator gives up
MAX_ATTEMPTS_PER_ROW = 20

# What each type uses: categories, how to pick a counterparty, payment methods
SETTINGS = {
    "revenue": {
        "categories": revenue.CATEGORIES,
        "counterparty": lambda rng, category: rng.choice(revenue.COUNTERPARTIES),
        "payment_methods": revenue.PAYMENT_METHODS,
    },
    "expense": {
        "categories": expenses.CATEGORIES,
        "counterparty": lambda rng, category: rng.choice(expenses.VENDORS[category]),
        "payment_methods": expenses.PAYMENT_METHODS + [""],
    },
}


def generate_records(kind, n, seed, start, end):
    """Generate n records of one type (revenue or expense) inside the period."""
    if n < 1:
        raise ValueError("The record count must be 1 or more.")
    settings = SETTINGS[kind]
    categories = settings["categories"]
    rng = random.Random(f"{seed}:{kind}")  # one seeded generator per type
    names = list(categories)
    weights = [categories[c][0] for c in names]
    days, cum_weights = build_calendar(start, end, kind)
    rows, seen = [], set()

    # Stop after a fixed number of attempts, so the loop cannot run forever
    attempts, max_attempts = 0, n * MAX_ATTEMPTS_PER_ROW

    while len(rows) < n:
        attempts += 1
        if attempts > max_attempts:
            raise RuntimeError(
                f"Could only generate {len(rows)} of {n} unique {kind} records "
                f"after {max_attempts} attempts. Try a smaller --count or a longer period.")
        category = rng.choices(names, weights=weights)[0]
        _, lo, hi, descriptions = categories[category]
        day = pick_date(rng, days, cum_weights)
        row = {
            "transaction_id": "",  # filled in after sorting
            "transaction_date": day,
            "type": kind,
            "amount": scale_amount(random_amount(rng, lo, hi), day, kind),
            "currency": CURRENCY,
            "category": category,
            "description": rng.choice(descriptions),
            "counterparty": settings["counterparty"](rng, category),
            "payment_method": rng.choice(settings["payment_methods"]),
        }
        # skip duplicates, using the definition from the schema
        key = duplicate_key(row)
        if key in seen:
            continue
        seen.add(key)
        rows.append(row)

    return assign_ids(rows, kind)  # sorted by date, IDs such as REV-000001


def check_dates_in_period(rows, start, end):
    """Make sure every generated date falls inside the requested period."""
    for row in rows:
        if not start.isoformat() <= row["transaction_date"] <= end.isoformat():
            raise RuntimeError(f"{row['transaction_id']}: date {row['transaction_date']} "
                               f"is outside the requested period")


def generate_all(kinds, n, seed, start, end):
    """Generate n records for each type, check them, and return them sorted by date."""
    rows = []
    for kind in kinds:
        rows += generate_records(kind, n, seed, start, end)
    rows.sort(key=lambda r: (r["transaction_date"], r["transaction_id"]))
    validate_rows(rows)  # stops with a clear message if any row breaks the schema
    check_dates_in_period(rows, start, end)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate synthetic transactions with dates and seasonal variation.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--count", type=expenses.positive_int, default=300,
                        help="number of records for each type")
    parser.add_argument("--type", choices=["revenue", "expense", "both"], default="both")
    parser.add_argument("--start-date", default=START_DATE.isoformat())
    parser.add_argument("--end-date", default=END_DATE.isoformat())
    parser.add_argument("--out", default="seasonal_records.csv")
    args = parser.parse_args()

    try:
        start, end = parse_period(args.start_date, args.end_date)
    except ValueError as error:
        parser.error(str(error))

    kinds = ["revenue", "expense"] if args.type == "both" else [args.type]
    rows = generate_all(kinds, args.count, args.seed, start, end)
    write_csv(rows, args.out)
    print(f"Wrote {len(rows)} records ({', '.join(kinds)}) to {args.out} "
          f"for {start} to {end} (seed={args.seed})")

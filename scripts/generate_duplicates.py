import argparse
import csv
import random
import sys
from datetime import date, timedelta
from decimal import Decimal

# Fixed range so the same seed always gives the same output
START, END = date(2024, 1, 1), date(2026, 10, 31)

COLS = ["transaction_id", "transaction_date", "type", "amount", "currency",
        "category", "description", "counterparty", "payment_method"]
KEY_FIELDS = ["transaction_date", "type", "category", "amount", "currency", "counterparty"]
PAYMENT_METHODS = ["card", "bank_transfer", "check", "cash", "other", ""]
PREFIX = {"revenue": "REV", "expense": "EXP"}

CUSTOMERS = ["Acme Corp", "Brightside LLC", "Maple Retail", "Northwind Co", "Cedar Supply", ""]

# Categories for revenue and expense transactions, follows structure -> (min amnt, max amnt, description, counterparties)
CATEGORIES = {
    "revenue": {
        "product_sales": (25, 2500, ["Starter kit order", "Bulk order"], CUSTOMERS),
        "services": (300, 5000, ["Consulting invoice", "Website build"], CUSTOMERS),
        "subscriptions": (19, 199, ["Monthly plan", "Annual plan"], CUSTOMERS),
        "other_revenue": (20, 500, ["Referral bonus", "Interest income"], CUSTOMERS)
    },
    "expense": {
        "payroll": (400, 1500, ["Payroll run"], ["", "Evergreen Payroll"]),
        "rent": (1200, 1800, ["Office rent"], ["Summit Properties"]),
        "software": (10, 200, ["Project tool license", "Cloud hosting"], ["Notion", "Taskly"]),
        "marketing": (50, 800, ["Online ads", "Newsletter tool"], ["AdReach", ""]),
        "supplies": (20, 300, ["Office supplies"], ["Paper Depot", ""]),
        "utilities": (40, 250, ["Internet service", "Electricity"], ["Beehive Telecom", ""]),
        "other_expense": (10, 200, ["Bank fees", "Misc expense"], ["Mountain Credit Union", ""]),
    },
}

# Function to duplicate key
def duplicate_key(row):
    return tuple(row[f] for f in KEY_FIELDS)

# Function for creating a new row
def new_row(rng, kind):
    category = rng.choice(list(CATEGORIES[kind]))
    lo, hi, descriptions, counterparties = CATEGORIES[kind][category]
    return {
        "transaction_id": "",
        "transaction_date": (START + timedelta(days=rng.randint(0, (END - START).days))).isoformat(),
        "type": kind,
        "amount": str((Decimal(rng.randint(lo * 100, hi * 100)) / 100).quantize(Decimal("0.01"))),
        "currency": "USD",
        "category": category,
        "description": rng.choice(descriptions),
        "counterparty": rng.choice(counterparties),
        "payment_method": rng.choice(PAYMENT_METHODS),
    }

# function to generate the data
def generate(seed, count, n_duplicates):
    rng = random.Random(seed)
    counters = {"revenue": 0, "expense": 0}

    def give_id(row):
        counters[row["type"]] += 1
        row["transaction_id"] = f"{PREFIX[row['type']]}-{counters[row['type']]:06d}"

    # original rows: half revenue, half expense, no two with the same duplicate key
    originals, seen = [], set()
    for kind, n in (("revenue", count // 2), ("expense", count - count // 2)):
        made = attempts =0
        while made < n:
            attempts += 1
            if attempts > n * 50 + 1000:
                raise SystemExit("Error: could not generate enough unique rows; use a smaller --count.")
            row = new_row(rng, kind)
            if duplicate_key(row) in seen:
                continue
            seen.add(duplicate_key(row))
            originals.append(row)
            made += 1
    originals.sort(key=lambda r: (r["type"] != "revenue", r["transaction_date"]))
    for row in originals:
        give_id(row)

    # duplicates: copies of originals with a new transaction_id, added at the end
    duplicates = []
    for _ in range(n_duplicates):
        copy = dict(rng.choice(originals))
        give_id(copy)
        duplicates.append(copy)
    return originals + duplicates

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate transaction data with known duplicate transactions")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--count", type=int, default=20, help="number of original rows")
    parser.add_argument("--duplicates", type=int, default=5, help="number of duplicate rows added at the end")
    parser.add_argument("--out", default="duplicates_fixture.csv")
    args = parser.parse_args()
    if args.count < 2 or args.duplicates < 0:
        parser.error("--count must be at least 2 and --duplicates cannot be negative")

    rows = generate(args.seed, args.count, args.duplicates)
    with open(args.out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {args.out}: {args.count} originals, "
          f"{args.duplicates} duplicates at the end (seed={args.seed})")
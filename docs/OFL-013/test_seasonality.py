"""Tests for the date and seasonality generator (OFL-013).

Run with:  python -m unittest test_seasonality -v
"""

import unittest
from collections import Counter
from datetime import date
from decimal import Decimal
from unittest import mock

import generate_seasonal as gs
from seasonality import parse_period, scale_amount

START, END = date(2024, 1, 1), date(2025, 12, 31)


def months(rows, kind):
    """Count how many records of a type fall in each calendar month (1 to 12)."""
    return Counter(int(r["transaction_date"][5:7]) for r in rows if r["type"] == kind)


class TestReproducibility(unittest.TestCase):
    def test_same_seed_gives_same_output(self):
        a = gs.generate_all(["revenue", "expense"], 200, 42, START, END)
        b = gs.generate_all(["revenue", "expense"], 200, 42, START, END)
        self.assertEqual(a, b)

    def test_different_seed_gives_different_output(self):
        a = gs.generate_all(["revenue"], 200, 42, START, END)
        b = gs.generate_all(["revenue"], 200, 7, START, END)
        self.assertNotEqual(a, b)


class TestPeriod(unittest.TestCase):
    def test_all_dates_inside_requested_period(self):
        start, end = date(2025, 3, 10), date(2025, 6, 20)
        rows = gs.generate_all(["revenue", "expense"], 300, 42, start, end)
        dates = [r["transaction_date"] for r in rows]
        self.assertGreaterEqual(min(dates), start.isoformat())
        self.assertLessEqual(max(dates), end.isoformat())

    def test_single_day_period(self):
        day = date(2025, 5, 5)
        rows = gs.generate_all(["expense"], 3, 42, day, day)
        self.assertEqual({r["transaction_date"] for r in rows}, {"2025-05-05"})

    def test_start_after_end_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_period("2025-06-01", "2025-01-01")

    def test_bad_date_format_is_rejected(self):
        for bad in ("2025-6-1", "20250601", "June 1", "2025-13-01"):
            with self.assertRaises(ValueError):
                parse_period(bad, "2025-12-01")

    def test_future_end_date_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_period("2025-01-01", "2999-01-01")


class TestSeasonality(unittest.TestCase):
    def test_busy_revenue_months_have_more_records(self):
        rows = gs.generate_all(["revenue"], 2000, 42, START, END)
        counts = months(rows, "revenue")
        holiday = counts[11] + counts[12]
        winter = counts[1] + counts[2]
        self.assertGreater(holiday, winter * 1.3)

    def test_expenses_stay_close_to_flat(self):
        rows = gs.generate_all(["expense"], 2000, 42, START, END)
        counts = months(rows, "expense")
        self.assertLess(max(counts.values()) / min(counts.values()), 1.5)

    def test_amount_scaling(self):
        # December revenue factor is 1.4, so amounts scale by 1 + 0.4/2 = 1.2
        self.assertEqual(scale_amount("100.00", "2025-12-10", "revenue"), "120.00")
        # January revenue factor is 0.85, so amounts scale by 0.925
        self.assertEqual(scale_amount("100.00", "2025-01-10", "revenue"), "92.50")
        # A month with factor 1.0 does not change the amount
        self.assertEqual(scale_amount("100.00", "2025-05-10", "revenue"), "100.00")

    def test_scaled_amounts_keep_two_decimals_and_stay_positive(self):
        for amount in ("0.01", "19.99", "2500.00"):
            for month in range(1, 13):
                result = scale_amount(amount, f"2025-{month:02d}-15", "revenue")
                self.assertGreater(Decimal(result), 0)
                self.assertGreaterEqual(Decimal(result).as_tuple().exponent, -2)


class TestSchemaAndLimits(unittest.TestCase):
    def test_rows_pass_schema_validation(self):
        # generate_all validates internally and raises ValueError if a row is bad
        rows = gs.generate_all(["revenue", "expense"], 300, 42, START, END)
        self.assertEqual(len(rows), 600)
        self.assertTrue(all(r["transaction_id"].startswith(("REV-", "EXP-")) for r in rows))

    def test_attempt_limit_stops_the_loop(self):
        # Force every record to be identical, so unique records cannot be found
        day = date(2025, 5, 5)
        one_category = {"categories": {"software": (1, 10, 10, ["A"])},
                        "counterparty": lambda rng, category: "X"}
        with mock.patch.object(gs, "random_amount", lambda rng, lo, hi: "10.00"), \
                mock.patch.dict(gs.SETTINGS["expense"], one_category):
            with self.assertRaises(RuntimeError):
                gs.generate_records("expense", 5, 42, day, day)

    def test_count_below_one_is_rejected(self):
        with self.assertRaises(ValueError):
            gs.generate_records("revenue", 0, 42, START, END)


if __name__ == "__main__":
    unittest.main()

import csv
import unittest
from collections import namedtuple
from pathlib import Path

MATCH_FIELDS = ("transaction_date", "type", "category", "amount", "currency", "counterparty")

Duplicate = namedtuple("Duplicate", ["duplicate_id", "original_id"])

def duplicate_key(record):
    return tuple((record.get(field) or "").strip() for field in MATCH_FIELDS)

def find_duplicates(records):
    seen = {}
    duplicates = []
    for record in records:
        key = duplicate_key(record)
        if key in seen:
            duplicates.append(Duplicate(record["transaction_id"], seen[key]))
        else:
            seen[key] = record["transaction_id"]
    return duplicates

# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

FIXTURE = Path(__file__).resolve().parents[2] / "data" / "raw" / "duplicates_fixture.csv"
FIXTURE_DUPLICATE_COUNT = 5

def make(transaction_id, **changes):
    record = {
        "transaction_id": transaction_id, "transaction_date": "2026-01-05", "type": "expense",
        "amount": "89.99", "currency": "USD", "category": "software",
        "description": "Project tool license", "counterparty": "Notion", "payment_method": "card",
    }
    record.update(changes)
    return record

class TestFixture(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        with open(FIXTURE, newline="") as f:
            cls.rows = list(csv.DictReader(f))

    def test_for_dups(self):
        found = find_duplicates(self.rows)
        known = [r["transaction_id"] for r in self.rows[-FIXTURE_DUPLICATE_COUNT:]]
        self.assertEqual([d.duplicate_id for d in found], known)

    def test_with_original(self):
        by_id = {r["transaction_id"]: (i,r) for i, r in enumerate(self.rows)}
        for d in find_duplicates(self.rows):
            dup_index, dup = by_id[d.duplicate_id]
            orig_index, orig = by_id[d.original_id]
            self.assertLess(orig_index, dup_index)
            self.assertEqual(duplicate_key(orig), duplicate_key(dup))

    def test_og_not_flagged(self):
        flagged = {d.duplicate_id for d in find_duplicates(self.rows)}
        originals = [r["transaction_id"] for r in self.rows[:-FIXTURE_DUPLICATE_COUNT]]
        self.assertFalse(flagged & set(originals))

# Class to test matching rules
class TestMatchingRule(unittest.TestCase):
    def test_id_is_dup(self):
        found = find_duplicates([make("A"), make("B")])
        self.assertEqual(found, [Duplicate("B", "A")])

    def test_ignored_fields(self):
        found = find_duplicates([make("A"), make("B", description="Licence", payment_method="check")])
        self.assertEqual(found, [Duplicate("B", "A")])

    def test_blank_counterparty(self):
        found = find_duplicates([make("A", counterparty=None), make("B", counterparty="")])
        self.assertEqual(found, [Duplicate("B", "A")])

    def test_copies_with_original(self):
        found = find_duplicates([make("A"), make("B"), make("C")])
        self.assertEqual(found, [Duplicate("B", "A"), Duplicate("C", "A")])

    def test_dups_not_flagged(self):
        lookalikes = {
            "different month": make("B", transaction_date="2026-02-05"),
            "different day": make("B", transaction_date="2026-01-06"),
            "amount off by 0.01": make("B", amount="90.00"),
            "different counterparty": make("B", counterparty="Taskly"),
            "blank vs named counterparty": make("B", counterparty=None),
            "different category": make("B", category="marketing"),
            "different type": make("B", type="revenue", category="services"),
            "different currency": make("B", currency="EUR"),
        }
        for label, other in lookalikes.items():
            with self.subTest(label):
                self.assertEqual(find_duplicates([make("A"), other]), [])

    def test_empty_and_unique(self):
        self.assertEqual(find_duplicates([]), [])
        self.assertEqual(find_duplicates([make("A"), make("B", amount="1.00")]), [])

if __name__ == "__main__":
    unittest.main()

import re
import unittest
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

PARSE_ERROR = "parse_error"
DISALLOWED_VALUE = "disallowed_value"

MAX_DECIMAL_PLACES = 2

# Defined formats for required fields to omit characters from other aplhabets
DATE_FORMAT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
AMOUNT_FORMAT = re.compile(r"-?[0-9]+(\.[0-9]+)?")

# creating a class that defines the proper field result
@dataclass
class FieldResult:
    ok: bool
    value: object = None    # output is a date or Decimal when ok, otherwise None
    error: str = None   # output is a date or Decimal when ok, otherwise None
    message: str = ""   # output is explanation when not ok

# function for if field result fails
def _fail(error, message):
    return FieldResult(ok=False, error=error, message=message)

# Function to validate the date
def validate_date(text, today=None):
    today = today or date.today()
    text = "" if text is None else str(text).strip()

    if not text:
        return _fail(PARSE_ERROR, "Date is empty")
    if not DATE_FORMAT.fullmatch(text):
        return _fail(PARSE_ERROR, f"date '{text}' must use the format YYYY-MM-DD")
    try:
        parsed = date(int(text[0:4]), int(text[5:7]), int(text[8:10]))
    except ValueError:
        return _fail(PARSE_ERROR, f"date '{text}' is not a real calender date")
    if parsed > today:
        return _fail(DISALLOWED_VALUE, f"date'{text}' is in the future")
    return FieldResult(ok=True, value=parsed)

# Function to validate the amount
def validate_amount(text):
    text = "" if text is None else str(text).strip()

    if not text:
        return _fail(PARSE_ERROR, "amount is empty")
    if not AMOUNT_FORMAT.fullmatch(text):
        return _fail(PARSE_ERROR, f"amount '{text}' must follow similar format: 1250.00")
    amount = Decimal(text)
    if amount <= 0:
        return _fail(DISALLOWED_VALUE, f"amount {text} must be greater than 0")
    if amount.as_tuple().exponent < -MAX_DECIMAL_PLACES:
        return _fail(DISALLOWED_VALUE, f"amount {text} has more than {MAX_DECIMAL_PLACES} decimal places")
    return FieldResult(ok=True, value=amount.quantize(Decimal("0.01")))

# ---------------------------------------------------------------------------
# Testing Scripts
# ---------------------------------------------------------------------------

# Made "today" a fixed value so tests give the same result on any day
TODAY = date(2026, 6, 15)

# Class to run validation test cases for dates
class TestDates(unittest.TestCase):
    def test_valid_dates(self):
        cases = [
            ("2026-01-05", date(2026, 1, 5)),
            ("2024-02-29", date(2024, 2, 29)),      # leap day
            ("2026-06-15", date(2026, 6, 15)),      # today is allowed
            (" 2026-01-05 ", date(2026, 1, 5)),     # spaces are trimmed
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                result = validate_date(text, today=TODAY)
                self.assertTrue(result.ok)
                self.assertEqual(result.value, expected)
                self.assertIsNone(result.error)

    def test_invalid_dates(self):
        cases = [
            "", "   ", None,
            "01/05/2026",            # wrong format
            "2026-1-5",              # missing zero padding
            "20260105",              # no dashes
            "2026-01-05T10:00:00",   # has a time
            "not a date",
            "2026-13-01",            # month 13
            "2026-02-30",            # day does not exist
            "2025-02-29",            # not a leap year
            "٢٠٢٦-٠١-٠٥",            # digits from another alphabet
        ]
        for text in cases:
            with self.subTest(text=text):
                result = validate_date(text, today=TODAY)
                self.assertFalse(result.ok)
                self.assertEqual(result.error, PARSE_ERROR)
                self.assertTrue(result.message)

    def test_future_dates(self):
        for text in ["2026-06-16", "2099-01-01"]:
            with self.subTest(text=text):
                result = validate_date(text, today=TODAY)
                self.assertFalse(result.ok)
                self.assertEqual(result.error, DISALLOWED_VALUE)
                self.assertIn("future", result.message)

    def test_date_defaults(self):
        self.assertTrue(validate_date(date.today().isoformat()).ok)
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        self.assertEqual(validate_date(tomorrow).error, DISALLOWED_VALUE)

# Class to run validation test cases for amounts
class TestAmounts(unittest.TestCase):
    def test_valid_amounts(self):
        cases = [
            ("1250.00", Decimal("1250.00")),
            ("89", Decimal("89.00")),               # whole number
            ("0.01", Decimal("0.01")),              # smallest allowed amount
            ("1250.5", Decimal("1250.50")),
            (" 12.30 ", Decimal("12.30")),          # spaces are trimmed
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                result = validate_amount(text)
                self.assertTrue(result.ok)
                self.assertEqual(result.value, expected)
                self.assertIsNone(result.error)

    def test_invalid_amounts(self):
        cases = [
            "", "   ", None,
            "abc",
            "1,250.00",              # thousands separator
            "$5.00",                 # currency symbol
            "1e2",                   # scientific notation
            "NaN", "Infinity",
            "5.", ".5",              # incomplete numbers
            "+5.00",
            "5.00.00",
            "1 250.00",
        ]
        for text in cases:
            with self.subTest(text=text):
                result = validate_amount(text)
                self.assertFalse(result.ok)
                self.assertEqual(result.error, PARSE_ERROR)
                self.assertTrue(result.message)

    def test_disallowed_amounts(self):
        cases = [
            ("0", "greater than 0"),
            ("0.00", "greater than 0"),
            ("-5.00", "greater than 0"),
            ("-0.01", "greater than 0"),
            ("10.999", "decimal places"),
            ("1.234", "decimal places"),
        ]
        for text, reason in cases:
            with self.subTest(text=text):
                result = validate_amount(text)
                self.assertFalse(result.ok)
                self.assertEqual(result.error, DISALLOWED_VALUE)
                self.assertIn(reason, result.message)

# Class to test that parsing errors and disallowed values are correctly distinguished``
class TestParsedDisallowed(unittest.TestCase):
    def test_parse_vs_disallowed(self):
        self.assertEqual(validate_date("2026-02-30", today=TODAY).error, PARSE_ERROR)
        self.assertEqual(validate_date("2099-01-01", today=TODAY).error, DISALLOWED_VALUE)
        self.assertEqual(validate_amount("abc").error, PARSE_ERROR)
        self.assertEqual(validate_amount("-5.00").error, DISALLOWED_VALUE)

if __name__ == "__main__":
    unittest.main()
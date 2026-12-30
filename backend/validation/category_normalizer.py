import re
import unittest


VARIANTS = {
    "software_tools": "software",
    "marketing_expense": "marketing",
    "office_supplies": "supplies"
}

SEPARATORS = re.compile(r"[\s_-]+")

def normalize_category(text):
    if text is None:
        return ""
    text= text.strip().lower()
    text = SEPARATORS.sub("_", text).strip("_")
    return VARIANTS.get(text, text)

# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------
SCHEMA_CATEGORIES = [
    "product_sales", "services", "subscriptions", "other_revenue",
    "payroll", "rent", "software", "marketing", "supplies", "utilities", "other_expense",
]

INCONSISTENT_CATEGORIES = {
    "Rent": "rent", "rent": "rent", "RENT": "rent",
    "software": "software", "Software": "software", "software tools": "software",
    "Marketing": "marketing", "marketing expense": "marketing",
    "Office Supplies": "supplies", "supplies": "supplies",
    "utilities": "utilities",
    "Travel": "travel", "office_snacks": "office_snacks", "random_category": "random_category",
}

# Other ways the same category is typed
def alts(category):
    words = category.split("_")
    return [
        category.upper(),                           # PRODUCT_SALES
        " ".join(words).title(),                    # Product Sales
        "-".join(words),                            # product-sales
        "  " + " ".join(words) + "  ",              # "  product sales  "
        "_".join(w.capitalize() for w in words),    # Product_Sales
        "\t" + category + "\n",                     # tab and line break around it
    ]

# Class that tests the same category
class TestSameCategory(unittest.TestCase):
    def test_inconsistent_categories(self):
        for text, expected in INCONSISTENT_CATEGORIES.items():
            self.assertEqual(normalize_category(text), expected)

    def test_table_after_cleanup(self):
        for text in ["Software Tools", "SOFTWARE-TOOLS", " software_tools "]:
            with self.subTest(text=text):
                self.assertEqual(normalize_category(text), "software")

    def test_schema_variants(self):
        for category in SCHEMA_CATEGORIES:
            for variant in alts(category):
                with self.subTest(variant=variant):
                    self.assertEqual(normalize_category(variant), category)

    def test_examples(self):
        cases = {
            "Other Expense": "other_expense",
            "OTHER-EXPENSE": "other_expense",
            "  other_expense ": "other_expense",
            "Product   Sales": "product_sales",     # several spaces in a row
            "product\u00a0sales": "product_sales",  # non-breaking space
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(normalize_category(text), expected)

# Class for testing other data behaviors
class TestOtherBehavior(unittest.TestCase):
    def test_unchanged(self):
        for category in SCHEMA_CATEGORIES:
            self.assertEqual(normalize_category(category), category)

    def test_twice_same(self):
        for text in ["  Other Expense ", "PRODUCT-SALES", "rent", "Software Tools", "Gadgets & Gizmos"]:
            once = normalize_category(text)
            self.assertEqual(normalize_category(once), once)

    def test_stay_different(self):
        results = {normalize_category(c) for c in SCHEMA_CATEGORIES}
        self.assertEqual(len(results), len(SCHEMA_CATEGORIES))

    def test_table_targets(self):
        # a typo in the VARIANTS table would send a variant to a category that doesn't exist
        for variant, category in VARIANTS.items():
            with self.subTest(variant=variant):
                self.assertIn(category, SCHEMA_CATEGORIES)
                self.assertEqual(normalize_category(variant), category)

    def test_empty(self):
        for text in [None, "", "   ", "\t\n", "_", " - "]:
            with self.subTest(text=text):
                self.assertEqual(normalize_category(text), "")

    def test_unknown(self):
        self.assertEqual(normalize_category("  Gadgets "), "gadgets")

if __name__ == "__main__":
    unittest.main()
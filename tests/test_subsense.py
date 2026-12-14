import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from subsense.detector import detect, merge_similar_merchants
from subsense.loader import Transaction, clean_merchant
from subsense.loader import load


def monthly(name, amounts):
    return [Transaction(date(2026, m, 5), name, a) for m, a in enumerate(amounts, 1)]


class SubSenseTests(unittest.TestCase):
    def test_cleans_names(self):
        self.assertEqual(clean_merchant("UPI-NETFLIX.COM 88231"), "NETFLIX")

    def test_finds_price_hike(self):
        sub = detect(monthly("NETFLIX", [499, 499, 649]))[0]
        self.assertEqual((sub.cycle, sub.price_change, sub.yearly_cost), ("monthly", 150, 7788))

    def test_ignores_irregular_amounts(self):
        self.assertEqual(detect(monthly("GROCER", [200, 1500, 640])), [])

    def test_needs_three_payments(self):
        self.assertEqual(detect(monthly("GYM", [900, 900])), [])

    def test_merges_similar_merchant_names(self):
        transactions = [
            Transaction(date(2026, 1, 5), "NETFLIX", 499),
            Transaction(date(2026, 2, 5), "NETFLIX MUMBAI", 499),
        ]
        merged = merge_similar_merchants(transactions)
        self.assertEqual([item.merchant for item in merged], ["NETFLIX", "NETFLIX"])

    def test_loads_bank_aliases_and_indian_dates(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "bank.csv"
            path.write_text(
                "Transaction Date,Narration,Debit Amount\n"
                "03/06/2026,UPI-NETFLIX.COM 6881,\"499.00\"\n",
                encoding="utf-8",
            )
            transactions = load(str(path))

        self.assertEqual(transactions[0].day, date(2026, 6, 3))
        self.assertEqual(transactions[0].merchant, "NETFLIX")
        self.assertEqual(transactions[0].amount, 499.0)


if __name__ == "__main__":
    unittest.main()

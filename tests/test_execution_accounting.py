import unittest
from decimal import Decimal
from execution_accounting import confirmed_fill, realized_pnl, UnconfirmedFill


class AccountingTests(unittest.TestCase):
    def test_confirmed_fill(self):
        f = confirmed_fill({"id": "abc", "filled": "2", "average": "101"})
        self.assertEqual(f["gross_quote"], Decimal("202"))

    def test_missing_fill_is_not_invented(self):
        with self.assertRaises(UnconfirmedFill):
            confirmed_fill({"id": "abc", "amount": 2, "price": 101})

    def test_net_pnl(self):
        buy = confirmed_fill({"id": "b", "filled": 2, "average": 100})
        sell = confirmed_fill({"id": "s", "filled": 2, "average": 110})
        self.assertEqual(realized_pnl(buy, sell, "1", "1.5"), Decimal("17.5"))

    def test_partial_position_rejected(self):
        buy = confirmed_fill({"id": "b", "filled": 2, "average": 100})
        sell = confirmed_fill({"id": "s", "filled": 1, "average": 110})
        with self.assertRaises(ValueError):
            realized_pnl(buy, sell, 1, 1)


if __name__ == "__main__":
    unittest.main()

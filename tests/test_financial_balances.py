"""Behavior tests for account balance snapshots."""

import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from scripts.financial_sources import scan_account_balances


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


class FinancialBalancesTest(unittest.TestCase):
    def test_account_pages_produce_question_ready_balance_rows(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "accounts"
            write_text(root / "usaa-checking/2026-12-05-page.txt", "Available Balance: $18,778.60\n")
            write_text(root / "usaa-visa/2026-12-05-page.txt", """$4,037.26
Current Balance
$15,910.00
Available Credit
Credit Limit
help text
, opens popup
$20,000.00
""")
            write_text(root / "capital-one-savings/2026-12-05-page.txt", """AVAILABLE BALANCE
$
15,885
30
$15885.30
""")
            balances = scan_account_balances(root)
        by_account = {row.account: row for row in balances}
        self.assertEqual(len(balances), 3)
        self.assertEqual(by_account["USAA checking"].balance, Decimal("18778.60"))
        self.assertEqual(
            (by_account["USAA Visa"].available_credit, by_account["USAA Visa"].credit_limit),
            (Decimal("15910.00"), Decimal("20000.00")),
        )


if __name__ == "__main__":
    unittest.main()

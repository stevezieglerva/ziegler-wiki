"""Behavior tests for copied account-page text ingestion."""

import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from scripts.financial_dedupe import deduplicate
from scripts.financial_models import Transaction
from scripts.financial_sources import scan_transactions


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


class FinancialTextTest(unittest.TestCase):
    def test_pasted_usaa_pages_normalize_transactions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "accounts"
            write_text(root / "usaa-visa/2026-12-05-page.txt", """Transaction History
Dec 05, 2026December 05, 2026\tSCHOOLFUNDR.ORG
Pendinghelp text for Pending, opens popup
Category Pending\t$52.00
Dec 03, 2026December 03, 2026\tCostco Gas
Gas
$44.74
Click to sort
""")
            write_text(root / "usaa-checking/2026-12-05-page.txt", """Transaction History
Dec 04, 2026December 04 2026\t
pendingAPPLE CASH SENT MONE 120426 , Opens popup
Pendinghelp text for Pending, opens popup
Category Pending\t-$70.00\t$18,778.60
Click to sort
""")
            rows = scan_transactions(root)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0].signed_amount, Decimal("-70.00"))
        self.assertEqual(rows[2].status, "Posted")

    def test_pasted_savings_page_uses_filename_and_section_years(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "accounts"
            write_text(root / "capital-one-savings/2026-12-05-page.txt", """Past Transactions
Nov
30

Monthly Interest Paid
Interest
+$55.55
$15,885.30
2025 Transactions
Dec
31

Monthly Interest Paid
Interest
+$78.35
$24,035.53
View More Transactions
""")
            rows = scan_transactions(root)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1].transaction_date, "2025-12-31")
        self.assertEqual(rows[0].signed_amount, Decimal("55.55"))

    def test_dedupe_matches_abbreviated_savings_page_to_csv(self) -> None:
        rows = [
            Transaction(
                "", "Capital One savings", "2026-11-25", "2026-11-25",
                "USAA FEDERAL SAVINGS BANK", "", "", Decimal("-7000"), "-7000",
                "Posted", "accounts/page.txt", "2", merchant_key="usaafederalsavingsbank",
                provenance=("accounts/page.txt:2",),
            ),
            Transaction(
                "", "Capital One savings", "2026-11-25", "2026-11-25",
                "Preauthorized Withdrawal to USAA FEDERAL SAVINGS BANK checking account",
                "", "", Decimal("-7000"), "-7000", "Posted", "accounts/export.csv", "2",
                merchant_key="preauthorizedwithdrawaltousaafederalsavingsbankcheckingaccount",
                provenance=("accounts/export.csv:2",),
            ),
        ]
        result = deduplicate(rows)
        self.assertEqual(len(result), 1)
        self.assertEqual(len(result[0].provenance), 2)


if __name__ == "__main__":
    unittest.main()

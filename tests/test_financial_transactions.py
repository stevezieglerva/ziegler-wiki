"""Behavior tests for the financial consolidation pipeline."""

import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from urllib.error import HTTPError

from scripts.financial_api import DecisionAnswer, _rate_limit_delay, build_decision_payload
from scripts.financial_categories import load_category_config
from scripts.financial_classification import classify_expenses
from scripts.financial_dedupe import deduplicate
from scripts.financial_models import Transaction
from scripts.financial_rules import apply_local_rules
from scripts.financial_sources import scan_transactions


def write_csv(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


class RecordingClient:
    """Named in-memory adapter used to test the classifier boundary."""

    def __init__(self, answers: dict[str, DecisionAnswer]) -> None:
        self.answers = answers
        self.calls = 0
        self.classified_ids: list[list[str]] = []

    def classify(self, rows: list[Transaction], categories: list[str]) -> dict[str, DecisionAnswer]:
        self.calls += 1
        self.classified_ids.append([row.transaction_id for row in rows])
        return {row.transaction_id: self.answers[row.transaction_id] for row in rows}


class FinancialTransactionsTest(unittest.TestCase):
    def test_supported_schemas_normalize_signs_and_empty_exports(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "accounts"
            write_csv(root / "usaa-visa/a.csv", "Date,Description,Original Description,Category,Amount,Status\n2026-01-02,Store,STORE,Shopping,12.34,Posted\n")
            write_csv(root / "discover-card-capital-one/empty.csv", "Transaction Date,Posted Date,Card No.,Description,Category,Debit,Credit\n")
            write_csv(root / "capital-one-savings/s.csv", "Account Number,Transaction Description,Transaction Date,Transaction Type,Transaction Amount,Balance\n3912,Interest,01/03/26,Credit,4.50,10\n")
            rows = scan_transactions(root)
        amounts = {row.account: row.signed_amount for row in rows}
        self.assertEqual(amounts["USAA Visa"], Decimal("-12.34"))
        self.assertEqual(amounts["Capital One savings"], Decimal("4.50"))

    def test_dedupe_keeps_provenance_replaces_pending_and_scopes_accounts(self) -> None:
        rows = [
            Transaction("", "USAA checking", "2026-01-03", "2026-01-03", "Store", "Store", "Store", Decimal("-5"), "5", "Posted", "b.csv", "2", merchant_key="store", provenance=("b.csv:2",)),
            Transaction("", "USAA checking", "2026-01-01", "", "Store", "Store", "Store", Decimal("-5"), "5", "Pending", "a.csv", "2", merchant_key="store", provenance=("a.csv:2",)),
            Transaction("", "USAA Visa", "2026-01-03", "2026-01-03", "Store", "Store", "Store", Decimal("-5"), "5", "Posted", "c.csv", "2", merchant_key="store", provenance=("c.csv:2",)),
        ]
        result = deduplicate(rows)
        self.assertEqual(len(result), 2)
        self.assertEqual({row.account for row in result}, {"USAA checking", "USAA Visa"})
        self.assertIn("a.csv:2", next(row for row in result if row.account == "USAA checking").provenance)

    def test_transfer_and_income_bypass_categories(self) -> None:
        transfer = Transaction("t", "USAA checking", "2026-01-01", "2026-01-01", "Discover Cap One", "DISCOVER CAP ONE CRCARDPMT", "", Decimal("-10"), "10", "Posted", "", "", source_category="Credit Card Payment")
        income = transfer.with_fields(transaction_id="i", merchant="Payroll", description="Payroll", signed_amount=Decimal("10"))
        self.assertEqual(apply_local_rules(transfer).transaction_kind, "transfer")
        self.assertEqual(apply_local_rules(income).transaction_kind, "income")

    def test_active_ynab_labels_exclude_inactive_markers(self) -> None:
        labels, _ = load_category_config(Path("scripts/ynab_categories.json"))
        self.assertIn("1️⃣ 🚙 Car Downpayment", labels)
        self.assertNotIn("❌ Groceries - Publix", labels)
        self.assertFalse(any("delete" in label.casefold() for label in labels))

    def test_decisions_payload_contains_only_merchant_inputs(self) -> None:
        row = Transaction("txn-1", "USAA checking", "2026-01-01", "", "Store", "SECRET DESCRIPTION", "SECRET ORIGINAL", Decimal("-9.99"), "9.99", "Posted", "account.csv", "2")
        payload = build_decision_payload([row], ["Fee"])
        encoded = json.dumps(payload, ensure_ascii=False)
        self.assertIn("Store", encoded)
        self.assertNotIn("SECRET DESCRIPTION", encoded)
        self.assertNotIn("USAA checking", encoded)

    def test_rate_limit_delay_prefers_millisecond_header(self) -> None:
        error = HTTPError(
            "https://api.openai.com/v1/decisions",
            429,
            "",
            {"Retry-After": "7569", "Retry-After-Ms": "3374"},
            None,
        )
        self.assertEqual(_rate_limit_delay(error), 3.374)

    def test_rate_limit_delay_preserves_long_wait_header(self) -> None:
        error = HTTPError("https://api.openai.com/v1/decisions", 429, "", {"Retry-After": "7569"}, None)
        self.assertEqual(_rate_limit_delay(error), 7569.0)

    def test_cache_hit_avoids_repeat_classification(self) -> None:
        row = Transaction("txn-1", "USAA Visa", "2026-01-01", "2026-01-01", "Store", "", "", Decimal("-9.99"), "9.99", "Posted", "a.csv", "2", transaction_kind="expense", merchant_key="store")
        client = RecordingClient({"txn-1": DecisionAnswer("choice", "Fee", 0.95)})
        first, cache = classify_expenses([row], ["Fee"], "categories-v1", {"entries": {}}, client)
        second, _ = classify_expenses(first, ["Fee"], "categories-v1", cache, client)
        self.assertEqual(client.calls, 1)
        self.assertEqual(second[0].ynab_category, "Fee")

    def test_reuses_one_classification_for_matching_merchants(self) -> None:
        rows = [
            Transaction("txn-1", "USAA Visa", "2026-01-01", "", "Store", "", "", Decimal("-9.99"), "9.99", "Posted", "a.csv", "2", transaction_kind="expense", merchant_key="store"),
            Transaction("txn-2", "USAA Visa", "2026-01-02", "", "Store", "", "", Decimal("-4.99"), "4.99", "Posted", "a.csv", "3", transaction_kind="expense", merchant_key="store"),
            Transaction("txn-3", "USAA Visa", "2026-01-03", "", "Other", "", "", Decimal("-2.99"), "2.99", "Posted", "a.csv", "4", transaction_kind="expense", merchant_key="other"),
        ]
        client = RecordingClient({"txn-1": DecisionAnswer("choice", "Fee", 0.95), "txn-3": DecisionAnswer("choice", "Groceries", 0.95)})
        result, cache = classify_expenses(rows, ["Fee", "Groceries"], "categories-v1", {"entries": {}}, client)
        self.assertEqual(client.classified_ids, [["txn-1", "txn-3"]])
        self.assertEqual([row.ynab_category for row in result], ["Fee", "Fee", "Groceries"])
        self.assertEqual(len(cache["entries"]), 2)


if __name__ == "__main__":
    unittest.main()

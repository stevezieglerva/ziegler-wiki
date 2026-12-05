"""Canonical transaction models and CSV column definitions."""

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import Any

CSV_COLUMNS = (
    "transaction_id",
    "account",
    "transaction_date",
    "posted_date",
    "merchant",
    "description",
    "original_description",
    "signed_amount",
    "original_amount",
    "status",
    "source_file",
    "source_row",
    "transaction_kind",
    "transfer_target",
    "ynab_category",
    "classification_status",
    "classification_suggestion",
    "classification_confidence",
    "classification_source",
)


@dataclass(frozen=True)
class Transaction:
    """One normalized transaction before or after classification."""

    transaction_id: str
    account: str
    transaction_date: str
    posted_date: str
    merchant: str
    description: str
    original_description: str
    signed_amount: Decimal
    original_amount: str
    status: str
    source_file: str
    source_row: str
    transaction_kind: str = ""
    transfer_target: str = ""
    ynab_category: str = ""
    classification_status: str = ""
    classification_suggestion: str = ""
    classification_confidence: float | None = None
    classification_source: str = ""
    source_category: str = ""
    merchant_key: str = ""
    provenance: tuple[str, ...] = ()

    def with_fields(self, **changes: Any) -> "Transaction":
        """Return a transaction with selected fields changed."""
        return replace(self, **changes)

    def as_csv_row(self) -> dict[str, str]:
        """Render stable, user-facing CSV values."""
        row = {name: str(getattr(self, name, "")) for name in CSV_COLUMNS}
        row["signed_amount"] = f"{self.signed_amount:.2f}"
        row["classification_confidence"] = (
            "" if self.classification_confidence is None else f"{self.classification_confidence:.4f}"
        )
        return row

"""Stable identity helpers for normalized transactions."""

import hashlib
import re

from .financial_models import Transaction


def normalize_merchant(value: str) -> str:
    """Make a readable merchant while removing masked account fragments."""
    text = re.sub(r"\*{2,}\S*", " ", value or "")
    text = re.sub(r"X{3,}[A-Z0-9-]*", " ", text, flags=re.IGNORECASE)
    return " ".join(text.split()).strip()


def merchant_key(merchant: str) -> str:
    """Make a case and punctuation insensitive merchant key."""
    return re.sub(r"[^a-z0-9]+", "", merchant.casefold())


def identity_key(transaction: Transaction) -> str:
    """Return the account-scoped key used for IDs and cache entries."""
    fields = (
        transaction.account,
        transaction.merchant_key,
        f"{transaction.signed_amount:.2f}",
        transaction.transaction_date,
    )
    return "|".join(fields)


def transaction_id(transaction: Transaction) -> str:
    """Hash the stable identity into a compact user-facing ID."""
    digest = hashlib.sha256(identity_key(transaction).encode("utf-8")).hexdigest()
    return f"txn_{digest[:24]}"

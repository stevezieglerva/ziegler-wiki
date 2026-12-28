"""Stable identity helpers for normalized transactions."""

from __future__ import annotations

import hashlib
import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .financial_models import Transaction


def normalize_merchant(value: str) -> str:
    """Make a readable merchant while removing masked account fragments."""
    text = re.sub(r"\*{2,}\S*", " ", value or "")
    text = re.sub(r"X{3,}[A-Z0-9-]*", " ", text, flags=re.IGNORECASE)
    return " ".join(text.split()).strip()


def merchant_key(merchant: str) -> str:
    """Make a case and punctuation insensitive merchant key."""
    return re.sub(r"[^a-z0-9]+", "", merchant.casefold())


def normalize_payee_abbr(payee: str) -> str:
    """Remove digits and symbols, then keep the first word within ten characters."""
    letters_and_spaces = "".join(
        character for character in (payee or "") if character.isalpha() or character.isspace()
    )
    prefix = " ".join(letters_and_spaces.split())[:10].strip()
    return prefix.split(" ", 1)[0].upper() if prefix else ""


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

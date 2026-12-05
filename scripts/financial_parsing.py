"""Parsing primitives for the supported bank export formats."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Callable

from .financial_identity import merchant_key, normalize_merchant
from .financial_models import Transaction


def parse_date(value: str) -> str:
    """Parse supported bank date formats into ISO dates."""
    clean = (value or "").strip()
    if not clean:
        return ""
    for pattern in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%b %d, %Y"):
        try:
            return datetime.strptime(clean, pattern).date().isoformat()
        except ValueError:
            continue
    raise ValueError(f"Unsupported transaction date: {value!r}")


def parse_amount(value: str, source: str, row_number: int) -> Decimal:
    """Parse a monetary cell with a useful source error."""
    try:
        return Decimal((value or "").strip().replace(",", ""))
    except InvalidOperation as exc:
        raise ValueError(f"Invalid amount in {source}:{row_number}: {value!r}") from exc


@dataclass(frozen=True)
class SourceValues:
    """Parsed values shared by all source-specific parsers."""

    account: str
    source_file: str
    row_number: int
    transaction_date: str
    posted_date: str
    merchant: str
    description: str
    original_description: str
    original_amount: str
    signed_amount: Decimal
    status: str
    source_category: str


def make_transaction(values: SourceValues) -> Transaction:
    """Build one canonical transaction from parsed source values."""
    clean_merchant = normalize_merchant(values.merchant)
    provenance = (f"{values.source_file}:{values.row_number}",)
    return Transaction(
        transaction_id="",
        account=values.account,
        transaction_date=values.transaction_date,
        posted_date=values.posted_date,
        merchant=clean_merchant,
        description=values.description.strip(),
        original_description=values.original_description.strip(),
        signed_amount=values.signed_amount,
        original_amount=values.original_amount.strip(),
        status=values.status,
        source_file=values.source_file,
        source_row=str(values.row_number),
        source_category=values.source_category.strip(),
        merchant_key=merchant_key(clean_merchant),
        provenance=provenance,
    )


Parser = Callable[[str, str, int, dict[str, str]], Transaction]

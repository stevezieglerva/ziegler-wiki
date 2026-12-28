"""Reconcile equivalent transactions between website pages and CSV exports."""

from collections.abc import Callable
from datetime import date

from .financial_models import Transaction

POSTED_DATE_WINDOW_DAYS = 7


def _date(value: str) -> date:
    return date.fromisoformat(value)


def _is_text_export_duplicate(left: Transaction, right: Transaction) -> bool:
    if left.account != right.account or left.signed_amount != right.signed_amount:
        return False
    left_is_text = left.source_file.endswith(".txt")
    right_is_text = right.source_file.endswith(".txt")
    if left_is_text == right_is_text or ";" in left.source_file + right.source_file:
        return False
    if not left.merchant_key or not right.merchant_key:
        return False
    if left.account == "Capital One savings":
        return left.transaction_date == right.transaction_date and (
            left.merchant_key in right.merchant_key or right.merchant_key in left.merchant_key
        )
    if left.account != "Discover card via Capital One":
        return False
    page, export = (left, right) if left_is_text else (right, left)
    return (
        export.source_file.endswith(".csv")
        and page.status.casefold() == export.status.casefold() == "posted"
        and page.merchant_key == export.merchant_key
        and bool(page.posted_date)
        and page.posted_date == export.posted_date
        and page.transaction_date == page.posted_date
        and export.transaction_date != export.posted_date
        and abs((_date(page.transaction_date) - _date(export.transaction_date)).days)
        <= POSTED_DATE_WINDOW_DAYS
    )


def collapse_text_export_duplicates(
    rows: list[Transaction], merge: Callable[[list[Transaction]], Transaction]
) -> list[Transaction]:
    """Merge matching savings and Discover website/CSV rows, retaining provenance."""
    result: list[Transaction] = []
    for row in rows:
        match = next(
            (i for i, existing in enumerate(result) if _is_text_export_duplicate(existing, row)),
            None,
        )
        if match is None:
            result.append(row)
        else:
            result[match] = merge([result[match], row])
    return result

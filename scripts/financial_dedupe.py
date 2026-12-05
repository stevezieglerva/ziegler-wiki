"""Account-scoped duplicate and pending-to-posted reconciliation."""

from datetime import date
from itertools import groupby

from .financial_identity import transaction_id
from .financial_models import Transaction

PENDING_POSTED_WINDOW_DAYS = 7


def _date(value: str) -> date:
    return date.fromisoformat(value)


def _exact_key(transaction: Transaction) -> tuple[str, str, str, str]:
    return (
        transaction.account,
        transaction.merchant_key,
        f"{transaction.signed_amount:.2f}",
        transaction.transaction_date,
    )


def _preferred(rows: list[Transaction]) -> Transaction:
    """Prefer posted records and then deterministic source order."""
    return sorted(
        rows,
        key=lambda row: (
            row.status.casefold() != "posted",
            row.source_file,
            row.source_row,
        ),
    )[0]


def _merge(rows: list[Transaction]) -> Transaction:
    """Keep the preferred record and append all provenance."""
    chosen = _preferred(rows)
    provenance = tuple(sorted({item for row in rows for item in row.provenance}))
    files = sorted({row.source_file for row in rows})
    return chosen.with_fields(
        source_file="; ".join(files),
        source_row="; ".join(provenance),
        provenance=provenance,
    )


def _collapse_exact(rows: list[Transaction]) -> list[Transaction]:
    ordered = sorted(rows, key=_exact_key)
    return [_merge(list(group)) for _, group in groupby(ordered, key=_exact_key)]


def _text_export_duplicate(left: Transaction, right: Transaction) -> bool:
    """Match abbreviated savings-page descriptions to CSV descriptions."""
    if left.account != "Capital One savings" or right.account != left.account:
        return False
    if left.transaction_date != right.transaction_date or left.signed_amount != right.signed_amount:
        return False
    if (".txt" in left.source_file) == (".txt" in right.source_file):
        return False
    if not left.merchant_key or not right.merchant_key:
        return False
    return left.merchant_key in right.merchant_key or right.merchant_key in left.merchant_key


def _collapse_text_export_duplicates(rows: list[Transaction]) -> list[Transaction]:
    result: list[Transaction] = []
    for row in rows:
        match = next(
            (index for index, existing in enumerate(result) if _text_export_duplicate(existing, row)),
            None,
        )
        if match is None:
            result.append(row)
        else:
            result[match] = _merge([result[match], row])
    return result


def _same_transaction(left: Transaction, right: Transaction) -> bool:
    if left.account != right.account or left.merchant_key != right.merchant_key:
        return False
    if left.signed_amount != right.signed_amount:
        return False
    if left.status.casefold() == right.status.casefold():
        return False
    return abs((_date(left.transaction_date) - _date(right.transaction_date)).days) <= PENDING_POSTED_WINDOW_DAYS


def _collapse_pending_posted(rows: list[Transaction]) -> list[Transaction]:
    pairs: dict[int, int] = {}
    used_posted: set[int] = set()
    for pending_index, pending in enumerate(rows):
        if pending.status.casefold() != "pending":
            continue
        candidates = [
            (abs((_date(pending.transaction_date) - _date(other.transaction_date)).days), other_index)
            for other_index, other in enumerate(rows)
            if other_index not in used_posted and _same_transaction(pending, other)
        ]
        if candidates:
            _, posted_index = min(candidates, key=lambda item: (item[0], item[1]))
            pairs[pending_index] = posted_index
            used_posted.add(posted_index)

    paired_pending = {posted: pending for pending, posted in pairs.items()}
    used: set[int] = set()
    result: list[Transaction] = []
    for index, row in enumerate(rows):
        if index in used:
            continue
        if index in pairs:
            posted_index = pairs[index]
            result.append(_merge([row, rows[posted_index]]))
            used.update({index, posted_index})
        elif index in paired_pending:
            pending_index = paired_pending[index]
            result.append(_merge([rows[pending_index], row]))
            used.update({index, pending_index})
        else:
            result.append(row)
            used.add(index)
    return result


def deduplicate(rows: list[Transaction]) -> list[Transaction]:
    """Deduplicate only within an account and assign stable transaction IDs."""
    collapsed = _collapse_pending_posted(_collapse_text_export_duplicates(_collapse_exact(rows)))
    identified = [row.with_fields(transaction_id=transaction_id(row)) for row in collapsed]
    return sorted(
        identified,
        key=lambda row: (
            row.account,
            row.transaction_date,
            row.posted_date,
            row.merchant_key,
            f"{row.signed_amount:.2f}",
            row.transaction_id,
        ),
    )

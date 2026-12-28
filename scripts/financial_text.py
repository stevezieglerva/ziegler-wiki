"""Parsers for copied account-page text snapshots."""

from decimal import Decimal
from pathlib import Path
import re

from .financial_models import Transaction
from .financial_parsing import SourceValues, make_transaction, parse_amount, parse_date
from .financial_text_discover import parse_discover_card_page
from .financial_text_investments import parse_trowe_activity_page
from .financial_text_savings import parse_savings_page

DATE_PREFIX = re.compile(r"^(?P<date>[A-Z][a-z]{2} \d{2}, \d{4})(?P<tail>.*)$")
MONEY = re.compile(r"(?<![\w])(?P<value>[+-]?\$[\d,]+\.\d{2})")
MONTH = re.compile(r"^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)$")
DAY = re.compile(r"^\d{1,2}$")


def _date_tail(line: str) -> tuple[str, str] | None:
    match = DATE_PREFIX.match(line.strip())
    if not match:
        return None
    tail = re.sub(r"^[A-Z][a-z]+ \d{2},? \d{4}", "", match.group("tail"))
    return parse_date(match.group("date")), tail.strip()


def _clean_label(value: str) -> str:
    value = re.sub(r",?\s+opens popup$", "", value.strip(), flags=re.IGNORECASE)
    value = re.sub(r"^pending", "", value, flags=re.IGNORECASE)
    value = re.sub(r"^Category\s+", "", value, flags=re.IGNORECASE)
    return value.strip(" ,\t")


def _amount(text: str, source: str, line: int) -> tuple[str, Decimal]:
    match = MONEY.search(text)
    if not match:
        raise ValueError(f"Missing amount in {source}:{line}")
    raw = match.group("value").replace("$", "")
    return raw, parse_amount(raw, source, line)


def _transaction(
    account: str,
    source: str,
    line: int,
    date: str,
    merchant: str,
    category: str,
    raw: str,
    signed: Decimal,
    status: str,
) -> Transaction:
    return make_transaction(SourceValues(
        account, source, line, date, date if status == "Posted" else "", merchant,
        merchant, merchant, raw, signed, status, category,
    ))


def _date_indices(lines: list[str], start: int, end: int) -> list[int]:
    return [index for index in range(start, end) if _date_tail(lines[index])]


def _page_bounds(lines: list[str]) -> tuple[int, int]:
    start = next(index for index, line in enumerate(lines) if line == "Transaction History")
    end = next((index for index in range(start, len(lines)) if lines[index] == "Click to sort"), len(lines))
    return start + 1, end


def parse_usaa_visa_page(account: str, source: str, lines: list[str]) -> list[Transaction]:
    """Parse the USAA Visa transaction-history paste."""
    start, end = _page_bounds(lines)
    rows = []
    for index in _date_indices(lines, start, end):
        parsed = _date_tail(lines[index])
        if not parsed:
            continue
        date, tail = parsed
        pending = "pending" in lines[index + 1].casefold()
        category_line = lines[index + 2] if pending else lines[index + 1]
        raw, amount = _amount("\n".join(lines[index:index + 3]), source, index + 1)
        category = _clean_label(MONEY.sub("", category_line))
        rows.append(_transaction(
            account, source, index + 1, date, _clean_label(tail), category,
            raw, -amount, "Pending" if pending else "Posted",
        ))
    return rows


def _checking_fields(tail: str, block: list[str]) -> list[str]:
    fields = []
    for line in ([tail] if tail else []) + block[1:]:
        if "pendinghelp" in line.casefold():
            continue
        for field in line.split("\t"):
            field = _clean_label(MONEY.sub("", field))
            if field:
                fields.append(field)
    return fields


def parse_usaa_checking_page(account: str, source: str, lines: list[str]) -> list[Transaction]:
    """Parse the USAA checking transaction-history paste."""
    start, end = _page_bounds(lines)
    starts = _date_indices(lines, start, end)
    rows = []
    for position, index in enumerate(starts):
        block_end = starts[position + 1] if position + 1 < len(starts) else end
        parsed = _date_tail(lines[index])
        if not parsed:
            continue
        date, tail = parsed
        block = lines[index:block_end]
        raw, amount = _amount("\n".join(block), source, index + 1)
        fields = _checking_fields(tail, block)
        merchant = fields[0] if fields else ""
        category = fields[1] if len(fields) > 1 else ""
        status = "Pending" if "pending" in "\n".join(block).casefold() else "Posted"
        rows.append(_transaction(
            account, source, index + 1, date, merchant, category, raw, amount, status,
        ))
    return rows


def normalize_text_file(path: Path, account: str, source: str) -> list[Transaction]:
    """Parse one copied account page using its account-specific layout."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if account == "USAA Visa":
        return parse_usaa_visa_page(account, source, lines)
    if account == "USAA checking":
        return parse_usaa_checking_page(account, source, lines)
    if account == "Discover card via Capital One":
        return parse_discover_card_page(account, source, lines)
    if account == "T. Rowe Price":
        return parse_trowe_activity_page(account, source, lines)
    if account in {"E*TRADE", "Vanguard"}:
        return []
    if account == "Capital One savings":
        return parse_savings_page(account, source, lines)
    raise ValueError(f"Unsupported financial text source: {path}")

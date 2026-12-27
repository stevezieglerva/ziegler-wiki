"""Parser for Capital One card account-page text."""

import re

from .financial_models import Transaction
from .financial_parsing import SourceValues, make_transaction, parse_amount, parse_date

MONTHS = {
    "Jan": 1,
    "Feb": 2,
    "Mar": 3,
    "Apr": 4,
    "May": 5,
    "Jun": 6,
    "Jul": 7,
    "Aug": 8,
    "Sep": 9,
    "Oct": 10,
    "Nov": 11,
    "Dec": 12,
}
DAY = re.compile(r"^\d{1,2}$")
MONEY = re.compile(r"^[+-]?\$[\d,]+\.\d{2}$")
PAGE_DATE = re.compile(r"(?<!\d)(20\d{2})-\d{2}-\d{2}(?!\d)")


def _source_year(source: str) -> int:
    match = PAGE_DATE.search(source)
    if not match:
        raise ValueError(f"Missing dated filename for card-page transactions: {source}")
    return int(match.group(1))


def _row_starts(lines: list[str], start: int, end: int) -> list[int]:
    return [
        index for index in range(start, end - 1)
        if lines[index].strip() in MONTHS and DAY.fullmatch(lines[index + 1].strip())
    ]


def _parse_row(
    account: str, source: str, line: int, date: str, block: list[str]
) -> Transaction:
    values = [value.strip() for value in block if value.strip()]
    amount_index = next(
        (index for index, value in enumerate(values) if MONEY.fullmatch(value)), None
    )
    if amount_index is None or amount_index == 0:
        raise ValueError(f"Missing card transaction fields in {source}:{line}")
    raw = values[amount_index].replace("$", "")
    amount = parse_amount(raw, source, line)
    merchant = values[0]
    category = values[1] if amount_index > 1 else ""
    return make_transaction(SourceValues(
        account, source, line, date, date, merchant, merchant, merchant,
        raw, -amount, "Posted", category,
    ))


def parse_discover_card_page(
    account: str, source: str, lines: list[str]
) -> list[Transaction]:
    """Parse dated posted rows; this page omits dates for pending transactions."""
    section_start = lines.index("Recent Transactions") + 1
    section_end = next(
        index for index in range(section_start, len(lines)) if lines[index] == "Total:"
    )
    starts = _row_starts(lines, section_start, section_end)
    year = _source_year(source)
    previous_month = None
    rows = []
    for position, index in enumerate(starts):
        month = lines[index].strip()
        month_number = MONTHS[month]
        if previous_month is not None and month_number > previous_month:
            year -= 1
        date = parse_date(f"{month} {lines[index + 1].strip()}, {year}")
        block_end = starts[position + 1] if position + 1 < len(starts) else section_end
        rows.append(_parse_row(account, source, index + 1, date, lines[index + 2:block_end]))
        previous_month = month_number
    return rows

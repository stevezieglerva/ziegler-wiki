"""Parser for Capital One savings account-page text."""

from datetime import datetime
from decimal import Decimal
import re

from .financial_models import Transaction
from .financial_parsing import SourceValues, make_transaction, parse_amount, parse_date

MONTH = re.compile(r"^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)$")
DAY = re.compile(r"^\d{1,2}$")
MONEY = re.compile(r"(?P<value>[+-]?\$[\d,]+\.\d{2})")


def _source_year(source: str) -> int:
    match = re.search(r"(?<!\d)(20\d{2})-\d{2}-\d{2}(?!\d)", source)
    return int(match.group(1)) if match else datetime.now().year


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
    description: str,
    category: str,
    raw: str,
    amount: Decimal,
) -> Transaction:
    return make_transaction(SourceValues(
        account, source, line, date, date, description, description, description,
        raw, amount, "Posted", category,
    ))


def _amount_index(lines: list[str], start: int) -> int | None:
    for candidate in range(start + 2, len(lines)):
        if re.match(r"^[+-]\$", lines[candidate].strip()):
            return candidate
    return None


def _parse_block(
    account: str, source: str, year: int, index: int, lines: list[str]
) -> tuple[Transaction, int] | None:
    date = parse_date(f"{lines[index]} {lines[index + 1]}, {year}")
    amount_index = _amount_index(lines, index)
    if amount_index is None:
        return None
    values = [line.strip() for line in lines[index + 2:amount_index] if line.strip()]
    raw, amount = _amount(lines[amount_index], source, amount_index + 1)
    row = _transaction(
        account, source, index + 1, date, values[0],
        values[1] if len(values) > 1 else "", raw, amount,
    )
    return row, amount_index + 1


def parse_savings_page(account: str, source: str, lines: list[str]) -> list[Transaction]:
    """Parse Capital One savings month/day transaction blocks."""
    start = next(index for index, line in enumerate(lines) if line == "Past Transactions")
    year = _source_year(source)
    rows = []
    index = start + 1
    while index + 1 < len(lines):
        year_match = re.match(r"^(20\d{2}) Transactions$", lines[index])
        if year_match:
            year = int(year_match.group(1))
            index += 1
            continue
        if not MONTH.match(lines[index]) or not DAY.match(lines[index + 1]):
            index += 1
            continue
        parsed = _parse_block(account, source, year, index, lines)
        if parsed is None:
            break
        row, index = parsed
        rows.append(row)
    return rows

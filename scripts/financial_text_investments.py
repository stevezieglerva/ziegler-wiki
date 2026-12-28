"""Parsers for investment account-page activity summaries."""

import re

from .financial_models import Transaction
from .financial_parsing import SourceValues, make_transaction, parse_amount, parse_date

DATE = re.compile(r"^\d{2}/\d{2}/\d{4}$")
MONEY = re.compile(r"^[+-]?\$[\d,]+\.\d{2}$")


def parse_trowe_activity_page(
    account: str, source: str, lines: list[str]
) -> list[Transaction]:
    """Parse explicitly dated T. Rowe Price investment activity rows."""
    start = lines.index("Activity Summary") + 1
    end = next(
        (index for index in range(start, len(lines)) if lines[index] == "View all Activity"),
        len(lines),
    )
    rows = []
    for index in range(start + 2, end):
        if not DATE.fullmatch(lines[index].strip()):
            continue
        description = lines[index - 2].strip()
        raw = lines[index - 1].strip().replace("$", "")
        if not MONEY.fullmatch(lines[index - 1].strip()):
            continue
        amount = parse_amount(raw, source, index)
        date = parse_date(lines[index].strip())
        rows.append(make_transaction(SourceValues(
            account, source, index - 1, date, date, description, description,
            description, raw, amount, "Posted", "Investment activity",
        )))
    return rows

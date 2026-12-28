"""Extract dated balances from copied account-page text."""

from decimal import Decimal
from pathlib import Path
import re

from .financial_models import AccountBalance
from .financial_parsing import parse_amount, parse_date

MONEY = re.compile(r"(?<![\w])(?P<value>\$[\d,]+\.\d{2})")
PAGE_DATE = re.compile(r"(?<!\d)(20\d{2}-\d{2}-\d{2})(?!\d)")


def _as_of_date(source: str) -> str:
    match = PAGE_DATE.search(source)
    if not match:
        raise ValueError(f"Missing dated filename for account balance: {source}")
    return match.group(1)


def _investment_as_of_date(lines: list[str], source: str) -> str:
    page = "\n".join(lines)
    numeric = re.search(r"\bas of (\d{1,2}/\d{1,2}/\d{4})", page, re.IGNORECASE)
    if numeric:
        return parse_date(numeric.group(1))
    market_close = re.search(
        r"\bMarket Closed ([A-Z][a-z]{2} \d{1,2}, 20\d{2})", page
    )
    if market_close:
        return parse_date(market_close.group(1))
    return _as_of_date(source)


def _amount(line: str, source: str) -> Decimal | None:
    match = MONEY.search(line)
    if not match:
        return None
    return parse_amount(match.group("value").replace("$", ""), source, 0)


def _find_amount(lines: list[str], start: int, source: str, limit: int = 8) -> Decimal:
    for line in lines[start:start + limit]:
        amount = _amount(line, source)
        if amount is not None:
            return amount
    raise ValueError(f"Missing balance amount in {source}")


def _snapshot(
    account: str,
    source: str,
    balance_type: str,
    balance: Decimal,
    available_credit: Decimal | None = None,
    credit_limit: Decimal | None = None,
) -> AccountBalance:
    return AccountBalance(
        account, _as_of_date(source), balance_type, balance,
        available_credit, credit_limit, source,
    )


def _checking_balance(account: str, source: str, lines: list[str]) -> AccountBalance | None:
    for line in lines:
        if line.startswith("Available Balance:"):
            balance = _amount(line, source)
            if balance is not None:
                return _snapshot(account, source, "available_balance", balance)
    return None


def _visa_balance(account: str, source: str, lines: list[str]) -> AccountBalance | None:
    current_index = next((i for i, line in enumerate(lines) if line == "Current Balance"), None)
    available_index = next((i for i, line in enumerate(lines) if line == "Available Credit"), None)
    limit_index = next((i for i, line in enumerate(lines) if line == "Credit Limit"), None)
    if current_index is None or available_index is None or limit_index is None:
        return None
    current = _find_amount(lines, max(0, current_index - 1), source, 1)
    available = _find_amount(lines, max(0, available_index - 1), source, 1)
    limit = _find_amount(lines, limit_index + 1, source, 8)
    return _snapshot(account, source, "current_balance", current, available, limit)


def _savings_balance(account: str, source: str, lines: list[str]) -> AccountBalance | None:
    index = next((i for i, line in enumerate(lines) if line == "AVAILABLE BALANCE"), None)
    if index is None:
        return None
    balance = _find_amount(lines, index + 1, source, 8)
    return _snapshot(account, source, "available_balance", balance)


def _investment_balance(
    account: str, source: str, lines: list[str], label: str
) -> AccountBalance | None:
    index = next((i for i, line in enumerate(lines) if label.casefold() in line.casefold()), None)
    if index is None:
        return None
    balance = _find_amount(lines, index + 1, source)
    return AccountBalance(
        account, _investment_as_of_date(lines, source), "investment_balance",
        balance, source_file=source,
    )


def normalize_balance_file(path: Path, account: str, source: str) -> AccountBalance | None:
    """Extract one balance snapshot from a supported account-page paste."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if account == "USAA checking":
        return _checking_balance(account, source, lines)
    if account == "USAA Visa":
        return _visa_balance(account, source, lines)
    if account == "Capital One savings":
        return _savings_balance(account, source, lines)
    investment_labels = {
        "E*TRADE": "Total Assets",
        "T. Rowe Price": "General Services Member",
        "Vanguard": "Ending balance",
    }
    if account in investment_labels:
        return _investment_balance(account, source, lines, investment_labels[account])
    return None

"""CSV discovery and account-export normalization."""

from pathlib import Path

from .financial_balances import normalize_balance_file
from .financial_models import AccountBalance, Transaction
from .financial_text import normalize_text_file
from .financial_parsing import (
    Parser,
    SourceValues,
    make_transaction,
    parse_amount,
    parse_date,
)

ACCOUNT_NAMES = {
    "usaa-checking": "USAA checking",
    "usaa-visa": "USAA Visa",
    "discover-card-capital-one": "Discover card via Capital One",
    "capital-one-savings": "Capital One savings",
    "wells-fargo-old-checking": "Wells Fargo old checking",
    "investment_etrade": "E*TRADE",
    "investment_troweprice": "T. Rowe Price",
    "investment_vanguard": "Vanguard",
}


def account_name(path: Path) -> str:
    """Resolve a raw account directory to the canonical account name."""
    for parent in path.parents:
        if parent.name in ACCOUNT_NAMES:
            return ACCOUNT_NAMES[parent.name]
    raise ValueError(f"CSV is outside a supported account directory: {path}")


def source_name(path: Path, input_dir: Path) -> str:
    """Use a stable path relative to the raw accounts parent."""
    return path.relative_to(input_dir.parent).as_posix()


def usaa_parser(account: str, source: str, line: int, row: dict[str, str]) -> Transaction:
    """Normalize USAA checking and Visa exports."""
    raw = parse_amount(row["Amount"], source, line)
    signed = raw if account == "USAA checking" else -raw
    status = row.get("Status", "").strip().title() or "Posted"
    date = parse_date(row.get("Date", ""))
    posted = date if status.casefold() == "posted" else ""
    return make_transaction(SourceValues(
        account, source, line, date, posted, row.get("Description", ""),
        row.get("Description", ""), row.get("Original Description", ""),
        row.get("Amount", ""), signed, status, row.get("Category", ""),
    ))


def discover_parser(account: str, source: str, line: int, row: dict[str, str]) -> Transaction:
    """Normalize Capital One/Discover debit and credit columns."""
    debit = (row.get("Debit") or "").strip()
    credit = (row.get("Credit") or "").strip()
    raw_value = debit or credit or "0"
    raw = parse_amount(raw_value, source, line)
    signed = -raw if debit else raw
    posted_date = parse_date(row.get("Posted Date", ""))
    date = parse_date(row.get("Transaction Date", ""))
    status = "Posted" if posted_date else "Pending"
    return make_transaction(SourceValues(
        account, source, line, date, posted_date, row.get("Description", ""),
        row.get("Description", ""), row.get("Description", ""), raw_value, signed,
        status, row.get("Category", ""),
    ))


def savings_parser(account: str, source: str, line: int, row: dict[str, str]) -> Transaction:
    """Normalize Capital One savings credit/debit rows."""
    raw = parse_amount(row.get("Transaction Amount", ""), source, line)
    kind = row.get("Transaction Type", "").strip().casefold()
    if kind not in {"credit", "debit"}:
        raise ValueError(f"Unsupported savings transaction type in {source}:{line}")
    signed = raw if kind == "credit" else -raw
    date = parse_date(row.get("Transaction Date", ""))
    return make_transaction(SourceValues(
        account, source, line, date, date, row.get("Transaction Description", ""),
        row.get("Transaction Description", ""), row.get("Transaction Description", ""),
        row.get("Transaction Amount", ""), signed, "Posted", kind,
    ))


def wells_parser(account: str, source: str, line: int, row: dict[str, str]) -> Transaction:
    """Normalize the legacy Wells Fargo checking export."""
    raw = row.get("AMOUNT", "")
    amount = parse_amount(raw, source, line)
    date = parse_date(row.get("DATE", ""))
    status = row.get("STATUS", "").strip().title() or "Posted"
    return make_transaction(SourceValues(
        account, source, line, date, date if status == "Posted" else "",
        row.get("DESCRIPTION", ""), row.get("DESCRIPTION", ""), row.get("DESCRIPTION", ""),
        raw, amount, status, "",
    ))


def parser_for(headers: list[str]) -> Parser:
    """Select a parser from normalized header names."""
    header_set = {header.strip() for header in headers}
    if {"Date", "Description", "Original Description", "Amount", "Status"} <= header_set:
        return usaa_parser
    if {"Transaction Date", "Posted Date", "Description", "Debit", "Credit"} <= header_set:
        return discover_parser
    if {"Account Number", "Transaction Description", "Transaction Date", "Transaction Type"} <= header_set:
        return savings_parser
    if {"DATE", "DESCRIPTION", "AMOUNT", "STATUS"} <= header_set:
        return wells_parser
    raise ValueError(f"Unsupported financial CSV headers: {headers}")


def normalize_file(path: Path, input_dir: Path) -> list[Transaction]:
    """Normalize every data row in one supported CSV."""
    source = source_name(path, input_dir)
    account = account_name(path)
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        import csv
        reader = csv.DictReader(handle)
        parser = parser_for(reader.fieldnames or [])
        return [parser(account, source, line, row) for line, row in enumerate(reader, 2) if any(row.values())]


def scan_transactions(input_dir: Path) -> list[Transaction]:
    """Scan supported account exports and pasted pages in path order."""
    files = sorted(path for path in input_dir.rglob("*") if path.suffix in {".csv", ".txt"})
    rows = []
    for path in files:
        account = account_name(path)
        source = source_name(path, input_dir)
        if path.suffix == ".txt":
            rows.extend(normalize_text_file(path, account, source))
        else:
            rows.extend(normalize_file(path, input_dir))
    return rows


def scan_account_balances(input_dir: Path) -> list[AccountBalance]:
    """Scan dated account-page pastes for balance snapshots."""
    files = sorted(input_dir.rglob("*.txt"))
    balances = []
    for path in files:
        account = account_name(path)
        source = source_name(path, input_dir)
        balance = normalize_balance_file(path, account, source)
        if balance is not None:
            balances.append(balance)
    return balances

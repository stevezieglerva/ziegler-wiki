"""Local transfer and income rules."""

from dataclasses import replace

from .financial_models import Transaction


def transfer_target(transaction: Transaction) -> str:
    """Return the local transfer destination, if one is recognizable."""
    text = f"{transaction.merchant} {transaction.description} {transaction.source_category}".casefold()
    target = ""
    if "discover" in text:
        target = "Discover card via Capital One" if transaction.account == "USAA checking" else "USAA checking"
    elif "target" in text and ("card" in text or "redcard" in text):
        target = "Target RedCard" if transaction.account == "USAA checking" else "USAA checking"
    elif "apple cash" in text or "apple pay" in text:
        target = "Apple Cash"
    elif transaction.account == "Capital One savings" and "usaa" in text:
        target = "USAA checking"
    elif transaction.account == "USAA checking" and "capital one" in text and "credit card payment" in text:
        target = "Discover card via Capital One"
    elif transaction.account == "USAA checking" and "capital one" in text and "transfer" in text:
        target = "Capital One savings"
    elif transaction.account == "USAA checking" and (
        "usaa credit card" in text or "usaa visa" in text
    ):
        target = "USAA Visa"
    elif transaction.account == "USAA Visa" and (
        "credit card payment" in text or "automatic payment" in text
    ):
        target = "USAA checking"
    elif transaction.account == "Discover card via Capital One" and "payment" in text:
        target = "USAA checking"
    elif transaction.source_category.casefold() == "transfer":
        target = "USAA checking" if transaction.account != "USAA checking" else "Capital One savings"
    return target


def apply_local_rules(transaction: Transaction) -> Transaction:
    """Assign transfer/income kinds without an API call."""
    target = transfer_target(transaction)
    if target:
        return replace(
            transaction,
            transaction_kind="transfer",
            transfer_target=target,
            ynab_category="",
            classification_status="not_applicable",
            classification_source="local_rule",
        )
    kind = "income" if transaction.signed_amount > 0 else "expense"
    return replace(
        transaction,
        transaction_kind=kind,
        transfer_target="",
        ynab_category="",
        classification_status="not_applicable" if kind == "income" else "pending",
        classification_source="local_rule" if kind == "income" else "",
    )

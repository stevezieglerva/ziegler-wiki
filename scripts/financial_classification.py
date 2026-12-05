"""Classification orchestration, confidence policy, and sidecar caching."""

from dataclasses import dataclass, replace
from typing import Protocol

from .financial_api import DecisionAnswer
from .financial_identity import merchant_key
from .financial_models import Transaction

CLASSIFIER_VERSION = "decisions-gpt-6-luna-merchant-v1"
CONFIDENCE_THRESHOLD = 0.80


class DecisionClient(Protocol):
    """Capability required by the classification use case."""

    def classify(self, transactions: list[Transaction], categories: list[str]) -> dict[str, DecisionAnswer]:
        """Return one answer per submitted transaction ID."""


@dataclass(frozen=True)
class ClassificationResult:
    """Normalized result used by both API and cache paths."""

    status: str
    suggestion: str = ""
    confidence: float | None = None
    source: str = "decisions_api"


def cache_key(transaction: Transaction, category_version: str) -> str:
    """Version cache entries by classifier, categories, and normalized merchant."""
    return f"{CLASSIFIER_VERSION}:{category_version}:merchant:{_merchant_key(transaction)}"


def _merchant_key(transaction: Transaction) -> str:
    return transaction.merchant_key or merchant_key(transaction.merchant)


def result_from_answer(answer: DecisionAnswer, categories: set[str]) -> ClassificationResult:
    """Apply refusal, confidence, and category validation rules."""
    if answer.answer_type == "refusal":
        return ClassificationResult("needs_review", source="decisions_api_refusal")
    if answer.answer_type != "choice" or answer.suggestion not in categories:
        return ClassificationResult("needs_review", source="decisions_api_error")
    confidence = answer.confidence
    if confidence is None or confidence < CONFIDENCE_THRESHOLD:
        return ClassificationResult("needs_review", answer.suggestion, confidence)
    return ClassificationResult("classified", answer.suggestion, confidence)


def apply_result(transaction: Transaction, result: ClassificationResult, source: str | None = None) -> Transaction:
    """Apply a classification while leaving review categories blank."""
    category = result.suggestion if result.status == "classified" else ""
    return replace(
        transaction,
        ynab_category=category,
        classification_status=result.status,
        classification_suggestion=result.suggestion,
        classification_confidence=result.confidence,
        classification_source=source or result.source,
    )


def _cache_result(entry: dict) -> ClassificationResult:
    return ClassificationResult(
        str(entry.get("status", "needs_review")),
        str(entry.get("suggestion", "")),
        entry.get("confidence"),
        str(entry.get("source", "cache")),
    )


def classify_expenses(
    transactions: list[Transaction],
    categories: list[str],
    category_version: str,
    cache: dict,
    client: DecisionClient | None,
) -> tuple[list[Transaction], dict]:
    """Classify each uncached merchant once and update the sidecar cache."""
    entries = cache.setdefault("entries", {})
    output = list(transactions)
    pending: dict[str, Transaction] = {}
    pending_indices: dict[str, list[int]] = {}
    for index, row in enumerate(transactions):
        if row.transaction_kind != "expense":
            continue
        key = cache_key(row, category_version)
        if key in entries:
            output[index] = apply_result(row, _cache_result(entries[key]), "cache")
            continue
        merchant_id = _merchant_key(row)
        pending.setdefault(merchant_id, row)
        pending_indices.setdefault(merchant_id, []).append(index)
    if pending:
        representatives = list(pending.values())
        results = _call_client(client, representatives, categories)
        for merchant_id, representative in pending.items():
            answer = results.get(representative.transaction_id, DecisionAnswer("error"))
            result = result_from_answer(answer, set(categories))
            for index in pending_indices[merchant_id]:
                output[index] = apply_result(output[index], result)
            if result.source != "decisions_api_error":
                entries[cache_key(representative, category_version)] = {
                    "status": result.status,
                    "suggestion": result.suggestion,
                    "confidence": result.confidence,
                    "source": result.source,
                }
    cache["classifier_version"] = CLASSIFIER_VERSION
    cache["category_version"] = category_version
    return output, cache


def _call_client(client: DecisionClient | None, rows: list[Transaction], categories: list[str]) -> dict[str, DecisionAnswer]:
    if client is None:
        return {row.transaction_id: DecisionAnswer("error") for row in rows}
    try:
        return client.classify(rows, categories)
    except Exception:
        return {row.transaction_id: DecisionAnswer("error") for row in rows}

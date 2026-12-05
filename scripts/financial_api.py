"""OpenAI Decisions API adapter with a privacy-limited payload."""

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from .financial_models import Transaction

MODEL = "gpt-6-luna"
DECISIONS_URL = "https://api.openai.com/v1/decisions"
MAX_QUESTIONS = 400


@dataclass(frozen=True)
class DecisionAnswer:
    """One typed answer returned by Decisions."""

    answer_type: str
    suggestion: str = ""
    confidence: float | None = None


class DecisionApiError(RuntimeError):
    """Raised when a Decisions request cannot be completed."""


def build_decision_payload(transactions: list[Transaction], categories: list[str]) -> dict:
    """Build a payload containing merchant names and category choices only."""
    choices = [{"value": label} for label in categories]
    questions = [
        {
            "type": "choice",
            "name": row.transaction_id,
            "instructions": f"Which YNAB category best fits merchant {row.merchant!r}?",
            "choices": choices,
        }
        for row in transactions
    ]
    return {
        "model": MODEL,
        "input": "Classify the merchant named in each independent question.",
        "questions": questions,
    }


def _answer_from_json(answer: dict) -> DecisionAnswer:
    if answer.get("type") == "choice":
        confidence = answer.get("confidence")
        return DecisionAnswer("choice", str(answer.get("choice", "")), confidence)
    if answer.get("type") == "refusal":
        return DecisionAnswer("refusal")
    return DecisionAnswer("error")


class OpenAIDecisionsClient:
    """Small standard-library HTTP client for the Decisions endpoint."""

    def __init__(self, api_key: str, timeout: float = 60.0) -> None:
        self._api_key = api_key
        self._timeout = timeout

    def classify(self, transactions: list[Transaction], categories: list[str]) -> dict[str, DecisionAnswer]:
        """Classify transactions in batches of at most 400 questions."""
        results: dict[str, DecisionAnswer] = {}
        for start in range(0, len(transactions), MAX_QUESTIONS):
            batch = transactions[start : start + MAX_QUESTIONS]
            results.update(self._classify_batch(batch, categories))
        return results

    def _classify_batch(
        self, transactions: list[Transaction], categories: list[str]
    ) -> dict[str, DecisionAnswer]:
        payload = json.dumps(build_decision_payload(transactions, categories), ensure_ascii=False).encode()
        request = urllib.request.Request(
            DECISIONS_URL,
            data=payload,
            headers={"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self._timeout) as response:
                data = json.load(response)
        except (OSError, urllib.error.HTTPError, json.JSONDecodeError) as exc:
            raise DecisionApiError("Decisions API request failed") from exc
        answers = data.get("answers", [])
        return {
            str(answer.get("name")): _answer_from_json(answer)
            for answer in answers
            if answer.get("name")
        }

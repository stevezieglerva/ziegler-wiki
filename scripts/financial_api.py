"""OpenAI Decisions API adapter with a privacy-limited payload."""

import json
import logging
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

from .financial_models import Transaction

MODEL = "gpt-6-luna"
DECISIONS_URL = "https://api.openai.com/v1/decisions"
MAX_QUESTIONS = 20
MAX_RATE_LIMIT_RETRIES = 3
RATE_LIMIT_WAIT_SECONDS = 60.0
MAX_AUTOMATIC_RETRY_WAIT_SECONDS = 60.0
LOGGER = logging.getLogger(__name__)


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
        """Classify transactions in batches sized for the Decisions token limit."""
        results: dict[str, DecisionAnswer] = {}
        for start in range(0, len(transactions), MAX_QUESTIONS):
            batch = transactions[start : start + MAX_QUESTIONS]
            try:
                results.update(self._classify_batch(batch, categories))
            except DecisionApiError as exc:
                LOGGER.warning(
                    "Decisions API batch unavailable; %d transactions need review: %s",
                    len(batch),
                    exc,
                )
        return results

    def _classify_batch(
        self, transactions: list[Transaction], categories: list[str]
    ) -> dict[str, DecisionAnswer]:
        payload = json.dumps(build_decision_payload(transactions, categories), ensure_ascii=False).encode()
        for attempt in range(MAX_RATE_LIMIT_RETRIES + 1):
            request = urllib.request.Request(
                DECISIONS_URL,
                data=payload,
                headers={"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(request, timeout=self._timeout) as response:
                    data = json.load(response)
                return _answers_from_response(data)
            except urllib.error.HTTPError as exc:
                if exc.code != 429 or attempt >= MAX_RATE_LIMIT_RETRIES:
                    raise DecisionApiError("Decisions API request failed") from exc
                delay = _rate_limit_delay(exc)
                if delay > MAX_AUTOMATIC_RETRY_WAIT_SECONDS:
                    raise DecisionApiError(
                        f"Decisions API rate limit requires waiting {delay:.0f} seconds"
                    ) from exc
                LOGGER.warning(
                    "Decisions API rate limited; retrying in %.1f seconds (%d/%d)",
                    delay,
                    attempt + 1,
                    MAX_RATE_LIMIT_RETRIES,
                )
                time.sleep(delay)
            except (OSError, json.JSONDecodeError) as exc:
                raise DecisionApiError("Decisions API request failed") from exc
        raise DecisionApiError("Decisions API request failed")


def _answers_from_response(data: dict) -> dict[str, DecisionAnswer]:
    answers = data.get("answers", [])
    return {
        str(answer.get("name")): _answer_from_json(answer)
        for answer in answers
        if answer.get("name")
    }


def _rate_limit_delay(error: urllib.error.HTTPError) -> float:
    retry_after_ms = error.headers.get("Retry-After-Ms")
    if retry_after_ms:
        try:
            return max(1.0, float(retry_after_ms) / 1000)
        except ValueError:
            pass
    retry_after = error.headers.get("Retry-After")
    try:
        delay = float(retry_after) if retry_after else RATE_LIMIT_WAIT_SECONDS
        return max(1.0, delay)
    except ValueError:
        return RATE_LIMIT_WAIT_SECONDS

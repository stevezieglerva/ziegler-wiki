"""Opt-in real Decisions API smoke test."""

import os
import unittest
from decimal import Decimal

from scripts.financial_api import OpenAIDecisionsClient
from scripts.financial_models import Transaction
from scripts.financial_secrets import AwsParameterProvider


@unittest.skipUnless(
    os.getenv("RUN_LIVE_FINANCE_TESTS") == "1",
    "set RUN_LIVE_FINANCE_TESTS=1 to run the paid integration check",
)
class LiveDecisionsTest(unittest.TestCase):
    def test_small_real_decisions_request(self) -> None:
        key = AwsParameterProvider("/ziegler-secrets-collection/openai/apikey").get()
        row = Transaction(
            "live-fixture", "fixture", "2026-01-01", "2026-01-01", "Example merchant",
            "", "", Decimal("-1.00"), "1.00", "Posted", "fixture.csv", "2",
        )
        answers = OpenAIDecisionsClient(key).classify([row], ["Fee"])
        self.assertIn("live-fixture", answers)

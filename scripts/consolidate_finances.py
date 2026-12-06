#!/usr/bin/env python3
"""Consolidate account exports into the categorized financial CSV."""

import argparse
import logging
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from scripts.financial_api import OpenAIDecisionsClient
    from scripts.financial_categories import load_category_config
    from scripts.financial_classification import classify_expenses
    from scripts.financial_dedupe import deduplicate
    from scripts.financial_rules import apply_local_rules
    from scripts.financial_secrets import AwsParameterProvider
    from scripts.financial_sources import scan_account_balances, scan_transactions
    from scripts.financial_storage import load_cache, write_balances, write_cache, write_transactions
else:
    from .financial_api import OpenAIDecisionsClient
    from .financial_categories import load_category_config
    from .financial_classification import classify_expenses
    from .financial_dedupe import deduplicate
    from .financial_rules import apply_local_rules
    from .financial_secrets import AwsParameterProvider
    from .financial_sources import scan_account_balances, scan_transactions
    from .financial_storage import load_cache, write_balances, write_cache, write_transactions

LOGGER = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = ROOT / "data/00-ziegler-wiki-raw/accounts"
DEFAULT_OUTPUT = ROOT / "data/10-categorized-files/💸 Finances/financial-transactions.csv"
DEFAULT_BALANCES = ROOT / "data/10-categorized-files/💸 Finances/financial-account-balances.csv"
DEFAULT_CACHE = ROOT / "data/10-categorized-files/💸 Finances/financial-transactions-classification-cache.json"
CATEGORY_CONFIG = Path(__file__).resolve().with_name("ynab_categories.json")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse the small set of useful CLI overrides."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--balances", type=Path, default=DEFAULT_BALANCES)
    parser.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    parser.add_argument("--offline", action="store_true", help="Skip Decisions API classification")
    return parser.parse_args(argv)


def build_client() -> OpenAIDecisionsClient:
    """Create the API client after retrieving the key at runtime."""
    parameter_name = "/ziegler-secrets-collection/openai/apikey"
    api_key = AwsParameterProvider(parameter_name).get()
    return OpenAIDecisionsClient(api_key)


def run(args: argparse.Namespace) -> int:
    """Run normalization, reconciliation, local rules, and classification."""
    categories, category_version = load_category_config(CATEGORY_CONFIG)
    rows = [apply_local_rules(row) for row in deduplicate(scan_transactions(args.input_dir))]
    cache = load_cache(args.cache)
    client = None if args.offline else build_client()
    rows, cache = classify_expenses(rows, categories, category_version, cache, client)
    write_transactions(args.output, rows)
    write_balances(args.balances, scan_account_balances(args.input_dir))
    write_cache(args.cache, cache)
    LOGGER.info("Wrote %d transactions to %s", len(rows), args.output)
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    return run(parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())

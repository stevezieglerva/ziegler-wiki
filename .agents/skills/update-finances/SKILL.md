---
name: update-finances
description: Refresh the categorized financial transaction and account-balance CSVs from raw account exports and copied website pages while preserving source files and avoiding duplicate transactions. Use when new financial data needs to be consolidated.
---

# Update Finances

Refresh the generated finance summaries from raw files under `data/00-ziegler-wiki-raw/accounts/`.

## Outputs

- `data/10-categorized-files/💸 Finances/financial-transactions.csv` — normalized transactions.
- `data/10-categorized-files/💸 Finances/financial-account-balances.csv` — dated balance snapshots parsed from account-page text.

## Workflow

1. Read the raw account inventory in `AGENTS.md`. Read `.context/recurring-financial-payments.md` when the update affects recurring-payment findings.
2. Inspect new or changed `.csv` and `.txt` files under the account folders. Confirm each account directory and file layout is supported by `scripts/financial_sources.py`, `scripts/financial_text.py`, and `scripts/financial_balances.py`. The scanner reads every CSV and text file recursively, so an unmapped account folder or unsupported text layout can stop the full run. Add the required account mapping or parser before running; if the source format cannot be interpreted reliably, report the blocker instead of silently skipping it.
3. Run `python3 scripts/consolidate_finances.py --offline` to refresh both CSVs without sending transaction details to the classification API. Use online classification only when the user asks for it; the default run retrieves the API key from AWS Systems Manager and classifies uncached expenses.
4. Review both outputs. Confirm expected accounts and source files appear in transaction provenance, amounts have the correct signs, and the latest dated page snapshots appear in the balances file. Do not calculate balances by summing transactions; the balance parser reads values shown on supported account pages. Never infer an absent balance or an undated transaction date.
5. Report any account or source that was not included, any undated pending transactions omitted by a parser, and whether offline classification left new expenses for review.

## Duplicate handling

Keep overlapping raw exports. `scripts/financial_dedupe.py` merges exact matches within an account using normalized merchant, signed amount, and transaction date, and reconciles pending-to-posted matches within seven days. `scripts/financial_text_export_dedupe.py` also matches Discover CSV rows to website rows when the posted date is the same but the page uses it as the transaction date. Merged rows retain provenance from their source files. Do not delete or edit raw rows to remove duplicates.

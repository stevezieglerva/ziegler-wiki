# Project

This project stores, organizes, and supports querying personal text information for Steve's personal wiki / second brain.

## Information categories

- 💼 Work
- 👨‍👨‍👦‍👦 Family
- ❤️ Health
- 📓 School
- 🛒 Errands
- 🏡 House
- 🚙 Cars
- 🏊‍♂️ Sports
- 💸 Finances
- 📷 Pictures
- 📇 Networking
- 🤓 Nerd
- 🎄 Christmas

## Financial accounts

Use these account identities when classifying or querying financial information:

- USAA checking
- USAA Visa
- Discover card via Capital One
- Wells Fargo old checking
- Capital One savings

## Raw financial-file coverage

The current raw-file inventory is organized under `data/00-ziegler-wiki-raw/accounts/`:

- **USAA checking — present:** `accounts/usaa-checking/bk_download.csv` and a copied website account-page snapshot under `accounts/usaa-checking/website_test_paste/`. It contains payroll, bill payments, and payments to the USAA Visa and Discover card.
- **USAA Visa — present:** `accounts/usaa-visa/bk_download (1).csv`, monthly PDF statements with matching Markdown conversions for January–December 2026 under `accounts/usaa-visa/statements/` (with a duplicate April statement), and a copied website account-page snapshot under `accounts/usaa-visa/website_test_paste/`. The CSV contains card purchases, automatic payments, and reward-point activity; payment amounts match entries in the USAA checking export.
- **Capital One savings — present:** `accounts/capital-one-savings/2026-11-24_HighYieldSavings...3912.csv` and a copied website account-page snapshot under `accounts/capital-one-savings/website_test_paste/`. The CSV explicitly identifies the high-yield savings account ending in 3912.
- **E*TRADE — present:** a copied website account-page snapshot under `accounts/investment_etrade/website_test_paste/`, covering the Stock Plan and Individual Brokerage accounts.
- **T. Rowe Price — present:** a copied website account-page snapshot under `accounts/investment_troweprice/website_test_paste/`, covering General Investments and Small Business Retirement accounts.
- **Vanguard — present:** a copied performance-balances page under `accounts/investment_vanguard/website_test_paste/`.
- **YNAB archive — present:** copies of the October, November, and December 2025 JSON exports are under `accounts/ynab_archive/`.
- **Discover card via Capital One — present:** transaction exports `accounts/discover-card-capital-one/2026-08-31_transaction_download.csv` and `2026-11-17_transaction_download.csv` (both header-only), the 55-row `2026-12-05_transaction_download.csv` (2026-11-06 through 2026-12-03), the 233-row `2026-12-27_transaction_download.csv` (2026-08-31 through 2026-12-24), and the 2,272-row `2026-12-28_transaction_download.csv` (2025-12-31 through 2026-12-26). A copied website account-page snapshot for card ending in 7837 is under `accounts/discover-card-capital-one/website_test_paste/2026-12-27-discover-card-capital-one-account-page.txt`, with posted activity through 2026-12-26. The exports and website capture overlap; preserve all sources and let consolidation de-duplicate matching transactions. Card payments appear in the USAA checking export.
- **Wells Fargo old checking — no raw file found.**

## Raw-export workflow

Steve manually downloads account exports as needed. Different exports may cover overlapping date ranges, so overlapping raw files are expected and should be preserved. A downstream processing step will de-duplicate matching transactions before categorization, indexing, or querying; do not treat duplicate raw rows as separate financial events.

YNAB has been used for some time to collect transactions from all accounts. It stopped tracking the Discover card around mid-2026, so YNAB data is incomplete for Discover after that point. Use the Discover account's direct exports for later transactions.

Each account has a `website_test_paste/` subfolder for verbatim text copied from that account's website. Keep downloaded source files in the account folder or its existing subfolders.

## Sister YNAB project

The sibling money/YNAB project is [`../ynab`](../ynab/README.md). Its [`process.py`](../ynab/process.py) fetches the configured budget's transaction list from the YNAB API by default when run as `python3 process.py YYYY-MM`, and saves the response as a month-stamped JSON file under that repo's `data/` directory. This is a fresh budget transaction-list fetch, not a request for only one newest transaction. Passing `--skip-download` uses cached data instead.

## Project context notes

Read the relevant files under `.context/` when a task touches their subject matter. Keep this inventory synchronized whenever files are added or removed.

- [`.context/recurring-financial-payments.md`](.context/recurring-financial-payments.md) — recurring and scheduled financial activity; revalidate against the consolidated ledger when newer financial exports are added.

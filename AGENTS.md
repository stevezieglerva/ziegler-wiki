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

The current raw-file inventory is under `data/00-ziegler-wiki-raw/`:

- **USAA checking — present:** `bk_download.csv`. It contains payroll, bill payments, and payments to the USAA Visa and Discover card.
- **USAA Visa — present:** `bk_download (1).csv`. It contains card purchases, automatic payments, and reward-point activity; payment amounts match entries in the USAA checking export.
- **Capital One savings — present:** `2026-11-24_HighYieldSavings...3912.csv`. It explicitly identifies the high-yield savings account ending in 3912.
- **Discover card via Capital One — no standalone raw file:** only payment transactions appear in the USAA checking export.
- **Wells Fargo old checking — no raw file found.**
- **Unassigned empty export:** `2026-11-17_transaction_download.csv` contains only column headers and no transactions, so do not treat it as populated account data.

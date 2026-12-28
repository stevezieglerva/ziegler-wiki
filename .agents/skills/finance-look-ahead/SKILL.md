---
name: finance-look-ahead
description: Create or refresh a monthly checking cash-flow calendar from recent balances, transactions, and recurring-payment history. Use for a bill map, cash-flow look-ahead, or proposed-purchase scenario.
---

# Finance Look-Ahead

Create a readable HTML calendar showing how identified income and bills may affect checking over the requested period.

## Sources

- Start with the latest USAA checking `available_balance` in `data/10-categorized-files/💸 Finances/financial-account-balances.csv`. Never recreate the starting balance by summing transactions.
- Use `financial-transactions.csv` for recent posted checking activity and recurring dates/amounts. The ledger is already deduplicated.
- Read `.context/recurring-financial-payments.md` for reviewed cadence notes, then verify relevant details against the newest dated account-page captures under `data/00-ziegler-wiki-raw/accounts/`.
- For any account/card the user identifies as a bill-payment route, inspect all of that account's raw CSV exports plus the newest website capture. Their date windows may overlap; use the consolidated ledger for deduplicated activity and state when the retained history is too short to confirm a recurring bill.
- When available, inspect YNAB monthly archive snapshots for older same-day recurring charges, especially on days 1–5. Confirm the payee, transaction date, account, and amount across snapshots. Treat older archive patterns as historical evidence and mark current status unverified unless newer account data confirms them.
- For a credit-card payment, use a current statement balance and due date only when a recent source explicitly shows them. If the user has stated they pay the full statement balance, model that amount on its due date and label the assumption. Do not treat the card's current balance as the due amount.

## Forecast rules

- Default to the next calendar month, starting with the latest available checking balance. Honor a different horizon requested by the user.
- Separate direct checking activity from automatic charges billed to cards. Show card-billed recurring charges in their own lane, but do not subtract them from projected checking; include a card settlement only once, from the checking side.
- Keep an archive-derived card charge separate from a current confirmed forecast: show its historical dates and amounts, identify the card, and label whether newer data confirms it remains active.
- Model stable, repeated payroll and bills. Keep one-off income and irregular payments out unless the user asks to include them.
- Preserve uncertainty: label exact dates/amounts from current sources separately from expected dates, date windows, and amount estimates based on history. Use ranges for variable amounts.
- If an expected transfer has no current due amount, show it as unknown. A historical range may be shown as a clearly labeled scenario, but do not present it as the upcoming bill amount.
- Do not carry forward a proposed purchase from an older mockup. Include a proposed purchase only when the user gives its amount and timing in the current request.
- Calculate a running balance from the current snapshot and forecast events. Show the assumptions behind the lowest point and any range. Do not call a projection guaranteed or label it safe.

## Output

- Write a standalone, responsive HTML report to `data/10-categorized-files/💸 Finances/financial-look-ahead-YYYY-MM.html`, using the forecast month in the filename. Do not overwrite older month reports.
- Use a compact cash-flow calendar with summary cards and week-grouped events, following the v7 calendar-bill-map idea: projected checking low point, next paycheck, income and outflows, and an explicit estimate legend.
- Show the opening available balance in neutral gray, separate from income and bills. Include recurring card charges throughout the forecast, especially early-month activity, and identify the destination account/card for each charge.
- Include the balance as-of date, forecast window, input files, dated assumptions, and any material unknown payment. Keep the numbers readable without relying on color alone.
- Follow the local HTML guidance referenced by `AGENTS.md` when creating the page. Do not schedule or initiate actual payments.

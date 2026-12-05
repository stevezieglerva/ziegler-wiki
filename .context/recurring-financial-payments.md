# Recurring and Scheduled Financial Activity

Analysis date: 2026-12-05
Source: [consolidated financial transactions](../data/10-categorized-files/💸%20Finances/financial-transactions.csv)
Coverage: approximately 2026-08-03 through 2026-12-05

This analysis uses the deduplicated consolidated ledger. Matching card/checking records are treated as one transfer where applicable.

## High-confidence recurring activity

| Transaction | Account | Observed pattern |
|---|---|---|
| ICF Payroll | USAA checking | 9 deposits, exactly every 14 days from 2026-08-13 through 2026-12-03. Usually $7,904.84; 2026-12-03 was $7,904.83. Next expected deposit is approximately 2026-12-17 if the cadence continues. |
| Bank of America Mortgage | USAA checking | $6,031.78 monthly, posted on the 2nd or 3rd. |
| Honda Financial | USAA checking | Two repeating monthly payments: $470.36 around the 11th–14th and $569.06 around the 20th–22nd. |
| USAA Insurance Payment | USAA Visa | $435.24 monthly, exactly on the 15th. |
| AT&T | USAA checking | Approximately $241.72–$246.76 monthly, around the 16th or 17th. |
| USAA Life Bill Payment | USAA checking | $111.03 monthly, around the 17th–19th. |
| Enbridge Gas | USAA checking | Variable monthly payment, approximately $39.89–$47.52, around the 10th–15th. |
| Xbox Game Pass | USAA Visa | $22.99 monthly, exactly on the 25th. |
| OpenAI / ChatGPT subscription | USAA Visa | $20.00 monthly, exactly on the 12th from September through November. |
| Uber One membership | USAA Visa | $9.99 monthly, around the 6th from August through November. |
| Amazon Web Services | USAA Visa | Monthly billing around the 1st or 2nd, often split into two variable charges. |
| Willowhills payment | Wells Fargo old checking | $77.00 monthly, observed September through November. |

## Likely recurring or scheduled transfers

- **USAA Visa payment:** Visa credits appeared monthly on the 13th, with matching USAA checking debits on the 14th–16th. Amounts varied from $1,530.55 to $5,216.04. The two account entries represent one transfer and should not be counted twice.
- **Discover/Capital One card payment:** USAA checking payments appeared monthly around the 22nd–24th, ranging from $8,828.41 to $10,934.81.
- **Target Credit Card:** Payments occurred in every month from August through November, but timing and amounts were irregular. This is recurring card activity, but not a reliably scheduled fixed payment.

## Recurring credits and bank-generated entries

- **Capital One savings interest:** Monthly credit near month-end, approximately $55–$60.
- **USAA checking interest and tax withholding:** Small monthly bank-generated entries around the 20th–21st; these are not household bills.

## Not classified as scheduled bills

Costco gas, Costco purchases, grocery purchases, Uber trip charges, and Apple Cash transfers recur as activity but do not show a dependable schedule or fixed amount. They should remain separate from scheduled-payment forecasting.

## Important accounting note

Credit-card payments are transfers that settle card balances. They should not be added to household spending totals if the underlying card purchases are already included in the consolidated ledger.

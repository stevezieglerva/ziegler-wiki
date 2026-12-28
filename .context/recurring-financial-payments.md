# Recurring and Scheduled Financial Activity

Analysis date: 2026-12-27
Source: [consolidated financial transactions](../data/10-categorized-files/💸%20Finances/financial-transactions.csv)
Coverage: approximately 2026-08-03 through 2026-12-26

This analysis uses the deduplicated consolidated ledger. Matching card/checking records are treated as one transfer where applicable.

## High-confidence recurring activity

| Transaction | Account | Observed pattern |
|---|---|---|
| ICF Payroll | USAA checking | 10 deposits, exactly every 14 days from 2026-08-13 through 2026-12-17. Usually $7,904.84; 2026-12-03 was $7,904.83 and 2026-12-17 was $7,904.85. Next expected deposit is approximately 2026-12-31 if the cadence continues. |
| ICF Consulting G Payments | USAA checking | Separate $652.50 deposit on 2026-12-24; only one observed, so no cadence established. |
| Bank of America Mortgage | USAA checking | $6,031.78 monthly, posted on the 2nd or 3rd. |
| Honda Financial | USAA checking | Two repeating monthly payments: $470.36 around the 11th–14th and $569.06 around the 20th–22nd. |
| USAA Insurance Payment | USAA Visa | $435.24 monthly on the 15th from August through November; 2026-12-15 was $120.99. Verify the next cycle before treating the earlier amount as current. |
| AT&T | USAA checking | Approximately $241.72–$246.76 monthly, around the 16th or 17th; 2026-12-16 was $246.76. |
| USAA Life Bill Payment | USAA checking | $111.03 monthly, around the 17th–19th. |
| Enbridge Gas | USAA checking | Variable monthly payment, around the 9th–15th; 2026-12-09 was $59.99, above the prior observed $39.89–$47.52 range. |
| Xbox Game Pass | USAA Visa | $22.99 monthly, exactly on the 25th. |
| OpenAI / ChatGPT subscription | USAA Visa | $20.00 monthly, exactly on the 12th from September through December. |
| Uber One membership | USAA Visa | $9.99 monthly, exactly on the 6th from August through December; other Uber charges are separate trips. |
| Amazon Web Services | USAA Visa | Monthly billing around the 1st or 2nd, often split into two variable charges; 2026-12-02 charges were $0.98 and $133.84. |
| Willowhills payment | Wells Fargo old checking | $77.00 monthly, observed September through November. |

## Likely recurring or scheduled transfers

- **USAA Visa payment:** Matching Visa credits and USAA checking debits appeared monthly August–December. Checking debits were $1,616.73 (Aug 14), $1,530.55 (Sep 14), $5,216.04 (Oct 14), $2,300.98 (Nov 16), and $1,486.34 (Dec 14). The two account entries represent one transfer and should not be counted twice.
- **Discover/Capital One card payment:** USAA checking payments appeared monthly around the 22nd–24th: $9,813.00 (Aug 24), $10,934.81 (Sep 22), $8,828.41 (Oct 22), $10,003.67 (Nov 23), and $11,367.34 (Dec 22). These are transfers to the Discover card, not Capital One savings.
- **Discover card autopays:** The 233-row CSV and Dec 27 account-page capture cover 2026-08-31 through 2026-12-26. That recent history does not confirm the early-month bills below remain active. Older YNAB snapshots for Oct–Dec 2025 show the same payees on the same day each month: Triangle Aquatic Center on the 1st ($363 in Oct/Nov, $492.50 in Dec), Apple on the 4th ($0.99), and HomeTeam Pest Defense on the 5th ($43.38), all on Discover. Treat these as historical patterns unless newer data confirms them. GiftHealth/LillyDirect charged $454.36 on Sep 4 and Dec 20; two charges with uneven spacing are not enough to forecast a January payment.
- **Target Credit Card:** Payments continued through 2026-12-24 ($744.64); timing and amounts were irregular. This is recurring card activity, but not a reliably scheduled fixed payment.

## Recurring credits and bank-generated entries

- **Capital One savings interest:** Monthly credits near month-end, approximately $55–$60; latest visible credit was $55.55 on 2026-11-30.
- **USAA checking interest and tax withholding:** Small monthly bank-generated entries around the 20th–21st, through 2026-12-21; these are not household bills.

## Not classified as scheduled bills

Costco gas, Costco purchases, grocery purchases, Uber trip charges, and Apple Cash transfers recur as activity but do not show a dependable schedule or fixed amount. They should remain separate from scheduled-payment forecasting.

## Important accounting note

Credit-card payments are transfers that settle card balances. They should not be added to household spending totals if the underlying card purchases are already included in the consolidated ledger.

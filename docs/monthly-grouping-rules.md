# Monthly Grouping Rules (OFL-036)

## 1. Purpose

This document defines how OpenFinanceLab groups transactions by
calendar month for monthly financial reporting.

## 2. Date Convention

Transactions use the `transaction_date` field defined in OFL-009.

The date format is `YYYY-MM-DD`. Each valid transaction is assigned
to the calendar month and year in its transaction date.

For example:

- `2026-03-14` belongs to March 2026.
- `2026-04-01` belongs to April 2026.
- `2025-03-14` belongs to March 2025, not March 2026.

The date is recorded as a date without a time. No time-zone conversion
is needed when assigning a transaction to a month.

Invalid dates are rejected during validation and are not included in
monthly calculations.

## 3. Month Boundaries

Each month includes every date from the first day through the last day
of that calendar month.

For example:

| Transaction date | Assigned month |
|---|---|
| 2026-02-28 | February 2026 |
| 2026-03-01 | March 2026 |
| 2026-03-31 | March 2026 |
| 2026-04-01 | April 2026 |

February includes February 29 in a leap year.

## 4. Empty Months

A month within the reporting period that has no accepted transactions
is still shown in the monthly timeline. Its revenue, expenses, and net
cash flow are displayed as `$0.00`.

For example, if the reporting period is January through April and
there are no transactions in February, the timeline still includes
February:

| Month | Revenue | Expenses | Net cash flow |
|---|---:|---:|---:|
| January 2026 | $1,000.00 | $600.00 | $400.00 |
| February 2026 | $0.00 | $0.00 | $0.00 |
| March 2026 | $800.00 | $1,000.00 | −$200.00 |
| April 2026 | $500.00 | $300.00 | $200.00 |

An empty month means there are no accepted transactions for that month;
it does not prove that the business had no activity outside the
uploaded data.

## 5. Reporting Period

For a selected reporting period, show every calendar month from the
start month through the end month, including months with no activity.

**Proposed default:** If the user has not selected a reporting period,
show every month from the earliest through the latest accepted
transaction. The team should confirm this default and decide what the
dashboard displays when there are no accepted transactions.

## 6. Relationship to Financial Calculations

After transactions are assigned to their months, monthly revenue,
expenses, and net cash flow are calculated using the approved rules in
OFL-030, OFL-032, and OFL-034.

Possible duplicates and refunds follow the approved transaction and
calculation rules; monthly grouping itself does not decide whether a
transaction should be accepted or excluded.

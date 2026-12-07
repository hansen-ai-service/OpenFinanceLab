# Expense Calculation Specification

## 1. Scope

Defines which transactions are expenses and how monthly totals are calculated. Inputs are rows that already passed OFL-009 validation. Invalid rows never reach these calculations.

## 2. What Counts as an Expense

A transaction is an expense if and only if `type = expense`. This covers all seven expense categories (`payroll`, `rent`, `software`, `marketing`, `supplies`, `utilities`, `other_expense`). Revenue rows are never expenses. OFL-009 specifies no pending, transfer, or uncategorized rows, and currency is USD only, so no other exclusions or conversions apply.

## 3. Monthly Totals

A transaction belongs to the calendar month of its `transaction_date`. For month *m*:

| Metric | Formula |
|---|---|
| Total expenses | Σ `amount` where `type = expense` and date in *m* |
| Expenses by category | Same sum, filtered by `category` |
| Total revenue | Σ `amount` where `type = revenue` and date in *m* |
| Net cash flow | Total revenue − Total expenses |

- Always report all seven expense categories, using `0.00` where there are no rows. A month with no data reports `0.00` everywhere.
- Category totals must sum exactly to total expenses.
- Net cash flow may be negative (a loss) and is never floored at zero.
- Use exact decimal arithmetic or integer cents, never floats.
- Rank categories by total descending, with ties broken alphabetically.

## 4. Refunds, Negative Amounts, and Duplicates

- **Negative or zero amounts:** OFL-009 requires `amount > 0`. Such rows are rejected at ingestion, reported as errors, and never counted.
- **Refunds:** there is no refund type. A refund received from a vendor is entered as `revenue` / `other_revenue`. A refund paid to a customer is entered as `expense` / `other_expense`. Expense totals are therefore gross. Net cash flow stays correct, but revenue and expenses are each overstated by the refund amount.
- **Duplicates:** OFL-009 flags duplicates but does not say how to total them. All rows are counted, and the report warns with the number of duplicate groups and the amount that would be overstated. Excluding a confirmed duplicate is a separate, explicit user action outside this spec.
- **Future improvement:** a refund type or flag in the transaction schema would let refunds net against the original category. It is out of scope for v1.

## 5. Worked Example: March 2026

| transaction_id | date | type | amount | category | Treatment |
|---|---|---|---:|---|---|
| REV-000001 | 2026-03-14 | revenue | 1250.00 | services | Counted |
| REV-000002 | 2026-03-22 | revenue | 60.00 | other_revenue | Counted (vendor refund) |
| EXP-000001 | 2026-03-01 | expense | 2000.00 | rent | Counted |
| EXP-000002 | 2026-03-05 | expense | 4500.00 | payroll | Counted |
| EXP-000003 | 2026-03-12 | expense | 45.25 | supplies | Counted |
| EXP-000004 | 2026-03-12 | expense | 45.25 | supplies | Counted, flagged duplicate of EXP-000003 |
| EXP-000005 | 2026-02-28 | expense | 500.00 | supplies | Excluded (February) |
| EXP-000006 | 2026-03-18 | expense | -30.00 | other_expense | Rejected (amount must be > 0) |

**Expected results**

| Category | Total |
|---|---:|
| payroll | 4500.00 |
| rent | 2000.00 |
| supplies | 90.50 |
| software, marketing, utilities, other_expense | 0.00 each |
| **Total expenses** | **6590.50** |

- Total revenue = 1250.00 + 60.00 = **1310.00**
- Total expenses = 4500.00 + 2000.00 + 90.50 = **6590.50**
- Net cash flow = 1310.00 − 6590.50 = **−5280.50** (a loss)
- Warnings: 1 duplicate group (up to 45.25 overstated) and 1 rejected row.
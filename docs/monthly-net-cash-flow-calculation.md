# Monthly Net Cash Flow Calculation (OFL-034)

## 1. Purpose

This document explains how OpenFinanceLab calculates net cash flow
for a selected month. It helps a small-business owner understand
whether more money came in than went out during that month.

## 2. Calculation Rule

Monthly net cash flow is calculated using accepted, valid transactions
for the selected calendar month.

**Formula:**

Monthly net cash flow = Monthly revenue − Monthly expenses

- Monthly revenue is the sum of accepted transactions where
  `type = revenue`.
- Monthly expenses are the sum of accepted transactions where
  `type = expense`.
- A transaction belongs to the month and year of its
  `transaction_date`.
- Invalid rows are rejected during validation and are not included.
- The calculation uses USD and exact decimal arithmetic or integer
  cents, not floating-point numbers.

Transaction dates need to represent when money was received or paid
for the result to describe cash flow.

## 3. Sign Convention

- **Positive:** More money came in than went out.
- **Negative:** More money went out than came in.
- **Zero:** The total money coming in equals the total money going out.

The result can be negative and must not be changed to zero. Individual
transaction amounts are positive; the transaction type determines
whether an amount is added or subtracted.

If a month has no accepted transactions, net cash flow is $0.00.

## 4. Refunds and Duplicates

Under the refund treatment documented in OFL-032:

- A refund received from a vendor is recorded as `revenue` with the
  category `other_revenue`.
- A refund paid to a customer is recorded as `expense` with the
  category `other_expense`.

These entries affect net cash flow in the month recorded.
Possible duplicate transactions are flagged. 

## 5. Worked Example: March 2026

| Transaction ID | Date | Type | Category | Amount | Treatment |
|---|---|---|---|---:|---|
| REV-000001 | 2026-03-14 | revenue | services | $1,250.00 | Included |
| REV-000002 | 2026-03-22 | revenue | other_revenue | $60.00 | Included: vendor refund |
| EXP-000001 | 2026-03-01 | expense | rent | $2,000.00 | Included |
| EXP-000002 | 2026-03-05 | expense | payroll | $4,500.00 | Included |
| EXP-000003 | 2026-03-12 | expense | supplies | $45.25 | Included |
| EXP-000004 | 2026-03-12 | expense | supplies | $45.25 | Included and flagged as a possible duplicate |
| EXP-000005 | 2026-02-28 | expense | supplies | $500.00 | Excluded: February transaction |

March revenue = $1,250.00 + $60.00 = **$1,310.00**

March expenses = $2,000.00 + $4,500.00 + $45.25 + $45.25
= **$6,590.50**

March net cash flow = $1,310.00 − $6,590.50

**Expected result: −$5,280.50**

The negative result means the business paid out $5,280.50 more than it
received in March. The report also warns about one possible duplicate
group. If the user confirms and excludes one $45.25 duplicate, the
recalculated net cash flow is **−$5,235.25**.

## 6. Interpretation

Net cash flow describes the difference between supported money-in and
money-out transactions for the selected month. It is not necessarily
the business's bank balance or accounting profit or loss: the dataset
does not include an opening balance or every possible cash movement.

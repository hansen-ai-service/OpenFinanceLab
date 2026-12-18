# Monthly Revenue Calculation (OFL-030)

## Purpose

This document explains how OpenFinanceLab calculates monthly revenue for
the first release, including the treatment of refunds and duplicates.

## Calculation rules

Monthly net revenue is the total of accepted, valid revenue transactions
minus accepted, valid refund transactions for the selected calendar month.

A transaction is included when:

- Its `type` is `revenue` or `refund`.
- Its `transaction_date` falls within the selected month and year.
- Its `category` is one of the allowed revenue categories:
  `product_sales`, `services`, `subscriptions`, or `other_revenue`.
- Its `amount` is greater than zero and has no more than two decimal places.
- It meets the other validation rules in the transaction schema.

Expense transactions and transactions from other months are not included.

**Formula:**

Monthly net revenue = Revenue transactions − Refund transactions

Amounts are calculated using exact decimal values and displayed in USD
with two decimal places. If there are no qualifying revenue or refund
transactions for the selected month, the monthly net revenue is $0.00.

## Refunds and negative amounts

A refund is recorded as a transaction with the type `refund` and a
positive amount. The refund amount is subtracted from revenue in the
month shown in the refund's `transaction_date`.

For example, if a sale occurs in March and the customer is refunded in
April, the refund reduces April's net revenue. A month with refunds but
no revenue transactions can therefore have a negative net revenue total.

Individual transaction amounts must remain greater than zero. Negative
and zero transaction amounts are not accepted.

**Schema change needed:** The transaction schema must be updated to include
`refund` as an allowed transaction type and permit it to use revenue
categories.

## Duplicate transactions

Transactions matching the duplicate criteria in the transaction schema
are flagged as possible duplicates for review.

- A confirmed duplicate is excluded from the calculation.
- A transaction confirmed as legitimate remains in the calculation.
- Possible duplicates are not automatically deleted.

## Worked example

The following accepted, valid transactions are available:

| Transaction ID | Date | Type | Category | Amount |
|---|---|---|---|---:|
| REV-000001 | 2026-03-05 | revenue | product_sales | $1,200.00 |
| REV-000002 | 2026-03-14 | revenue | services | $850.00 |
| REV-000003 | 2026-03-20 | revenue | subscriptions | $125.00 |
| REF-000001 | 2026-03-22 | refund | product_sales | $100.00 |
| EXP-000001 | 2026-03-25 | expense | rent | $600.00 |
| REV-000004 | 2026-04-02 | revenue | product_sales | $500.00 |

The three March revenue transactions are added, and the March refund is
subtracted. The rent transaction is excluded because it is an expense.
The April revenue transaction is excluded because it is outside March.

March 2026 net revenue = $1,200.00 + $850.00 + $125.00 − $100.00

**Expected result: $2,075.00**

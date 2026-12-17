# Known defects in `data/sample_accounts.csv`

All data in this file is **synthetic** (made up). The account IDs, the
names ("Synthetic Customer 01" ... "Synthetic Customer 50"), balances and
dates do not describe any real person, company or account.

## Shape of the file

- 50 data rows, plus 1 header line (51 lines in total).
- 6 columns, in this order:
  `account_id, customer_name, country, balance, status, opened_date`

## Row numbering

"Row 1" is the first data row, the line **after** the header. So row N
is line N + 1 when you open the file in an editor. This is the same
numbering the rule functions in `src/dq_lab/rules.py` return.

## The deliberate defects

The table below is read by `tests/test_sample_data.py`. If you change
the CSV, change this table too, or those tests will fail.

| defect          | column        | rows   | value        | rule that should catch it           |
|-----------------|---------------|--------|--------------|-------------------------------------|
| empty           | customer_name | 8      |              | `check_not_null`                    |
| empty           | country       | 19     |              | `check_not_null`                    |
| empty           | balance       | 44     |              | `check_not_null`                    |
| duplicate       | account_id    | 12, 23 | ACC1012      | `check_unique`                      |
| duplicate       | account_id    | 30, 47 | ACC1030      | `check_unique`                      |
| negative        | balance       | 15     | -250.00      | `check_in_range` (low = 0)          |
| bad_status      | status        | 38     | suspended    | `check_allowed_values`              |
| bad_date        | opened_date   | 41     | 17/03/2021   | `check_date_format`                 |

Notes:

- "Two duplicate account_id values" means two IDs (`ACC1012` and
  `ACC1030`) that each appear twice, so four rows are involved.
- Allowed status values are `active`, `closed`, `dormant`.
- A sensible balance range for the sample is 0 to 1,000,000.
- Dates should be written `YYYY-MM-DD`.

## What your finished rules should report on this file

Once you have implemented the rules, running them on the sample should
give exactly these row numbers. Anything else means either a rule
behaves differently from its docstring, or the data has changed.

| check                                                     | expected rows      |
|-----------------------------------------------------------|--------------------|
| `check_not_null` on customer_name                         | [8]                |
| `check_not_null` on country                               | [19]               |
| `check_not_null` on balance                               | [44]               |
| `check_not_null` on account_id, status, opened_date       | []                 |
| `check_unique` on account_id                              | [12, 23, 30, 47]   |
| `check_in_range` on balance, 0 to 1,000,000               | [15]               |
| `check_allowed_values` on status, {active, closed, dormant} | [38]             |
| `check_date_format` on opened_date                        | [41]               |

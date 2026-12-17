# The data-quality agent: concepts and a build order

This page explains the idea. It contains no solutions.

## 1. What "data quality" means here

Data quality is how far a table can be trusted for its purpose. We test
it with **rules**: statements that each row should satisfy.

| Rule kind | Plain question | In this project |
|-----------|----------------|-----------------|
| Completeness | Is the value filled in? | `check_not_null` |
| Uniqueness | Does each key appear once? | `check_unique` |
| Validity (range) | Is the number sensible? | `check_in_range` |
| Validity (domain) | Is it one of the allowed codes? | `check_allowed_values` |
| Validity (format) | Is it written the agreed way? | `check_date_format` |

AS400 comparison: these are the field edits and validity checks a
batch program performs before posting a file, the ones that write
records to an exception report. Alteryx comparison: a chain of Filter
tools, where you keep the "False" output to see what failed.

Each rule returns **row numbers**, not true or false, because the
useful question is "which rows?", not "is the table good?".

## 2. Why the rules come before the model

A language model writes good explanations, but on its own it is the
wrong tool for finding the problems:

- **Exactness.** Counting duplicates across 50 rows (or 5 million) is a
  calculation. Code gets it right every time; a model can miscount or
  invent a row that is not there.
- **Repeatability.** The same file must give the same findings every
  run, for audit. Rules are deterministic; model replies vary.
- **Cost and size.** A model reads text in limited amounts and you pay
  per amount read. A real table does not fit; a summary does.
- **Testability.** You can write a test that `check_unique` returns
  `[12, 23, 30, 47]`. You cannot write such a test for "ask the model".

So the division of work is: **code finds and counts; the model explains**.
The model turns `unique:account_id: 4 bad row(s) (8.0%)` into a sentence
a business reader understands, and can suggest likely causes.

## 3. Why only samples of bad rows go to the model

`explain_violations` sends at most **5 example rows per rule** and at most
**20 rows in total**. Reasons:

- **Enough to explain.** Five examples show the pattern ("dates written
  day/month/year"); the 5,000th adds nothing. The exact totals are
  already in the summary.
- **Limits.** A model has a maximum prompt size. A fixed cap means the
  prompt stays small whether the table has 50 rows or 50 million.
- **Cost and speed.** Less text in means a cheaper, faster call.
- **Privacy.** Sending less data out means less exposure. With real
  data you would also mask sensitive columns before sending anything.

Alteryx comparison: the Sample tool ("first N rows") placed before a
Browse tool, so you inspect a few records rather than the whole stream.

## 4. Why `llm` is a parameter

`explain_violations(summary, rows, llm)` does not know which model it
talks to. It receives a function and calls it. The tests pass a fake
that returns scripted text, so they run offline, free and the same every
time. Connecting a real model later means writing one small function
elsewhere, and this module does not change.

## 5. A suggested order to implement

Work one function at a time. For each: read its docstring, read its
tests, run them (red), write code until they pass (green).

1. `loader.load_rows`. Run `pytest tests/test_loader.py`.
   You need to be able to read the data before anything else.
2. `rules.check_not_null`. It is the simplest rule and teaches looping
   with row numbers.
3. `rules.check_allowed_values`, the same shape plus a membership test.
4. `rules.check_in_range`, which adds converting text to a number and
   handling text that is not a number.
5. `rules.check_date_format`, which adds working with dates and choosing
   how strict to be.
6. `rules.check_unique`, which needs two passes or a count over the
   whole column, and reports every copy of a repeated value.
7. `report.summarise`, simple arithmetic and building a nested dictionary.
8. `report.format_report`, building text from that dictionary.
9. `agent.explain_violations`. Start with the "no problems" case, then
   the prompt content, then the two caps (5 per rule, 20 in total).

After step 6, try your rules on the real sample file in a Python shell
and compare with the "expected rows" table in
[`known_defects.md`](known_defects.md).

## 6. Ideas for later (optional)

- A small script that runs the whole pipeline on the sample file and
  prints the report.
- A real `llm` function for a model you have access to, with the key
  read from `.env`, never written in code.
- Masking a column (for example `customer_name`) before rows are put in
  the prompt.

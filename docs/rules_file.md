# Rules as data: `rules.json` and `run_rules`

This page explains the idea and the file format, and suggests an order
to implement `run_rules`. It contains no solution.

## 1. The idea

`rules.py` gives you five check functions. Something still has to say
**which** checks to run, on **which** columns, with **which** limits.

You could write that in Python:

```python
check_in_range(rows, "balance", 0, 1000000)
```

Then every business change ("balances up to 2,000,000 are fine now")
needs a programmer, a code change and a release. Instead, the decisions
live in a plain file, `rules.json`, and one small function,
`run_rules`, reads the file and calls the right check for each entry.

- **The checks (code)** say *how* to test a value. They rarely change.
- **The rules file (data)** says *what* to test. A business user can
  read it, review it and change it.

**AS400 comparison.** This is a table-driven program. Instead of
hard-coding valid status codes in RPG, you keep them in a control file
or data area, and the program CHAINs to it at run time. Users maintain
the control file through a maintenance screen; the program stays the same.

**Alteryx comparison.** It is like feeding Filter conditions in from an
input file, or a Control Parameter in a batch macro, instead of typing
them into each Filter tool's configuration.

## 2. Why JSON

JSON (JavaScript Object Notation) is a plain-text format that almost
every tool can read. Python reads it with the standard `json` module,
which turns it into lists and dictionaries, the same shapes you
already use for rows.

| JSON | Python after `json.loads` |
|------|---------------------------|
| `[ ... ]` | list |
| `{"key": value}` | dict |
| `"text"` | str |
| `0`, `1000000` | int |
| `true` / `false` | `True` / `False` |

Two things trip people up: JSON uses double quotes only, and it has **no
comments**. That is why each rule has an optional `"description"` field
for a note to people.

## 3. The file format

`rules.json` is a list of rule objects. Every object has `"rule"` (which
check) and `"column"` (which column). Some rules need more keys:

| `"rule"` | Calls | Extra keys needed | Example |
|----------|-------|-------------------|---------|
| `not_null` | `check_not_null` | none | `{"rule": "not_null", "column": "country"}` |
| `unique` | `check_unique` | none | `{"rule": "unique", "column": "account_id"}` |
| `in_range` | `check_in_range` | `low`, `high` (numbers) | `{"rule": "in_range", "column": "balance", "low": 0, "high": 1000000}` |
| `allowed_values` | `check_allowed_values` | `allowed` (list of text) | `{"rule": "allowed_values", "column": "status", "allowed": ["active", "closed", "dormant"]}` |
| `date_format` | `check_date_format` | none | `{"rule": "date_format", "column": "opened_date"}` |

`"description"` is optional on every rule and is ignored by the code.

`run_rules` returns a dictionary keyed by a readable name,
`"<rule>:<column>"`, for example `"in_range:balance"`. That is exactly
the input `report.summarise` expects, so the pipeline becomes:

```
rules.json ──┐
             ├─> run_rules ─> summarise ─> format_report / explain_violations
load_rows ───┘
```

## 4. What protects the file

A business user can now break the checks by mistyping the file, so
`tests/test_rules_file.py` guards it. It checks that the file is valid
JSON, that every rule name is known, that each rule has the keys it
needs (with the right types), that every column exists in the CSV, that
every defect in `known_defects.md` has a rule aimed at it, and that each
rule flags exactly as many sample rows as `known_defects.md` predicts.
Those tests use their own small plain-Python checks, not your stubs,
so they pass today.

Try it: change `"high": 1000000` to `"high": 10` in `rules.json`, run
`pytest tests/test_rules_file.py`, read the failures, then change it back.

## 5. A suggested order to implement `run_rules`

Finish `rules.py` first: `run_rules` only calls those functions.
Then work through `tests/test_config_runner.py` in this order:

1. **One rule.** Make `test_single_rule` pass: read `"rule"` and
   `"column"`, call `check_not_null`, and build the `"<rule>:<column>"` key.
2. **Many rules, order and empty results.** `test_clean_rule_is_kept`,
   `test_result_keeps_rule_order`, `test_no_rules`. Python dictionaries
   remember the order you add keys in.
3. **All five names.** `test_all_five_rule_names`. Decide how a rule
   name finds its function, and how `in_range` and `allowed_values` get
   their extra values. Ask yourself whether a long if/elif chain is the
   only way to do it.
4. **Errors.** `test_unknown_rule_raises`, then `test_missing_key_raises`.
   Look up `raise ValueError("...")` and make the message name the
   problem, because that message is what a business user will see.
5. **Tidy-up.** `test_description_is_ignored`, `test_rules_not_changed`.
6. **Try it for real.** In a Python shell, load the sample CSV and
   `rules.json`, call `run_rules`, and compare with the "expected rows"
   table in `known_defects.md`.

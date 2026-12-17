# Learning notes

Concepts first, with AS400 and Alteryx comparisons, then where each one
appears in this project. Keep this open beside the code.

## 1. A Python project, a package and a module

- A **module** is one `.py` file, for example `src/dq_lab/rules.py`.
  AS400: a source member.
- A **package** is a folder of modules with an `__init__.py` file, here
  `src/dq_lab/`. AS400: a library holding related members.
- `import dq_lab.rules` or `from dq_lab.rules import check_unique` makes
  code from another module usable. AS400: like a binding directory or a
  `CALLP` to a service program procedure.
- **src layout**: the package sits inside `src/` so that tests use the
  code the same way a real user would. `pyproject.toml` tells pytest to
  look in `src/` (`pythonpath = ["src"]`).

## 2. The virtual environment (`.venv`)

A private folder of installed packages for one project, so projects do
not interfere with each other. AS400: a job's own library list. You
switch it on with `source .venv/bin/activate`. The `.venv` folder is
never committed (it is in `.gitignore`).

## 3. The data: a list of dictionaries

`load_rows` returns something like:

```python
[
    {"account_id": "ACC1001", "balance": "8019.37"},
    {"account_id": "ACC1002", "balance": "15938.74"},
]
```

- A **list** (`[...]`) is an ordered sequence, like the records of a
  physical file in arrival order. `rows[0]` is the first one.
- A **dictionary** (`{...}`) maps names to values, like one record with
  named fields. `row["balance"]` reads a field.
- Every value is **text** (`str`). `"10" + "5"` is `"105"`, not 15.
  Converting text to a number (`float("10.5")`) can fail, and the rule
  docstrings say what to do then.

Python counts list positions from 0, but this project numbers rows from
1 for people. So row number `n` is `rows[n - 1]`. The built-in
`enumerate(rows, start=1)` gives you both the number and the row.

## 4. Functions and docstrings

```python
def check_unique(rows, column) -> list[int]:
    """...the rules..."""
```

- `def` starts a function (AS400: a procedure with parameters).
- `-> list[int]` is a **type hint**: "returns a list of whole numbers".
  Python does not enforce it; it documents intent.
- The text in triple quotes is the **docstring**: the specification.
  Read it before you write anything.

## 5. Tests and pytest

A **test** is a small function whose name starts with `test_`. It runs
your code on a tiny, hand-written input and `assert`s the expected
answer. If the assert is false, or the code raises an error, the test fails.

Think of it as an Alteryx **Test** tool or a set of expected-results
spool files you compare against after every change.

Workflow ("red, green, refactor"):

1. **Red**: run `pytest tests/test_rules.py`; a test fails.
2. **Green**: write the smallest code that makes it pass.
3. **Refactor**: tidy the code; the tests show you broke nothing.

Reading a failure: pytest prints the test name, the line that failed
and both values, for example `assert [2] == [2, 3]`. The left side is
what your code returned; the right side is what the test expected.

Useful commands:

```bash
pytest -q
```

```bash
pytest tests/test_rules.py -k unique
```

`-k unique` runs only tests whose names contain "unique".

## 6. Passing a function as a value (the `llm` parameter)

In Python a function can be passed to another function like any value.
`explain_violations(summary, rows, llm)` receives `llm` and calls it with
`llm(prompt)`. The tests pass a **fake** that records the prompt and
returns fixed text. AS400 comparison: a program name held in a variable
and called with `CALL &PGM`: the caller does not care which program it
is, only its parameters.

This is why the tests need no network or API key, and why you can plug
in a real model later without changing `agent.py`.

## 7. What a "prompt" and a "language model" are, here

A language model takes text in (the **prompt**) and returns text out.
It is good at explaining and summarising, and weak at exact counting
over large tables. So the rules do the counting and the model does the
explaining. See `docs/agent.md`.

## 8. Standard library only

The project code uses only modules that come with Python: `csv`,
`datetime`, `collections` and similar. Nothing extra to install except
`pytest`, which is only for running tests.

"""Run data-quality rules that are written as DATA (rules.json), not as code.

The idea: "rules as data"
-------------------------
In rules.py each check is a Python function. Which checks run, on which
columns and with which limits, could be hard-coded in a program, but
then every change ("balances up to 2,000,000 are fine now") needs a
programmer. Instead, the list of checks lives in a plain file,
rules.json, that a business user can read and change. This module reads
that list and calls the matching check_* function for each entry.

AS400 analogy: this is a table-driven program. Rather than hard-coding
valid status codes in RPG, you keep them in a control file or a data
area, and the program CHAINs to it at run time. Users maintain the
control file; the program does not change.

Alteryx analogy: a workflow whose Filter conditions come from an input
file (or a Workflow Constants / Control Parameter in a batch macro)
instead of being typed into each Filter tool's configuration.

See docs/rules_file.md for the file format.
"""


def run_rules(rows: list[dict], rules: list[dict]) -> dict[str, list[int]]:
    """Run every rule in `rules` against `rows` and collect the bad row numbers.

    Input:
    - `rows`: the list of row dictionaries from loader.load_rows.
    - `rules`: a list of rule dictionaries, as read from rules.json,
      for example
          [{"rule": "not_null", "column": "customer_name"},
           {"rule": "in_range", "column": "balance", "low": 0, "high": 1000000}]

    Which check each rule name calls, and the keys it needs:
        "not_null"        -> rules.check_not_null(rows, column)
                             keys: column
        "unique"          -> rules.check_unique(rows, column)
                             keys: column
        "in_range"        -> rules.check_in_range(rows, column, low, high)
                             keys: column, low, high
        "allowed_values"  -> rules.check_allowed_values(rows, column, allowed)
                             keys: column, allowed
        "date_format"     -> rules.check_date_format(rows, column)
                             keys: column
    An optional "description" key is ignored by the code; it is for people.

    Output: a dictionary from a readable rule name to the list of row
    numbers that broke the rule (exactly what the check_* function
    returned). The readable name is "<rule>:<column>", for example
    "not_null:customer_name". This is the shape report.summarise expects.

    Rules:
    - Rules are run in the order given. The result keeps that order.
    - Every rule appears in the result, even when its list is empty.
    - An unknown rule name (for example "not_empty") raises ValueError,
      and the message names the unknown rule.
    - A rule that is missing a key it needs (for example "in_range"
      without "high") raises ValueError, and the message names the key.
    - An empty `rules` list returns an empty dictionary.
    - Neither `rows` nor `rules` is changed.

    Hint: a dictionary that maps each rule name to its check function
    is one way to avoid a long chain of if/elif.
    """
    raise NotImplementedError("TODO: learner implements this")

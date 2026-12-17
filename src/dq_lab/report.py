"""Step 3: turn lists of bad row numbers into a summary and a readable report.

Alteryx analogy: the Summarize tool (count per group) followed by a
Report Text tool. AS400 analogy: control totals at the end of a batch
job's spool file.
"""


def summarise(violations: dict[str, list[int]], total_rows: int) -> dict:
    """Count and percentage of bad rows for each rule.

    Input:
    - `violations` maps a rule name to the row numbers that broke it,
      for example {"not_null:customer_name": [8], "unique:account_id": [12, 23]}.
      Rule names are free text; the convention here is "rule:column".
    - `total_rows` is how many data rows were checked.

    Output: a dictionary shaped exactly like this:
        {
            "total_rows": 50,
            "rules": {
                "not_null:customer_name": {"count": 1, "percent": 2.0, "rows": [8]},
                "unique:account_id": {"count": 2, "percent": 4.0, "rows": [12, 23]},
            },
        }

    Rules:
    - Every rule in `violations` appears in "rules", even with 0 bad rows.
    - "count" is the number of row numbers in the list.
    - "percent" is count / total_rows * 100, rounded to 1 decimal place.
    - If total_rows is 0, every percent is 0.0 (never divide by zero).
    - "rows" is a sorted copy of the row numbers.
    - The input dictionary is not changed.
    """
    raise NotImplementedError("TODO: learner implements this")


def format_report(summary: dict) -> str:
    """Turn a summary (from summarise) into plain text for a person to read.

    Rules:
    - The text mentions the total number of rows checked.
    - Each rule gets its own line showing the rule name, its count and
      its percent followed by "%", for example
          not_null:customer_name: 1 bad row(s) (2.0%)
    - Rules are listed in alphabetical order of rule name.
    - If no rule has any bad rows (or there are no rules), the text
      contains the words "No problems found".
    - The result is one string; lines are separated by "\\n".

    The exact wording is your choice beyond these rules.
    """
    raise NotImplementedError("TODO: learner implements this")

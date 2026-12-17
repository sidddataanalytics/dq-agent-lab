"""Step 2: data-quality rules.

Each function checks ONE column against ONE rule and returns the row
numbers that break it. Row numbers start at 1 (the first data row
after the header), like relative record numbers on AS400. Alteryx
analogy: each rule is a Filter tool, and the list returned is the
"False" output, reduced to row numbers.

Shared rules for every function in this module:
- `rows` is the list returned by loader.load_rows: a list of dicts
  whose values are all text.
- The returned list is in ascending order, with each row number at
  most once. An empty list means "no problems".
- "Empty" means the value is missing from the row, is "", or contains
  only spaces.
- Only check_not_null reports empty values. Every other check SKIPS
  empty values, so that one missing cell is not reported by several
  rules at once. (Run check_not_null to find empties.)
- A function never changes `rows`.
"""


def check_not_null(rows, column) -> list[int]:
    """Return the row numbers where `column` is empty.

    Rules:
    - A value breaks the rule if it is missing, "" or only spaces.
    - "0", "N/A" and "-" are NOT empty; they are real text values.

    Example: rows [{"name": "Ann"}, {"name": ""}, {"name": "  "}]
    with column "name" returns [2, 3].
    """
    raise NotImplementedError("TODO: learner implements this")


def check_unique(rows, column) -> list[int]:
    """Return the row numbers whose `column` value appears more than once.

    Rules:
    - EVERY row that shares a repeated value is reported, including
      the first one. If rows 2 and 5 both hold "A7", return [2, 5].
    - Values are compared exactly after removing leading/trailing
      spaces; "a7" and "A7" are different.
    - Empty values are skipped: two empty cells are not duplicates.

    Example: values ["A1", "A2", "A1", "", ""] return [1, 3].
    """
    raise NotImplementedError("TODO: learner implements this")


def check_in_range(rows, column, low, high) -> list[int]:
    """Return the row numbers where `column` is not a number between low and high.

    Rules:
    - The range is inclusive: low and high themselves are allowed.
    - A value is numeric if Python's float() accepts it after removing
      spaces, for example "10", "-3.5" or "1e3".
    - A NON-numeric value (for example "abc" or "12,50") breaks the
      rule, because it cannot be inside the range.
    - Empty values are skipped (check_not_null reports them).

    Example: values ["5", "-1", "abc", "", "10"] with low=0, high=10
    return [2, 3].
    """
    raise NotImplementedError("TODO: learner implements this")


def check_allowed_values(rows, column, allowed) -> list[int]:
    """Return the row numbers where `column` is not one of the `allowed` values.

    Rules:
    - `allowed` is any collection of strings (list, set or tuple).
    - Matching is exact and case-sensitive after removing leading and
      trailing spaces: "Active" does not match "active".
    - Empty values are skipped (check_not_null reports them).

    Example: values ["active", "Active", "gone", ""] with
    allowed {"active", "closed"} return [2, 3].
    """
    raise NotImplementedError("TODO: learner implements this")


def check_date_format(rows, column) -> list[int]:
    """Return the row numbers where `column` is not a real date written YYYY-MM-DD.

    Rules:
    - The only accepted layout is four-digit year, two-digit month,
      two-digit day, separated by "-", for example "2021-03-17".
    - The date must exist on the calendar: "2021-02-30" breaks the rule.
    - Other layouts break the rule: "17/03/2021", "2021/03/17",
      "2021-3-7", "yesterday".
    - Empty values are skipped (check_not_null reports them).

    Example: values ["2021-03-17", "17/03/2021", "2021-02-30", ""]
    return [2, 3].

    Hint: look at datetime.date.fromisoformat or datetime.strptime,
    and check what each accepts.
    """
    raise NotImplementedError("TODO: learner implements this")

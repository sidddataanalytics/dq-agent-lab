"""Profile a CSV file: a quick look at each column before writing quality rules.

The idea
--------
Before you can write rules such as "balance must be 0 to 1,000,000" or
"account_id must be unique", you need to know what the data actually
looks like. A *profile* answers that per column: how many rows, how
many are empty, how many different values, and for number columns the
smallest and largest value. Profiling comes first; rules come after,
based on what the profile shows. For example, a column with 50 rows
and 48 distinct values that should be a key is a hint to add a
"unique" rule, and a negative minimum balance suggests an "in_range" rule.

AS400 analogy: like running a quick query (WRKQRY or interactive SQL
with COUNT, COUNT(DISTINCT ...), MIN and MAX) over a physical file to
get to know it before you write the edit program.

Alteryx analogy: the Field Summary tool or the Browse tool's data
profile, which show nulls, unique values and min/max for each field.

Definitions used here:
- row count: the number of data rows (the header line is not a row).
- null: a value that is missing, "" or only spaces (the same meaning
  of "empty" as in src/dq_lab/rules.py).
- distinct count: the number of different non-empty values, after
  removing leading and trailing spaces.
- numeric column: a column where at least one value is filled in and
  every filled-in value is a finite number that float() accepts. For a
  numeric column, min and max are floats; otherwise both are None.
  Empty values are ignored when deciding this.

Run it from the repository root:
    python scripts/profile_csv.py
    python scripts/profile_csv.py data/sample_accounts.csv

This script uses only the Python standard library.
"""

import argparse
import csv
import math
import sys

DEFAULT_PATH = "data/sample_accounts.csv"


def _as_number(text):
    """Return text as a finite float, or None if it is not a number."""
    try:
        number = float(text)
    except ValueError:
        return None
    return number if math.isfinite(number) else None  # "nan" and "inf" are not data


def profile_csv(path) -> dict[str, dict]:
    """Return a profile of every column in the CSV file at `path`.

    The result maps each column name (in header order) to:
        {"row_count": int, "null_count": int, "distinct_count": int,
         "min": float or None, "max": float or None}
    """
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames or []
        rows = list(reader)

    profile = {}
    for column in columns:
        values = [(row.get(column) or "").strip() for row in rows]
        filled = [v for v in values if v]
        numbers = [_as_number(v) for v in filled]
        is_numeric = bool(filled) and all(n is not None for n in numbers)
        profile[column] = {
            "row_count": len(rows),
            "null_count": len(values) - len(filled),
            "distinct_count": len(set(filled)),
            "min": min(numbers) if is_numeric else None,
            "max": max(numbers) if is_numeric else None,
        }
    return profile


def format_table(profile: dict[str, dict]) -> str:
    """Turn a profile into a text table with one line per column."""
    headers = ["column", "rows", "nulls", "distinct", "min", "max"]
    lines = [
        [name, str(p["row_count"]), str(p["null_count"]), str(p["distinct_count"]),
         "-" if p["min"] is None else f"{p['min']:.15g}",
         "-" if p["max"] is None else f"{p['max']:.15g}"]
        for name, p in profile.items()
    ]
    widths = [max(len(row[i]) for row in [headers] + lines) for i in range(len(headers))]

    def fmt(row):
        # first column left-aligned (text), the rest right-aligned (numbers)
        cells = [row[0].ljust(widths[0])] + [c.rjust(w) for c, w in zip(row[1:], widths[1:])]
        return "  ".join(cells)

    divider = "  ".join("-" * w for w in widths)
    return "\n".join([fmt(headers), divider] + [fmt(row) for row in lines])


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Profile the columns of a CSV file.")
    parser.add_argument("path", nargs="?", default=DEFAULT_PATH, help=f"CSV file (default: {DEFAULT_PATH})")
    args = parser.parse_args(argv)
    print(format_table(profile_csv(args.path)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

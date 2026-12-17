"""Tests for dq_lab.rules. Rows are written by hand: a list of dicts of text values."""

from dq_lab.rules import (
    check_allowed_values,
    check_date_format,
    check_in_range,
    check_not_null,
    check_unique,
)


def col(name, *values):
    """Build rows with one column, e.g. col("x", "a", "") -> [{"x": "a"}, {"x": ""}]."""
    return [{name: v} for v in values]


# Proves: "" and whitespace-only values are reported, and row numbers start at 1.
def test_not_null_finds_empty_and_blank():
    rows = col("name", "Ann", "", "  ", "Bob")
    assert check_not_null(rows, "name") == [2, 3]


# Proves: "0", "N/A" and "-" count as real values, not as empty.
def test_not_null_keeps_placeholder_text():
    rows = col("name", "0", "N/A", "-")
    assert check_not_null(rows, "name") == []


# Proves: a row that lacks the column entirely is treated as empty.
def test_not_null_missing_key():
    rows = [{"name": "Ann"}, {}]
    assert check_not_null(rows, "name") == [2]


# Proves: every row sharing a repeated value is reported, including the first.
def test_unique_reports_all_copies():
    rows = col("id", "A1", "A2", "A1", "A3", "A2")
    assert check_unique(rows, "id") == [1, 2, 3, 5]


# Proves: empty values are skipped, and comparison is case-sensitive.
def test_unique_skips_empty_and_is_case_sensitive():
    rows = col("id", "", "", "a7", "A7")
    assert check_unique(rows, "id") == []


# Proves: the range is inclusive and values outside it are reported.
def test_in_range_inclusive_bounds():
    rows = col("balance", "0", "10", "-0.01", "10.5", "5")
    assert check_in_range(rows, "balance", 0, 10) == [3, 4]


# Proves: non-numeric text breaks the rule, but empty values are skipped.
def test_in_range_non_numeric_and_empty():
    rows = col("balance", "abc", "", "12,50", "3")
    assert check_in_range(rows, "balance", 0, 100) == [1, 3]


# Proves: only exact allowed values pass; matching is case-sensitive.
def test_allowed_values_exact_match():
    rows = col("status", "active", "Active", "closed", "gone")
    assert check_allowed_values(rows, "status", {"active", "closed", "dormant"}) == [2, 4]


# Proves: empty values are skipped and a list works as well as a set for `allowed`.
def test_allowed_values_skips_empty():
    rows = col("status", "", "dormant")
    assert check_allowed_values(rows, "status", ["active", "closed", "dormant"]) == []


# Proves: wrong layouts are reported and a correct YYYY-MM-DD date passes.
def test_date_format_wrong_layouts():
    rows = col("opened", "2021-03-17", "17/03/2021", "2021/03/17", "yesterday")
    assert check_date_format(rows, "opened") == [2, 3, 4]


# Proves: an impossible calendar date is reported, and empty values are skipped.
def test_date_format_impossible_date_and_empty():
    rows = col("opened", "2021-02-30", "", "2024-02-29")
    assert check_date_format(rows, "opened") == [1]


# Proves: the checks do not change the rows they are given.
def test_rules_do_not_change_rows():
    rows = col("x", " a ", "")
    before = [dict(r) for r in rows]
    check_not_null(rows, "x")
    check_unique(rows, "x")
    assert rows == before

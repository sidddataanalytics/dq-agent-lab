"""Tests for dq_lab.report."""

from dq_lab.report import format_report, summarise


# Proves: counts, percentages (1 decimal) and sorted rows are produced per rule.
def test_summarise_counts_and_percent():
    result = summarise({"not_null:name": [8], "unique:id": [23, 12]}, total_rows=50)
    assert result == {
        "total_rows": 50,
        "rules": {
            "not_null:name": {"count": 1, "percent": 2.0, "rows": [8]},
            "unique:id": {"count": 2, "percent": 4.0, "rows": [12, 23]},
        },
    }


# Proves: percentages are rounded to one decimal place (1 of 3 -> 33.3).
def test_summarise_rounds_percent():
    result = summarise({"r": [1]}, total_rows=3)
    assert result["rules"]["r"]["percent"] == 33.3


# Proves: a rule with no bad rows is kept, with count 0.
def test_summarise_keeps_clean_rules():
    result = summarise({"r": []}, total_rows=10)
    assert result["rules"]["r"] == {"count": 0, "percent": 0.0, "rows": []}


# Proves: zero total rows gives 0.0 percent instead of a division-by-zero crash.
def test_summarise_zero_rows():
    result = summarise({"r": []}, total_rows=0)
    assert result["rules"]["r"]["percent"] == 0.0


# Proves: the report shows total rows and each rule's name, count and percent.
def test_format_report_lists_rules():
    summary = {
        "total_rows": 50,
        "rules": {
            "unique:id": {"count": 2, "percent": 4.0, "rows": [12, 23]},
            "not_null:name": {"count": 1, "percent": 2.0, "rows": [8]},
        },
    }
    text = format_report(summary)
    assert "50" in text
    assert "not_null:name" in text and "2.0%" in text
    assert "unique:id" in text and "4.0%" in text


# Proves: rules appear in alphabetical order of rule name.
def test_format_report_alphabetical():
    summary = {
        "total_rows": 10,
        "rules": {
            "b_rule": {"count": 1, "percent": 10.0, "rows": [1]},
            "a_rule": {"count": 1, "percent": 10.0, "rows": [2]},
        },
    }
    text = format_report(summary)
    assert text.index("a_rule") < text.index("b_rule")


# Proves: a clean summary says "No problems found".
def test_format_report_clean():
    summary = {"total_rows": 10, "rules": {"r": {"count": 0, "percent": 0.0, "rows": []}}}
    assert "No problems found" in format_report(summary)

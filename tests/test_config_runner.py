"""Tests for dq_lab.config_runner. Rows and rules are small and written by hand."""

import pytest

from dq_lab.config_runner import run_rules

ROWS = [
    {"id": "A1", "name": "Ann", "balance": "10", "status": "active", "opened": "2021-03-17"},
    {"id": "A2", "name": "", "balance": "-5", "status": "gone", "opened": "17/03/2021"},
    {"id": "A1", "name": "Cy", "balance": "abc", "status": "closed", "opened": "2022-01-01"},
]


# Proves: one rule produces one entry, keyed "<rule>:<column>", holding the bad row numbers.
def test_single_rule():
    result = run_rules(ROWS, [{"rule": "not_null", "column": "name"}])
    assert result == {"not_null:name": [2]}


# Proves: each of the five rule names calls the matching check with its parameters.
def test_all_five_rule_names():
    rules = [
        {"rule": "not_null", "column": "name"},
        {"rule": "unique", "column": "id"},
        {"rule": "in_range", "column": "balance", "low": 0, "high": 100},
        {"rule": "allowed_values", "column": "status", "allowed": ["active", "closed"]},
        {"rule": "date_format", "column": "opened"},
    ]
    assert run_rules(ROWS, rules) == {
        "not_null:name": [2],
        "unique:id": [1, 3],
        "in_range:balance": [2, 3],
        "allowed_values:status": [2],
        "date_format:opened": [2],
    }


# Proves: a rule with no problems still appears, with an empty list.
def test_clean_rule_is_kept():
    result = run_rules(ROWS, [{"rule": "not_null", "column": "id"}])
    assert result == {"not_null:id": []}


# Proves: the result keeps the same order as the rules list.
def test_result_keeps_rule_order():
    rules = [{"rule": "unique", "column": "id"}, {"rule": "not_null", "column": "name"}]
    assert list(run_rules(ROWS, rules)) == ["unique:id", "not_null:name"]


# Proves: the optional "description" key is accepted and does not affect the result.
def test_description_is_ignored():
    rules = [{"rule": "not_null", "column": "name", "description": "Name is required."}]
    assert run_rules(ROWS, rules) == {"not_null:name": [2]}


# Proves: an empty rules list gives an empty result.
def test_no_rules():
    assert run_rules(ROWS, []) == {}


# Proves: an unknown rule name raises ValueError that names the bad rule.
def test_unknown_rule_raises():
    with pytest.raises(ValueError, match="not_empty"):
        run_rules(ROWS, [{"rule": "not_empty", "column": "name"}])


# Proves: a rule missing a key it needs raises ValueError that names the missing key.
def test_missing_key_raises():
    with pytest.raises(ValueError, match="high"):
        run_rules(ROWS, [{"rule": "in_range", "column": "balance", "low": 0}])


# Proves: running the rules does not change the rules list given in.
def test_rules_not_changed():
    rules = [{"rule": "not_null", "column": "name"}]
    before = [dict(r) for r in rules]
    run_rules(ROWS, rules)
    assert rules == before

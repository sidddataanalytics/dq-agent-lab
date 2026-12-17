"""Working tests: check rules.json against the sample CSV and docs/known_defects.md.

These tests do NOT use the dq_lab stubs, so they pass today. They read
everything with plain Python, and they count rule-breaking rows with
small independent checks written below.

Spoiler warning: the helper functions under "Independent checks" show
one way to write the rules. If you want to work out rules.py on your
own first, skip that section until you are done.
"""

import csv
import json
import re
from datetime import datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = ROOT / "rules.json"
CSV_PATH = ROOT / "data" / "sample_accounts.csv"
DEFECTS_MD = ROOT / "docs" / "known_defects.md"

# The keys each rule name needs. "description" is always optional.
REQUIRED_KEYS = {
    "not_null": {"column"},
    "unique": {"column"},
    "in_range": {"column", "low", "high"},
    "allowed_values": {"column", "allowed"},
    "date_format": {"column"},
}
OPTIONAL_KEYS = {"rule", "description"}


# ---------- reading the files ----------

def read_rules():
    return json.loads(RULES_PATH.read_text(encoding="utf-8"))


def read_csv():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


def read_defect_table():
    """Rows of the 'deliberate defects' table in known_defects.md, as dicts."""
    lines = [ln.strip() for ln in DEFECTS_MD.read_text(encoding="utf-8").splitlines()]
    start = lines.index("## The deliberate defects")
    table = []
    for ln in lines[start:]:
        if ln.startswith("|"):
            table.append([cell.strip() for cell in ln.strip("|").split("|")])
        elif table:
            break
    header, _separator, *body = table
    entries = []
    for cells in body:
        e = dict(zip(header, cells))
        e["rows"] = [int(n) for n in e["rows"].split(",")]
        # "`check_in_range` (low = 0)" -> "in_range"
        e["rule"] = re.search(r"check_(\w+)", e["rule that should catch it"]).group(1)
        entries.append(e)
    return entries


def expected_count(rule):
    """How many rows known_defects.md says this rule should flag (0 if none listed)."""
    return sum(
        len(e["rows"])
        for e in read_defect_table()
        if e["rule"] == rule["rule"] and e["column"] == rule["column"]
    )


def rule_id(rule):
    return f"{rule['rule']}:{rule['column']}"


RULES = read_rules()


# ---------- independent checks (plain Python, not the stubs) ----------

def is_empty(value):
    return value is None or value.strip() == ""


def is_number(text):
    try:
        float(text)
        return True
    except ValueError:
        return False


def is_iso_date(text):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return False
    try:
        datetime.strptime(text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def count_breaking_rows(rows, rule):
    values = [(r.get(rule["column"]) or "").strip() for r in rows]
    name = rule["rule"]
    if name == "not_null":
        return sum(1 for v in values if is_empty(v))
    present = [v for v in values if v]  # all other rules skip empty values
    if name == "unique":
        return sum(1 for v in present if present.count(v) > 1)
    if name == "in_range":
        return sum(
            1 for v in present
            if not is_number(v) or not rule["low"] <= float(v) <= rule["high"]
        )
    if name == "allowed_values":
        return sum(1 for v in present if v not in rule["allowed"])
    if name == "date_format":
        return sum(1 for v in present if not is_iso_date(v))
    raise AssertionError(f"no independent check for rule {name!r}")


# ---------- the tests ----------

# Proves: rules.json is valid JSON and holds a non-empty list of objects.
def test_rules_file_is_valid_json_list():
    rules = read_rules()  # json.loads raises an error if the JSON is broken
    assert isinstance(rules, list) and rules
    assert all(isinstance(r, dict) for r in rules)


# Proves: every rule uses one of the five known rule names.
@pytest.mark.parametrize("rule", RULES, ids=rule_id)
def test_rule_name_is_known(rule):
    assert rule.get("rule") in REQUIRED_KEYS


# Proves: every rule has the keys its rule name needs, and no unexpected keys.
@pytest.mark.parametrize("rule", RULES, ids=rule_id)
def test_rule_has_required_keys(rule):
    needed = REQUIRED_KEYS[rule["rule"]]
    assert needed <= rule.keys(), f"missing: {needed - rule.keys()}"
    assert rule.keys() <= needed | OPTIONAL_KEYS, f"unexpected: {rule.keys() - needed - OPTIONAL_KEYS}"


# Proves: the extra values have the right type (numbers for a range, text list for allowed).
@pytest.mark.parametrize("rule", RULES, ids=rule_id)
def test_rule_parameter_types(rule):
    if rule["rule"] == "in_range":
        assert isinstance(rule["low"], (int, float)) and isinstance(rule["high"], (int, float))
        assert rule["low"] <= rule["high"]
    if rule["rule"] == "allowed_values":
        assert isinstance(rule["allowed"], list) and rule["allowed"]
        assert all(isinstance(v, str) for v in rule["allowed"])


# Proves: every column named in rules.json exists in the CSV header.
@pytest.mark.parametrize("rule", RULES, ids=rule_id)
def test_rule_column_exists_in_csv(rule):
    columns, _ = read_csv()
    assert rule["column"] in columns


# Proves: no two rules share the same readable name "<rule>:<column>".
def test_rule_names_are_unique():
    names = [rule_id(r) for r in RULES]
    assert len(names) == len(set(names))


# Proves: every defect listed in known_defects.md has a rule in rules.json that targets it.
@pytest.mark.parametrize("defect", read_defect_table(), ids=lambda d: f"{d['defect']}-{d['column']}")
def test_every_documented_defect_is_covered(defect):
    targets = {(r["rule"], r["column"]) for r in RULES}
    assert (defect["rule"], defect["column"]) in targets


# Proves: for each rule, the number of breaking rows equals what known_defects.md says.
@pytest.mark.parametrize("rule", RULES, ids=rule_id)
def test_breaking_row_count_matches_known_defects(rule):
    _, rows = read_csv()
    assert count_breaking_rows(rows, rule) == expected_count(rule)

"""Working tests: check data/sample_accounts.csv against docs/known_defects.md.

These tests do NOT use the dq_lab stubs, so they pass today. They read
the CSV with the standard csv module and read the defect table from the
Markdown file, so the documentation and the data cannot drift apart.
"""

import csv
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "sample_accounts.csv"
DEFECTS_MD = ROOT / "docs" / "known_defects.md"

EXPECTED_COLUMNS = ["account_id", "customer_name", "country", "balance", "status", "opened_date"]
EXPECTED_ROW_COUNT = 50


def read_sample():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


def read_defect_table():
    """Return the 'deliberate defects' table rows as dicts (first Markdown table in the file)."""
    lines = [ln.strip() for ln in DEFECTS_MD.read_text(encoding="utf-8").splitlines()]
    start = lines.index("## The deliberate defects")
    table = []
    for ln in lines[start:]:
        if ln.startswith("|"):
            table.append([cell.strip() for cell in ln.strip("|").split("|")])
        elif table:
            break  # the table has ended
    header, _separator, *body = table
    entries = [dict(zip(header, cells)) for cells in body]
    for e in entries:
        e["rows"] = [int(n) for n in e["rows"].split(",")]
    return entries


DEFECTS = read_defect_table()


def value_at(rows, row_number, column):
    return rows[row_number - 1][column]  # row 1 is the first data row


# Proves: the file has exactly the documented number of data rows.
def test_row_count():
    _, rows = read_sample()
    assert len(rows) == EXPECTED_ROW_COUNT


# Proves: the header has exactly the documented columns, in order.
def test_columns():
    columns, _ = read_sample()
    assert columns == EXPECTED_COLUMNS


# Proves: the defect table was found and lists one entry of every defect kind.
def test_defect_table_is_readable():
    kinds = {e["defect"] for e in DEFECTS}
    assert kinds == {"empty", "duplicate", "negative", "bad_status", "bad_date"}


# Proves: each documented defect really is in the CSV, with the documented value.
@pytest.mark.parametrize("entry", DEFECTS, ids=lambda e: f"{e['defect']}-{e['column']}-{e['rows']}")
def test_documented_defect_is_present(entry):
    _, rows = read_sample()
    for n in entry["rows"]:
        assert value_at(rows, n, entry["column"]) == entry["value"]


# Proves: each duplicated account_id appears exactly twice, at the documented rows only.
def test_duplicates_appear_exactly_at_documented_rows():
    _, rows = read_sample()
    for e in (d for d in DEFECTS if d["defect"] == "duplicate"):
        found = [i for i, r in enumerate(rows, start=1) if r["account_id"] == e["value"]]
        assert found == e["rows"]


# Proves: the negative balance really parses as a number below zero.
def test_negative_balance_is_negative():
    _, rows = read_sample()
    for e in (d for d in DEFECTS if d["defect"] == "negative"):
        assert float(value_at(rows, e["rows"][0], "balance")) < 0


# Proves: the bad status is not one of the three allowed values.
def test_bad_status_is_not_allowed():
    _, rows = read_sample()
    for e in (d for d in DEFECTS if d["defect"] == "bad_status"):
        assert value_at(rows, e["rows"][0], "status") not in {"active", "closed", "dormant"}


# Proves: every name in the file is visibly synthetic (or one of the documented empties).
def test_names_are_synthetic():
    _, rows = read_sample()
    for r in rows:
        assert r["customer_name"] == "" or r["customer_name"].startswith("Synthetic Customer ")

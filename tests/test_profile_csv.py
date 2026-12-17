"""Tests for scripts/profile_csv.py, on the sample CSV and on tiny CSVs written to a temp folder."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "data" / "sample_accounts.csv"

# scripts/ is not a package on the import path, so load the file directly by its location.
_spec = importlib.util.spec_from_file_location("profile_csv", ROOT / "scripts" / "profile_csv.py")
profile_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(profile_module)
profile_csv = profile_module.profile_csv


def write_csv(tmp_path, text):
    path = tmp_path / "tiny.csv"
    path.write_text(text, encoding="utf-8")
    return path


# Proves: every sample column is profiled, in header order, with 50 rows each.
def test_sample_columns_and_row_count():
    profile = profile_csv(SAMPLE)
    assert list(profile) == ["account_id", "customer_name", "country", "balance", "status", "opened_date"]
    assert all(p["row_count"] == 50 for p in profile.values())


# Proves: null counts match the three empty fields listed in docs/known_defects.md.
def test_sample_null_counts():
    profile = profile_csv(SAMPLE)
    assert {c: p["null_count"] for c, p in profile.items()} == {
        "account_id": 0, "customer_name": 1, "country": 1,
        "balance": 1, "status": 0, "opened_date": 0,
    }


# Proves: two duplicated IDs give 48 distinct account_ids, and "suspended" makes 4 statuses.
def test_sample_distinct_counts():
    profile = profile_csv(SAMPLE)
    assert profile["account_id"]["distinct_count"] == 48
    assert profile["status"]["distinct_count"] == 4


# Proves: balance is numeric, and its min is the documented negative balance.
def test_sample_balance_min_max():
    balance = profile_csv(SAMPLE)["balance"]
    assert balance["min"] == -250.0
    assert balance["max"] == 87293.39


# Proves: text columns, including dates, have no min or max.
def test_sample_text_columns_not_numeric():
    profile = profile_csv(SAMPLE)
    for column in ["account_id", "customer_name", "country", "status", "opened_date"]:
        assert profile[column]["min"] is None and profile[column]["max"] is None


# Proves: blanks and spaces count as nulls, and surrounding spaces do not create new distinct values.
# (A second column "n" is used because Python's csv reader skips fully blank lines.)
def test_tiny_nulls_and_distinct(tmp_path):
    path = write_csv(tmp_path, "code,n\nA,1\n A ,2\n,3\n   ,4\nB,5\n")
    assert profile_csv(path)["code"] == {
        "row_count": 5, "null_count": 2, "distinct_count": 2, "min": None, "max": None,
    }


# Proves: a numeric column gets min and max as floats, ignoring its empty values.
def test_tiny_numeric_min_max(tmp_path):
    path = write_csv(tmp_path, "amount,n\n10,1\n-3.5,2\n,3\n7,4\n")
    p = profile_csv(path)["amount"]
    assert (p["min"], p["max"], p["null_count"]) == (-3.5, 10.0, 1)


# Proves: one non-number makes the whole column non-numeric (no min or max).
def test_tiny_mixed_column_is_not_numeric(tmp_path):
    path = write_csv(tmp_path, "amount\n10\nabc\n")
    p = profile_csv(path)["amount"]
    assert p["min"] is None and p["max"] is None


# Proves: "nan" and "inf" are not treated as numbers.
def test_tiny_nan_and_inf_not_numeric(tmp_path):
    path = write_csv(tmp_path, "x\n1\nnan\n")
    assert profile_csv(path)["x"]["min"] is None
    path = write_csv(tmp_path, "x\n1\ninf\n")
    assert profile_csv(path)["x"]["max"] is None


# Proves: an all-empty column has no min/max and zero distinct values.
def test_tiny_all_empty_column(tmp_path):
    path = write_csv(tmp_path, "a,b\n1,\n2,\n")
    assert profile_csv(path)["b"] == {
        "row_count": 2, "null_count": 2, "distinct_count": 0, "min": None, "max": None,
    }


# Proves: a header-only file still lists its columns, with zero rows.
def test_tiny_header_only(tmp_path):
    path = write_csv(tmp_path, "a,b\n")
    profile = profile_csv(path)
    assert list(profile) == ["a", "b"]
    assert profile["a"]["row_count"] == 0


# Proves: a missing file raises FileNotFoundError.
def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        profile_csv(tmp_path / "nope.csv")


# Proves: main() prints a table with a header line and one line per column.
def test_main_prints_table(tmp_path, capsys):
    path = write_csv(tmp_path, "id,amount\nA1,10\nA2,\n")
    assert profile_module.main([str(path)]) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert lines[0].split() == ["column", "rows", "nulls", "distinct", "min", "max"]
    assert lines[2].split() == ["id", "2", "0", "2", "-", "-"]
    assert lines[3].split() == ["amount", "2", "1", "1", "10", "10"]

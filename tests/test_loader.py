"""Tests for dq_lab.loader. Each test writes a tiny CSV into a temporary folder."""

import pytest

from dq_lab.loader import load_rows


def write_csv(tmp_path, text):
    path = tmp_path / "tiny.csv"
    path.write_text(text, encoding="utf-8")
    return path


# Proves: the header becomes the keys and every data row becomes one dict, in file order.
def test_reads_rows_as_dicts(tmp_path):
    path = write_csv(tmp_path, "account_id,balance\nA1,10.50\nA2,7\n")
    assert load_rows(path) == [
        {"account_id": "A1", "balance": "10.50"},
        {"account_id": "A2", "balance": "7"},
    ]


# Proves: values stay as text; "7" is not turned into the number 7.
def test_values_are_strings(tmp_path):
    path = write_csv(tmp_path, "balance\n7\n")
    assert load_rows(path)[0]["balance"] == "7"


# Proves: empty cells become "" and surrounding spaces are removed.
def test_empty_cells_and_spaces(tmp_path):
    path = write_csv(tmp_path, "name,country\n,  India  \n")
    assert load_rows(path) == [{"name": "", "country": "India"}]


# Proves: a text path works as well as a pathlib.Path.
def test_accepts_str_path(tmp_path):
    path = write_csv(tmp_path, "a\n1\n")
    assert load_rows(str(path)) == [{"a": "1"}]


# Proves: a file with only a header gives an empty list, not an error.
def test_header_only_returns_empty_list(tmp_path):
    path = write_csv(tmp_path, "a,b\n")
    assert load_rows(path) == []


# Proves: a missing file raises FileNotFoundError.
def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_rows(tmp_path / "does_not_exist.csv")

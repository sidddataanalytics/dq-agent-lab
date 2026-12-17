"""Tests for dq_lab.agent. No network, API key or real model: `llm` is a scripted fake."""

import re

from dq_lab.agent import explain_violations


class FakeLLM:
    """Stands in for a language model. Records every prompt and returns a fixed reply."""

    def __init__(self, reply="SCRIPTED REPLY"):
        self.reply = reply
        self.prompts = []

    def __call__(self, prompt):
        self.prompts.append(prompt)
        return self.reply


def make_rows(n):
    """n rows whose account_id is a marker like BAD-007, easy to spot in a prompt."""
    return [{"account_id": f"BAD-{i:03d}", "status": "x"} for i in range(1, n + 1)]


def rule(rows):
    return {"count": len(rows), "percent": 0.0, "rows": rows}


def markers_in(prompt):
    return set(re.findall(r"BAD-\d{3}", prompt))


# Proves: a summary with no problems returns "no problems found" and never calls the model.
def test_no_problems_skips_model():
    llm = FakeLLM()
    summary = {"total_rows": 3, "rules": {"r": rule([])}}
    assert explain_violations(summary, make_rows(3), llm) == "no problems found"
    assert llm.prompts == []


# Proves: a summary with no rules at all also counts as "no problems found".
def test_no_rules_skips_model():
    llm = FakeLLM()
    assert explain_violations({"total_rows": 0, "rules": {}}, [], llm) == "no problems found"
    assert llm.prompts == []


# Proves: the model is called exactly once and its reply is returned unchanged.
def test_returns_model_reply():
    llm = FakeLLM(reply="Two accounts share an ID.")
    summary = {"total_rows": 3, "rules": {"unique:account_id": rule([1, 2])}}
    assert explain_violations(summary, make_rows(3), llm) == "Two accounts share an ID."
    assert len(llm.prompts) == 1


# Proves: the prompt names each problem rule with its count and percent, and skips clean rules.
def test_prompt_contains_rule_details():
    llm = FakeLLM()
    summary = {
        "total_rows": 50,
        "rules": {
            "not_null:customer_name": {"count": 1, "percent": 2.0, "rows": [8]},
            "check_clean:country": {"count": 0, "percent": 0.0, "rows": []},
        },
    }
    explain_violations(summary, make_rows(50), llm)
    prompt = llm.prompts[0]
    assert "not_null:customer_name" in prompt and "2.0" in prompt
    assert "check_clean:country" not in prompt


# Proves: example rows come only from the bad-row list (row 8 is sent, row 9 is not).
def test_prompt_contains_only_bad_rows():
    llm = FakeLLM()
    summary = {"total_rows": 10, "rules": {"r": rule([8])}}
    explain_violations(summary, make_rows(10), llm)
    assert markers_in(llm.prompts[0]) == {"BAD-008"}


# Proves: no more than 5 example rows are sent for one rule.
def test_at_most_five_examples_per_rule():
    llm = FakeLLM()
    summary = {"total_rows": 30, "rules": {"r": rule(list(range(1, 31)))}}
    explain_violations(summary, make_rows(30), llm)
    assert 1 <= len(markers_in(llm.prompts[0])) <= 5


# Proves: no more than 20 rows are sent in total, even with many rules.
def test_at_most_twenty_rows_total():
    llm = FakeLLM()
    rules = {f"rule_{k}": rule(list(range(k * 10 + 1, k * 10 + 11))) for k in range(6)}
    summary = {"total_rows": 60, "rules": rules}
    explain_violations(summary, make_rows(60), llm)
    assert 1 <= len(markers_in(llm.prompts[0])) <= 20

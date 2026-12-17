"""Step 4: ask a language model to explain the problems in plain English.

The rules already FOUND the problems; the model only EXPLAINS them.
See docs/agent.md for why it is done in that order.

`llm` is any function that takes one prompt string and returns one
reply string. In tests it is a fake that returns scripted text, so no
network, API key or real model is needed. Later you can pass a function
that calls a real model, and this module will not need to change.
(AS400 analogy: `llm` is like a program name passed as a parameter and
CALLed at run time.)
"""

MAX_EXAMPLES_PER_RULE = 5
MAX_EXAMPLES_TOTAL = 20


def explain_violations(summary: dict, rows, llm) -> str:
    """Build a prompt from the summary and some bad rows, ask `llm`, return its reply.

    Input:
    - `summary`: the dictionary from report.summarise.
    - `rows`: the list of row dictionaries from loader.load_rows.
      Row number n is rows[n - 1].
    - `llm`: a function, llm(prompt: str) -> str.

    Rules:
    - If the summary has no problems (no rules, or every rule has
      count 0), return exactly "no problems found" and do NOT call llm.
    - Otherwise call llm exactly once and return its reply unchanged.
    - The prompt must contain, for every rule with problems: the rule
      name, its count and its percent.
    - The prompt includes example bad rows (the row number and its
      values) taken from each rule's "rows" list:
        * at most MAX_EXAMPLES_PER_RULE (5) examples per rule, and
        * at most MAX_EXAMPLES_TOTAL (20) example rows in the whole
          prompt, however many rules there are.
    - Rules with count 0 are left out of the prompt.
    - The prompt asks the model to explain the problems in plain
      English for a non-technical reader. The wording is your choice.
    """
    raise NotImplementedError("TODO: learner implements this")

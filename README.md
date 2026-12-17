# dq-agent-lab

A beginner-friendly learning project: build a small **data-quality agent**.

The agent does three things:

1. **Checks** a table against rules (no empty names, unique account IDs,
   balances in range, allowed status values, proper dates).
2. **Finds** the rows that break each rule.
3. **Explains** the problems in plain English using a language model.

The project is a skeleton. The functions in `src/dq_lab/` are **empty
stubs**: each one only raises `NotImplementedError`. Writing them is the
exercise. The tests already describe what each function must do.

> **All data in this repository is synthetic.** `data/sample_accounts.csv`
> was generated for this project. No row describes a real person,
> company or account. The project makes no API calls and needs no API keys.

## The idea in one picture

```
data/sample_accounts.csv
        |
   loader.load_rows        read the file          (Alteryx: Input Data)
        |
   rules.check_*           find bad row numbers   (Alteryx: Filter, "False" side)
        |
   report.summarise        count + percent        (Alteryx: Summarize)
   report.format_report    readable text          (AS400: control totals on a spool file)
        |
   agent.explain_violations  model explains it    (the "AI" step)
```

Read [`docs/agent.md`](docs/agent.md) for why the rules run before the
model, and [`LEARNING.md`](LEARNING.md) for the Python concepts you need.

## Folder layout

| Path | What it holds |
|------|---------------|
| `src/dq_lab/` | The package (your code goes here). |
| `tests/` | Tests, one file per module, plus `test_sample_data.py`. |
| `data/sample_accounts.csv` | 50 synthetic accounts with deliberate defects. |
| `docs/known_defects.md` | The list of those defects, by row. |
| `docs/agent.md` | The data-quality idea and a suggested build order. |
| `pyproject.toml` | Project settings for pip and pytest. |
| `requirements.txt` | Tools to install (only `pytest`). |
| `.env.example` | Template for local settings (comments only; no keys needed). |
| `.github/workflows/tests.yml` | Runs the tests on GitHub for every push and pull request. |

## Setup on WSL 2 Ubuntu

Run these in the Ubuntu terminal (or the VS Code terminal connected to WSL).

1. Install Python's virtual-environment tool, pip and git (one time only):

```bash
sudo apt update
```

```bash
sudo apt install python3-venv python3-pip git
```

2. Get the code and go into the folder:

```bash
git clone https://github.com/sidddataanalytics/dq-agent-lab.git
```

```bash
cd dq-agent-lab
```

3. Create a virtual environment, a private set of Python packages for
   this project only (AS400 analogy: a library list just for this job):

```bash
python3 -m venv .venv
```

4. Switch it on. Do this every time you open a new terminal; your prompt
   then starts with `(.venv)`:

```bash
source .venv/bin/activate
```

5. Install the tools listed in `requirements.txt`:

```bash
pip install -r requirements.txt
```

6. Run the tests:

```bash
pytest
```

To run one file only, for example the loader tests:

```bash
pytest tests/test_loader.py
```

## What to expect from `pytest` today

```
32 failed, 15 passed
```

- The **15 passing** tests are in `tests/test_sample_data.py`. They check
  the CSV against `docs/known_defects.md` and prove that your setup works.
- The **32 failing** tests each fail with
  `NotImplementedError: TODO: learner implements this`. That is expected:
  every failure is a function waiting for you to write it. When you are
  done, the result should be `47 passed`.

## Status

| Module | Function | Tests | Status |
|--------|----------|-------|--------|
| `loader.py` | `load_rows` | 6 in `test_loader.py` | TODO |
| `rules.py` | `check_not_null` | 3 in `test_rules.py` | TODO |
| `rules.py` | `check_unique` | 2 in `test_rules.py` | TODO |
| `rules.py` | `check_in_range` | 2 in `test_rules.py` | TODO |
| `rules.py` | `check_allowed_values` | 2 in `test_rules.py` | TODO |
| `rules.py` | `check_date_format` | 2 in `test_rules.py` | TODO |
| `rules.py` | (all rules leave rows unchanged) | 1 in `test_rules.py` | TODO |
| `report.py` | `summarise` | 4 in `test_report.py` | TODO |
| `report.py` | `format_report` | 3 in `test_report.py` | TODO |
| `agent.py` | `explain_violations` | 7 in `test_agent.py` | TODO |
| sample data | (checks on the CSV) | 15 in `test_sample_data.py` | Passing |

Change TODO to Done as your tests turn green.

## Continuous integration (CI)

On GitHub, every push to `main` and every pull request runs two jobs:

- **working code** runs `tests/test_sample_data.py`. It must pass.
- **learner progress** runs every test. It is allowed to fail
  (`continue-on-error: true`), so unfinished stubs do not block you; open
  the job's log to see how many tests pass so far.

## Rules for this project

- Synthetic data only.
- No API keys and no calls to real services, in code or in tests.
- Project code uses only the Python standard library.

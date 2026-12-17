# Glossary

Fifteen data-quality terms used in this project, in alphabetical order.
Each has a plain definition, an AS400 or Alteryx comparison, and where
to find it in the repository. Four terms (severity, false positive,
remediation, data lineage) are not used in the code yet; for those,
the "In this repo" line points to the closest related file.

## Allowed values

- **Meaning:** a rule that a column may only hold one of a fixed list of codes, such as `active`, `closed` or `dormant`.
- **Comparison:** AS400, a `VALUES` keyword on a DDS field, or an RPG edit that checks a status code against a code table.
- **In this repo:** `check_allowed_values` in `src/dq_lab/rules.py`; the list itself is in `rules.json`.

## Data lineage

- **Meaning:** the record of where data came from and which steps changed it on the way to where it is now.
- **Comparison:** Alteryx, following a workflow from its Input Data tool through each connected tool to the Output; AS400, tracing which programs in a batch job stream wrote to a file.
- **In this repo:** not yet used. The closest is the pipeline diagram in `README.md` (CSV → `load_rows` → rules → report → agent).

## Date format

- **Meaning:** a rule that a date must be written in one agreed layout (here `YYYY-MM-DD`) and must exist on the calendar.
- **Comparison:** AS400, a date field defined with `DATFMT(*ISO)`, which rejects `17/03/2021` or 30 February.
- **In this repo:** `check_date_format` in `src/dq_lab/rules.py`; the bad date is row 41 in `docs/known_defects.md`.

## Defect

- **Meaning:** something actually wrong in the data itself, such as an empty name or a negative balance, whether or not a rule has found it yet.
- **Comparison:** AS400, a bad record sitting in the physical file before any edit program has run over it.
- **In this repo:** the deliberate defects listed in `docs/known_defects.md` and checked by `tests/test_sample_data.py`.

## False positive

- **Meaning:** a row that a rule flags as bad when the data is actually fine, which usually means the rule is too strict.
- **Comparison:** Alteryx, a Filter condition written so tightly that valid records go to the "False" output.
- **In this repo:** not named. The closest is the rule wording in `src/dq_lab/rules.py` that avoids false positives: `"0"` and `"N/A"` are not empty, and two empty cells are not duplicates.

## Not-null

- **Meaning:** a rule that a value must be filled in; here a value that is missing, empty or only spaces breaks it.
- **Comparison:** AS400, a field defined without `ALWNULL`, or an RPG check that rejects a blank mandatory field.
- **In this repo:** `check_not_null` in `src/dq_lab/rules.py`; listed for every column in `rules.json`.

## Profile

- **Meaning:** a quick per-column summary of a table (row count, empties, distinct values, minimum and maximum), done before writing rules.
- **Comparison:** Alteryx, the Field Summary tool; AS400, a quick WRKQRY or SQL `COUNT` / `MIN` / `MAX` query to get to know a file.
- **In this repo:** `scripts/profile_csv.py`, tested by `tests/test_profile_csv.py`.

## Range check

- **Meaning:** a rule that a number must lie between a lowest and a highest allowed value, both included.
- **Comparison:** AS400, a `RANGE` keyword on a DDS field, or an RPG test such as `IF BAL < 0 OR BAL > 1000000`.
- **In this repo:** `check_in_range` in `src/dq_lab/rules.py`; the limits 0 and 1,000,000 are in `rules.json`.

## Remediation

- **Meaning:** fixing the defects a check has found, either by correcting the data or the process that produced it.
- **Comparison:** AS400, working through the exception report and correcting records through a maintenance screen before rerunning the job.
- **In this repo:** not yet done in code; the project finds and explains problems but does not fix them. The closest is `docs/agent.md`, where the model may suggest likely causes.

## Report

- **Meaning:** the readable summary of results, showing how many rows broke each rule and what percentage of the table that is.
- **Comparison:** AS400, the control totals printed on a batch job's spool file; Alteryx, the Summarize tool followed by Report Text.
- **In this repo:** `summarise` and `format_report` in `src/dq_lab/report.py`.

## Rule

- **Meaning:** one statement that every row should satisfy, applied to one column, such as "account_id must be unique".
- **Comparison:** Alteryx, one Filter tool with its condition; AS400, one field edit in a validation program.
- **In this repo:** the five `check_*` functions in `src/dq_lab/rules.py`.

## Rules as data

- **Meaning:** keeping the list of checks to run in a file that people can edit, instead of writing them into the program.
- **Comparison:** AS400, a table-driven program that reads its valid codes from a control file; Alteryx, a batch macro whose filter conditions come from a Control Parameter.
- **In this repo:** `rules.json`, read by `run_rules` in `src/dq_lab/config_runner.py`; explained in `docs/rules_file.md`.

## Severity

- **Meaning:** how serious a problem is, for example "critical" for a duplicate account ID but "warning" for a missing country, so the worst problems get fixed first.
- **Comparison:** AS400, message severity codes (00 to 99) on `SNDPGMMSG`, where a higher number means a more serious error.
- **In this repo:** not yet used; every rule counts equally. The closest is `src/dq_lab/report.py`, which shows count and percent per rule.

## Uniqueness

- **Meaning:** a rule that a value, usually a key such as an account ID, must not appear on more than one row.
- **Comparison:** AS400, a `UNIQUE` keyword on a keyed logical or physical file, which rejects a second record with the same key.
- **In this repo:** `check_unique` in `src/dq_lab/rules.py`; the duplicate IDs are in `docs/known_defects.md`.

## Violation

- **Meaning:** one row breaking one rule, which is what a rule *reports*, as opposed to the defect that is in the data.
- **Comparison:** Alteryx, a record coming out of a Filter tool's "False" output; AS400, one line on an exception report.
- **In this repo:** the `violations` input to `summarise` in `src/dq_lab/report.py`, and `explain_violations` in `src/dq_lab/agent.py`.

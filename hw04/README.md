# HW4: Cleaning the Wildcat Capital Data

Audits the eight-table Wildcat Capital extract, cleans it without inventing data, and proves the result. Claude drafted every script from my specifications and decision log; I ran them in VS Code; a separate Claude review checked each script before commit (findings below).

## Structure

```
hw04/
├── README.md                      this file
├── decision_log.md                Part B: one entry per issue (written before the cleaning code)
├── scripts/
│   ├── common.py                  shared schema, code lists, ranges, relationships, NYSE holidays
│   ├── 01_profile.py              Part A: generic profiler + four groups of checks
│   ├── 02_clean.py                Part C: incremental, asserted cleaning
│   └── 03_validate.py             Part D: RI function, rules, reconciliations, IQR, scorecard
├── data/
│   ├── raw/                       the eight raw files (git-ignored, never modified)
│   ├── clean/                     8 clean tables + README_clean.md
│   └── audit/                     cleaning_log.csv, value_changes.csv, quarantine_*.csv
└── reports/
    ├── profile_raw.csv            column profile of every raw table
    ├── dq_summary_raw.csv         57 findings tagged ERROR / WARN / INFO
    ├── data_quality_scorecard.csv raw vs clean, one row per table per stage
    ├── referential_integrity.csv  all 13 relationships, raw and clean
    ├── rule_checks.csv            every business rule, raw and clean
    ├── cleaning_report.md         Part E: report for the portfolio committee
    └── run_0*.txt                 terminal output of each script
```

## How to run (VS Code terminal, from the repo root, venv active)

Put the eight raw files in `hw04/data/raw/`, then:

```bat
python hw04\scripts\01_profile.py
python hw04\scripts\02_clean.py
python hw04\scripts\03_validate.py
```

`02_clean.py` stops with an `AssertionError` if any fix doesn't do what the decision log claims.

## Results at a glance

- **Audit:** 57 findings (10 ERROR, 7 WARN, 40 INFO) across all four check groups.
- **Cleaning:** 7 repairs, 2 quarantines (25 duplicate clients; 200 orphan transactions worth $10,888,495.37) and 5 flag columns. Raw = clean + quarantined holds for all eight tables.
- **Validation:** all 13 relationships at 100% match after cleaning (`fact_transactions` was 81.95%). Every reconciliation passes at 100%. The only rule still failing is the 1,475 flagged implausible returns, which were flagged by decision rather than changed.

## Review findings and what I did

A separate Claude session reviewed all four scripts before commit, without running them. It flagged 11 items. Here is what each one led to:

| # | Finding | Type | What I did |
|---|---|---|---|
| 1 | Three reconciliation checks in `01_profile.py` counted blank/unparseable numbers (NaN) as passing, while `03_validate.py` counted them as failing | Bug | Fixed: NaN now counts as a failure in both scripts |
| 2 | Blank `client_since` counted as "before 2020"; unmatched clients counted as account-type mismatches | Bug | Fixed with explicit blank / not-null guards |
| 3 | Scorecard left null foreign keys out of the referential-match denominator, so an all-blank key would score 100% | Risk | Fixed: nulls now count as failures unless the column is blank by design (`security_id` on cash rows) |
| 4 | RI checks strip spaces but cleaning doesn't, so a padded key could pass validation and still fail a BI join | Risk | Added a precondition to `02_clean.py` asserting no key has leading/trailing spaces (none do) |
| 5 | D4 claimed duplicates are "identical except last name" but didn't verify it | Risk | Added an assert comparing every other column of each copy with its original |
| 6 | `01_profile.py` not fully generic: only loaded known tables and assumed a schema | Risk | Now profiles every CSV in the folder and infers types for any table or column not in the schema; Wildcat-specific rules run only when those tables are present |
| 7 | Date parsing could crash on blank dates | Risk | Switched to `errors="coerce"` |
| 8 | ETF/stock pattern always reported as INFO; cash-row check only tested `security_id` | Risk | WARN if the pattern breaks; check now covers `security_id`, `shares` and `price` |
| 9 | Weak asserts (flag checked against itself; % conversion didn't check values parse; hard-coded 47) | Nit | Strengthened: values left blank, converted returns parse, expected counts derived from data; D10 uses the shared range |
| 10 | `03` used `shares × price` and `01` used `\|shares\| × price` | Nit | Made consistent (`\|shares\|`; the sign rule checks sign separately); removed unused variables |
| 11 | Minor items (month stored as `01`, blank primary keys counted as duplicates, `nan%` on empty columns, unknown quarantine file names) | Nit | Fixed |

After the fixes, all three scripts were re-run. The findings, cleaning results and scorecard were unchanged, which confirms the fixes didn't alter the data.

## Commits (one per part)

1. `HW4 Part A: generic profiler — 57 findings (10 ERROR, 7 WARN) across column, single-table, RI and cross-table checks`
2. `HW4 Part B: decision log — 11 decisions + 9 leave-as-is entries with evidence and risk`
3. `HW4 Part C: clean all 8 tables — 225 rows quarantined, 835 share signs reconciled to amount, raw = clean + quarantined`
4. `HW4 Part D: RI on 13 relationships (fact_transactions 81.95% -> 100%), rules, reconciliations, scorecard`
5. `HW4 Part E: committee cleaning report built from scorecard and decision log`

## Rubric checklist

| Requirement | Points | Where it's satisfied | Status |
|---|---|---|---|
| A Audit: generic, all issue types, four check groups | 15 | `scripts/01_profile.py`, `reports/profile_raw.csv`, `reports/dq_summary_raw.csv` | ✓ |
| B Decision log: real issues, defects vs structure, evidence | 15 | `decision_log.md` (11 decisions, 9 leave-as-is, each with evidence and risk) | ✓ |
| C Cleaning: incremental, asserted, ordered, reconciled, quarantine and audit trail | 30 | `scripts/02_clean.py`, `data/clean/`, `data/audit/`, `data/clean/README_clean.md` | ✓ |
| D RI + validation + scorecard | 25 | `scripts/03_validate.py`, `reports/data_quality_scorecard.csv` | ✓ |
| E Business report: numbers match output, judgment calls | 15 | `reports/cleaning_report.md` | ✓ (fill in the date in the footer) |
| **Total** | **100** | | |

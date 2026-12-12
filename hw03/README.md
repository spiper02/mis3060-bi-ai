# HW3: Building a Corporate Intelligence Database from SEC 8-K Filings

Two extraction pipelines that read SEC 8-K filings for Apple, Microsoft, NVIDIA, JPMorgan Chase and Walmart: one for earnings (Item 2.02) and one for executive changes (Item 5.02). A third script joins them into a corporate events timeline. The data window ends on a fixed as-of date (`AS_OF_DATE = "2026-09-30"`, the assignment's original due date), so results don't change depending on when the scripts are run.

## Contents

| File | Part | What it is |
|---|---|---|
| `specifications.md` | 1 | Specifications A and B, plus the as-of-date revision |
| `hw03_earnings.py` → `earnings_history.csv` | 2 | Earnings pipeline (19 rows) |
| `hw03_executives.py` → `executive_events.csv` | 3 | Executive events pipeline (26 events) |
| `hw03_timeline.py` → `corporate_events_timeline.csv` | 4 | Join and timing classification |
| `analysis.md` | 4 | Business interpretation |
| `hw03_yfinance_check.py` | 5C | Yahoo Finance cross-check |
| `validation.md` | 5 | 5A–5D, including the regex before/after log |
| `run_*.txt` | 2–5 | Terminal output of the final runs |
| `hw03_save_press_text.py` | 2 | Debugging helper that saves press release text for checking patterns (its output folder is git-ignored) |
| `ai_usage_log.md` | 6 | Prompts, iterations, reflection |

## How to run (VS Code terminal, from the repo root, venv active)

```bat
pip install requests beautifulsoup4 yfinance
python hw03\hw03_earnings.py
python hw03\hw03_executives.py
python hw03\hw03_timeline.py
python hw03\hw03_yfinance_check.py AAPL
```

## Still to do

- [ ] Commit and push: `git add hw03/ .gitignore` then
  `git commit -m "HW3: 8-K pipeline — 19 earnings rows, 26 executive events, timeline built for 5 companies"`
  (The root `.gitignore` now has the `!hw*/*.csv` exception, so the three CSVs are committed.)

## Rubric checklist

| Requirement | Points | Where it's satisfied | Status |
|---|---|---|---|
| Specifications: both written before code, all elements | 15 | `specifications.md` | ✓ |
| Earnings pipeline: runs, CSV, `NOT_FOUND` used, no crashes | 20 | `hw03_earnings.py`, `earnings_history.csv`, `run_earnings.txt` | ✓ |
| Executive pipeline: runs, edge cases, zero-event companies reported | 20 | `hw03_executives.py`, `executive_events.csv`, `run_executives.txt` (multi-event filings → multiple rows; no-event and compensation-only filings reported, not skipped) | ✓ |
| Timeline join and analysis | 20 | `hw03_timeline.py`, `corporate_events_timeline.csv`, `analysis.md` | ✓ |
| Validation: 5A–5D, cross-validation, discrepancies explained | 15 | `validation.md` | ✓ |
| Commit and AI log: counts in message, all three prompts in log | 10 | Commit message above; `ai_usage_log.md` | ☐ commit pending |
| **Total** | **100** | | |

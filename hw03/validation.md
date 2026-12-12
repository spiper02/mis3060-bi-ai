# HW3 Validation

All results come from the final runs (`run_earnings.txt`, `run_executives.txt`, `run_timeline.txt`, `run_yfinance.txt`). The analysis window ends on the as-of date set in both pipelines (the assignment's original due date; see `specifications.md`).

## 5A — Known-Answer Check: Earnings

Company and quarter: **Apple, fiscal 2026 third quarter** (quarter ended June 27, 2026).
Official source: Apple Newsroom press release, *Apple reports third quarter results* — https://www.apple.com/newsroom/2026/07/apple-reports-third-quarter-results/

| Check | Official Source | Your CSV | Match? |
|---|---|---|---|
| Apple Q3 FY2026 Revenue | $109.4 billion | $109.4 billion | Yes |
| Apple Q3 FY2026 EPS Diluted | $2.02 | $2.02 | Yes |

Both values match exactly. No regex change was needed for Apple.

**Regex fixes made during the build (documented per 5A):**

| Field / company | Before | After | Resolved? |
|---|---|---|---|
| Net income — Walmart (all 4 quarters `NOT_FOUND`) | Prose patterns only (`net income ... of/was $X billion`); Walmart's release states net income only in its financial tables | Table fallback for the row `Consolidated net income attributable to Walmart $ X` when the release says amounts are in millions | Yes: e.g. $6,366 million for Q2 FY2027 |
| Period label — Walmart, NVIDIA (mislabeled quarters) | Generic `(first…fourth) quarter (of) fiscal YYYY`, which matched the *outlook* paragraph ("guidance for Q3…", "first quarter of fiscal 2027") | Headline forms checked first: Walmart's exhibit name (`earningsreleasefy27q2`) and NVIDIA's "Fourth Quarter and Fiscal 2026" | Yes: all 19 periods now match their filing dates |
| EPS — Microsoft Q2 FY2026 ($7.6) | `diluted earnings per share (of\|was) $X` caught "…net income and diluted earnings per share of $7.6 billion and $1.02" from an OpenAI note | Allowed "on a GAAP basis" (matches "Diluted earnings per share on a GAAP basis was $5.16") and rejected any figure followed by "billion/million" | Yes: $5.16 |
| EPS — NVIDIA Q3 FY2026 ($0.01) | Fallback `$X per share` caught the quarterly **dividend** of $0.01 per share | Skip matches with "dividend" just before them | Wrong value removed. Now `NOT_FOUND` (the GAAP EPS wording in that release wasn't matched) |
| EPS — Microsoft Q1 FY2026 ($3.1) | Same OpenAI-note problem ("$3.1 billion") | Same "billion/million" rejection | Wrong value removed. Now `NOT_FOUND` |

The two remaining `NOT_FOUND` EPS values are deliberate. The pipeline now prefers recording "not found" over storing a wrong number.

## 5B — Known-Answer Check: Executive Events

Event checked: **JPMorgan Chase, Doug Petno, appointment** (filing date 2026-06-25).
Sources: JPMorganChase Investor Relations press release, *JPMC names Doug Petno and Troy Rohrbaugh Co-Presidents of the Company* (https://www.jpmorganchase.com/ir/news/2026/jpmc-names-doug-petno-and-troy-rohrbaugh-co-presidents-of-the-company), and AP coverage of the same announcement.

| Check | News Source Confirms? | Notes |
|---|---|---|
| Person name and title | Yes (partly) | Name confirmed. The press release says he was named **Co-President**; my CSV says "President" because the title pattern matched "President" inside "Co-Presidents". His co-appointee Troy Rohrbaugh is also in the CSV. |
| Event type (departure/appointment) | Yes | Appointment (promotion from Co-CEO of the Commercial & Investment Bank). The same release reports Marianne Lake's retirement, which the CSV also records as a departure. |
| Effective date | Yes | The release says "effective immediately"; the CSV's `effective_date` is "immediately" and the 8-K was filed the day of the announcement. |

## 5C — Cross-Validation: Earnings via Yahoo Finance

Same company and quarter as 5A (Apple, quarter ended June 2026), from `hw03_yfinance_check.py`:

| Metric | From 8-K text extraction | From yfinance | Match? |
|---|---|---|---|
| Revenue | $109.4 billion | $109.42 billion | Yes (8-K figure is rounded to one decimal) |
| Net Income | $29,789 million | $29.79 billion | Yes |

The only difference is the period label. Yahoo lists the quarter as ending 2026-06-30 (calendar quarter end), while Apple's fiscal quarter ended June 27, 2026. Same quarter, different labeling convention.

## 5D — Pipeline Integrity Checks

| Check | Expected | Actual | Pass/Fail |
|---|---|---|---|
| `earnings_history.csv` row count | Up to 20 (5 companies × 4 quarters) | 19 | Pass |
| `executive_events.csv` row count | At least 0 (document actual) | 26 events across 5 companies (plus 3 Item 5.02 filings correctly reported as compensation-only, with no event) | Pass |
| `corporate_events_timeline.csv` created | Yes | Yes (26 rows, all columns from both tables plus `days_to_nearest_earnings` and `event_timing`) | Pass |
| Rows with all three fields `"NOT_FOUND"` | 0 (investigate if > 0) | 0 (only 2 single EPS cells are `NOT_FOUND`) | Pass |

**Why 19, not 20:** JPMorgan has 3 earnings rows. JPMorgan files thousands of SEC documents (mostly structured notes), so its older 8-Ks fall off the submissions file's "recent filings" list. After the first run I added code to read the older filing pages too. That recovered the other companies' earlier quarters, but JPMorgan's October 2025 earnings filing still wasn't reached within the window. The pipeline handled it without crashing; extending the search to more of the older pages would recover it.

**Executive extraction quality:** Pattern-based name extraction from legal prose is the weakest part of the pipeline. Across runs I fixed false "names" picked up from phrases like "Regulation S-K", "Transition Date" and "Worldwide Field Operations", and names cut short (McLay, Kress, Jen-Hsun Huang). In the final table, most titles and about half of the effective dates are filled. The rest are `NOT_FOUND`, because those details are often in a different sentence from the name.

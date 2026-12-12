# HW6: DAX Measure Library — AUM & Performance

Twelve DAX measures on the portfolio snapshot (balances, growth, fee yield, organic growth, alpha and concentration). Each one uses the pattern that fits its additivity class and is reconciled to an independent pandas calculation.

## Structure

```
hw06/
├── README.md
├── powerbi/
│   ├── hw06.pbix                 posted Wildcat_Star_Model + _Measures table + "Measures" report page
│   ├── measures.md               Part A documentation + Part C answers
│   ├── measures_dax.txt          every measure, ready to paste
│   ├── export_query.dax          one DAX query that exports all 91 reconciliation values
│   └── metadata_queries.dax      the three INFO.VIEW queries (guide §2)
├── scripts/
│   └── 01_reconcile_measures.py  pandas recomputation + comparison
├── reports/
│   ├── pandas_values.csv         pandas side (written by the script)
│   ├── powerbi_values.csv        Power BI side (from export_query.dax)
│   └── measure_reconciliation.csv
├── claude/
│   ├── model_metadata.md         exported metadata (Part D step 1)
│   ├── prompt.txt / dax_session.md   prompt + Claude's full response (Part D step 2)
│   ├── test_query.dax / test_query_result.txt   Claude's test query and its output
│   └── verification.md           Part D step 3
└── data/Wildcat Capital Clean/   the eight clean CSVs (git-ignored)
```

## How to run

1. In Power BI (DAX query view), run `powerbi/export_query.dax` and paste the result grid into `reports/powerbi_values.csv`. Tab-separated is fine.
2. From the repo root:

```bat
python hw06\scripts\01_reconcile_measures.py
```

The script recomputes every measure from the CSVs without reading anything from Power BI. It then compares the two sides into `reports/measure_reconciliation.csv`, with a tolerance of 0.01 for currency, counts and bps, and 0.0001 for ratios. It also prints the evidence used in the Part C and Part D answers.

## Reconciliation coverage

91 rows:
- every measure at the grand total, including `AUM (naive SUM)` and the base measures `Total Fees` and `Net Flows`;
- measures 1, 4, 6–10 and the naive SUM by year (2020–2024);
- measures 1, 3, 4, 7–11 by client tier for 2024;
- measure 5 for December 2024.

Result: **91 rows, 91 match, 0 do not, 0 present on only one side** (`reports/run_01_reconcile.txt`). Every measure and slice agrees with pandas within tolerance ($0.01 for amounts, 0.0001 for ratios and bps).

Blank results are expected and match as blanks:
- **2020:** `Ending AUM LY`, `AUM YoY %` and `Organic Growth Rate` are blank, because there's no prior year. The measures deliberately use `DIVIDE` without a 0 fallback so they show blank, not a misleading 0%.

## Mismatches and fixes

None in the final run: 91 of 91 rows match. Two problems came up before the export worked, and both were fixed in Power BI, not by changing the pandas script:
- Claude's measure used `LastDate` as a variable name. That's a reserved DAX function, so the query failed with a syntax error. Renamed to `LastSnapshotDate`.
- The export query failed with "The value for 'AUM MoM %' cannot be determined" because that measure was missing or named differently. It was created with the exact name `AUM MoM %`.

## Notes on the report page

- **Cards:** the Card visual wouldn't render on the Apporto virtual desktop (it stayed blank even for a single measure), although the same measures showed correctly in tables. The four headline values are therefore shown in small single-value table visuals in the card positions. The values are identical, as the reconciliation confirms.
- **Model:** `dim_date` is marked as the date table on `date`. The file also contains Power BI's hidden auto date/time tables, which no measure uses.
- **Starting file:** the `_Measures` table also holds the measures from ICE 9 and ICE 10. `AUM-Weighted Alpha` was rewritten to the HW6 definition: last snapshot only, excluding suspect returns.

## Claude review findings and what I did

A separate Claude session reviewed `01_reconcile_measures.py` (read-only) against the DAX definitions. It confirmed the filter-context logic matches the DAX: last date found inside the slice, suspects removed after that, and tier kept on the time shifts. It flagged:

| # | Finding | Type | What I did |
|---|---|---|---|
| 1 | A row missing from `powerbi_values.csv` could pass as "blank = blank" (e.g. 2020 LY/YoY) | Bug | Outer merge with an indicator. A row present on only one side never matches, and only an empty string counts as a Power BI blank. |
| 2 | Formatted exports (`12.34%`, `$`, `bps`, `(negatives)`) would be misread or crash | Bug | Added `parse_num()`, which strips symbols and divides `%` values by 100 |
| 3 | An empty sum gives 0 in pandas but BLANK in DAX | Risk | Empty sums now return NaN, like DAX |
| 4 | The date window was hard-coded | Risk | Added an assert that every fact date is inside `dim_date`'s 2020–2024 range |
| 5 | TOPN keeps ties at 10th place; `nlargest(10)` doesn't | Risk | `nlargest(10, keep="all")` |
| 6 | Fragile file reading (separator guessing, Excel BOM, duplicate rows) | Risk | Separator chosen from the header, `utf-8-sig` encoding, fails on duplicate (measure, slice) rows |
| 7–10 | Month-end shifting, blank suspect flags, rounding on formatted exports, dead code | Nit | Suspect blanks treated as 0, dead code removed; the export query uses unformatted `General Number` values, so there's no rounding |

After the fixes I tested the comparison against a copy of the pandas values: 91 of 91 matched. Then I ran it on the real Power BI export.

## Rubric checklist

| Requirement | Points | Where it's satisfied | Status |
|---|---|---|---|
| A Measure library: 1–11 correct, formatted, documented; Measures page; naive SUM labeled | 40 | `powerbi/measures.md`, `powerbi/hw06.pbix` | ✓ |
| B Reconciliation: independent pandas, required slices, CSV structure and tolerance, mismatches explained | 25 | `scripts/01_reconcile_measures.py`, `reports/measure_reconciliation.csv` | ✓ 91/91 |
| C Design questions (a)–(d), (b) with pandas evidence | 20 | `powerbi/measures.md` Part C | ✓ |
| D Claude-assisted measure: metadata, prompt with grain/additivity/definition, verification | 15 | `claude/` | ✓ |
| **Total** | **100** | | |

# HW5: Modeling the Wildcat Capital Data as a Star Schema in Power BI

Works out how the eight clean Wildcat Capital tables fit together (keys, grain, measure types), proves it in code, and builds the star schema in Power BI. No new tables or columns are created.

## Structure

```
hw05/
├── README.md
├── star_design.md                  Parts A, B, C, E, F (+ Part D summary)
├── scripts/
│   ├── check_model.py              proves PKs, grain, all 13 FKs and row counts (reuses HW4's RI function)
│   └── check_model_output.txt      its output: ALL CHECKS PASSED
├── powerbi/
│   ├── hw05.pbix                   the saved model
│   ├── model_view.png              Model view: every table and relationship
│   └── row_counts.png              card visuals: row counts vs. handout
└── data/Wildcat Capital Clean/     the eight clean CSVs (git-ignored)
```

## How to run

```bat
python hw05\scripts\check_model.py
```

It needs `hw04\scripts\03_validate.py` (for `check_referential_integrity`) and the eight files in `hw05\data\Wildcat Capital Clean\`. It stops with an `AssertionError` if any key, grain, relationship or row count check fails.

Open `powerbi\hw05.pbix` in Power BI Desktop to see the model.

## Results

- **Keys and grain:** all 8 primary keys are unique and never blank. `dim_date[date]` (the join column) is unique. Each fact is unique at its grain: fees and snapshots one per client-month, transactions one per `txn_id`.
- **Relationships:** all 13 foreign keys match 100%. The only blank key is `fact_transactions[security_id]`, on exactly the 101,528 cash rows.
- **Power BI:** 13 many-to-one, single-direction relationships, one of them inactive (`dim_client → dim_advisor`), with `dim_date` marked as the date table. Row counts in Power BI match the handout.

## Review findings and what I did

A separate Claude session reviewed `check_model.py` before commit (read-only). Its findings and what I did:

| # | Finding | Type | What I did |
|---|---|---|---|
| 1 | Blank foreign keys were printed but never failed the run | Bug | Fixed: any blank FK now fails, except `fact_transactions.security_id`, which must be blank on exactly the cash rows and nowhere else |
| 2 | The transaction grain check used `txn_id`, which is just the primary key, so it couldn't fail | Bug | Kept `txn_id` as the event grain and added a real test: no event booked twice (same client, date, type, security, shares and amount). 0 duplicates. |
| 3 | Key uniqueness compared raw text, but Power BI ignores case and spaces when matching keys | Risk | Keys are now trimmed and case-folded before the uniqueness check; `dim_date[date]` is also checked for blanks |
| 4 | The two-paths-to-advisor check didn't fail the run | Risk | Now part of the pass/fail result |
| 5 | Importing HW4's script could run the whole HW4 pipeline | Risk | Checked: `03_validate.py` runs only under `if __name__ == "__main__":`, so importing it is safe |
| 6–8 | `assert` skipped under `python -O`; blank rules inconsistent; import placement | Nit | Ends with `sys.exit(0/1)`; "nan"/"none" count as blank; imports tidied |

Re-run after the fixes: ALL CHECKS PASSED.

## Rubric checklist

| Requirement | Points | Where it's satisfied | Status |
|---|---|---|---|
| A Keys: every PK and FK; uniqueness and integrity proven in code | 20 | `star_design.md` Part A; `scripts/check_model.py` sections 1 and 3 | ✓ |
| B Grain: one-sentence grains with a uniqueness check | 10 | `star_design.md` Part B; `check_model.py` section 2 | ✓ |
| C Measures: every fact measure classified with a reason; non-measures separated | 20 | `star_design.md` Part C | ✓ |
| D Power BI model: .pbix; relationships, cardinality, direction, types; date table; row counts | 25 | `powerbi/hw05.pbix`, `powerbi/model_view.png`, `powerbi/row_counts.png` | ✓ |
| E Relationships and design: conformed dims, inactive relationship explained, (a)–(d) | 15 | `star_design.md` Part E | ✓ |
| F Reflection | 10 | `star_design.md` Part F | ✓ |
| **Total** | **100** | | |

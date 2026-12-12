# HW7: Where Did 2024 Growth Come From? A Two-Page Wildcat Dashboard

**Business question:** "Where did 2024 growth come from — markets or new money — and which client segments and regions drove it?"

**Answer in one line:** AUM grew $2.08B (+19.6%) to $12.73B. Market change was $2.01B (96%) and net flows only $77.5M (0.73% organic). UHNW produced 78% of the market change. Retail is the only tier where new money was larger than market change.

## Structure
```
hw07/
├── README.md                     this file (how to run, Claude Code findings, extract check, filter audit)
├── design_plan.md                Part A (incl. section 6: Claude-assisted formatting measure)
├── executive_summary.md          Part F (summary + audit table)
├── design/
│   ├── wireframe_page1_growth_drivers.png, wireframe_page2_segment_detail.png
│   └── prototypes/               Claude's three prototypes + make_prototypes.py
├── data/
│   ├── growth_extract.csv        75 rows: year x client tier x region
│   └── README.md                 balance vs. flow labels
├── scripts/
│   ├── 00_make_extract.py        builds the extract (pandas, from the HW6 clean CSVs)
│   └── 01_reconcile_kpis.py      Part D reconciliation + extract check (exits 1 on any mismatch)
├── dashboard/
│   ├── hw07.pbix, page1.png, page2.png
│   ├── measures_dax.txt          the HW7 measures as built (titles, alt text, waterfall)
│   ├── measures_in_model.txt     every measure in the model (INFO.VIEW.MEASURES export)
│   ├── export_query.dax          DAX query that exports all 45 reconciled values
│   └── BUILD_GUIDE.md            the original click-by-click build plan
├── reports/
│   ├── pandas_values.csv, powerbi_values.csv, kpi_reconciliation.csv
│   └── run_00_extract.txt, run_01_reconcile.txt
└── claude/
    ├── prototype_session.md, formatting_measure_session.md, summary_draft.md
    └── design_critique.md, before.png, after.png
```

## How to run (from the repository root, venv active)
```
python hw07\scripts\00_make_extract.py  > hw07\reports\run_00_extract.txt 2>&1
python hw07\scripts\01_reconcile_kpis.py > hw07\reports\run_01_reconcile.txt 2>&1
```
- Both scripts read the clean CSVs in `hw06/data/Wildcat Capital Clean/`, the same source as the HW6 script.
- `01_reconcile_kpis.py` needs `reports/powerbi_values.csv`. To produce it, run `dashboard/export_query.dax` in DAX query view and copy the result with headers.
- `01_reconcile_kpis.py` exits with code 1 if any value or the extract check fails.

## Claude Code review findings

### `scripts/00_make_extract.py`
| # | Finding | Change |
|---|---|---|
| 1 | December was hard-coded. It matches DAX LASTNONBLANK only because every cell happens to have December data | Now takes each year's last snapshot date (LASTNONBLANK) and asserts it is December |
| 2 | `fillna(0)` on `ending_aum` would turn a missing balance (BLANK in DAX) into 0, which then feeds the next year's LY | Only `net_flows` is filled with 0. A missing balance now stops the script with an assert |
| 3 | Column order differed from `data/README.md` | Columns reordered explicitly before saving |

The reviewer also confirmed: snapshots are all dated the 1st; fact `advisor_id` always equals the client's advisor, so the region assignment matches the model; and a rebuilt extract is byte-identical.

### `scripts/01_reconcile_kpis.py`
| # | Finding | Change |
|---|---|---|
| 1 | Mismatches only printed; the script always exited 0 | `sys.exit(1)` if any reconciliation row or the extract check fails |
| 2 | BLANK Net Flows: pandas gave NaN, DAX treats BLANK as 0 inside Market Change | Market Change uses 0 for missing flows, matching DAX |
| 3 | The firm totals were printed twice and never checked | Replaced with a check of the extract's 2024 firm totals against the `2024 \| Firm` rows |
| 4 | `.iloc[0]` crashed on a missing slice; a NaN target failed with no message | Targets looked up in a dict; missing targets reported by name |
| 5 | A paste without headers crashed with KeyError; comma-decimal exports would be misread | Assert with a clear message that the header must be `measure,slice,value`; single decimal comma handled |
| 6 | Dead code inherited from HW6 (unpinned Top 10 function, unreconciled measures, unused ratio names) | Removed. `measures()` now returns only the reconciled measures |
| 7 | Stale comment (the context now includes region) | Updated |
| 8 | The extract check didn't confirm 2020 blanks in the saved file | Assert added |

Reviewer's info notes (no change needed):
- The 45 (measure, slice) pairs in `export_query.dax` match the script exactly.
- A simulated tab-separated paste with `[measure]`-style headers reconciled 45/45.
- Tolerances (0.01 absolute; 0.0001 for ratios) are appropriate for `FORMAT(..., "General Number")`.

## Verification (Part D)
- **Reconciliation** (`reports/kpi_reconciliation.csv`): **45 rows, 45 match, 0 do not, 0 on only one side** (`reports/run_01_reconcile.txt`). Tolerance is $0.01 for amounts and 0.0001 for ratios.
- **What was reconciled for 2024:**
  - Page 1 cards at firm level: Ending AUM, Ending AUM LY, AUM YoY %, Net Flows, Market Change, Organic Growth Rate.
  - Ending AUM, LY, Net Flows and Market Change for each of the 3 tiers and each of the 5 regions.
  - The Page 2 cards for **HNW**.
  - 45 values in all.
- **Extract check:** the 2024 rows of `data/growth_extract.csv`, summed to each tier and each region (and to the firm), **match** the corresponding reconciliation rows, within $0.05 of cent rounding (`run_01_reconcile.txt`: "all 2024 tier, region and firm totals match").

### Filter audit
Read from the saved `hw07.pbix` report definition, not from memory.

**Page 1 — Growth Drivers**

| Level | Filter / interaction | Effect | Silent change? |
|---|---|---|---|
| Report | none | — | — |
| Page | none | — | — |
| Slicer | `dim_date[year]` = 2024 (single select, saved) | Filters every visual; carried to Page 2 | No: visible top-right, and every title names the year |
| Slicer | `dim_client[risk_profile]` = All | Filters every visual when changed | No: visible next to Year. When a profile is picked, the titles and numbers change with it, and the slicer shows the choice |
| Edited interaction | Tier bar → KPI table, waterfall, region bar: **Filter** | Clicking a tier shows only that tier's totals | No: the clicked bar stays highlighted, and the alt text and bar titles update |
| Edited interaction | Tier bar → page title: Filter, but `Insight Title Firm` removes tier and region filters | The headline stays firm-level after a click | Intended: the headline always answers the firm question. The KPIs below it follow the click |
| Edited interaction | Region bar → tier bar: **Filter**; waterfall → region bar: **Filter** | Cross-filtering instead of highlighting | No: same visual cues as above |
| Visual | Waterfall: none (`Growth Component` is a disconnected table) | — | No |
| Visual | Bars, KPI table: none | — | No |

**Page 2 — Segment Detail**

| Level | Filter / interaction | Effect | Silent change? |
|---|---|---|---|
| Drill-through | `dim_client[client_tier]` = the tier clicked; Keep all filters on | Carries the tier, the year and the risk profile | No: the subtitle names the segment and year |
| Slicer | `year` and `risk_profile`, synced from Page 1 and **hidden** on this page | They apply here without being visible | **Partly.** The year is shown in the subtitle, but a risk-profile choice is not named on Page 2. A reader should drill from Page 1 with Risk Profile = All, or check the Filters pane |
| Visual | Top 10 table: Top N = 10 clients by `[Ending AUM]` | Shows only the 10 largest clients | No: the title says "Top 10" |
| Visual | Cards, line chart: none | — | No |

**Known limitation:** the `Market Change` measure uses the assignment's formula as written. In DAX a blank prior year counts as 0, so for 2020 it would show Ending AUM − Net Flows. The page title catches this ("Select a single year (2021–2024)"), and 2024 is unaffected.

## Rubric checklist

| Part | Requirement | Status |
|---|---|---|
| A | Audience and question; 10-second conclusion | ✓ `design_plan.md` §1 |
| A | Labeled wireframe of each page | ✓ `design/` |
| A | Week 11 reasoning for each visual | ✓ §3 |
| A | Interaction plan (slicers, edited interactions, drill-through, tooltip) | ✓ §4 |
| A | `00_make_extract.py`, `growth_extract.csv` (75 rows), `data/README.md` (balance vs. flow) | ✓ |
| A | Claude Code findings for the extract script | ✓ above |
| A | ≥ 3 Claude prototypes, compared in Week 11 terms, choice and reason, Claude errors noted | ✓ §5, `design/prototypes/` |
| A | §6 formatting measure: Claude draft, final DAX, changes | ✓ §6 |
| B | KPI cards: Ending AUM (+YoY), Net Flows, Market Change, Organic Growth Rate | ✓ |
| B | Split visual (waterfall), split by tier and by region | ✓ |
| B | Market Change caveat on the page | ✓ |
| B | Year slicer saved on 2024 + second slicer | ✓ |
| B | Insight titles, sorting, one accent, bars from zero, accessible colour | ✓ |
| B | Dynamic alt text (fx) on every visual | ✓ fx on every chart, the KPI table and the cards; static text on slicers and buttons |
| C | Drill-through on client tier, Keep all filters on, back button | ✓ |
| C | Required cards, AUM trend, top 10 with conditional formatting, dynamic subtitle | ✓ |
| D | `powerbi_values.csv`; `01_reconcile_kpis.py`; `kpi_reconciliation.csv` | ✓ 45/45 |
| D | Claude Code findings for the reconciliation script | ✓ above |
| D | Extract check reported | ✓ above |
| D | Filter audit | ✓ above (from the saved pbix) |
| E | `claude/design_critique.md` (≥ 5 suggestions, decisions, one Claude error), before/after | ✓ 10 suggestions, decisions, a Claude error, before/after |
| F | Claude draft from verified values; edited summary; audit table; limitation | ✓ draft and audit table; **Solomon to put it in his own voice** |

## AI usage
- **Claude Desktop** drafted:
  - both scripts;
  - the three prototypes (`claude/prototype_session.md`);
  - the formatting measure, dynamic titles and alt-text measures (`claude/formatting_measure_session.md`);
  - the executive summary (`claude/summary_draft.md`).
- **Claude Code** reviewed both scripts. The findings and changes are listed above.
- Every number was checked against pandas and Power BI before use.

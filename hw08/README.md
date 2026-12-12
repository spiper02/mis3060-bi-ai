# HW8: Wildcat Capital Insights, a multipage Streamlit app

**Live app:** https://wildcat-insights-spiper.streamlit.app/

An interactive version of the Wildcat Capital work from Assignments 4–7. It answers three questions:
- How big is the firm, and where did growth come from: markets or new money?
- Which advisors drive it?
- Who are the largest clients?

Every KPI uses the same definition as the Power BI measures and is tested against the values reconciled in Assignments 6–7. Full design: [`spec.md`](spec.md).

| Growth Overview | Advisor Explorer | Client Explorer |
|---|---|---|
| ![](docs/app_overview.png) | ![](docs/app_advisors.png) | ![](docs/app_clients.png) |

## Structure
```
hw08/
├── streamlit_app.py        entry point: cached load, shared sidebar filters (session_state), st.navigation
├── app_pages/              overview.py · advisors.py · clients.py · about.py · common.py · summary_2024.md
├── wildcat/                data.py (load, aggregate, filter) · metrics.py (KPI functions)
├── tests/                  test_metrics.py (KPIs = verified values) · test_app.py (AppTest smoke tests) · conftest.py
├── .streamlit/config.toml  theme
├── data/wildcat/           the five clean CSVs the app reads (largest ~17 MB)
├── requirements.txt        streamlit, pandas, plotly    ·  requirements-dev.txt adds pytest
├── spec.md                 specification
└── docs/                   screenshots
```

## Run locally (Windows cmd, from `hw08`)
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
streamlit run streamlit_app.py
```
The data path is built from the package's own location (`Path(__file__)`), so the app runs from any folder and on Community Cloud.

## Test
```
pytest -q        →  31 passed
```
- **`test_metrics.py`** (24 tests). It checks every KPI function against the Assignment 6–7 reconciled values, to the cent or 1e-6:
  - firm all years: Ending AUM $12,729,572,078.86, 2,325 clients, fees $204,675,583.12, net flows $327,439,026.62, fee yield 43.342 bps, alpha 1.448%, Top 10 share 6.159%;
  - 2024: LY $10,644,971,737.00, YoY 19.583%, fee yield 43.154 bps;
  - the 2024 growth split: net flows $77,513,055.26 and market change $2,007,087,286.60, plus each of the 3 tiers and each of the 5 regions;
  - the HNW drill-through cards.

  It also documents the "sum across months" trap, and covers the advisor table (ICE 12 checkpoint), plain-text client search, the first year, empty selections, alpha thresholds and formatting.
- **`test_app.py`** (7 tests). It uses `streamlit.testing.v1.AppTest` to check that:
  - the overview shows $12.73B / $77.5M / $2.01B / 0.73% for 2024;
  - filtering to HNW gives $2.55B;
  - 2020 and an empty region selection show messages instead of crashing;
  - the Advisor, Client and About pages run without exceptions;
  - a client search for "(" shows a message instead of crashing.

## Deploy (Streamlit Community Cloud)
1. Push the repository, including `hw08/data/wildcat/*.csv`. The root `.gitignore` has an exception for them.
2. On share.streamlit.io, sign in with GitHub and choose **Create app**:
   - repository `spiper02/mis3060-bi-ai`
   - branch `main`
   - main file path **`hw08/streamlit_app.py`**
3. Under **Advanced settings**, set the Python version to match the local venv (3.13), then click **Deploy** and watch the build log. Community Cloud installs `hw08/requirements.txt`, the one next to the main file.
4. Open the URL in a private window and check the overview against the tests: $12.73B, $77.5M, $2.01B, 0.73% for 2024.
5. Every `git push` redeploys. The app sleeps after 12 hours without traffic and wakes on the next visit.

The app is public, which is fine for synthetic Wildcat data and never acceptable for real client data. There are no secrets and no API keys.

## KPI definitions
These are the same as the Assignment 6 DAX measures; the About page has the full table.
- **Ending AUM:** the balance on the last month with data. It is never summed across months.
- **Net flows:** deposits − withdrawals.
- **Market change:** (Ending AUM − prior-year Ending AUM) − net flows.
- **Organic growth:** net flows ÷ prior-year AUM.
- **Fee yield:** fees × 12 × 10,000 ÷ sum of monthly AUM.
- **AUM-weighted alpha:** calculated on the last month, excluding return-suspect rows.
- **Top 10 client share:** the 10 largest client balances ÷ Ending AUM on the last month.

## Limitations
- Market change is a residual. It includes fees and other cash effects, not only performance.
- Year-end AUM is the December 1 snapshot, while net flows run through December 31.
- Region is the advisor's region.
- The executive summary is static text about 2024, all tiers and all regions. The app labels it with its provenance and says it does not follow the filters.

## Claude Code review findings
A separate Claude Code session reviewed the package, the pages and the tests. It confirmed that:
- every KPI definition matches the Power BI measures, with no balances summed across months;
- there are no absolute paths and loading is cached;
- the per-advisor prior-year logic and the empty-state guard are correct;
- the summary is labelled as static.

It flagged 11 items:

| # | Finding | Severity | Change |
|---|---|---|---|
| 1 | Client search treated the input as a regex: typing "(" crashed the page, and "." matched everything | High | Moved to `data.search_clients` with `regex=False`. Tested with "(" and "." in `test_metrics.py` and `test_app.py` |
| 2 | Requirements set only minimums, so Cloud installs the newest Streamlit, where `use_container_width` is deprecated | Medium | Replaced with `width="stretch"` everywhere. Pinned compatible ranges (`streamlit>=1.50,<1.69`, `pandas>=2.2,<3.1`, `plotly>=5.20,<7.3`) |
| 3 | Subfolder deployment details; slow cold start reading unused columns | Medium | Deploy steps state the main file path `hw08/streamlit_app.py` and that `hw08/requirements.txt` is used. `usecols` added to every CSV read |
| 4 | Untested functions (`pct`, tier split, YoY with zero prior, 2024 alpha and Top 10, advisor table, client search); About page overstated "every KPI is tested" | Medium | The advisor table moved into `metrics.advisor_table` and is tested against the ICE 12 checkpoint (Jeffery Wagner, $903.54M, 95 clients). Added tests for the rest (31 now). About wording made precise |
| 5 | `st.metric` drew arrows for text deltas ("Lagging" got an up arrow; region and suspect flag shown as deltas) | Medium | The alpha signal, region and suspect flag now appear as captions, not deltas |
| 6 | Sidebar said filters apply to every page, but the trend charts span all years and About and the summary are static | Low | Caption reworded; chart titles say "all years (tier and region filters applied)" |
| 7 | The client history chart uses the all-years table | Low | Kept on purpose, now labelled "all years". A client's tier and advisor never change in this data |
| 8 | Search only covered the last month, so clients who left mid-year couldn't be found | Low | Search covers the whole selected year and shows each client's latest row; the message names the year and filters |
| 9 | Hard-coded tier and region counts and "2021–2024" | Low | Compared against the values in the data |
| 10 | Possible "nan bps" text | Low | New `mt.bps()` formatter returns "–" |
| 11 | `cache_data` copies the frames on each rerun; `cache_resource` would not | Low | **Kept `cache_data`.** The copy protects the cached tables from accidental mutation by a page, and the load still takes about a second |


## Rubric checklist (from the Week 14 Assignment 8 brief)
| Requirement | Status |
|---|---|
| Multipage app with `st.navigation`; pages in `app_pages/` (overview, advisors, clients, about, common) | ✓ |
| Package `wildcat/` (data.py + metrics.py): pages draw, the package computes | ✓ |
| Shared sidebar filters through `session_state` (`key=`), applied on every page | ✓ |
| Drill from a list to a detail view (advisor table → advisor detail; client search → client history) | ✓ |
| Cached loading and aggregation (`st.cache_data`); charts use the 4,500-row monthly table | ✓ |
| Empty states (no tier or region, first year, no search match) | ✓ |
| Tables with column config, data bars, CSV downloads | ✓ |
| `tests/test_metrics.py`: KPIs equal the verified Assignment 6–7 values; `pytest -q` passes | ✓ 31 passed |
| `.streamlit/config.toml`, `requirements.txt`, relative paths, data committed | ✓ |
| No live AI calls; pre-generated, audited summary with provenance; disclaimer | ✓ |
| Claude Code review of the package and tests, with changes recorded | ✓ above |
| Deployed to Streamlit Community Cloud; URL in this README | ✓ https://wildcat-insights-spiper.streamlit.app/ |

## AI usage
Claude drafted the specification, the package, the pages and the tests. I supplied the expected test values from my Assignment 6–7 reconciliations. A separate Claude Code session reviewed the package and the tests; the findings and my changes are listed above. The executive summary shown in the app is the audited HW7 summary.

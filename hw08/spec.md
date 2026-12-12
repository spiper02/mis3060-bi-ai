# HW8 specification: Wildcat Capital Insights (multipage Streamlit app)

## Purpose and users
- **Users:** Wildcat Capital's managing director (firm view) and the five regional heads (their region, their advisors).
- **Questions the app answers:**
  1. How big is the firm, and where did the year's AUM growth come from: markets or new money? (Assignment 7, now interactive)
  2. Which advisors run the largest books, grow fastest, and charge above or below the firm's fee yield?
  3. Who are the largest clients, how concentrated is AUM, and what does one client's history look like?

## Data
- The clean Wildcat CSVs (Assignment 4 output; the same files as the Power BI model), committed in `data/wildcat/`.
- Only the five files the app needs are included; the largest is about 17 MB.
- `wildcat/data.py` builds two tables, once, cached with `st.cache_data`:
  - **monthly**: month × client tier × advisor (4,500 rows), with ending AUM, clients, fees, net flows and alpha sums. Charts and KPIs use this table, so pages never aggregate 300K rows.
  - **clients**: one row per client-month snapshot (129,547 rows), for client-level views and Top 10 share.

## Business rules (must equal the Assignment 6 DAX measures)
- AUM is a **balance**: Ending AUM is the sum on the **last month with data** in the selection. It is never summed across months.
- Net flows = deposits − withdrawals. Market change = (Ending AUM − prior-year Ending AUM) − net flows. Market change is blank for 2020, the first year.
- Fee yield (bps) = fees × 12 × 10,000 ÷ the sum of monthly AUM.
- AUM-weighted alpha uses the last month and excludes return-suspect rows. The signal reads "Outperforming" at ≥ 2% and "Lagging" at ≤ −2%.
- Top 10 client share = the 10 largest client balances ÷ Ending AUM, both on the last month.
- Region = the region of the advisor on each record, the same relationship as the Power BI model.

## Structure
```
hw08/
├── streamlit_app.py        entry: page config, cached load, shared sidebar filters (key= → session_state), st.navigation
├── app_pages/              overview.py · advisors.py · clients.py · about.py · common.py · summary_2024.md
├── wildcat/                data.py (load, aggregate, filter) · metrics.py (KPI functions)
├── tests/                  test_metrics.py (KPIs vs. verified values) · test_app.py (AppTest smoke tests)
├── .streamlit/config.toml  theme (Wildcat blue #118DFF)
├── data/wildcat/           five clean CSVs
├── requirements.txt        streamlit, pandas, plotly   (requirements-dev.txt adds pytest)
└── README.md               run, test, deploy, definitions, limitations, Claude Code findings
```

## Pages
| Page | Content | Interaction |
|---|---|---|
| **Growth Overview** (default) | 4 KPIs (Ending AUM + YoY, Net flows, Market change, Organic growth); dynamic insight title; tabs: AUM bridge (waterfall), split by tier, split by region (stacked bars + table + CSV download); caveat; monthly AUM trend with the selected year shaded; pre-generated executive summary with provenance | Sidebar filters; tabs; download |
| **Advisor Explorer** | Ranked advisor table (AUM data bars, clients, YoY, net flows, fees, fee yield, alpha) + CSV; detail for one advisor: 4 KPIs (fee yield vs. the selection), AUM trend, top 10 clients | Select an advisor (list → detail drill) |
| **Client Explorer** | Ending clients, average AUM, Top 10 share; top-N client table (slider) + CSV; client lookup by name or ID → KPIs and AUM history | Slider, search, select |
| **About & Definitions** | Data, KPI definitions, verification, limitations, AI use, disclaimer | — |

**Shared filters:** Year (default: latest), Client tier (multi-select), Advisor region (multi-select). They apply to every page, and each page shows its filter state in a caption.

## Empty states and edge cases
- No tier or no region selected: a warning and `st.stop()`. No crash and no misleading zeros.
- 2020 (no prior year): KPIs show no delta, and the overview explains that growth can't be split.
- A client search with no match shows an info message.

## Responsible AI
- **No live AI calls.** The executive summary was drafted with Claude from verified KPI values, edited and audited (the Assignment 7 method).
- It is shown with a provenance warning and states that it describes **2024, all tiers, all regions** and does not follow the filters.
- Disclaimer: synthetic data, not investment advice.

## Acceptance tests (`pytest -q`)
- KPI functions equal the Assignment 6 and 7 reconciled values to the cent or 1e-6. This covers:
  - firm all-years and 2024;
  - the 2024 growth split for the firm, each tier and each region;
  - the HNW Page 2 cards.
- The "sum across months" trap is documented in a test.
- Edge cases: first year, empty selection, alpha thresholds, money formatting.
- AppTest: the overview shows $12.73B / $77.5M / $2.01B / 0.73% for 2024; the HNW filter gives $2.55B; the 2020 and empty states don't crash; every page runs.

## Deployment
Streamlit Community Cloud from `spiper02/mis3060-bi-ai`:
- branch `main`;
- main file `hw08/streamlit_app.py`;
- Python version matching the local venv.

The app is public: fine for synthetic data, never for real client data.

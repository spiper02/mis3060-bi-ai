# AI use log: HW8

| Step | Tool | What I asked for | What I kept or changed |
|---|---|---|---|
| Specification | Claude | A spec for a multipage Wildcat app: users, pages, KPI rules (balance vs. flow), filters, empty states, tests, deployment | Kept the structure. Set the KPI definitions to match my Assignment 6 DAX measures exactly |
| Data layer and KPI functions | Claude | `wildcat/data.py` (monthly month × tier × advisor table, client snapshots) and `wildcat/metrics.py` (KPI functions with no Streamlit code) | Checked every function against my Assignment 6/7 reconciled values before building pages |
| Pages | Claude | Growth Overview, Advisor Explorer, Client Explorer and About pages; shared sidebar filters through `session_state` | Plotly charts in the Assignment 7 colours. The waterfall and tier/region splits mirror my Power BI page |
| Tests | Claude | pytest tests with expected values taken from `hw06/reports` and `hw07/reports`, plus AppTest smoke tests | I supplied the expected values from my reconciliations. I broke the code three ways to confirm the tests fail (README) |
| Review | Claude Code | A review of the package, pages and tests (filtered vs. unfiltered frames, balances, paths, caching, empty states, deployment) | 11 findings. 10 fixed, and 1 kept with a reason (README table) |
| Executive summary | Claude | Drafted from verified KPI values in Assignment 7 | Edited and audited number by number (`hw07/executive_summary.md`). Shown in the app as static text with its provenance |

The app makes no live AI calls.

"""About: data, definitions, verification, limitations and AI use."""

import streamlit as st

st.title("About & Definitions")

st.markdown("""
**Wildcat Capital Insights** is a multipage Streamlit app for Wildcat Capital's managing director and regional heads.
It answers: *how big is the firm, where did growth come from, and which advisors and clients drive it?*

### Data
- The eight **Wildcat Capital Clean** CSVs from Assignment 4 (synthetic data, 2020–2024); the app reads five of them
  from `data/wildcat/`: `dim_client`, `dim_advisor`, `fact_portfolio_snapshot`, `fact_fees`, `fact_transactions`.
- Snapshots are dated the **1st of each month**; "year-end" AUM is the December 1 snapshot.
- Region is the region of the **advisor** on each record, as in the Power BI model.

### Definitions (same as the Assignment 6 DAX measures)
| KPI | Definition |
|---|---|
| Ending AUM | Sum of AUM on the **last month with data** in the selection (a balance: never summed across months) |
| Ending clients | Distinct clients on that same month |
| Net flows | Deposits − withdrawals in the selection |
| Market change | (Ending AUM − prior-year Ending AUM) − net flows (Assignment 7); blank in 2020 |
| Organic growth rate | Net flows ÷ prior-year Ending AUM |
| Fee yield (bps) | Fees × 12 × 10,000 ÷ sum of monthly AUM (annualized fees over average monthly AUM) |
| AUM-weighted alpha | Σ(AUM × active alpha YTD) ÷ Σ AUM on the last month, excluding return-suspect rows; signal: ≥ 2% outperforming, ≤ −2% lagging |
| Top 10 client share | AUM of the 10 largest clients ÷ Ending AUM, on the last month |

### Verification
`tests/test_metrics.py` checks every KPI function against the values reconciled between pandas and Power BI in
Assignments 6 and 7 (for example 2024 Ending AUM **$12,729,572,078.86**, market change **$2,007,087,286.60**).
Run `pytest -q` from the `hw08` folder.

### Limitations
- Market change is a residual: it includes fees and other cash effects, not only investment performance.
- December flows fall after the December 1 snapshot, so they are in net flows but not yet in year-end AUM.
- Alpha uses year-to-date values on the last snapshot; 148 return-suspect rows are excluded at end-2024.

### AI use
The code was drafted with Claude and reviewed with Claude Code; every KPI function is tested against values verified in Assignments 6–7, and each page is smoke-tested.
The executive summary on the overview page was drafted with Claude from verified numbers, edited and audited; it is
static text describing 2024, all tiers and regions. **The app makes no live AI calls.**

*Synthetic data for a course project; not investment advice.*
""")

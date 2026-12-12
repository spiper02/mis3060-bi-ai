# growth_extract.csv

Built by `../scripts/00_make_extract.py` with pandas from the clean Wildcat Capital CSVs (the same files the HW6 script reads), not from Power BI.

**Grain:** one row per **year × client tier × region**: 5 years (2020–2024) × 3 tiers × 5 regions = **75 rows**. Region is the region of the advisor on each fact row (`advisor_id → dim_advisor[region]`), the same relationship the Power BI model uses.

| Column | Type | Meaning | How it may be added up |
|---|---|---|---|
| `year` | key | Calendar year | — |
| `client_tier` | key | Retail / HNW / UHNW (`dim_client[client_tier]`) | — |
| `region` | key | Advisor's region (`dim_advisor[region]`) | — |
| `ending_aum` | **balance** | AUM on the December snapshot of the year (dated Dec 1, the last snapshot of the year) | Sum across tiers and regions **within one year**; **never across years** |
| `ending_aum_ly` | **balance** | The same balance one year earlier (the prior December). **Blank for 2020**, the first year in the data | Same as `ending_aum` |
| `net_flows` | **flow** | Deposits − withdrawals during the calendar year (same definition as the `Net Flows` measure) | Can be summed across tiers, regions **and** years |
| `market_change` | **flow** (derived) | `ending_aum − ending_aum_ly − net_flows`: the part of the year's AUM change not explained by net new money (investment performance, plus fees and other cash effects). **Blank for 2020.** | Sum across tiers and regions within a year. Summing across years gives cumulative market change. |

2024 firm totals: ending AUM $12.73B, prior year $10.64B, net flows $77.5M, market change $2.01B.

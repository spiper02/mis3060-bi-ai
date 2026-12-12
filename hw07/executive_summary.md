# Executive summary: where did 2024 growth come from?


Markets, not new client money, drove nearly all of Wildcat’s 2024 growth. Ending AUM rose 19.6% ($2.08B) to $12.73B, with market appreciation accounting for $2.01B—or 96%—of the gain. Net new flows came in at just $77.5M, representing a 0.73% organic growth rate.

Most of that market lift came from UHNW accounts, which added $1.57B in market value (78% of the firm's total) against just $8.1M in net new money. HNW followed a similar pattern, adding $393M from markets and $25.2M from flows. Retail was the only segment where organic growth outpaced the market, bringing in $44.2M in net flows (57% of the firm total) compared to $41.5M in market gains.

Regionally, the Northeast led both categories with $32.2M in flows and $703M in market appreciation, followed by the Mid-Atlantic and Southeast. Together, those three regions generated 92% of all net flows, while the West and Midwest remained relatively flat.

A couple of data caveats to keep in mind: first, "Market Change" is a residual figure that blends actual investment returns with fees and cash adjustments, so it shouldn't be read as pure performance. Second, year-end AUM is captured as a December 1 snapshot while flows are tracked through December 31—meaning December flows are included in our flow totals, but not yet reflected in the ending balance.

## Audit table
Every value was checked against `reports/kpi_reconciliation.csv` (pandas vs. Power BI) or computed from rows in it.

| # | Number or claim in the summary | Measure | Reconciliation row(s) (`slice` / `measure`) | Value there | Status |
|---|---|---|---|---|---|
| 1 | AUM rose 19.6% | AUM YoY % | 2024 \| Firm / AUM YoY % | 0.195830 | Correct (Claude wrote 19.58%; rounded to 19.6% to match the card) |
| 2 | Ending AUM $12.73 billion | Ending AUM | 2024 \| Firm / Ending AUM | 12,729,572,078.86 | Correct |
| 3 | Increase of $2.08 billion | Ending AUM − Ending AUM LY | 2024 \| Firm / Ending AUM, Ending AUM LY | 12,729,572,078.86 − 10,644,971,737.00 = 2,084,600,341.86 | Correct |
| 4 | Market change $2.01 billion | Market Change | 2024 \| Firm / Market Change | 2,007,087,286.60 | Correct |
| 5 | 96% of the increase | Market Change ÷ AUM change | rows 3–4 | 2,007.09 ÷ 2,084.60 = 96.3% | Correct |
| 6 | Net flows $77.5 million | Net Flows | 2024 \| Firm / Net Flows | 77,513,055.26 | Correct |
| 7 | Organic growth 0.73% | Organic Growth Rate | 2024 \| Firm / Organic Growth Rate | 0.007282 | Correct |
| 8 | UHNW market change $1.57 billion | Market Change | 2024 \| Tier UHNW / Market Change | 1,572,474,887.34 | Correct |
| 9 | 78% of firm market change | UHNW ÷ firm Market Change | rows 4, 8 | 1,572.47 ÷ 2,007.09 = 78.3% | Correct |
| 10 | UHNW net flows $8.1 million | Net Flows | 2024 \| Tier UHNW / Net Flows | 8,101,601.39 | Correct |
| 11 | HNW market change $393 million; flows $25.2 million | Market Change; Net Flows | 2024 \| Tier HNW / Market Change, Net Flows | 393,139,597.65; 25,227,406.26 | Correct |
| 12 | Retail flows $44.2 million > market change $41.5 million (only tier where flows were larger) | Net Flows; Market Change | 2024 \| Tier Retail / Net Flows, Market Change (and rows 8, 10, 11 for the other tiers) | 44,184,047.61 vs 41,472,801.61 | Correct |
| 13 | Retail = 57% of firm net flows | Retail ÷ firm Net Flows | rows 6, 12 | 44.18 ÷ 77.51 = 57.0% | Correct |
| 14 | Northeast led both: $32.2M flows, $703M market change | Net Flows; Market Change | 2024 \| Region Northeast / Net Flows, Market Change (vs. the other four region rows) | 32,200,393.44; 703,081,496.10 (largest of the five on both) | Correct |
| 15 | Followed by Mid-Atlantic and Southeast | Market Change; Net Flows | 2024 \| Region Mid-Atlantic, Southeast | MA 22.19M / 598.80M; SE 16.77M / 479.27M | Correct (2nd and 3rd on both) |
| 16 | Those three regions = 92% of net flows | Sum of three regions ÷ firm | rows 6, 14, 15 | (32.20 + 22.19 + 16.77) ÷ 77.51 = 91.8% | Correct |
| 17 | West and Midwest added little | Net Flows; Market Change | 2024 \| Region West, Midwest | West 4.56M / 167.27M; Midwest 1.80M / 58.66M | Correct |
| 18 | Market Change is a residual including fees and other cash effects | Market Change definition | assignment definition; `data/README.md` | — | Correct (the limitation sentence) |
| 19 | Year-end balance = Dec 1 snapshot; flows run through Dec 31 | Ending AUM (LASTNONBLANK) vs. Net Flows | `data/README.md`; snapshot dates in the source | — | **Corrected:** Claude said December flows "distort" Market Change. Reworded to the precise effect: they are counted in flows but not yet in the balance |

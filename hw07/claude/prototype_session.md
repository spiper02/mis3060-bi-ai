# Claude Desktop prototype session (Part A, item 5)

**Uploaded:** `data/growth_extract.csv`, `data/README.md`

**Prompt:**
> Wildcat Capital's managing director asks: "Where did 2024 growth come from — markets or new money — and which client segments and regions drove it?" Using this extract, propose at least three visual options for showing the split of 2024 AUM growth into net flows vs. market change, each one available in Power BI Desktop. For each option, say what analysis type it serves (comparison / composition / relationship / distribution), what it shows well and what it hides. Then draw all three as prototypes.

Claude wrote `design/prototypes/make_prototypes.py` and drew the three PNGs in `design/prototypes/`.

**Claude's response (summary):**

| # | Option (Power BI visual) | Analysis type Claude claimed | Shows well | Hides |
|---|---|---|---|---|
| 1 | Waterfall chart (bridge Dec-2023 AUM → net flows → market change → Dec-2024 AUM) | Composition | The headline in about five seconds: $10.64B + $77.5M flows + $2.01B market = $12.73B | Segments and regions. The flows bar is a sliver next to a $10B base, so the labels have to carry it |
| 2 | 100% stacked bar of flows vs. market share of growth, by tier and by region | Composition compared across segments | Retail is the only tier where new money is about half of growth ($44.2M flows vs $41.5M market). HNW ~6%, UHNW ~1% | Segment size (52% of $86M looks the same as 99% of $1.58B). Breaks if a part is negative |
| 3 | Scatter: organic growth rate vs. market-driven rate, 15 tier × region bubbles sized by AUM | Relationship | Retail stands apart (5–11% organic vs. 0.6–1.6% HNW, 0.0–0.2% UHNW) | Dollar amounts. Overlapping points. Harder for a non-analyst to read |

Claude recommended the waterfall for the headline plus the tier bar. It said the scatter belongs on an analyst page. It flagged its own judgment calls: balances were summed only within 2024, 2020 was excluded (no prior year), market change is a residual, region is the advisor's region, and the "December" snapshot is dated Dec 1.

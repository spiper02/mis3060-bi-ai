# Design critique with Claude (Part E)

**Input:** screenshots of both pages (`../dashboard/page1.png`, `../dashboard/page2.png` before the changes).

**Prompt:**
> This two-page Power BI report is for Wildcat Capital's managing director. The question it answers: "Where did 2024 growth come from — markets or new money — and which client segments and regions drove it?" Critique both pages against the Week 11 checklist: chart choice, preattentive focus, clutter / data-ink, axes, color and accessibility, layout and reading order, titles. Give the top three changes in priority order, then any other suggestions.

## Claude's suggestions and my decisions

| # | Claude's suggestion (summary) | Principle | Decision | Reason |
|---|---|---|---|---|
| 1 | **Top 3, #1.** Page 2: the Top 10 table is sorted by Region, so the largest client sits last although the title says "by Ending AUM". Sort by Ending AUM, and drop the all-green icon set (it adds ink without information and relies on colour alone) | Layout and reading order; data-ink | **Accept (sort)**, **reject (icons)** | The wrong sort was a real error, and the table is now sorted by Ending AUM, descending. I kept the icons with the data bars: the icons are the conditional formatting the page asks for on YoY, and they would show a different colour for any client whose AUM fell |
| 2 | **Top 3, #2.** Waterfall: the "Total" bar is the AUM change, not Ending AUM. Retitle it as an insight, and colour the Net Flows step blue to match the bars | Titles; preattentive focus | **Reject** | **Claude error:** Power BI's waterfall colours steps only by sentiment (Increase / Decrease / Total), so one step can't be made blue. The page headline directly above already states the insight ("Market change drove 96% of 2024's $2.08B AUM growth"), and the waterfall's alt text names the total as the AUM change |
| 3 | **Top 3, #3.** Page 1 layout: an empty block top-right, and the region chart floats lower than the tier chart. Put the tier and region charts side by side and widen the waterfall | Layout and reading order | **Accept** | The two "same split, different cut" charts now sit side by side at the same top edge, so they read as a pair. The waterfall spans the width under the KPI row. Before and after below |
| 4 | Make number formats consistent ($2.01bn vs $2,007M vs $1,572M; "bn" vs "B") | Clarity | **Reject** | Balances in billions on the KPI row and flows and segment bars in millions keep each label readable at its own scale. The units are always shown |
| 5 | Shrink the caveat text box and move it lower, so it doesn't compete with the headline | Visual hierarchy | **Reject** | The assignment requires the caveat on the page, and I want it read right after the headline, before anyone reads "market change" as pure return |
| 6 | Raise the bar-chart label, axis and legend fonts to ≥ 9–10 pt | Accessibility | Noted, not done | Lower priority than the layout and sort fixes for this submission |
| 7 | Page 2 line chart: use short, horizontal month labels | Axes | Noted, not done | Readable as is. Claude agreed the non-zero y-axis is fine for a line chart |
| 8 | Page 2 KPI row: put Alpha Signal next to Alpha; use consistent decimals | Layout | Noted, not done | Minor |
| 9 | Call out Retail (new money > market change) in the tier title or a tooltip | Titles | Noted, not done | The executive summary carries this insight |
| 10 | Accessibility check: blue vs. grey is colour-blind safe; the only colour-only encoding is the Page 2 icons | Color and accessibility | No change needed | Confirms the palette |

## A claim Claude made that was wrong
In suggestion #2, Claude recommended making the Net Flows step of the waterfall blue so the accent matched the bar charts. In Power BI Desktop the waterfall chart only offers **sentiment colours** (Increase, Decrease, Total), not a colour per category. Without restructuring the visual (for example a Breakdown field), a single step can't be coloured. Claude half-hedged ("if the waterfall's sentiment colours allow it") but still presented it as a fix.

## Before / after (accepted change #3: Page 1 layout)

**Before:** the region chart floats to the right and lower than the tier chart, with empty space top-right.

![Before](before.png)

**After:** the tier and region charts sit side by side in the bottom row with aligned tops, and the waterfall spans the width under the KPIs.

![After](after.png)

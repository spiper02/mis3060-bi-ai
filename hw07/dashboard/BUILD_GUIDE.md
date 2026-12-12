# HW7 Power BI build guide (fast path)

> This was the build plan. The final report differs in a few places: a risk-profile second slicer, clustered bars, a `Growth Component` waterfall on the AUM change, and its own measure names. `../design_plan.md` (§3, §4, §6) and `measures_dax.txt` describe what was actually built.

**Measures:** `measures_dax.txt` (same folder).
**Export query:** `export_query.dax`.
**Expected values:** `../reports/pandas_values.csv`. Use these to check each visual as you go.

## 0. Setup (3 min)
1. Open **ICE12.pbix** and **Save As** `C:\MIS3060\mis3060-bi-ai\hw07\dashboard\hw07.pbix`.
2. File → Options → Current file → Data load → **clear Auto date/time**.
3. Make sure `_Measures` has every HW6 measure: Ending AUM, Ending AUM LY, AUM YoY %, Ending Clients, Avg AUM per Client, Fee Yield (bps), Organic Growth Rate, AUM-Weighted Alpha, Alpha Signal, Top 10 Client Share, Total Fees, Net Flows.
   - If any are missing, copy them from `hw06\powerbi\measures_dax.txt` (same names).
4. Add the new HW7 measures from `measures_dax.txt` (Home → New measure, one at a time). Formats:
   - **Market Change**, **AUM Change**, **Bridge Value**: Currency, 0 decimals.
   - **Market Change Share**: Percentage, 1 decimal.
5. **Bridge table:** Modeling → **New table**, paste the `Bridge` DATATABLE from the file. Then select the `Bridge[Step]` column → Column tools → **Sort by column → Order**. Don't relate it to anything.

## 1. Page 1 "Growth Drivers" (about 20 min)
Rename the page **Growth Drivers**. Add a text box at the top: **Wildcat Capital — Where did 2024 growth come from?**

| # | Visual | Fields | Format |
|---|---|---|---|
| S1 | Slicer (Dropdown, single select) | `dim_date[year]` | Select **2024**. Top-left |
| S2 | Slicer (Tile) | `dim_client[client_tier]` | Under S1 |
| K1 | Card (new) | `[Ending AUM]`; reference label `[AUM YoY %]` | Billions, 2 decimals |
| K2 | Card | `[Net Flows]` | Millions, 1 decimal |
| K3 | Card | `[Market Change]` | Billions, 2 decimals |
| K4 | Card | `[Organic Growth Rate]` | % 2 decimals |
| V1 | **Waterfall chart** | Category `Bridge[Step]`; Y `[Bridge Value]` | Sort by Order (… → Sort axis → Step, ascending by Order). Total label "2024 Ending AUM". Colors: Increase `#118DFF`, Decrease `#E66C37`, Total `#C8C8C8`. Data labels on, Billions/Millions. Title **fx → [Growth Title]** |
| V2 | **Stacked bar chart** | Y `dim_client[client_tier]`; X `[Net Flows]`, `[Market Change]` | Sort by Market Change, descending. Colors: Net Flows `#12239E` (dark blue), Market Change `#118DFF`. Data labels in $M. Title **fx → [Tier Title]** |
| V3 | **Stacked bar chart** | Y `dim_advisor[region]`; X `[Net Flows]`, `[Market Change]` | Same colors and sort. Title **fx → [Region Title]** |
| T1 | Text box (caveat) | Text below | Small, grey italic, under the waterfall |

**Caveat text (T1):**
> Market Change = change in Ending AUM not explained by net new money (net flows). It includes investment performance plus fees and other cash effects, so it is not a pure market return.

**Cards blank on Apporto?** Try the classic **Card** visual. If that is blank too, use a one-column **Table** with just the measure, as in HW6, and note it in the README.

**Alt text:** select each visual → Format → General → Alt text → **fx** → Field value → the measure:

| Visual | Alt-text measure |
|---|---|
| K1 | `[Alt Ending AUM]` |
| K2 | `[Alt Net Flows]` |
| K3 | `[Alt Market Change]` |
| K4 | `[Alt Organic]` |
| V1 | `[Alt Waterfall]` |
| V2 | `[Alt Tier]` |
| V3 | `[Alt Region]` |
| Slicers and text boxes | Static text, e.g. "Year slicer, single select" |

**Formatting measure:** V2 and V3 → Format → Bars → Market Change series color → **fx** → Format style **Field value** → `[Change Color]`. In 2024 all values are positive, so the bars stay blue; select 2022 to check that they turn orange.

**Interactions** (Format ribbon → Edit interactions):
- **Year slicer (S1):** filters everything. Leave it.
- **Tier slicer (S2):** filters K1–K4, V1 and V3. Set V2 (the tier bar) to **None** so all three tiers stay visible.
- **Tier bar (V2):** cross-highlights V3 → set it to **Filter**. Leave the cards as Filter. Turn it off when done.

**Checks with 2024 and all tiers selected:**
- Ending AUM **$12.73B**, YoY **+19.6%**
- Net Flows **$77.5M**
- Market Change **$2.01B**
- Organic **0.73%**
- Waterfall: $10.64B → +$77.5M → +$2.01B → $12.73B
- Tier: UHNW $8.1M / $1.57B · HNW $25.2M / $393.1M · Retail $44.2M / $41.5M
- Region: Northeast $32.2M / $703.1M (largest)

## 2. Tooltip page (optional, 3 min)
1. New page **TT Segment** → Format → Page information → **Allow use as tooltip** on; Canvas settings → Type: **Tooltip**.
2. Add cards for `[Ending AUM]`, `[Ending Clients]` and `[AUM YoY %]`.
3. On V2 → Format → General → Tooltips → Type **Report page** → **TT Segment**.

## 3. Page 2 "Segment Detail" drill-through (about 12 min)
1. New page **Segment Detail**. In Visualizations → **Drill through**, drag `dim_client[client_tier]` and keep **Keep all filters = On**. This adds the back button top-left automatically.
2. Text box title, plus a card or text with **fx → [Segment Subtitle]**. A card on `[Segment Subtitle]` works: turn the category label off.
3. Cards: `[Ending AUM]`, `[Ending Clients]`, `[Avg AUM per Client]`, `[Fee Yield (bps)]`, `[AUM-Weighted Alpha]`, `[Alpha Signal]`. Alpha Signal can be its own card next to Alpha.
4. **Line chart:** X `dim_date[date]`, Y `[Ending AUM]`, title **fx → [Segment Trend Title]**. Keep all filters carries the selected year, so the chart shows that year's 12 month-ends for the segment. The title says so; that's intended.
5. **Table:** `dim_client[first_name]`, `dim_client[last_name]`, `dim_advisor[region]`, `[Ending AUM]`, `[AUM YoY %]`.
   - Filters pane → `dim_client[client_id]` → **Top N = 10 by [Ending AUM]**. If client_id isn't in the table, add it to the filter well only.
   - Conditional formatting: Ending AUM → **Data bars**. AUM YoY % → Font color → Field value `[YoY Color]`.
6. Alt text with fx: cards → `[Alt Segment Cards]`, line → `[Alt Segment Trend]`, table → static "Top 10 clients in the selected tier by Ending AUM".
7. **Test:** go to Page 1, right-click **HNW** in the tier bar → Drill through → Segment Detail. Expected (2024, HNW):
   - Ending AUM **$2.55B**
   - Clients **687**
   - Avg **$3.71M**
   - Fee Yield **61.39 bps**
   - Alpha **1.40% "In line"**
   - Back button → Ctrl+click.

## 4. Export values, screenshots, save (5 min)
1. **DAX query view** → paste `export_query.dax` → Run. Copy the table and paste it into Notepad as `hw07\reports\powerbi_values.csv`. Keep the header row `measure,slice,value`, the same format as HW6.
2. Screenshots, each with the slicer and filter state visible:
   - `dashboard\page1.png`: Page 1 with 2024 selected.
   - `dashboard\page2.png`: Page 2 after drilling into HNW.
3. Ask Claude Desktop for the critique (Part E). Screenshot one accepted change before and after, as `claude\before.png` and `claude\after.png`.
4. Save the pbix. Then in VS Code: `python hw07\scripts\01_reconcile_kpis.py > hw07\reports\run_01_reconcile.txt 2>&1`

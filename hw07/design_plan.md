# HW7 Design plan: Where did 2024 growth come from?

## 1. Audience and question
- **Audience:** Wildcat Capital's managing director, an executive who reads the page in under a minute.
- **Question:** "Where did 2024 growth come from — markets or new money — and which client segments and regions drove it?"
- **The 10-second conclusion:** AUM grew $2.08B (+19.6%) to $12.73B in 2024. Almost all of it (96%) was market change; net new money was only $77.5M (0.7% organic growth). UHNW clients produced most of the market change. Retail is the one tier where new money was about half of growth.

## 2. Wireframes
Every visual is labeled with its fields, measures and the question it answers.

| Page | Wireframe |
|---|---|
| Page 1 — Growth Drivers | ![Page 1 wireframe](design/wireframe_page1_growth_drivers.png) |
| Page 2 — Segment Detail (drill-through) | ![Page 2 wireframe](design/wireframe_page2_segment_detail.png) |

## 3. Visual choices (Week 11 framework: understand data → encode → anticipate usage → choose visual)

| Visual | Data (types) | # measures | Analysis type | Choice and why |
|---|---|---|---|---|
| KPI row (Ending AUM, AUM YoY %, Net Flows, Market Change, Organic Growth Rate) | No dimension; one selected year | 5 | Comparison with the prior year | The 10-second answer, top-left in reading order. YoY sits next to Ending AUM as its comparison; the organic rate puts flows in % terms. Built as a one-row table because the Card visual does not render on Apporto (same as HW6) |
| Waterfall: Net flows → Market change → Total (= the year's AUM change) | Ordinal steps (a disconnected 2-row `Growth Component` table) | 1 (`Growth Component Value`) | Composition of a change | A bridge is the clearest encoding of "parts add up to the change". Starting at the change rather than at last year's $10.6B base keeps the $78M flows step visible; labels carry the values. The page title states the conclusion |
| Clustered bar: Net Flows and Market Change by client tier | Nominal, 3 categories | 2 | Comparison across categories | Bars in **dollars**, so segment size stays visible (the 100% bar hid it). Horizontal, sorted by AUM change, from zero. Net flows (the "new money" story) is the blue accent; market change is grey |
| Clustered bar: same split by advisor region | Nominal, 5 categories | 2 | Comparison across categories | Same encoding and colors as the tier bar, so the two read together. 5 categories fits the 5 ± 2 rule |
| Market Change caveat text box | — | — | — | Required. Stops the reader treating the residual as pure investment return |
| Slicers: `dim_date[Year]` (dropdown, saved on 2024) and `dim_client[risk_profile]` (dropdown) | Interval (time); nominal | — | Filtering | Year sets the context. Tier is already a bar, so the second slicer adds a different cut: risk profile. Both sit top-right beside the KPI row |
| Page 2 cards (Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield, AUM-Weighted Alpha + Alpha Signal) | One tier, one year | 1 each | Comparison | The segment profile at a glance |
| Page 2 line chart: segment Ending AUM by month-end | Time, interval | 1 | Trend (change over time) | A line is the standard encoding for a balance over time. Points are month-end balances, never summed |
| Page 2 table: top 10 clients by Ending AUM | Nominal (client) | 2 | Ranking / comparison | A table gives exact names and values. Data bars add a quick length comparison; YoY font colour flags who shrank |

**Color:** one accent. Net flows are blue `#118DFF` in both bar charts; market change is light grey; the waterfall total is dark grey. Blue vs. grey is safe for every common colour-blindness type and survives grayscale.

## 4. Interaction plan (as built)
- **Slicers:**
  - `dim_date[Year]` (single select, saved on 2024) and `dim_client[risk_profile]`. They filter every visual on Page 1.
  - Both are synced to Page 2 as hidden slicers, so the selection carries over.
- **Edited interactions:** every one below is set to **Filter**, not the default highlight, so the numbers stay true totals.
  - Clicking a **tier bar** filters the KPI row, the waterfall and the region bar to that tier. The page title (`Insight Title Firm`) deliberately ignores the click and keeps the firm-level answer.
  - Clicking a **region bar** filters the tier bar.
  - Clicking a **waterfall** step filters the region bar.
- **Drill-through:** Page 1 tier bar → right-click a tier → **Drill through → Segment Detail**.
  - The drill-through field is `dim_client[client_tier]`, and Keep all filters is **on**, so the year and risk profile carry over.
  - A back button sits top-left.
- **Tooltip:** not built (optional). The bar tooltips show the measure values.

## 5. Prototypes with Claude
The extract was built by `scripts/00_make_extract.py` → `data/growth_extract.csv` (75 rows, year × tier × region). Columns are labeled balance or flow in `data/README.md`.

The full Claude session is in `claude/prototype_session.md`.

| # | Option (prototype in `design/prototypes/`) | Claude's analysis type | My comparison in Week 11 terms |
|---|---|---|---|
| 1 | Waterfall bridge (`option1_waterfall_bridge.png`) | Composition | Best for the 10-second answer. Position on a common zero-based axis shows that net flows are a sliver of growth. Hides segments |
| 2 | 100% stacked bar by tier and region (`option2_100pct_stacked_bar.png`) | Composition across segments | Shows Retail's ~52% flows share well. But a 100% scale **hides size**: Retail's $86M change looks as long as UHNW's $1.58B. It would also break with a negative part (2022 had negative market change) |
| 3 | Scatter of organic rate vs. market-driven rate, 15 tier × region bubbles (`option3_scatter_rates.png`) | Relationship | Shows that Retail sits apart, but encodes rates, not dollars. Overlapping points and an analyst-level read; wrong for an executive |

**What I build:**
- Option 1 (waterfall) for the firm-level split, built on the AUM change (net flows + market change = total change) so the small flows step stays visible.
- Option 2 **adapted** to **clustered bars in dollars**, by tier and by region. The bars keep each segment's size (the 100% version hid it), show both components side by side, and still work in a year with negative market change.
- Option 3 rejected for this audience.

**What Claude got wrong or overstated:**
- **No balances added across years.** It summed `ending_aum` only within 2024, as the README says. That was the main risk, and I checked it.
- **Region range understated.** It said every region gets "3–4%" of growth from flows. From the CSV: West 2.7% ($4.6M of $171.8M) and Northeast 4.4% ($32.2M of $735.3M). So the range is 2.7–4.4%. The bar labels round West to "3%".
- **Unchecked explanation.** It suggested Retail's lower market-driven rate is partly because new money arrived mid-year. That's a plausible story, but nothing in the extract shows it, so I did not use it.
- **Labels.** It called the second component "markets", but it's a residual (Claude did flag this itself). I label it "market change" everywhere and add the caveat.

Check of one Claude number against the CSV: UHNW 2024 net flows $8.1M. The 2024 UHNW rows sum to $8,101,601.39 ✓.

## 6. Claude-assisted formatting measure (added after building Page 1)
The formatting measure is the **dynamic insight title** that heads Page 1. The full prompt and Claude's drafts are in `claude/formatting_measure_session.md`; every measure in the final model is in `dashboard/measures_dax.txt`.

**Claude's draft (`Growth Title`, condensed):**
```DAX
Growth Title =
VAR _yr = SELECTEDVALUE ( dim_date[Year] )
VAR _cur = [Ending AUM]   VAR _ly = [Ending AUM LY]   VAR _growth = _cur - _ly
VAR _mkt = [Market Change]   VAR _flows = [Net Flows]
RETURN SWITCH ( TRUE (),
    ISBLANK ( _yr ),  "Select a single year to see where AUM growth came from",
    ISBLANK ( _cur ), "No AUM data for " & _yr,
    ISBLANK ( _ly ),  _yr & ": no prior year to compare, so growth can't be split",
    _growth > 0 && _mkt >= 0 && _flows >= 0,
        IF ( _mkt >= _flows, "Markets drove " & FORMAT ( DIVIDE ( _mkt, _growth ), "0%" ) & " of " & _yr & "'s " & _gTxt & " AUM growth",
                             "Net flows drove ..." ),
    _growth > 0 && _mkt >= 0, "Markets added ... more than offsetting ... net outflows",
    _growth > 0, "Net inflows of ... outweighed a ... market decline",
    _growth < 0, "AUM fell ... : markets ±..., net flows ±...",
    "AUM was flat in " & _yr )
```

**Final DAX (in the model):**
```DAX
Insight Title =
VAR Yr     = SELECTEDVALUE ( dim_date[year] )
VAR LY     = [Ending AUM LY]
VAR Chg    = [Ending AUM] - LY
VAR Flows  = [Net Flows]
VAR Mkt    = [Market Change]
VAR MktLed = ABS ( Mkt ) >= ABS ( Flows )
VAR Share  = DIVIDE ( IF ( MktLed, Mkt, Flows ), Chg )
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( Yr ) || ISBLANK ( LY ),
            "Select a single year (2021–2024)",
        Chg >= 0,
            IF ( MktLed, "Market change", "Net new money" ) & " drove "
                & FORMAT ( Share, "0%" ) & " of " & Yr & "'s "
                & FORMAT ( Chg / 1e9, "$0.00" ) & "B AUM growth",
        "AUM fell " & FORMAT ( -Chg / 1e9, "$0.00" ) & "B in " & Yr
            & ": market change " & FORMAT ( Mkt / 1e9, "$0.00" ) & "B, net flows +"
            & FORMAT ( Flows / 1e6, "$0" ) & "M"
    )

Insight Title Firm =
CALCULATE ( [Insight Title], REMOVEFILTERS ( dim_client[client_tier] ), REMOVEFILTERS ( dim_advisor[region] ) )
```
For 2024 it reads **"Market change drove 96% of 2024's $2.08B AUM growth"**.

**What changed and why:**
1. **"Markets drove" became "Market change drove".** Market Change is a residual that includes fees and other cash effects, so "markets" overstates it. The wording now matches the caveat on the page.
2. **Seven branches became three.** The larger driver is chosen with `ABS`, so a single "X drove N%" sentence covers every growth year. Claude's three mixed-sign wordings ran past 90 characters and wrapped. The one fall case (2022, when market change was negative) has its own short line.
3. **The empty-year message names the valid years.** "Select a single year (2021–2024)" tells the reader 2020 has no prior year, instead of only saying growth can't be split.
4. **Added `Insight Title Firm`.** The title is the page's headline, but clicking a tier bar filters the page. `REMOVEFILTERS` on tier and region keeps the headline at firm level while the KPIs and waterfall follow the click.
5. **Kept the assignment's `Market Change` formula as written.** Claude pointed out that it doesn't go blank in 2020, because BLANK counts as 0 in DAX. The title handles this: it checks `ISBLANK ( LY )` first, so the 2020 case never reaches the arithmetic.

The bar titles (`Tier Bars Title`, `Region Bars Title`) and all the fx alt text use the same pattern. The alt text was drafted with Claude and checked against each visual's numbers. Claude's `Change Color` draft (`claude/formatting_measure_session.md`) was not used: in the final design market change is grey and net flows carry the accent, so there was no colour to switch.

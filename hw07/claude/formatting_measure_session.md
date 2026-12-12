# Claude Desktop: formatting measure, title and alt-text drafts (Part B)

**Uploaded:** `hw06/claude/model_metadata.md` (INFO.VIEW export of tables, columns, measures and relationships)

**Prompt:**
> My model now also has: Market Change = ( [Ending AUM] - [Ending AUM LY] ) - [Net Flows]. On a two-page Power BI report about where 2024 AUM growth came from (net flows vs market change), please write DAX for:
> 1. A dynamic insight title measure 'Growth Title' for the main split visual, like 'Markets drove 96% of 2024's $2.08B AUM growth', using the selected dim_date[year]; it must handle a year with no prior year (blank LY) and a year where AUM fell.
> 2. A conditional formatting measure 'Change Color' returning a hex color for Field value formatting on a bar chart of [Market Change]: blue #118DFF when positive, orange #E66C37 when negative, grey #C8C8C8 when blank.
> 3. Dynamic alt text measures (for the fx alt text box) for: the Ending AUM KPI card (value + YoY), and a bar chart of Net Flows and Market Change by dim_client[client_tier] (name the tier with the largest market change and its value).
> 4. A subtitle measure for a drill-through page on dim_client[client_tier]: 'Segment: <tier> · Year: <year>'.
> Explain any assumptions briefly.

## Claude's points before the DAX
1. `[Ending AUM]` and `[Ending AUM LY]` weren't in the metadata export, so Claude assumed they exist with those names.
2. **The Market Change formula as given never goes blank.** In DAX, BLANK counts as 0, so for the first year it returns Ending AUM − Net Flows. Claude proposed a guarded version: `IF ( NOT ISBLANK ( _cur ) && NOT ISBLANK ( _ly ), ( _cur - _ly ) - [Net Flows] )`.
3. Snapshots are dated the 1st, so "Ending AUM 2024" is the Dec 1 snapshot. Net flows cover Jan 1 to Dec 31, and the timing gap lands in the Market Change residual.
4. Assumed withdrawals are stored as positive amounts, so `[Deposit] - [Withdraws]` is correct.

## Claude's drafts (condensed; full logic kept)

```DAX
Growth Title =
VAR _yr = SELECTEDVALUE ( dim_date[Year] )
VAR _cur = [Ending AUM]   VAR _ly = [Ending AUM LY]   VAR _growth = _cur - _ly
VAR _mkt = [Market Change]   VAR _flows = [Net Flows]
-- _gTxt / _mTxt / _fTxt: $X.XXB above 1e9, else $X.XM
RETURN SWITCH ( TRUE (),
    ISBLANK ( _yr ),  "Select a single year to see where AUM growth came from",
    ISBLANK ( _cur ), "No AUM data for " & _yr,
    ISBLANK ( _ly ),  _yr & ": no prior year to compare, so growth can't be split",
    _growth > 0 && _mkt >= 0 && _flows >= 0,
        IF ( _mkt >= _flows, "Markets drove " & FORMAT ( DIVIDE ( _mkt, _growth ), "0%" ) & " of " & _yr & "'s " & _gTxt & " AUM growth",
                             "Net flows drove " & ... ),
    _growth > 0 && _mkt >= 0, "Markets added " & _mTxt & " in " & _yr & ", more than offsetting " & _fTxt & " of net outflows ...",
    _growth > 0, "Net inflows of " & _fTxt & " outweighed a " & _mTxt & " market decline ...",
    _growth < 0, "AUM fell " & _gTxt & " in " & _yr & ": markets ±" & _mTxt & ", net flows ±" & _fTxt,
    "AUM was flat in " & _yr )

Change Color =
VAR _mc = [Market Change]
RETURN SWITCH ( TRUE (), ISBLANK ( _mc ), "#C8C8C8", _mc > 0, "#118DFF", _mc < 0, "#E66C37", "#C8C8C8" )

Alt Text Ending AUM = -- "KPI card: Ending AUM for <yr> is $X.XXB, up/down X.X% from $X.XXB the year before."
Alt Text Tier Bars  = -- ADDCOLUMNS ( VALUES ( dim_client[client_tier] ), "@MC", [Market Change], "@NF", [Net Flows] ),
                      -- TOPN 1 by ABS([@MC]); names that tier and value, plus totals
Drill Subtitle =
VAR _tier = IF ( HASONEVALUE ( dim_client[client_tier] ), VALUES ( dim_client[client_tier] ),
                 IF ( ISFILTERED ( dim_client[client_tier] ), "Multiple tiers", "All tiers" ) )
VAR _yr = SELECTEDVALUE ( dim_date[Year] )
RETURN "Segment: " & _tier & " " & UNICHAR ( 183 ) & " Year: " & IF ( ISBLANK ( _yr ), "All years", _yr )
```

# HW6 Part D — Claude-assisted measure session (Top 10 Client Share)

Workflow: **Draft → Test → Debug → Review**. This file records the **Draft** step: my prompt and Claude's full response. Test, debug and review are in `verification.md`.

## Prompt (sent to a new Claude session)

The metadata section of the prompt was the full contents of `model_metadata.md` (sections 1–3), pasted where marked.

```
I'm building a DAX measure in Power BI for Wildcat Capital, a wealth manager. My model's exported metadata (columns, relationships and existing measures from the three INFO.VIEW queries) is pasted below.

What the metadata can't tell you:
- Grain: fact_portfolio_snapshot has one row per client per month, and every snapshot_date is the 1st of the month.
- aum is a balance (semi-additive): it can be summed across clients for one date, but never across months.
- active_alpha_ytd and return_ytd are year-to-date rates (non-additive).
- dim_date is marked as the date table on dim_date[date]; the facts join to dim_date[date], not date_id.
- The LocalDateTable_* tables are Power BI auto date/time tables; ignore them.
- I have already added this measure, which you should reuse rather than rewrite:
  Ending AUM = CALCULATE ( SUM ( fact_portfolio_snapshot[aum] ), LASTNONBLANK ( dim_date[date], CALCULATE ( COUNTROWS ( fact_portfolio_snapshot ) ) ) )

Business definition of the measure I need:
Top 10 Client Share = the share of Ending AUM held by the 10 largest clients WITHIN THE CURRENT FILTER. For example, in a table by dim_client[client_tier] filtered to 2024, each tier's row should show the share of that tier's Ending AUM held by that tier's 10 largest clients. Hint from my instructor: TOPN over VALUES ( dim_client[client_id] ).

Please give me:
1. The DAX for the measure (name: Top 10 Client Share), using only tables, columns and measures that exist in the metadata or the Ending AUM measure above.
2. A plain-English explanation of its filter context: how TOPN, VALUES and CALCULATE interact, and what happens at the grand total, in a single year, and in the tier table.
3. A DAX test query I can run in DAX query view to check it (grand total, by year, and by tier for 2024).
4. Anything that could make the result wrong or surprising.

[model_metadata.md pasted here]
```

## Claude's response

## 1. The measure

```dax
Top 10 Client Share =
VAR LastDate =
    LASTNONBLANK ( dim_date[date], CALCULATE ( COUNTROWS ( fact_portfolio_snapshot ) ) )
VAR TotalAUM = [Ending AUM]
VAR Top10Clients =
    CALCULATETABLE (
        TOPN ( 10, VALUES ( dim_client[client_id] ), [Ending AUM], DESC ),
        LastDate
    )
VAR Top10AUM =
    CALCULATE ( [Ending AUM], Top10Clients, LastDate )
RETURN
    DIVIDE ( Top10AUM, TotalAUM )
```

This uses your instructor's hint: TOPN over VALUES ( dim_client[client_id] ). It also reuses [Ending AUM] unchanged. Format the measure as a percentage.

**Why it pins `LastDate`:** a shorter version would be `DIVIDE ( SUMX ( TOPN ( 10, VALUES ( dim_client[client_id] ), [Ending AUM] ), [Ending AUM] ), [Ending AUM] )`. It works, but it has a hidden flaw. When [Ending AUM] is evaluated for one client, LASTNONBLANK finds *that client's* last snapshot. A client who left in March 2024 would be ranked on their March balance. Their AUM would land in the top 10 total but not in the bottom line, which only counts clients present on the last date. The share could then be too high, or even above 100%. Pinning everything to one `LastDate` means the top and bottom of the fraction are measured on the same day.

## 2. How the filter context works

- **VALUES ( dim_client[client_id] )** returns the clients visible in the current filter context. Tier, state and other client slicers narrow this list. Date filters do not, because the relationship runs one way from dim_client to the fact table. So in "2024", VALUES returns every client, and clients with no 2024 snapshots get a blank [Ending AUM] and sort to the bottom.
- **TOPN** goes through that list one client at a time. Because [Ending AUM] is a measure, it is wrapped in an implicit CALCULATE. That turns the current client row into a filter (context transition), so each client gets its own Ending AUM. The outer `CALCULATETABLE ( …, LastDate )` makes every client be valued on the same date.
- **CALCULATE ( [Ending AUM], Top10Clients, LastDate )** applies the 10 client_ids as a filter. That filter is on `client_id`, a different column from `client_tier`, so the tier filter stays in place and the two combine. The result is the total AUM of those 10 clients on `LastDate`.
- **`LastDate`** is the latest date in the current context that has any snapshot rows. That is the same date [Ending AUM] picks, so `TotalAUM` matches.

| Context | LastDate | Clients ranked | Result |
|---|---|---|---|
| Grand total (no filters) | Last snapshot in the whole table | All clients | Top 10 firm-wide ÷ firm AUM on the latest date |
| A single year (e.g. 2024) | Last snapshot in 2024 (probably 2024-12-01) | All clients; only those with a Dec snapshot have values | Top 10 at year-end ÷ year-end AUM |
| Tier row, 2024 | Last 2024 snapshot for that tier | Only that tier's clients | That tier's top 10 ÷ that tier's AUM |
| Tier table total row | Last 2024 snapshot | All clients | Firm-wide top 10 share, **not** a sum or average of the rows |

## 3. Test query (DAX query view)

```dax
DEFINE
    MEASURE _Measures[Top 10 Client Share] =
        VAR LastDate =
            LASTNONBLANK ( dim_date[date], CALCULATE ( COUNTROWS ( fact_portfolio_snapshot ) ) )
        VAR TotalAUM = [Ending AUM]
        VAR Top10Clients =
            CALCULATETABLE ( TOPN ( 10, VALUES ( dim_client[client_id] ), [Ending AUM], DESC ), LastDate )
        RETURN
            DIVIDE ( CALCULATE ( [Ending AUM], Top10Clients, LastDate ), TotalAUM )
    MEASURE _Measures[Last Snapshot] =
        CALCULATE ( MAX ( fact_portfolio_snapshot[snapshot_date] ) )
    MEASURE _Measures[Clients on Last Date] =
        CALCULATE (
            DISTINCTCOUNT ( fact_portfolio_snapshot[client_id] ),
            LASTNONBLANK ( dim_date[date], CALCULATE ( COUNTROWS ( fact_portfolio_snapshot ) ) )
        )

// 1. Grand total
EVALUATE
ROW (
    "Last Snapshot", [Last Snapshot],
    "Ending AUM", [Ending AUM],
    "Top 10 Share", [Top 10 Client Share]
)

// 2. By year
EVALUATE
SUMMARIZECOLUMNS (
    dim_date[Year],
    "Last Snapshot", [Last Snapshot],
    "Clients", [Clients on Last Date],
    "Ending AUM", [Ending AUM],
    "Top 10 Share", [Top 10 Client Share]
)
ORDER BY dim_date[Year]

// 3. By tier, 2024
EVALUATE
SUMMARIZECOLUMNS (
    dim_client[client_tier],
    TREATAS ( { 2024 }, dim_date[Year] ),
    "Clients", [Clients on Last Date],
    "Ending AUM", [Ending AUM],
    "Top 10 Share", [Top 10 Client Share]
)
ORDER BY dim_client[client_tier]
```

Checks to make: every share is between 0 and 1; any tier with 10 or fewer clients shows exactly 1; "Last Snapshot" is the date you expect for each year. You can also check by hand: put dim_client[client_id] and [Ending AUM] in a table visual filtered to one tier and 2024, sort it, and add up the top 10. If the measure is already saved in the model, DEFINE overrides it only for this query.

## 4. What could make the result wrong or surprising

1. **Client rows show 100%.** If dim_client[client_id] is on rows, VALUES holds one client, so every row is 1. Correct by definition, but it looks odd.
2. **Ties.** TOPN keeps every row tied at the 10th value, so you can get 11 or more clients. Rare with currency balances, but possible with zeros.
3. **"Ending" means the 1st of the month.** The 2024 figure comes from the 2024-12-01 snapshot. `is_month_end` won't line up with snapshot dates.
4. **Partial years.** If the latest year only runs to, say, June, its "ending" figure is June. A tier with no rows in the last month uses an earlier date than the other tiers.
5. **Tier is the current value.** dim_client has one row per client, so a client who changed tier is reported under today's tier for every year.
6. **Filter on dim_date, not the fact columns.** fact_portfolio_snapshot also has its own `Year` and `Month` columns; use dim_date[Year] in visuals.
7. **Advisor slicers.** dim_client is not related to dim_advisor, so VALUES still lists every client; the measure works only because [Ending AUM] is blank for clients outside the advisor's book.
8. **Ignore the auto date tables.** Never build visuals on the auto Date hierarchy, or LASTNONBLANK will be working on the wrong column.
9. **Don't swap in DISTINCT or ALL.** ALL ( dim_client[client_id] ) would ignore the tier filter and break the "within the current filter" rule.
10. **Performance.** TOPN runs [Ending AUM] once per client; fine for this model size.

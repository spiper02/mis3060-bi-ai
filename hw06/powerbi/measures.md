# HW6 Measure Library — AUM & Performance

All measures live in the `_Measures` table of `hw06.pbix`. Every value below is reconciled to an independent pandas calculation in `../reports/measure_reconciliation.csv`. The figures quoted here are the **pandas** values from `../scripts/01_reconcile_measures.py`.

**Additivity patterns used** (from HW5 Part C):
- **SUM:** additive flows, e.g. fees and net flows.
- **Last balance:** semi-additive balances (AUM) take the value at the last snapshot date in the filter, using `LASTNONBLANK` because snapshots are dated the 1st of the month.
- **Recompute-and-weight:** non-additive rates are rebuilt from additive parts, never summed or averaged.

Base measures from the ICEs (reused):
```DAX
Total Fees = SUM ( fact_fees[amount] )
Net Flows  = [Deposit] - [Withdraws]   -- Deposit / Withdraws = CALCULATE ( SUM ( amount ), txn_type = "Deposit" / "Withdrawal" )
```

---

## Part A — The measures

### 0. `AUM (naive SUM)` — ⚠️ WRONG ON PURPOSE, never on a report
```DAX
AUM (naive SUM) = SUM ( fact_portfolio_snapshot[aum] )
```
- **Pattern:** plain SUM, which is the wrong pattern for a balance.
- **Meaning:** it adds every monthly snapshot together, so a year's figure counts the same money about 12 times. 2024 shows **$135.46B**, while Wildcat actually manages **$12.73B**. It's kept only to show the trap; pandas makes exactly the same mistake.

### 1. `Ending AUM` — currency
```DAX
Ending AUM =
CALCULATE (
    SUM ( fact_portfolio_snapshot[aum] ),
    LASTNONBLANK ( dim_date[date], CALCULATE ( COUNTROWS ( fact_portfolio_snapshot ) ) )
)
```
- **Pattern:** last balance.
- **Meaning:** how much Wildcat manages at the end of the selected period. $12.73B at the latest snapshot (December 2024).

### 2. `Ending Clients` — whole number
```DAX
Ending Clients =
CALCULATE (
    DISTINCTCOUNT ( fact_portfolio_snapshot[client_id] ),
    LASTNONBLANK ( dim_date[date], CALCULATE ( COUNTROWS ( fact_portfolio_snapshot ) ) )
)
```
- **Pattern:** last balance (a count of clients on the last snapshot date).
- **Meaning:** how many clients still hold an account at period end: 2,325, compared with 2,500 clients ever served.

### 3. `Avg AUM per Client` — currency
```DAX
Avg AUM per Client = DIVIDE ( [Ending AUM], [Ending Clients] )
```
- **Pattern:** recompute (ratio of two balances on the same date).
- **Meaning:** the typical relationship size: $5.48M overall, from $382.7K for Retail to $39.5M for UHNW.

### 4. `Ending AUM LY` and `AUM YoY %` — currency / %
```DAX
Ending AUM LY = CALCULATE ( [Ending AUM], SAMEPERIODLASTYEAR ( dim_date[date] ) )
AUM YoY % = DIVIDE ( [Ending AUM] - [Ending AUM LY], [Ending AUM LY] )
```
- **Pattern:** last balance on shifted dates, then recompute. `LASTNONBLANK` runs inside the shifted year.
- **Meaning:** year-over-year growth in managed assets. +19.58% in 2024 ($10.64B → $12.73B). Blank in 2020, which has no prior year; the `DIVIDE` deliberately has no 0 fallback, so it isn't shown as 0%.

### 5. `Ending AUM PM` and `AUM MoM %` — currency / %
```DAX
Ending AUM PM = CALCULATE ( [Ending AUM], DATEADD ( dim_date[date], -1, MONTH ) )
AUM MoM % = DIVIDE ( [Ending AUM] - [Ending AUM PM], [Ending AUM PM] )
```
- **Pattern:** last balance on shifted dates, then recompute.
- **Meaning:** month-over-month growth. December 2024 vs. November 2024: $12.21B → $12.73B, +4.25%.

### 6. `Avg Monthly AUM` — currency
```DAX
Avg Monthly AUM =
DIVIDE ( SUM ( fact_portfolio_snapshot[aum] ), DISTINCTCOUNT ( fact_portfolio_snapshot[snapshot_date] ) )
```
- **Pattern:** recompute (total balance ÷ number of months). It's the correct way to "average" a balance.
- **Meaning:** the average assets managed through the period: $11.29B in 2024. This is the right base for revenue-style ratios, because fees are earned over the whole year, not just at year-end.

### 7. `Fee Yield (bps)` — decimal, 2 places
```DAX
Fee Yield (bps) = DIVIDE ( [Total Fees] * 12 * 10000, SUM ( fact_portfolio_snapshot[aum] ) )
```
- **Pattern:** recompute-and-weight across **two fact tables**: monthly fees over monthly AUM, annualized.
- **Meaning:** annual fee revenue per dollar managed: 43.15 bps in 2024. By tier it's highest for Retail (82.8 bps) and lowest for UHNW (36.1 bps), the usual fee-schedule discount for the largest relationships.

### 8. `Organic Growth Rate` — %
```DAX
Organic Growth Rate = DIVIDE ( [Net Flows], [Ending AUM LY] )
```
- **Pattern:** recompute (an additive flow ÷ a prior-year balance).
- **Meaning:** how much the business grew from clients bringing in new money, as opposed to markets: only 0.73% in 2024. At the grand total it divides five years of net flows by the prior-year ending AUM, which isn't a meaningful rate; read it by year.

### 9. `AUM-Weighted Alpha` — %
```DAX
AUM-Weighted Alpha =
CALCULATE (
    DIVIDE (
        SUMX ( fact_portfolio_snapshot, fact_portfolio_snapshot[aum] * fact_portfolio_snapshot[active_alpha_ytd] ),
        SUM ( fact_portfolio_snapshot[aum] )
    ),
    LASTNONBLANK ( dim_date[date], CALCULATE ( COUNTROWS ( fact_portfolio_snapshot ) ) ),
    fact_portfolio_snapshot[is_return_suspect] = 0
)
```
- **Pattern:** recompute-and-weight (SUMX of aum × alpha ÷ Σ aum), at the last snapshot only, excluding suspect returns.
- **Meaning:** how far, dollar-weighted, client portfolios beat or trailed their benchmarks year-to-date: +1.45% in 2024.

### 10. `Alpha Signal` — text
```DAX
Alpha Signal =
VAR a = [AUM-Weighted Alpha]
RETURN
    SWITCH ( TRUE (), ISBLANK ( a ), BLANK (), a >= 0.02, "Outperforming", a <= -0.02, "Lagging", "In line" )
```
- **Pattern:** a label on a recomputed rate (VAR + SWITCH).
- **Meaning:** a one-word verdict for managers. 2024 overall is "In line". 2022 was "Outperforming" (+2.85%), and so are Retail clients in 2024 (+2.40%).

### 11. `Top 10 Client Share` — % (drafted by Claude, see Part D)
```DAX
Top 10 Client Share =
VAR LastSnapshotDate =
    LASTNONBLANK ( dim_date[date], CALCULATE ( COUNTROWS ( fact_portfolio_snapshot ) ) )
VAR TotalAUM = [Ending AUM]
VAR Top10Clients =
    CALCULATETABLE ( TOPN ( 10, VALUES ( dim_client[client_id] ), [Ending AUM], DESC ), LastSnapshotDate )
VAR Top10AUM = CALCULATE ( [Ending AUM], Top10Clients, LastSnapshotDate )
RETURN DIVIDE ( Top10AUM, TotalAUM )
```
- **Pattern:** last balance plus ranking within the current filter. `TOPN` runs over `VALUES ( dim_client[client_id] )` so it respects the tier filter, and both parts of the ratio use the same snapshot date.
- **Meaning:** concentration risk: the 10 largest clients hold 6.16% of firm AUM, and 8.13% within UHNW.

---

## Part C — Design questions

**(a) `Ending AUM` vs. `SUMX ( VALUES ( dim_client[client_id] ), [Ending AUM] )` with no filters**
- `Ending AUM` = **$12,729,572,078.86**.
- The SUMX version = **$13,149,297,713.80**. It's larger by **$419,725,634.94**.

The SUMX evaluates `[Ending AUM]` once per client, and for each client `LASTNONBLANK` finds *that client's* last snapshot. For the 2,325 current clients that's December 2024. But for the **175 clients who left** (no December 2024 snapshot), it picks up their last balance from 2022 or 2023. Those 175 stale balances add up to exactly $419,725,634.94, the whole difference. **`Ending AUM` answers "How much do we manage today?"** The SUMX version counts money that has already walked out the door.

**(b) Why 2024 `Fee Yield (bps)` (43.15) is lower than the ICE 9 `Effective Fee Rate (bps)` (45.53)**
Both measures divide the same 2024 fees. The difference is the denominator:
- **Effective Fee Rate** divides by `fact_fees[aum_basis]`: $128.39B summed over 2024.
- **Fee Yield** divides by `fact_portfolio_snapshot[aum]`: $135.46B.

pandas shows the gap is **1,684 snapshot client-months in 2024 that have no fee row at all**, holding $7.07B of AUM. When I recompute Fee Yield on fee-matched snapshots only, it comes back to **45.53 bps**, identical to the Effective Fee Rate. So the rates agree wherever both tables have data. Fee Yield is lower because AUM is counted for months where no fee was recorded.

**The data limitation this reveals:** the fee table is incomplete relative to the snapshot table. The HW4 audit found 7,350 snapshot months with no fee row across the five years. Either those fees weren't extracted, or those clients weren't billed, and the data can't tell which. Fee Yield understates revenue per dollar by about 2.4 bps unless the missing fees are explained.

**(c) Why read `AUM-Weighted Alpha` at the last snapshot only, and why exclude suspects**
`active_alpha_ytd` is **year-to-date**: each month's value already includes all earlier months of the year. Averaging across months would mix January's 1-month figure with December's 12-month figure and count the early months over and over. Only the last snapshot of the period holds the full-period result.

The 148 rows flagged `is_return_suspect = 1` at the last snapshot have implausible returns (HW4 flagged YTD returns above +100% or below −90%). Because the measure is weighted by AUM, a few large accounts with bad data can move the whole number.

At the last snapshot (December 2024, 2,325 rows):

| Version | Value |
|---|---:|
| **Weighted, suspects excluded (the measure)** | **+1.448%** |
| Simple mean, suspects excluded | +0.879% |
| Weighted, suspects included | +1.668% |

- **Suspects:** including them would overstate alpha by about 0.22 points.
- **Simple mean:** it gives a small account the same say as a $40M one, so it isn't the client-dollar experience. The gap between it and the weighted figure shows larger accounts did better than smaller ones.

**(d) Organic Growth Rate by tier in 2024**

| Tier | Organic Growth Rate | AUM YoY % | Net flows | Ending AUM LY |
|---|---:|---:|---:|---:|
| Retail | **9.87%** | 19.13% | $44.2M | $447.8M |
| HNW | 1.18% | 19.64% | $25.2M | $2.13B |
| UHNW | **0.10%** | 19.59% | $8.1M | $8.07B |

**What it says:**
- **Net new money comes mostly from Retail.** Retail brought in the most net money in dollars ($44.2M of the firm's $77.5M) and grew 9.9% from it.
- **UHNW added almost nothing** relative to its size: $8.1M on an $8.07B base.

**What it doesn't say:**
- **Where the growth came from.** All three tiers grew AUM by about 19–20%, so **market performance, not new money, drove almost all of 2024's growth.** Even for Retail, net flows explain only about half of its growth.
- **Which tier matters most to the firm.** UHNW is 76% of AUM and earns the lowest fee rate. A small organic rate on a huge base can still be the most valuable relationship book.
- **Underlying activity.** The rate is a net figure, so it hides gross deposits and withdrawals, and it says nothing about client acquisition versus churn (175 clients left over the period).

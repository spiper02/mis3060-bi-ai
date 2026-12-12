# Wildcat Capital Data Cleaning Report
**To:** Portfolio Committee **From:** Solomon Piper, BI Analyst

## Executive summary

The eight-table warehouse extract (2,525 clients, 122,197 fees, 129,547 portfolio snapshots and 298,772 transactions) was audited, cleaned and re-validated. The audit found 10 errors that would break joins or calculations and 7 warnings. After cleaning:

- **Every relationship joins.** All 13 table relationships now match 100%. The transaction table started at 81.95% referential match.
- **Every repair reconciles.** Each change is checked against another column or table: transaction amounts equal shares × price on all 197,044 trades, and fees equal AUM × rate on all 122,197 fee rows.
- **Nothing was deleted silently.** 225 rows were set aside in quarantine files and can be restored.
- **Some values couldn't be corrected.** Where the true value is unknown, the data is flagged rather than guessed. These flags matter for reporting: exclude flagged rows from AUM totals and return averages.

## Cleaning summary

| Issue | Rows | Action | Verification |
|---|---:|---|---|
| Security IDs stored as `45.0` | 197,175 | Standardized to `45` | Unmatched securities fell from 197,175 to 0 |
| State names spelled out | 78 | Converted to 2-letter codes | 100% valid codes |
| YTD returns stored as `9.28%` | 300 | Converted to decimals | All 300 reconcile to benchmark + alpha |
| Duplicate client records | 25 | Quarantined | 2,500 clients remain, the same set that appears in fees and snapshots |
| Transactions for unknown clients | 200 ($10,888,495.37) | Quarantined | Raw 298,772 = clean 298,572 + 200 quarantined |
| Negative shares on Buy trades | 835 | Sign corrected | Every row reconciles to amount = shares × price |
| Market holidays marked as trading days | 47 | Corrected | Matches the NYSE calendar |
| Blank risk profiles | 75 | Flagged, left blank | — |
| AUM recorded as a $1,000 placeholder | 420 snapshots / 386 fees | Flagged | All 386 fee placeholders match a flagged snapshot month |
| YTD returns above +100% or below −90% | 1,475 | Flagged | — |
| Trades dated on weekends or holidays | 44,241 | Flagged | — |

## Data quality scorecard (raw → clean)

| Table | Type validity | Rule pass | Referential match |
|---|---|---|---|
| `fact_transactions` | 91.73% → 100% | 99.92% → 100% | 81.95% → 100% |
| `fact_portfolio_snapshot` | 99.98% → 100% | 99.81% → 99.81%* | 100% → 100% |
| `dim_client` | 100% → 100% | 99.41% → 100% | 100% → 100% |
| `dim_date` | 100% → 100% | 99.36% → 100% | — |

\*The remaining 0.19% are the 1,475 implausible returns, which are flagged rather than changed. The other four tables scored 100% on every measure before and after.

## Key judgment calls

1. **Negative-share Buys were treated as sign errors, not reversals.** All 836 have a positive amount equal to |shares| × price, none cancels an earlier trade, and they're spread across all 25 advisors and five years. A reversal would look different. *Risk:* if some were real reversals, holdings are overstated. Every change is logged and can be undone.
2. **Risk profiles were not inferred.** Benchmark choice hints at a likely profile for the 75 blank clients, but a risk profile is a suitability record agreed with the client, and writing one in would invent a regulated fact. *Risk:* analyses by risk profile have an "Unknown" group of 75 clients (3%).
3. **Unknown-client transactions were quarantined, not deleted or reassigned.** $10.9M of activity has no matching client record, and assigning it to anyone would be a guess. *Risk:* if the client records were simply missing from the extract, this activity is understated until they're restored from the quarantine file.
4. **Placeholder AUM was flagged, not interpolated.** $1,000 is a system value for "unknown," and fees on those months were calculated from it. *Risk:* totals that include flagged months understate AUM.

## Limitations

- 7,350 client-months have a portfolio snapshot but no fee row. Fees weren't created, so fee totals may be understated.
- 1,475 implausible YTD returns and 44,241 trades dated on non-trading days remain in the data, flagged. Exclude them for return and daily-trading analysis.
- The trading calendar marks full-day NYSE closures only; half-day sessions still count as trading days.
- The sign correction on negative shares should be confirmed with the trading system's owner.

---
*AI-assisted report — reviewed for factual accuracy on November 2nd by Solomon Piper*

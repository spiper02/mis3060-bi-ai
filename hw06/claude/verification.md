# HW6 Part D — Verification of the Claude-drafted `Top 10 Client Share`

**Workflow:** Draft (`dax_session.md`) → Test (Claude's test query, `test_query_result.txt`) → Debug (fix below) → Review (reconciliation and edge cases).

## Did Claude's measure run as written?

**No.** Pasting Claude's measure into Power BI failed with *"The syntax for 'LastDate' is incorrect."* Claude named a variable `LastDate`, but `LASTDATE` is a built-in DAX time-intelligence function. DAX names aren't case-sensitive, so the parser read the variable as a call to that function. Claude's test query had the same variable and failed the same way.

**What I changed:** I renamed the variable to `LastSnapshotDate` in both the measure and the test query (`test_query.dax`). Nothing else changed. The logic, the TOPN over `VALUES ( dim_client[client_id] )` and the reuse of `[Ending AUM]` are exactly Claude's. The lesson is that AI-written DAX can be logically sound and still not compile, because Claude couldn't test it against a real model.

## What the test query returned

Claude's test query (after the rename) returns three tables. Expected values from pandas are in brackets.

| Context | Last snapshot | Top 10 Share in Power BI | pandas |
|---|---|---|---|
| Grand total | 1 Dec 2024 | 0.061589 | [0.061589] |
| 2020 | 1 Dec 2020 | 0.070411 | [0.070411] |
| 2021 | 1 Dec 2021 | 0.063754 | [0.063754] |
| 2022 | 1 Dec 2022 | 0.055309 | [0.055309] |
| 2023 | 1 Dec 2023 | 0.060379 | [0.060379] |
| 2024 | 1 Dec 2024 | 0.061589 | [0.061589] |
| 2024, HNW | 1 Dec 2024 | 0.031397 | [0.031397] |
| 2024, Retail | 1 Dec 2024 | 0.018348 | [0.018348] |
| 2024, UHNW | 1 Dec 2024 | 0.081264 | [0.081264] |

## Which rows of `measure_reconciliation.csv` prove it

`Top 10 Client Share` appears in `../reports/measure_reconciliation.csv` at the grand total (`Total`) and for each tier in 2024 (`2024 | HNW`, `2024 | Retail`, `2024 | UHNW`). All match pandas within 0.0001: ✓ (4 of 4 rows match; overall reconciliation 91/91).

The pandas twin (`top10_share()` in `01_reconcile_measures.py`) is written independently. It takes the last snapshot date in the slice, ranks clients by their balance on that date, and divides the top 10's AUM by the total. It reads nothing from Power BI.

## Edge cases checked

1. **Grand total (no filters).** The share must use the firm-wide last snapshot (December 2024) for both the top 10 and the total. Expected 6.16%: Power BI returned 0.061589 on 1 Dec 2024 ✓.
2. **`dim_date[year]` = 2022, a year in the middle.** This checks that LASTNONBLANK lands on December 2022 inside the year filter rather than on the overall last date. Expected 5.53%: Power BI returned 0.055309, last snapshot 1 Dec 2022 ✓.
3. **The 2024 tier table.** Each tier must rank only its own clients: TOPN over `VALUES`, not `ALL`. If the tier filter were ignored, every tier would show the firm's top 10, and the small Retail tier would come out above 100%. Results: Retail 1.83%, HNW 3.14%, UHNW 8.13%. All are well below 100%, and they rise with relationship size, as expected.
4. **Sanity bounds.** Every value is between 0 and 1, and no tier has 10 or fewer clients, so none should show exactly 1.

## A claim Claude made, and whether it held up

**Claim:** a shorter measure without the pinned `LastDate` "has a hidden flaw". Each client would be ranked on *their own* last snapshot, so a client who has left could enter the top 10, and the share "could be too high, or even above 100%."

**Verdict: confirmed in principle, but it makes no difference in this data.** I built both versions in pandas (`top10_share()` pinned, `top10_share_unpinned()` unpinned) and compared them at every slice:
- **Result:** they agree to six decimals everywhere (grand total, each year, each 2024 tier).
- **Why:** none of the 175 clients who left ranks among the 10 largest at the period's last date, because the biggest accounts are all still active.

The logic of the claim is right. Part C (a) shows the same mechanism adding $419.7M of departed-client balances when `[Ending AUM]` is evaluated per client. So the pinned version is the safer measure, even though here the two give the same numbers.

**Second claim checked:** that the tier table's total row shows the firm-wide share rather than a sum of the rows. Confirmed: the rows add to 13.1%, while the total row shows 6.16%.

# HW5 Star Schema Design — Wildcat Capital

Built on the eight files in `Wildcat Capital Clean/`. Every key, grain and relationship claim below is checked in `scripts/check_model.py`; its output is in `scripts/check_model_output.txt`. All primary keys are unique with no blanks, each fact is unique at its stated grain, all 13 foreign keys match 100%, and all row counts equal the handout.

---

## Part A — Keys

| Table | Type | Primary key | Foreign keys (column → table[column]) |
|---|---|---|---|
| dim_advisor | Dimension | `advisor_id` | — |
| dim_benchmark | Dimension | `benchmark_id` | — |
| dim_client | Dimension | `client_id` | `advisor_id` → dim_advisor[advisor_id] |
| dim_date | Dimension | `date_id` | — |
| dim_security | Dimension | `security_id` | `benchmark_id` → dim_benchmark[benchmark_id] |
| fact_fees | Fact | `fee_id` | `client_id` → dim_client[client_id]<br>`advisor_id` → dim_advisor[advisor_id]<br>`fee_date` → dim_date[date] |
| fact_portfolio_snapshot | Fact | `snapshot_id` | `client_id` → dim_client[client_id]<br>`advisor_id` → dim_advisor[advisor_id]<br>`benchmark_id` → dim_benchmark[benchmark_id]<br>`snapshot_date` → dim_date[date] |
| fact_transactions | Fact | `txn_id` | `client_id` → dim_client[client_id]<br>`advisor_id` → dim_advisor[advisor_id]<br>`security_id` → dim_security[security_id] *(blank on cash rows)*<br>`txn_date` → dim_date[date] |

Notes:
- **Date joins use `dim_date[date]`, not `date_id`.** The facts store calendar dates (`2023-04-12`), not the date table's integer ID. `dim_date[date]` is unique (checked), so it can serve as the one side of the join.
- **One foreign key can legitimately be blank:** `fact_transactions[security_id]` is blank on 101,528 rows: every Deposit (35,956), Withdrawal (29,830) and Advisory Fee (35,742), and no others. Cash movements don't involve a security (see Part E a).
- **`dim_client[client_since]` is not a foreign key.** It's a date attribute, and 1,549 clients joined before 2020, outside `dim_date`'s range.

## Part B — Grain

- **fact_fees:** One row represents the fee charged to one client for one calendar month (unique on `client_id` × `fee_date`; one fee type per client-month).
- **fact_portfolio_snapshot:** One row represents one client's account position at the start of one month: AUM, year-to-date returns and cash share (unique on `client_id` × `snapshot_date`).
- **fact_transactions:** One row represents one transaction event (a buy, sell, dividend, deposit, withdrawal or advisory fee debit) for one client on one date (unique on `txn_id`).

## Part C — Measures

### Numeric measures in the fact tables

| Table | Column | Classification | What it means for summing / averaging |
|---|---|---|---|
| fact_fees | `amount` | **Additive** | A fee is a flow of money, so it can be summed across clients, advisors and months (total fee revenue). |
| fact_fees | `aum_basis` | **Semi-additive** | A balance at a point in time: sum across clients within one month, but never across months. Use the last month of the period instead. |
| fact_fees | `bps_charged` | **Non-additive** | A rate. Summing it is meaningless; take an AUM-weighted average, or recompute it as total fees ÷ total AUM basis × 12 × 10,000. |
| fact_portfolio_snapshot | `aum` | **Semi-additive** | A month-start balance: sum across clients for one month (firm AUM), but adding months counts the same money 12 times. Use the last snapshot of the period. |
| fact_portfolio_snapshot | `return_ytd` | **Non-additive** | A cumulative percentage, so it can't be summed across clients or months. Compare at a point in time, weighted by AUM. |
| fact_portfolio_snapshot | `benchmark_return_ytd` | **Non-additive** | The benchmark's YTD percentage. The same rules apply, and it's the same for every client on a given benchmark and month. |
| fact_portfolio_snapshot | `active_alpha_ytd` | **Non-additive** | Return minus benchmark, a percentage. Use an AUM-weighted average at a point in time, never a sum. |
| fact_portfolio_snapshot | `cash_pct` | **Non-additive** | A share of the account. Average it weighted by AUM (cash ÷ AUM); summing shares is meaningless. |
| fact_transactions | `amount` | **Additive (within a transaction type)** | Can be summed across clients and dates, but always positive: direction comes from `txn_type`. Adding Buys and Sells (or Deposits and Withdrawals) together gives activity volume, not a net figure. |
| fact_transactions | `shares` | **Additive only within one security** | Shares of different securities aren't the same unit, so a total across securities means nothing. Summing within one security and type is fine. |
| fact_transactions | `price` | **Non-additive** | A per-share price. Never sum it; average it within one security, weighted by shares if needed. |

### Numeric columns in the facts that are not measures

- **Keys:** `fee_id`, `snapshot_id`, `txn_id`, `client_id`, `advisor_id`, `benchmark_id`, `security_id`. They're labels, so count or filter by them, never sum them.
- **Date parts:** `fact_portfolio_snapshot[year]`, `[month]`. Use `dim_date` for these instead.
- **Flags (0/1):** `fact_portfolio_snapshot[is_return_suspect]`, `fact_transactions[is_post_departure_txn]`. Use them to filter, or count rows where they equal 1. Their sum is just a count.

### Numeric attributes in the dimensions (never sum)

- **dim_client:** `age`, `initial_aum` (each client's starting balance, a one-time attribute), `zip_code` (stored as text; an identifier, not a number).
- **dim_advisor:** `years_experience`, `aum_target_mm` (a target, not a balance).
- **dim_security:** `expense_ratio_bps` (a rate).
- **dim_date:** `year`, `quarter`, `month`, `week_of_year`, `date_id` and the `is_*` flags.

---

## Part D — Power BI model (summary)

Built in Power BI Desktop following `powerbi_guide.md`: eight tables loaded as-is, column types set in Power Query, 13 relationships, and `dim_date` marked as the date table on `date`. All relationships are **many-to-one, single direction** (dimension filters fact). See `powerbi/model_view.png`.

| From (many) | To (one) | Active? |
|---|---|---|
| fact_transactions[client_id] | dim_client[client_id] | Active |
| fact_transactions[advisor_id] | dim_advisor[advisor_id] | Active |
| fact_transactions[security_id] | dim_security[security_id] | Active |
| fact_transactions[txn_date] | dim_date[date] | Active |
| fact_fees[client_id] | dim_client[client_id] | Active |
| fact_fees[advisor_id] | dim_advisor[advisor_id] | Active |
| fact_fees[fee_date] | dim_date[date] | Active |
| fact_portfolio_snapshot[client_id] | dim_client[client_id] | Active |
| fact_portfolio_snapshot[advisor_id] | dim_advisor[advisor_id] | Active |
| fact_portfolio_snapshot[benchmark_id] | dim_benchmark[benchmark_id] | Active |
| fact_portfolio_snapshot[snapshot_date] | dim_date[date] | Active |
| dim_security[benchmark_id] | dim_benchmark[benchmark_id] | Active |
| dim_client[advisor_id] | dim_advisor[advisor_id] | **Inactive** (see E b) |

## Part E — Relationships and design questions

**Conformed dimensions.** `dim_client`, `dim_advisor` and `dim_date` are shared by all three fact tables, so one slicer on any of them filters fees, snapshots and transactions consistently. `dim_benchmark` is shared by snapshots (directly) and transactions (through `dim_security`). `dim_security` belongs to transactions only.

**(a) Why do some transactions have no `security_id`, and is it a defect?**
The 101,528 rows with no `security_id` are exactly the Deposits, Withdrawals and Advisory Fee debits; every Buy, Sell and Dividend has one. These rows move cash into or out of an account or charge a fee, so no security is involved. That's legitimate structure, not a defect. `shares` and `price` are blank on the same rows for the same reason. In Power BI the cash rows appear as a `(Blank)` member when transactions are sliced by security, which is expected. Filling in a value would invent trades.

**(b) Which `advisor_id` relationship(s) did I keep active, and why?**
I kept the three fact → `dim_advisor` relationships active and made `dim_client[advisor_id]` → `dim_advisor` **inactive**. With all four active, a fact table could reach `dim_advisor` two ways (directly, and through `dim_client`), which Power BI won't allow. The direct links keep the model a true star, so an advisor slicer filters each fact in one step, and advisor is recorded on every fact row. The check script confirms the two paths agree: on all three facts, the fact's `advisor_id` equals the client's advisor in `dim_client` on 100% of rows, so making the client path inactive loses nothing. The inactive relationship stays in the model for questions about the client list itself (e.g. clients per advisor), which a measure can switch on with `USERELATIONSHIP` in HW6.

**(c) Which date column did I join on, and why?**
`dim_date[date]`. The facts store calendar dates (`txn_date`, `fee_date`, `snapshot_date`), not the integer `date_id`, so `date` is the only column whose values actually match. `date` is unique across all 1,827 days (checked), so it works as the one side. Joining on `date_id` would match nothing. `dim_date` is also marked as the date table on `date`, which time-intelligence functions in HW6 need.

**(d) Star or snowflake?**
Two links connect one dimension to another: `dim_client → dim_advisor` and `dim_security → dim_benchmark`. I kept both, but they play different roles:
- **`dim_security → dim_benchmark` is active**, a small snowflake. Transactions have no benchmark key of their own, so this is the only way to group trades by benchmark, and it creates no second path.
- **`dim_client → dim_advisor` is inactive**, for the reason in (b), because the facts already carry `advisor_id` directly.

So the model is a star with one active snowflake branch.

## Part F — Reflection

| Fact table | Business question | One visual, no DAX workaround? |
|---|---|---|
| fact_fees | *How much fee revenue did each advisor bring in each year, by fee type?* | **Yes.** Fees are additive, so a matrix with advisor on rows, year on columns, fee type as a legend and the default Sum of `amount` answers it directly. |
| fact_portfolio_snapshot | *What was total firm AUM at the end of each year, and how much did it grow?* | **No.** AUM is semi-additive, and Power BI's default Sum by year adds all 12 monthly snapshots, overstating AUM about 12 times. It needs a measure that takes only the last snapshot in the period. **Schema fix:** date snapshots at month-end so `dim_date[is_month_end]` / `[is_year_end]` can filter them, or add a year-end snapshot table at that grain. |
| fact_transactions | *What was each client's net new money (deposits minus withdrawals) last year?* | **No.** `amount` is always positive, so a visual can only show deposits and withdrawals side by side; netting them needs a measure that changes the sign by `txn_type`. **Schema fix:** add a signed amount (or a +1/−1 direction column) to the fact in the cleaning step, which this assignment's "no new columns" rule doesn't allow. |

Overall the model answers "how much" questions on flows (fees, transaction volume) well. Balance and net-flow questions need either DAX measures (HW6) or schema changes, and the model is honest about that because it hasn't flattened or pre-aggregated anything.

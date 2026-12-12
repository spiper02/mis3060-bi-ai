# Wildcat Capital — Clean Data

Eight clean tables produced by `hw04/scripts/02_clean.py` from the raw extract. File names and columns match the raw files. The only additions are the 0/1 flag columns listed below. Every change is logged in `../audit/value_changes.csv`, every removed row is in a `../audit/quarantine_*.csv` file, and raw rows = clean rows + quarantined rows for every table.

## Tables and relationships

| Table | Grain | Primary key | Rows |
|---|---|---|---:|
| `dim_advisor` | one advisor | `advisor_id` | 25 |
| `dim_client` | one client | `client_id` | 2,500 |
| `dim_date` | one calendar day, 2020–2024 | `date_id` (join on `date`) | 1,827 |
| `dim_security` | one security or ETF | `security_id` | 500 |
| `dim_benchmark` | one benchmark | `benchmark_id` | 8 |
| `fact_fees` | one fee charge per client-month | `fee_id` | 122,197 |
| `fact_portfolio_snapshot` | one account snapshot per client-month | `snapshot_id` | 129,547 |
| `fact_transactions` | one transaction | `txn_id` | 298,572 |

Relationships (many-to-one, fact → dimension), all at 100% match in the clean data:

- `fact_transactions.client_id → dim_client.client_id`; `.advisor_id → dim_advisor.advisor_id`; `.security_id → dim_security.security_id` (blank on cash movements); `.txn_date → dim_date.date`
- `fact_fees.client_id → dim_client`; `.advisor_id → dim_advisor`; `.fee_date → dim_date.date`
- `fact_portfolio_snapshot.client_id → dim_client`; `.advisor_id → dim_advisor`; `.benchmark_id → dim_benchmark`; `.snapshot_date → dim_date.date`
- `dim_client.advisor_id → dim_advisor`; `dim_security.benchmark_id → dim_benchmark`

`dim_client.client_since` is an attribute, **not** a date key. 1,549 clients joined before 2020, outside `dim_date`.

## Column-type settings for a BI tool

| Type | Columns |
|---|---|
| Whole number (keys) | all `*_id` columns, `age`, `year`, `quarter`, `month`, `week_of_year`, `years_experience`, `aum_target_mm` |
| Decimal | `initial_aum`, `aum`, `aum_basis`, `amount`, `price`, `shares`, `bps_charged`, `expense_ratio_bps`, `cash_pct`, `return_ytd`, `benchmark_return_ytd`, `active_alpha_ytd` |
| Percent format | `return_ytd`, `benchmark_return_ytd`, `active_alpha_ytd`, `cash_pct` (stored as decimals: 0.0928 = 9.28%) |
| Date | `date`, `client_since`, `fee_date`, `snapshot_date`, `txn_date` (all `YYYY-MM-DD`) |
| True/False | `is_active`, `is_etf` (text `True`/`False`) |
| 0/1 | `is_month_end`, `is_quarter_end`, `is_year_end`, `is_trading_day`, all `flag_*` columns |
| **Text** (don't convert) | `zip_code` (leading zeros, e.g. `08531`), `primary_account_type` / `account_type` (contain the code `529`), `certifications` (the word `None` means no certification, so don't let the tool read it as null) |

`security_id`, `shares` and `price` are blank by design on Deposit, Withdrawal and Advisory Fee rows. `fact_transactions.amount` is always positive; the direction comes from `txn_type`.

## Flag columns added

| Table | Column | 1 means | Rows = 1 |
|---|---|---|---:|
| `dim_client` | `flag_risk_profile_missing` | risk_profile is blank (left blank on purpose) | 75 |
| `fact_portfolio_snapshot` | `flag_aum_placeholder` | aum = 1,000.00 system placeholder (real AUM unknown) | 420 |
| `fact_fees` | `flag_aum_placeholder` | aum_basis = 1,000.00 placeholder, so the fee was computed from it | 386 |
| `fact_portfolio_snapshot` | `flag_return_implausible` | YTD return above +100% or below −90% | 1,475 |
| `fact_transactions` | `flag_non_trading_day` | Buy/Sell dated on a weekend or NYSE holiday | 44,241 |

## Known limitations (not fixed, with reasons)

1. **75 clients have no risk profile.** It's a compliance record agreed with the client, so it isn't inferred from benchmark choice. Treat as "Unknown".
2. **AUM placeholders (420 snapshots, 92 clients; 386 fee rows).** The real balance isn't recorded anywhere, and interpolating would invent balances. Exclude flagged rows from AUM totals or footnote them.
3. **1,475 implausible YTD returns.** There's no source to correct them from; the alpha on those rows is consistent with the bad return. Exclude flagged rows from return averages.
4. **44,241 trades dated on non-trading days.** The real trade date can't be recovered, so dates were left as is. Monthly analysis is unaffected; daily analysis should filter the flag.
5. **7,350 client-months have a snapshot but no fee row.** Fees weren't invented, so fee totals may be understated for those months.
6. **200 transactions (client IDs 2702–3192, $10.9M) are quarantined** because their clients don't exist in `dim_client`. They can be restored from the quarantine file if the missing client records appear.
7. **836 negative-share Buys were treated as sign errors** (835 corrected; 1 was in the quarantine). The evidence is strong (amount = |shares| × price, no offsetting trades), but the trading system's owner hasn't confirmed it.
8. **Holiday calendar.** `is_trading_day` now uses the published NYSE full-day closures for 2020–2024; early-close half days are still marked as trading days.

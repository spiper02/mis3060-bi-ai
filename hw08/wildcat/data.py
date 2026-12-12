"""Data layer: read the clean Wildcat CSVs and build the tables the app uses.

Two tables come out of build_tables():

monthly  one row per month x client_tier x advisor_id (about 4,500 rows). Columns:
         month, year, client_tier, advisor_id, advisor, region, ending_aum, clients,
         fees, net_flows, alpha_aum, alpha_weight
clients  one row per client x month from the snapshots (client-level detail for the
         Client Explorer and Top 10 share). Columns: month, year, client_id, client,
         client_tier, advisor_id, advisor, region, aum, active_alpha_ytd, is_return_suspect

Business rules (same as the Power BI measures in Assignment 6):
- AUM is a balance: summed across clients within one month, never across months.
- Net flows = deposits - withdrawals, by transaction month.
- Region is the region of the advisor on each fact row (fact advisor_id -> dim_advisor).
- alpha_aum / alpha_weight hold aum x active_alpha_ytd and aum for rows that are NOT
  return-suspect, so AUM-weighted alpha can be recomputed from sums.
"""

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "wildcat"   # relative: works on any computer
KEYS = ["month", "client_tier", "advisor_id"]


def load_raw(data_dir=DATA_DIR):
    """Read the five CSVs the app needs and return them in a dict keyed by file name."""
    d = Path(data_dir)
    return {
        "dim_client": pd.read_csv(d / "dim_client.csv", dtype={"zip_code": str}),
        "dim_advisor": pd.read_csv(d / "dim_advisor.csv"),
        "fact_portfolio_snapshot": pd.read_csv(
            d / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"],
            usecols=["client_id", "advisor_id", "snapshot_date", "aum", "active_alpha_ytd", "is_return_suspect"]),
        "fact_fees": pd.read_csv(d / "fact_fees.csv", parse_dates=["fee_date"],
                                 usecols=["client_id", "advisor_id", "fee_date", "amount"]),
        "fact_transactions": pd.read_csv(d / "fact_transactions.csv", parse_dates=["txn_date"],
                                         usecols=["client_id", "advisor_id", "txn_date", "txn_type", "amount"]),
    }


def build_tables(raw):
    """Return (monthly, clients) as described in the module docstring."""
    cl = raw["dim_client"][["client_id", "first_name", "last_name", "client_tier"]].copy()
    cl["client"] = cl.first_name + " " + cl.last_name
    adv = raw["dim_advisor"][["advisor_id", "first_name", "last_name", "region"]].copy()
    adv["advisor"] = adv.first_name + " " + adv.last_name
    adv = adv[["advisor_id", "advisor", "region"]]
    tier = cl[["client_id", "client_tier"]]

    # Snapshots: one row per client per month (dated the 1st)
    snap = raw["fact_portfolio_snapshot"].merge(tier, on="client_id", how="left")
    snap["month"] = snap.snapshot_date
    suspect = snap.is_return_suspect.fillna(0).astype(int)
    snap["alpha_weight"] = snap.aum.where(suspect == 0, 0.0)
    snap["alpha_aum"] = (snap.aum * snap.active_alpha_ytd.fillna(0)).where(suspect == 0, 0.0)
    snap_m = snap.groupby(KEYS, as_index=False).agg(
        ending_aum=("aum", "sum"), clients=("client_id", "nunique"),
        alpha_aum=("alpha_aum", "sum"), alpha_weight=("alpha_weight", "sum"))

    fees = raw["fact_fees"].merge(tier, on="client_id", how="left")
    fees["month"] = fees.fee_date.dt.to_period("M").dt.to_timestamp()
    fee_m = fees.groupby(KEYS, as_index=False).agg(fees=("amount", "sum"))

    txn = raw["fact_transactions"]
    txn = txn[txn.txn_type.isin(["Deposit", "Withdrawal"])].merge(tier, on="client_id", how="left")
    txn["month"] = txn.txn_date.dt.to_period("M").dt.to_timestamp()
    txn["signed"] = txn.amount.where(txn.txn_type == "Deposit", -txn.amount)
    flow_m = txn.groupby(KEYS, as_index=False).agg(net_flows=("signed", "sum"))

    monthly = snap_m.merge(fee_m, on=KEYS, how="outer").merge(flow_m, on=KEYS, how="outer")
    nums = ["ending_aum", "clients", "fees", "net_flows", "alpha_aum", "alpha_weight"]
    monthly[nums] = monthly[nums].fillna(0)
    monthly["clients"] = monthly.clients.astype(int)
    monthly = monthly.merge(adv, on="advisor_id", how="left")
    monthly["year"] = monthly.month.dt.year
    monthly = monthly[["month", "year", "client_tier", "advisor_id", "advisor", "region", *nums]]
    monthly = monthly.sort_values(KEYS).reset_index(drop=True)

    clients = snap[["month", "client_id", "client_tier", "advisor_id", "aum", "active_alpha_ytd",
                    "is_return_suspect"]].merge(cl[["client_id", "client"]], on="client_id", how="left")
    clients = clients.merge(adv, on="advisor_id", how="left")
    clients["year"] = clients.month.dt.year
    clients = clients[["month", "year", "client_id", "client", "client_tier", "advisor_id", "advisor",
                       "region", "aum", "active_alpha_ytd", "is_return_suspect"]]
    return monthly, clients


def load(data_dir=DATA_DIR):
    """Read the CSVs and return (monthly, clients)."""
    return build_tables(load_raw(data_dir))


def apply_filters(df, year=None, tiers=None, regions=None):
    """Filter a monthly or clients table. year=None keeps every year; an empty
    list of tiers or regions means nothing is selected (returns no rows)."""
    m = pd.Series(True, index=df.index)
    if year is not None:
        m &= df.year == year
    if tiers is not None:
        m &= df.client_tier.isin(tiers)
    if regions is not None:
        m &= df.region.isin(regions)
    return df[m]


def search_clients(clients, query):
    """Clients in `clients` whose name contains `query` (plain text, not a regex) or whose ID equals it.
    Returns each matching client's latest row in the table, largest AUM first."""
    q = str(query).strip()
    if not q:
        return clients.iloc[0:0]
    if q.isdigit():
        hits = clients[clients.client_id == int(q)]
    else:
        hits = clients[clients.client.str.contains(q, case=False, regex=False, na=False)]
    latest = hits.sort_values("month").groupby("client_id").tail(1)
    return latest.sort_values("aum", ascending=False)

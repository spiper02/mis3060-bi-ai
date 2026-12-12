# =============================================================================
# 00_make_extract.py — HW7 Part A: growth extract for prototyping
# (drafted by Claude, run in VS Code, reviewed before commit)
# Builds data/growth_extract.csv with pandas from the same clean CSVs the HW6
# script reads (nothing from Power BI). Grain: year x client tier x region
# (5 x 3 x 5 = 75 rows). Region = the region of the snapshot's advisor
# (fact_portfolio_snapshot[advisor_id] -> dim_advisor[region]), the same
# relationship the Power BI model uses.
# Run from the repository root:  python hw07/scripts/00_make_extract.py
# =============================================================================

from pathlib import Path

import pandas as pd

HW_DIR = Path(__file__).resolve().parent.parent
DATA = HW_DIR.parent / "hw06" / "data" / "Wildcat Capital Clean"   # same source as HW6
OUT = HW_DIR / "data" / "growth_extract.csv"

snap = pd.read_csv(DATA / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"])
txns = pd.read_csv(DATA / "fact_transactions.csv", parse_dates=["txn_date"])
clients = pd.read_csv(DATA / "dim_client.csv", dtype={"zip_code": str})
advisors = pd.read_csv(DATA / "dim_advisor.csv")

tier_of = dict(zip(clients.client_id, clients.client_tier))
region_of = dict(zip(advisors.advisor_id, advisors.region))
for df in (snap, txns):
    df["client_tier"] = df.client_id.map(tier_of)
    df["region"] = df.advisor_id.map(region_of)          # advisor on the fact row, as in the model
assert snap.client_tier.notna().all() and snap.region.notna().all()
assert txns.client_tier.notna().all() and txns.region.notna().all()

years = sorted(snap.snapshot_date.dt.year.unique())
tiers = sorted(clients.client_tier.unique())
regions = sorted(advisors.region.unique())
grid = pd.MultiIndex.from_product([years, tiers, regions], names=["year", "client_tier", "region"]).to_frame(index=False)

# ending_aum: balance on the last snapshot of each year (LASTNONBLANK, as in DAX). Snapshots are
# dated the 1st, so this is the Dec 1 snapshot; the assert proves every year ends in December.
snap["year"] = snap.snapshot_date.dt.year
last_date = snap.groupby("year").snapshot_date.transform("max")
assert (last_date.dt.month == 12).all(), "a year's last snapshot is not December"
dec = snap[snap.snapshot_date == last_date]
ending = (dec.groupby(["year", "client_tier", "region"]).aum.sum()
          .rename("ending_aum").reset_index())

# net_flows: deposits minus withdrawals summed over the calendar year (same as the Net Flows measure)
flows = txns[txns.txn_type.isin(["Deposit", "Withdrawal"])].copy()
flows["signed"] = flows.amount.where(flows.txn_type == "Deposit", -flows.amount)
net = (flows.groupby([flows.txn_date.dt.year.rename("year"), "client_tier", "region"]).signed.sum()
       .rename("net_flows").reset_index())

out = grid.merge(ending, how="left").merge(net, how="left")
# A missing balance would be BLANK in DAX, not 0: stop instead of filling it.
assert out.ending_aum.notna().all(), "a year x tier x region cell has no December snapshot"
out["net_flows"] = out.net_flows.fillna(0.0)   # no deposits/withdrawals in a cell = 0 flows
prior = out[["year", "client_tier", "region", "ending_aum"]].assign(year=lambda d: d.year + 1)
out = out.merge(prior.rename(columns={"ending_aum": "ending_aum_ly"}), how="left")
out.loc[out.year == years[0], "ending_aum_ly"] = pd.NA          # first year: no prior year, keep the row
out["market_change"] = out.ending_aum - out.ending_aum_ly - out.net_flows
out = out.sort_values(["year", "client_tier", "region"]).reset_index(drop=True)
out = out[["year", "client_tier", "region", "ending_aum", "ending_aum_ly", "net_flows", "market_change"]]

assert len(out) == 75, len(out)
assert out.loc[out.year == years[0], ["ending_aum_ly", "market_change"]].isna().all().all()
out.round(2).to_csv(OUT, index=False)
print(f"Saved {len(out)} rows to {OUT.relative_to(HW_DIR.parent)}")
y24 = out[out.year == 2024]
print(f"2024 firm: ending {y24.ending_aum.sum():,.2f} | LY {y24.ending_aum_ly.sum():,.2f} | "
      f"net flows {y24.net_flows.sum():,.2f} | market change {y24.market_change.sum():,.2f}")

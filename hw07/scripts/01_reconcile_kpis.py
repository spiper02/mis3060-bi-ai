# =============================================================================
# 01_reconcile_kpis.py — HW7 Part D (extends the HW6 reconciliation script;
# drafted by Claude, run in VS Code, reviewed before commit)
# Reconciles, for 2024: every Page 1 card at firm level, the net flows /
# market change split for each client tier and each region, and the Page 2
# cards for one tier (HNW). Also runs the extract check: growth_extract.csv
# 2024 rows summed to tier and region must equal the reconciled values.
# Inputs: reports/powerbi_values.csv (measure, slice, value) from DAX query view
# Output: reports/kpi_reconciliation.csv (same columns and tolerance as HW6)
# Run from the repository root:  python hw07/scripts/01_reconcile_kpis.py
# =============================================================================

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HW_DIR = Path(__file__).resolve().parent.parent
DATA = HW_DIR.parent / "hw06" / "data" / "Wildcat Capital Clean"   # same source as HW6
REPORTS = HW_DIR / "reports"
EXTRACT = HW_DIR / "data" / "growth_extract.csv"

snap = pd.read_csv(DATA / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"])
fees = pd.read_csv(DATA / "fact_fees.csv", parse_dates=["fee_date"])
txns = pd.read_csv(DATA / "fact_transactions.csv", parse_dates=["txn_date"])
clients = pd.read_csv(DATA / "dim_client.csv", dtype={"zip_code": str})
advisors = pd.read_csv(DATA / "dim_advisor.csv")
tier_of = dict(zip(clients.client_id, clients.client_tier))
region_of = dict(zip(advisors.advisor_id, advisors.region))
for df in (snap, fees, txns):
    df["client_tier"] = df.client_id.map(tier_of)
    df["region"] = df.advisor_id.map(region_of)   # fact advisor -> dim_advisor[region], as in the model

RATIO_MEASURES = {"AUM YoY %", "Organic Growth Rate", "AUM-Weighted Alpha", "Top 10 Client Share"}
TEXT_MEASURES = {"Alpha Signal"}


# --- Filter context: a slice is a date window plus an optional client tier and region --------------
class Context:
    def __init__(self, start, end, tier=None, region=None):
        self.start, self.end = pd.Timestamp(start), pd.Timestamp(end)
        self.tier, self.region = tier, region

    def rows(self, df, date_col):
        m = (df[date_col] >= self.start) & (df[date_col] <= self.end)
        if self.tier:
            m &= df.client_tier == self.tier
        if self.region:
            m &= df.region == self.region
        return df[m]

    def shifted(self, years=0, months=0):
        """Like SAMEPERIODLASTYEAR / DATEADD: same tier and region, dates moved back."""
        off = pd.DateOffset(years=years, months=months)
        return Context(self.start - off, self.end - off, self.tier, self.region)


ALL = Context("2020-01-01", "2024-12-31")  # = dim_date's range (1,827 days)
for df, col in ((snap, "snapshot_date"), (fees, "fee_date"), (txns, "txn_date")):
    assert df[col].between(ALL.start, ALL.end).all(), f"{col} outside the dim_date window"


def last_rows(ctx, rows=None):
    """LASTNONBLANK: snapshot rows on the last date that has data in the context."""
    r = ctx.rows(snap, "snapshot_date") if rows is None else rows
    return r[r.snapshot_date == r.snapshot_date.max()] if len(r) else r


def ending_aum(ctx):
    r = last_rows(ctx)
    return r.aum.sum() if len(r) else np.nan


def ending_clients(ctx):
    r = last_rows(ctx)
    return r.client_id.nunique() if len(r) else np.nan


def divide(a, b):
    return np.nan if (b == 0 or pd.isna(b) or pd.isna(a)) else a / b


def total_fees(ctx):
    r = ctx.rows(fees, "fee_date")
    return r.amount.sum() if len(r) else np.nan  # SUM over no rows is BLANK in DAX


def net_flows(ctx):
    r = ctx.rows(txns, "txn_date")
    if not r.txn_type.isin(["Deposit", "Withdrawal"]).any():
        return np.nan
    return r.amount[r.txn_type == "Deposit"].sum() - r.amount[r.txn_type == "Withdrawal"].sum()


def weighted_alpha(ctx, include_suspect=False):
    last = last_rows(ctx)  # last date is found before the suspect filter, as in DAX
    if not include_suspect:
        last = last[last.is_return_suspect.fillna(0) == 0]  # BLANK = 0 in DAX
    return divide((last.aum * last.active_alpha_ytd).sum(), last.aum.sum()) if len(last) else np.nan


def alpha_signal(alpha):
    if pd.isna(alpha):
        return ""
    return "Outperforming" if alpha >= 0.02 else "Lagging" if alpha <= -0.02 else "In line"


def top10_share(ctx):
    """Matches the Claude-drafted DAX: find the context's last snapshot date, rank clients by
    their balance ON THAT DATE, and divide the 10 largest by Ending AUM on the same date."""
    last = last_rows(ctx)
    if last.empty:
        return np.nan
    top = last.groupby("client_id").aum.sum().nlargest(10, keep="all")  # TOPN keeps ties
    return divide(top.sum(), last.aum.sum())


def measures(ctx):
    end, ly = ending_aum(ctx), ending_aum(ctx.shifted(years=1))
    nf = net_flows(ctx)
    alpha = weighted_alpha(ctx)
    return {
        "Ending AUM": end,
        "Ending Clients": ending_clients(ctx),
        "Avg AUM per Client": divide(end, ending_clients(ctx)),
        "Ending AUM LY": ly,
        "AUM YoY %": divide(end - ly, ly),
        "Fee Yield (bps)": divide(total_fees(ctx) * 12 * 10000, ctx.rows(snap, "snapshot_date").aum.sum()),
        "Organic Growth Rate": divide(nf, ly),
        "AUM-Weighted Alpha": alpha,
        "Alpha Signal": alpha_signal(alpha),
        "Top 10 Client Share": top10_share(ctx),
        "Net Flows": nf,
        # HW7: Market Change = ( [Ending AUM] - [Ending AUM LY] ) - [Net Flows]; BLANK flows act as 0 in DAX,
        # and the measure is BLANK when there is no prior year
        "Market Change": (end - ly) - (0 if pd.isna(nf) else nf) if not (pd.isna(end) or pd.isna(ly)) else np.nan,
    }


# --- Required 2024 slices ---------------------------------------------------------------
Y24 = ("2024-01-01", "2024-12-31")
PAGE1 = ["Ending AUM", "Ending AUM LY", "AUM YoY %", "Net Flows", "Market Change", "Organic Growth Rate"]
SPLIT = ["Ending AUM", "Ending AUM LY", "Net Flows", "Market Change"]
DRILL_TIER = "HNW"
PAGE2 = ["Ending AUM", "Ending Clients", "Avg AUM per Client", "Fee Yield (bps)", "AUM-Weighted Alpha",
         "Alpha Signal", "Top 10 Client Share"]

rows = []
m = measures(Context(*Y24))
rows += [("2024 | Firm", name, m[name]) for name in PAGE1]
for tier in sorted(clients.client_tier.unique()):
    m = measures(Context(*Y24, tier=tier))
    rows += [(f"2024 | Tier {tier}", name, m[name]) for name in SPLIT]
for region in sorted(advisors.region.unique()):
    m = measures(Context(*Y24, region=region))
    rows += [(f"2024 | Region {region}", name, m[name]) for name in SPLIT]
m = measures(Context(*Y24, tier=DRILL_TIER))
rows += [(f"2024 | Page 2 {DRILL_TIER}", name, m[name]) for name in PAGE2]
pandas_df = pd.DataFrame(rows, columns=["slice", "measure", "pandas_value"])
REPORTS.mkdir(parents=True, exist_ok=True)
pandas_df.to_csv(REPORTS / "pandas_values.csv", index=False)
pbi_path = REPORTS / "powerbi_values.csv"


def parse_num(text):
    """Read a Power BI value whether exported raw or formatted ($, %, bps, commas, (negatives)).
    A single comma with no dot is read as a decimal comma (European locale export)."""
    s = str(text).strip()
    if s.count(",") == 1 and "." not in s and len(s.split(",")[1]) != 3:
        s = s.replace(",", ".")
    s = s.replace("\u2212", "-").replace(",", "").replace("$", "").replace("bps", "").strip()
    negative = s.startswith("(") and s.endswith(")")
    s = s.strip("()")
    pct = s.endswith("%")
    value = float(s.rstrip("%"))
    value = value / 100 if pct else value
    return -value if negative else value


if pbi_path.exists():
    header = pbi_path.read_text(encoding="utf-8-sig").splitlines()[0]
    pbi = pd.read_csv(pbi_path, sep="\t" if "\t" in header else ",", dtype=str,
                      keep_default_na=False, encoding="utf-8-sig")
    pbi.columns = [c.strip().split("[")[-1].rstrip("]").lower() for c in pbi.columns]
    assert {"measure", "slice", "value"} <= set(pbi.columns), (
        f"powerbi_values.csv needs a header row measure,slice,value (copy the DAX result WITH headers); got {list(pbi.columns)}")
    pbi["measure"], pbi["slice"] = pbi.measure.str.strip(), pbi.slice.str.strip()
    assert not pbi.duplicated(["measure", "slice"]).any(), "duplicate (measure, slice) rows in powerbi_values.csv"
    rec = pandas_df.merge(pbi.rename(columns={"value": "powerbi_value"}), on=["measure", "slice"],
                          how="outer", indicator=True)

    def compare(row):
        if row["_merge"] != "both":
            return np.nan, False                      # missing on one side never counts as a match
        pv, qv = row.powerbi_value, row.pandas_value
        if row.measure in TEXT_MEASURES:
            return np.nan, str(pv).strip() == ("" if pd.isna(qv) else str(qv).strip())
        if str(pv).strip() == "":
            return np.nan, pd.isna(qv)                # BLANK in Power BI must be blank in pandas
        if pd.isna(qv):
            return np.nan, False
        diff = abs(parse_num(pv) - float(qv))
        tol = 0.0001 if row.measure in RATIO_MEASURES else 0.01
        return diff, diff <= tol

    rec[["abs_diff", "match"]] = rec.apply(lambda r: pd.Series(compare(r)), axis=1)
    rec["match"] = rec["match"].astype(bool)
    missing = int((rec["_merge"] != "both").sum())
    rec = rec[["measure", "slice", "powerbi_value", "pandas_value", "abs_diff", "match"]]
    rec.to_csv(REPORTS / "kpi_reconciliation.csv", index=False)
    print(f"Reconciliation: {len(rec)} rows, {int(rec.match.sum())} match, {int((~rec.match).sum())} do not "
          f"({missing} present on only one side)")
    if not rec.match.all():
        print(rec[~rec.match].to_string(index=False))
else:
    print("reports/powerbi_values.csv not found yet: wrote reports/pandas_values.csv only")

# --- Extract check: growth_extract.csv (2024) summed to tier and region vs. the reconciled pandas values ---
print("\nEXTRACT CHECK (growth_extract.csv 2024 rows vs. kpi slices)")
ext = pd.read_csv(EXTRACT)
assert ext.loc[ext.year == ext.year.min(), ["ending_aum_ly", "market_change"]].isna().all().all(), \
    "first-year ending_aum_ly / market_change must be blank in the extract"
e24 = ext[ext.year == 2024]
col_of = {"Ending AUM": "ending_aum", "Ending AUM LY": "ending_aum_ly", "Net Flows": "net_flows",
          "Market Change": "market_change"}
target_of = {(r.slice, r.measure): r.pandas_value for r in pandas_df.itertuples()}
ok_all = True


def check(label, measure, got, slice_name):
    global ok_all
    key = (slice_name, measure)
    if key not in target_of or pd.isna(target_of[key]):
        print(f"  MISSING target for {slice_name} / {measure}")
        ok_all = False
        return
    if abs(got - target_of[key]) > 0.05:      # the extract is rounded to cents per row
        print(f"  MISMATCH {label} {measure}: extract {got:,.2f} vs {target_of[key]:,.2f}")
        ok_all = False


for dim, prefix in (("client_tier", "Tier"), ("region", "Region")):
    sums = e24.groupby(dim)[list(col_of.values())].sum()
    for key, row in sums.iterrows():
        for measure, col in col_of.items():
            check(f"{prefix} {key}", measure, row[col], f"2024 | {prefix} {key}")
for measure in ("Ending AUM", "Ending AUM LY", "Net Flows", "Market Change"):
    check("Firm", measure, e24[col_of[measure]].sum(), "2024 | Firm")
print("  all 2024 tier, region and firm totals match" if ok_all else "  see mismatches above")

recon_ok = (not pbi_path.exists()) or bool(rec.match.all())
sys.exit(0 if (ok_all and recon_ok) else 1)

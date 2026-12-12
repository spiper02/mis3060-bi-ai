"""KPI functions. Same definitions as the Assignment 6 DAX measures, verified in
Assignments 6 and 7. Each takes an already-filtered table and returns one number
(NaN when DAX would return BLANK)."""

import math

import pandas as pd

from wildcat.data import apply_filters

NAN = float("nan")


def _div(a, b):
    return NAN if (b == 0 or pd.isna(a) or pd.isna(b)) else a / b


def _last_month(df):
    """LASTNONBLANK: the last month in df that has snapshot (AUM) rows."""
    with_aum = df[df.ending_aum > 0] if "ending_aum" in df else df
    return with_aum.month.max() if len(with_aum) else None


def ending_aum(m):
    """Ending AUM: balance in the last month with data. Never summed across months."""
    last = _last_month(m)
    return NAN if last is None else m.loc[m.month == last, "ending_aum"].sum()


def ending_clients(m):
    last = _last_month(m)
    return NAN if last is None else int(m.loc[m.month == last, "clients"].sum())


def avg_aum_per_client(m):
    return _div(ending_aum(m), ending_clients(m))


def total_fees(m):
    return m.fees.sum() if len(m) else NAN


def net_flows(m):
    return m.net_flows.sum() if len(m) else NAN


def fee_yield_bps(m):
    """Fees x 12 x 10,000 / sum of monthly AUM (= annualized fees over average monthly AUM)."""
    return _div(total_fees(m) * 12 * 10_000, m.ending_aum.sum() if len(m) else NAN)


def aum_weighted_alpha(m):
    """Alpha weighted by AUM on the last month, excluding return-suspect rows."""
    last = _last_month(m)
    if last is None:
        return NAN
    r = m[m.month == last]
    return _div(r.alpha_aum.sum(), r.alpha_weight.sum())


def alpha_signal(alpha):
    if pd.isna(alpha):
        return ""
    return "Outperforming" if alpha >= 0.02 else "Lagging" if alpha <= -0.02 else "In line"


def top10_client_share(clients):
    """Share of Ending AUM held by the 10 largest clients on the last month (ties kept)."""
    if clients.empty:
        return NAN
    last = clients[clients.month == clients.month.max()]
    per_client = last.groupby("client_id").aum.sum()
    return _div(per_client.nlargest(10, keep="all").sum(), per_client.sum())


def prior_year(monthly, year, tiers=None, regions=None):
    """Same filters, previous year (SAMEPERIODLASTYEAR)."""
    return apply_filters(monthly, year - 1, tiers, regions)


def yoy(cur, prev):
    """Growth rate; NaN when there is no prior value."""
    return _div(cur - prev, prev)


def growth_split(monthly, year, tiers=None, regions=None):
    """Assignment 7 split of the year's AUM change into net flows and market change.
    Returns NaN for the change and market change in the first year (no prior year)."""
    cur = apply_filters(monthly, year, tiers, regions)
    prev = prior_year(monthly, year, tiers, regions)
    end, ly, flows = ending_aum(cur), ending_aum(prev), net_flows(cur)
    change = NAN if (pd.isna(end) or pd.isna(ly)) else end - ly
    market = NAN if pd.isna(change) else change - (0 if pd.isna(flows) else flows)
    return {"ending_aum": end, "ending_aum_ly": ly, "aum_change": change, "net_flows": flows,
            "market_change": market, "organic_growth": _div(flows, ly), "aum_yoy": yoy(end, ly)}


def split_by(monthly, year, dim, tiers=None, regions=None):
    """growth_split for each value of dim ('client_tier' or 'region') under the other filters."""
    base = apply_filters(monthly, year, tiers, regions)
    rows = []
    for key in sorted(base[dim].dropna().unique()):
        t = [key] if dim == "client_tier" else tiers
        r = [key] if dim == "region" else regions
        rows.append({dim: key, **growth_split(monthly, year, t, r)})
    return pd.DataFrame(rows)


def money(x):
    """Format dollars: $12.73B, $48.7M, $512K; an en dash for missing."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    sign = "-" if x < 0 else ""
    x = abs(x)
    if x >= 1e9:
        return f"{sign}${x / 1e9:.2f}B"
    if x >= 1e6:
        return f"{sign}${x / 1e6:.1f}M"
    return f"{sign}${x / 1e3:.0f}K"


def bps(x):
    return "–" if x is None or pd.isna(x) else f"{x:.1f} bps"


def advisor_table(cur, prev):
    """One row per advisor for the filtered year (cur) with the prior year (prev) under the same
    filters: ending AUM, clients, YoY, net flows, fees, fee yield, alpha. Sorted by ending AUM."""
    rows = []
    for (aid, name, region), g in cur.groupby(["advisor_id", "advisor", "region"]):
        end, ly = ending_aum(g), ending_aum(prev[prev.advisor_id == aid])
        rows.append({"advisor_id": aid, "advisor": name, "region": region, "ending_aum": end,
                     "clients": ending_clients(g), "aum_yoy": yoy(end, ly), "net_flows": net_flows(g),
                     "fees": total_fees(g), "fee_yield_bps": fee_yield_bps(g), "alpha": aum_weighted_alpha(g)})
    cols = ["advisor_id", "advisor", "region", "ending_aum", "clients", "aum_yoy", "net_flows", "fees",
            "fee_yield_bps", "alpha"]
    return pd.DataFrame(rows, columns=cols).sort_values("ending_aum", ascending=False).reset_index(drop=True)


def pct(x, decimals=1):
    return "–" if x is None or pd.isna(x) else f"{x * 100:.{decimals}f}%"

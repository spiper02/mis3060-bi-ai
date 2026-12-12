"""Growth Overview: where did the year's AUM growth come from?"""

from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from app_pages.common import BLUE, GREY, NAVY, ORANGE, current_frames, delta_text, filter_label, filters
from wildcat import metrics as mt

st.title("Growth Overview")
st.caption(filter_label())

year, tiers, regions = filters()
cur, prev, ccur = current_frames()
m = st.session_state["monthly"]
g = mt.growth_split(m, year, tiers, regions)

# KPI row: value + comparison
k1, k2, k3, k4 = st.columns(4)
k1.metric("Ending AUM", mt.money(g["ending_aum"]), delta_text(g["aum_yoy"]))
k2.metric("Net flows", mt.money(g["net_flows"]), help="Deposits minus withdrawals in the year")
k3.metric("Market change", mt.money(g["market_change"]),
          help="(Ending AUM − prior-year Ending AUM) − net flows")
k4.metric("Organic growth rate", mt.pct(g["organic_growth"], 2), help="Net flows ÷ prior-year Ending AUM")

if g["aum_change"] != g["aum_change"]:   # NaN: first year in the data
    yrs = sorted(m.year.unique())
    st.info(f"{year} is the first year in the data, so there is no prior year to split growth against. "
            f"Choose {yrs[1]}–{yrs[-1]} to see the split.")
else:
    share = mt._div(g["market_change"], g["aum_change"])
    title = (f"Market change drove {share:.0%} of {year}'s {mt.money(g['aum_change'])} AUM change"
             if g["aum_change"] > 0 and 0 <= share <= 1 else
             f"AUM changed {mt.money(g['aum_change'])} in {year}: market change {mt.money(g['market_change'])}, "
             f"net flows {mt.money(g['net_flows'])}")
    st.subheader(title)

    tab1, tab2, tab3 = st.tabs(["AUM bridge", "By client tier", "By advisor region"])
    with tab1:
        fig = go.Figure(go.Waterfall(
            x=[f"{year - 1} ending AUM", "Net flows", "Market change", f"{year} ending AUM"],
            measure=["absolute", "relative", "relative", "total"],
            y=[g["ending_aum_ly"], g["net_flows"], g["market_change"], 0],
            text=[mt.money(v) for v in (g["ending_aum_ly"], g["net_flows"], g["market_change"], g["ending_aum"])],
            textposition="outside",
            increasing={"marker": {"color": BLUE}}, decreasing={"marker": {"color": ORANGE}},
            totals={"marker": {"color": GREY}}, connector={"line": {"color": GREY}}))
        fig.update_layout(height=420, showlegend=False, margin=dict(t=20, b=10), yaxis_title="AUM ($)")
        st.plotly_chart(fig, width="stretch")

    for tab, dim, label in ((tab2, "client_tier", "Client tier"), (tab3, "region", "Advisor region")):
        with tab:
            s = mt.split_by(m, year, dim, tiers, regions).sort_values("aum_change")
            fig = go.Figure()
            fig.add_bar(y=s[dim], x=s.net_flows, name="Net flows", orientation="h", marker_color=NAVY,
                        text=[mt.money(v) for v in s.net_flows], textposition="inside")
            fig.add_bar(y=s[dim], x=s.market_change, name="Market change", orientation="h", marker_color=BLUE,
                        text=[mt.money(v) for v in s.market_change], textposition="inside")
            fig.update_layout(barmode="relative", height=360, margin=dict(t=10, b=10),
                              xaxis_title="Change in AUM ($)", legend=dict(orientation="h", y=-0.2))
            st.plotly_chart(fig, width="stretch")
            table = s.sort_values("aum_change", ascending=False)[
                [dim, "ending_aum", "ending_aum_ly", "net_flows", "market_change", "aum_yoy"]]
            st.dataframe(table, hide_index=True, width="stretch", column_config={
                dim: label,
                "ending_aum": st.column_config.NumberColumn("Ending AUM", format="dollar"),
                "ending_aum_ly": st.column_config.NumberColumn("Prior-year AUM", format="dollar"),
                "net_flows": st.column_config.NumberColumn("Net flows", format="dollar"),
                "market_change": st.column_config.NumberColumn("Market change", format="dollar"),
                "aum_yoy": st.column_config.NumberColumn("AUM YoY", format="percent")})
            st.download_button("Download (CSV)", table.to_csv(index=False), f"growth_by_{dim}_{year}.csv",
                               "text/csv", key=f"dl_{dim}")

st.caption("Market change is a residual: the AUM change not explained by net new money. It includes investment "
           "performance plus fees and other cash effects. Year-end AUM is the December 1 snapshot.")

# Monthly trend for the selected tiers/regions, all years (balances by month, never summed across months)
st.subheader("Ending AUM by month, all years (tier and region filters applied; selected year shaded)")
mm = m[m.client_tier.isin(tiers) & m.region.isin(regions)]
trend = mm.groupby("month", as_index=False).ending_aum.sum()
fig = go.Figure(go.Scatter(x=trend.month, y=trend.ending_aum, mode="lines", line=dict(color=BLUE)))
fig.add_vrect(x0=f"{year}-01-01", x1=f"{year}-12-31", fillcolor=GREY, opacity=0.25, line_width=0)
fig.update_layout(height=300, margin=dict(t=10, b=10), yaxis_title="Ending AUM ($)")
st.plotly_chart(fig, width="stretch")

# Pre-generated, audited summary with provenance (no live AI calls)
with st.expander("Executive summary: 2024, all tiers, all regions", expanded=(year == 2024)):
    st.warning("Drafted with Claude from KPI values verified in Assignments 6–7 (pandas = Power BI), edited and "
               "audited number by number. It describes **2024, all tiers, all regions** only and does **not** "
               "change with the filters.")
    st.markdown((Path(__file__).resolve().parent / "summary_2024.md").read_text(encoding="utf-8"))

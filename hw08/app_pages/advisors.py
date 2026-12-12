"""Advisor Explorer: rank advisors for the selected filters, then drill into one."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app_pages.common import BLUE, current_frames, filter_label, filters
from wildcat import data, metrics as mt

st.title("Advisor Explorer")
st.caption(filter_label())

year, tiers, regions = filters()
cur, prev, ccur = current_frames()


table = mt.advisor_table(cur, prev)

firm_yield = mt.fee_yield_bps(cur)
st.subheader(f"{len(table)} advisors · fee yield {mt.bps(firm_yield)} for this selection")
st.dataframe(table.drop(columns="advisor_id"), hide_index=True, width="stretch", column_config={
    "advisor": "Advisor", "region": "Region",
    "ending_aum": st.column_config.ProgressColumn("Ending AUM", format="dollar", min_value=0,
                                                  max_value=float(table.ending_aum.max())),
    "clients": st.column_config.NumberColumn("Clients"),
    "aum_yoy": st.column_config.NumberColumn("AUM YoY", format="percent"),
    "net_flows": st.column_config.NumberColumn("Net flows", format="dollar"),
    "fees": st.column_config.NumberColumn("Fees", format="dollar"),
    "fee_yield_bps": st.column_config.NumberColumn("Fee yield (bps)", format="%.1f"),
    "alpha": st.column_config.NumberColumn("AUM-weighted alpha", format="percent")})
st.download_button("Download (CSV)", table.to_csv(index=False), f"advisors_{year}.csv", "text/csv")

st.divider()
st.subheader("Advisor detail")
pick = st.selectbox("Choose an advisor", table.advisor.tolist(), key="advisor_pick")
row = table[table.advisor == pick].iloc[0]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Ending AUM", mt.money(row.ending_aum), None if pd.isna(row.aum_yoy) else f"{mt.pct(row.aum_yoy)} vs. prior year")
c2.metric("Clients", f"{row.clients:,}")
gap = row.fee_yield_bps - firm_yield
c3.metric("Fee yield", mt.bps(row.fee_yield_bps), None if pd.isna(gap) else f"{gap:+.1f} bps vs. selection",
          delta_color="off")
c4.metric("AUM-weighted alpha", mt.pct(row.alpha, 2), help="Signal: ≥ 2% Outperforming, ≤ −2% Lagging")
c4.caption(f"Signal: **{mt.alpha_signal(row.alpha) or '–'}**")

m = st.session_state["monthly"]
hist = data.apply_filters(m, None, tiers, regions)
hist = hist[hist.advisor_id == row.advisor_id].groupby("month", as_index=False).ending_aum.sum()
fig = go.Figure(go.Scatter(x=hist.month, y=hist.ending_aum, mode="lines", line=dict(color=BLUE)))
fig.update_layout(height=280, margin=dict(t=10, b=10), yaxis_title="Ending AUM ($)",
                  title=f"{pick}: ending AUM by month, all years (tier and region filters applied)")
st.plotly_chart(fig, width="stretch")

book = ccur[(ccur.advisor_id == row.advisor_id) & (ccur.month == ccur.month.max())]
top = book.nlargest(10, "aum")[["client", "client_tier", "aum"]]
st.markdown(f"**Top {len(top)} clients of {pick}** (last month of {year})")
st.dataframe(top, hide_index=True, width="stretch", column_config={
    "client": "Client", "client_tier": "Tier", "aum": st.column_config.NumberColumn("AUM", format="dollar")})

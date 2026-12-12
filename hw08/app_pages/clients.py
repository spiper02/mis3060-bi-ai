"""Client Explorer: the largest relationships, concentration, and a single-client view."""

import plotly.graph_objects as go
import streamlit as st

from app_pages.common import BLUE, current_frames, filter_label, filters
from wildcat import data, metrics as mt

st.title("Client Explorer")
st.caption(filter_label())

year, tiers, regions = filters()
cur, prev, ccur = current_frames()
last = ccur[ccur.month == ccur.month.max()]

c1, c2, c3 = st.columns(3)
c1.metric("Ending clients", f"{mt.ending_clients(cur):,}")
c2.metric("Average AUM per client", mt.money(mt.avg_aum_per_client(cur)))
c3.metric("Top 10 client share", mt.pct(mt.top10_client_share(ccur)),
          help="AUM of the 10 largest clients ÷ Ending AUM, both on the last month of the year")

st.subheader(f"Largest clients, {ccur.month.max():%B %Y} snapshot")
n = st.slider("How many clients", 5, 50, 10, step=5, key="top_n")
top = last.nlargest(n, "aum")[["client_id", "client", "client_tier", "advisor", "region", "aum", "active_alpha_ytd"]]
st.dataframe(top, hide_index=True, width="stretch", column_config={
    "client_id": "ID", "client": "Client", "client_tier": "Tier", "advisor": "Advisor", "region": "Region",
    "aum": st.column_config.ProgressColumn("AUM", format="dollar", min_value=0, max_value=float(top.aum.max())),
    "active_alpha_ytd": st.column_config.NumberColumn("Alpha YTD", format="percent")})
st.download_button("Download (CSV)", top.to_csv(index=False), f"top_clients_{year}.csv", "text/csv")

st.divider()
st.subheader("Look up a client")
query = st.text_input("Name or client ID", key="client_query", placeholder="e.g. Shelton or 1")
if query.strip():
    hits = data.search_clients(ccur, query)        # plain-text search over the whole selected year
    if hits.empty:
        st.info(f"No client matches that search in {year} for the current tier and region filters.")
    else:
        options = {f"{r.client} (ID {r.client_id}, {r.client_tier})": r.client_id for r in hits.itertuples()}
        label = st.selectbox(f"{len(hits)} match(es)", list(options), key="client_pick")
        cid = options[label]
        r = hits[hits.client_id == cid].iloc[0]
        a, b, c = st.columns(3)
        a.metric(f"AUM ({r.month:%b %Y})", mt.money(r.aum))
        b.metric("Advisor", r.advisor)
        b.caption(f"Region: {r.region}")
        c.metric("Alpha YTD", mt.pct(r.active_alpha_ytd, 2))
        if r.is_return_suspect == 1:
            c.caption("⚠️ Return flagged as suspect in the data")
        # Client history: all years (a client's tier and advisor do not change in this data)
        hist = st.session_state["clients"]
        hist = hist[hist.client_id == cid].sort_values("month")
        fig = go.Figure(go.Scatter(x=hist.month, y=hist.aum, mode="lines", line=dict(color=BLUE)))
        fig.update_layout(height=260, margin=dict(t=30, b=10), yaxis_title="AUM ($)",
                          title=f"{r.client}: AUM by month, all years")
        st.plotly_chart(fig, width="stretch")

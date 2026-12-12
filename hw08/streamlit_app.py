"""Wildcat Capital Insights: entry point.

Loads the data once (cached), draws the shared sidebar filters, and runs the page
the reader picks. Widgets use key= so every page reads the same filters from
st.session_state.  Run:  streamlit run streamlit_app.py
"""

import streamlit as st

from app_pages.common import load_data

st.set_page_config(page_title="Wildcat Capital Insights", page_icon="📈", layout="wide")

monthly, clients = load_data()
st.session_state["monthly"], st.session_state["clients"] = monthly, clients

years = sorted(monthly.year.unique())
tiers = [t for t in ["Retail", "HNW", "UHNW"] if t in set(monthly.client_tier)]
regions = sorted(monthly.region.dropna().unique())

with st.sidebar:
    st.header("Filters")
    st.selectbox("Year", years, index=len(years) - 1, key="year")
    st.multiselect("Client tier", tiers, default=tiers, key="tiers")
    st.multiselect("Advisor region", regions, default=regions, key="regions")
    st.caption("Year sets the KPIs and tables; tier and region filters also apply to the trend charts. "
               "The About page and the executive summary are static. Synthetic Wildcat Capital data.")

pg = st.navigation([
    st.Page("app_pages/overview.py", title="Growth Overview", icon="📈", default=True),
    st.Page("app_pages/advisors.py", title="Advisor Explorer", icon="🧑‍💼"),
    st.Page("app_pages/clients.py", title="Client Explorer", icon="🔎"),
    st.Page("app_pages/about.py", title="About & Definitions", icon="ℹ️"),
])
pg.run()

"""Helpers shared by every page: cached loading, filtered frames, empty states, labels."""

import streamlit as st

from wildcat import data, metrics as mt

BLUE, NAVY, ORANGE, GREY = "#118DFF", "#12239E", "#E66C37", "#C8C8C8"


@st.cache_data(show_spinner="Loading Wildcat data…")
def load_data():
    """Read the CSVs and aggregate once per session; later reruns reuse the cache."""
    return data.load()


def filters():
    """Current sidebar selections (year, tiers, regions)."""
    ss = st.session_state
    return ss["year"], list(ss["tiers"]), list(ss["regions"])


def filter_label():
    year, tiers, regions = filters()
    m = st.session_state["monthly"]
    t = "All tiers" if set(tiers) == set(m.client_tier.unique()) else ", ".join(tiers) or "no tier"
    r = "All regions" if set(regions) == set(m.region.dropna().unique()) else ", ".join(regions) or "no region"
    return f"Year: {year} · {t} · {r}"


def current_frames():
    """(monthly for the year, monthly for the prior year, clients for the year), all filtered.
    Stops the page with a warning when the selection leaves no data."""
    year, tiers, regions = filters()
    if not tiers or not regions:
        st.warning("Select at least one client tier and one region in the sidebar.")
        st.stop()
    m, c = st.session_state["monthly"], st.session_state["clients"]
    cur = data.apply_filters(m, year, tiers, regions)
    prev = data.apply_filters(m, year - 1, tiers, regions)
    ccur = data.apply_filters(c, year, tiers, regions)
    if cur.empty or cur.ending_aum.sum() == 0:
        st.warning("No data for this selection. Try another year, tier or region.")
        st.stop()
    return cur, prev, ccur


def delta_text(value, fmt=mt.pct, label="vs. prior year"):
    """Text for st.metric's delta; None hides the arrow when there is no prior year."""
    return None if value is None or value != value else f"{fmt(value)} {label}"

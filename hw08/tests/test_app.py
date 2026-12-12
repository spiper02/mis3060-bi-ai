"""Smoke tests: every page runs without an exception, and the overview shows the verified 2024 KPIs."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "streamlit_app.py")


@pytest.fixture
def at():
    a = AppTest.from_file(APP, default_timeout=120)
    a.run()
    assert not a.exception
    return a


def test_overview_kpis_2024(at):
    values = {mtr.label: mtr.value for mtr in at.metric}
    assert values["Ending AUM"] == "$12.73B"
    assert values["Net flows"] == "$77.5M"
    assert values["Market change"] == "$2.01B"
    assert values["Organic growth rate"] == "0.73%"


def test_hnw_filter(at):
    at.sidebar.multiselect(key="tiers").set_value(["HNW"]).run()
    assert not at.exception
    values = {mtr.label: mtr.value for mtr in at.metric}
    assert values["Ending AUM"] == "$2.55B"


def test_first_year_and_empty_states(at):
    at.sidebar.selectbox(key="year").set_value(2020).run()
    assert not at.exception and at.info                 # "first year" message, no crash
    at.sidebar.multiselect(key="regions").set_value([]).run()
    assert not at.exception and at.warning              # "select at least one" message


@pytest.mark.parametrize("page", ["app_pages/advisors.py", "app_pages/clients.py", "app_pages/about.py"])
def test_other_pages_run(at, page):
    at.switch_page(page).run()
    assert not at.exception


def test_client_search_special_characters(at):
    at.switch_page("app_pages/clients.py").run()
    at.text_input(key="client_query").input("(").run()
    assert not at.exception and at.info

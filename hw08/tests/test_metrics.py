"""KPI functions vs. the values reconciled (pandas = Power BI) in Assignments 6 and 7.
Expected numbers come from hw06/reports/pandas_values.csv and hw07/reports/pandas_values.csv,
not from the app. Run from hw08/:  pytest -q"""

import math

import pytest

from wildcat import data, metrics as mt

CENT = dict(abs=0.01)
RATE = dict(abs=1e-6)


def test_table_shapes(m, c):
    assert len(m) == 4500                         # 60 months x 3 tiers x 25 advisors
    assert not m.duplicated(["month", "client_tier", "advisor_id"]).any()
    assert len(c) == 129547                       # one row per client-month snapshot
    assert m.isna().sum().sum() == 0


def test_ending_aum_is_last_month_not_sum(m):
    y = data.apply_filters(m, 2024)
    assert mt.ending_aum(y) == pytest.approx(12_729_572_078.86, **CENT)
    assert y.ending_aum.sum() > 10 * mt.ending_aum(y)                  # the trap, documented
    assert mt.ending_aum(m) == pytest.approx(12_729_572_078.86, **CENT)  # all years -> last month too
    assert m.ending_aum.sum() == pytest.approx(566_681_084_542.48, **CENT)  # HW6 "naive SUM"


def test_firm_all_years_hw6(m, c):
    assert mt.ending_clients(m) == 2325
    assert mt.avg_aum_per_client(m) == pytest.approx(5_475_084.765, abs=0.001)
    assert mt.total_fees(m) == pytest.approx(204_675_583.12, **CENT)
    assert mt.net_flows(m) == pytest.approx(327_439_026.62, **CENT)
    assert mt.fee_yield_bps(m) == pytest.approx(43.342, abs=0.001)
    assert mt.aum_weighted_alpha(m) == pytest.approx(0.014480, abs=1e-6)
    assert mt.alpha_signal(mt.aum_weighted_alpha(m)) == "In line"
    assert mt.top10_client_share(c) == pytest.approx(0.061589, abs=1e-6)


def test_year_2024_hw6(m):
    y = data.apply_filters(m, 2024)
    ly = data.apply_filters(m, 2023)
    assert mt.ending_aum(ly) == pytest.approx(10_644_971_737.00, **CENT)
    assert mt.yoy(mt.ending_aum(y), mt.ending_aum(ly)) == pytest.approx(0.195830, abs=1e-6)
    assert mt.fee_yield_bps(y) == pytest.approx(43.154, abs=0.001)
    assert mt.total_fees(y) == pytest.approx(48_700_000, abs=50_000)    # ICE 12 card: $48.7M


def test_growth_split_2024_hw7(m):
    g = mt.growth_split(m, 2024)
    assert g["net_flows"] == pytest.approx(77_513_055.26, **CENT)
    assert g["market_change"] == pytest.approx(2_007_087_286.60, **CENT)
    assert g["organic_growth"] == pytest.approx(0.007282, abs=1e-6)
    assert g["ending_aum"] - g["ending_aum_ly"] == pytest.approx(g["net_flows"] + g["market_change"], **CENT)


@pytest.mark.parametrize("tier, flows, market", [
    ("HNW", 25_227_406.26, 393_139_597.65),
    ("Retail", 44_184_047.61, 41_472_801.61),
    ("UHNW", 8_101_601.39, 1_572_474_887.34),
])
def test_split_by_tier_hw7(m, tier, flows, market):
    g = mt.growth_split(m, 2024, tiers=[tier])
    assert g["net_flows"] == pytest.approx(flows, **CENT)
    assert g["market_change"] == pytest.approx(market, **CENT)


@pytest.mark.parametrize("region, flows, market", [
    ("Mid-Atlantic", 22_187_226.96, 598_795_967.58),
    ("Midwest", 1_799_229.70, 58_661_621.61),
    ("Northeast", 32_200_393.44, 703_081_496.10),
    ("Southeast", 16_770_096.18, 479_273_300.29),
    ("West", 4_556_108.98, 167_274_901.02),
])
def test_split_by_region_hw7(m, region, flows, market):
    g = mt.growth_split(m, 2024, regions=[region])
    assert g["net_flows"] == pytest.approx(flows, **CENT)
    assert g["market_change"] == pytest.approx(market, **CENT)


def test_split_by_sums_to_firm(m):
    s = mt.split_by(m, 2024, "region")
    g = mt.growth_split(m, 2024)
    assert s.market_change.sum() == pytest.approx(g["market_change"], abs=0.05)


def test_hnw_page2_cards_hw7(m, c):
    h = data.apply_filters(m, 2024, ["HNW"])
    assert mt.ending_aum(h) == pytest.approx(2_548_521_154.33, **CENT)
    assert mt.ending_clients(h) == 687
    assert mt.avg_aum_per_client(h) == pytest.approx(3_709_637.779, abs=0.001)
    assert mt.fee_yield_bps(h) == pytest.approx(61.3857, abs=0.0001)
    assert mt.aum_weighted_alpha(h) == pytest.approx(0.013988, abs=1e-6)
    assert mt.top10_client_share(data.apply_filters(c, 2024, ["HNW"])) == pytest.approx(0.031397, abs=1e-6)


def test_first_year_has_no_split(m):
    g = mt.growth_split(m, 2020)
    assert math.isnan(g["ending_aum_ly"]) and math.isnan(g["market_change"]) and math.isnan(g["aum_yoy"])


def test_empty_selection_is_blank_not_zero(m, c):
    e = data.apply_filters(m, 2024, tiers=[])
    assert e.empty
    assert math.isnan(mt.ending_aum(e)) and math.isnan(mt.net_flows(e)) and math.isnan(mt.fee_yield_bps(e))
    assert math.isnan(mt.top10_client_share(data.apply_filters(c, 2024, tiers=[])))


def test_alpha_signal_thresholds():
    assert mt.alpha_signal(0.02) == "Outperforming"
    assert mt.alpha_signal(-0.02) == "Lagging"
    assert mt.alpha_signal(0.0199) == "In line"
    assert mt.alpha_signal(float("nan")) == ""


def test_money_format():
    assert mt.money(12_729_572_078.86) == "$12.73B"
    assert mt.money(77_513_055.26) == "$77.5M"
    assert mt.money(-512_000) == "-$512K"
    assert mt.money(float("nan")) == "–"


def test_split_by_tier_and_firm_2024_alpha_top10(m, c):
    s = mt.split_by(m, 2024, "client_tier").set_index("client_tier")
    assert s.loc["UHNW", "market_change"] == pytest.approx(1_572_474_887.34, **CENT)
    y = data.apply_filters(m, 2024)
    assert mt.aum_weighted_alpha(y) == pytest.approx(0.014480, abs=1e-6)          # same last month as all years
    assert mt.top10_client_share(data.apply_filters(c, 2024)) == pytest.approx(0.061589, abs=1e-6)


def test_yoy_with_zero_or_missing_prior():
    assert math.isnan(mt.yoy(100.0, 0.0)) and math.isnan(mt.yoy(100.0, float("nan")))


def test_advisor_table_2024(m):
    t = mt.advisor_table(data.apply_filters(m, 2024), data.apply_filters(m, 2023))
    assert len(t) == 25
    assert t.ending_aum.sum() == pytest.approx(12_729_572_078.86, abs=0.05)   # advisors partition the firm
    top = t.iloc[0]
    assert top.advisor == "Jeffery Wagner"                                    # ICE 12 checkpoint
    assert top.ending_aum == pytest.approx(903_536_243, abs=1)                # ICE 12: $903.54M
    assert top.clients == 95


def test_client_search_is_plain_text(c):
    year = data.apply_filters(c, 2024)
    assert data.search_clients(year, "(").empty                               # no regex error
    assert data.search_clients(year, ".").empty                               # "." is not a wildcard
    hit = data.search_clients(year, "1")
    assert list(hit.client_id) == [1]
    assert hit.client_id.is_unique and not data.search_clients(year, "smith").client_id.duplicated().any()


def test_formatters():
    assert mt.pct(0.19583) == "19.6%" and mt.pct(float("nan")) == "–"
    assert mt.bps(43.154) == "43.2 bps" and mt.bps(float("nan")) == "–"

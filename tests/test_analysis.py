import math
import pytest
from commalaga.analysis import (
    capital_flows,
    compare_days,
    csv_bytes,
    hourly_profile,
    municipal_metrics,
    select_days,
)

CALENDAR = {
    "2023-03-01": "Laborable",
    "2023-03-02": "Laborable",
    "2023-03-05": "Festivo / domingo",
}


def test_dependency_uses_external_destinations_and_excludes_intra(
    sample_flows, sample_zones
):
    work = select_days(sample_flows, CALENDAR, "Laborable")
    row = (
        municipal_metrics(work, sample_zones, "29067").set_index("zone_id").loc["29001"]
    )
    assert row.outbound == 100
    assert row.to_capital == 10
    assert row.dependency_pct == 10  # No 100 %, ni 20 %, ni 20/700.


def test_missing_denominators_are_not_zero(sample_flows, sample_zones):
    m = municipal_metrics(sample_flows, sample_zones, "29067").set_index("zone_id")
    assert math.isnan(m.loc["29002", "dependency_pct"])
    assert math.isnan(m.loc["29067", "dependency_pct"])
    with pytest.raises(ValueError):
        municipal_metrics(sample_flows.iloc[:0], sample_zones, "29067")


def test_comparison_divides_by_observed_days(sample_flows, sample_zones):
    c = compare_days(sample_flows, sample_zones, "29067", CALENDAR).set_index("zone_id")
    assert c.loc["29001", "to_capital_work"] == 10
    assert c.loc["29001", "to_capital_holiday"] == 5
    assert c.loc["29001", "change_pct"] == -50
    assert math.isnan(c.loc["29002", "change_pct"])


def test_hourly_profiles_and_exports(sample_flows):
    selected = select_days(sample_flows, CALENDAR, "Laborable")
    rank = capital_flows(selected, "29067")
    assert rank.iloc[0].trips == 10
    hours = hourly_profile(selected, "29067")
    assert len(hours) == 24 and hours.trips.sum() == 10
    assert hours.loc[hours.hour == 8, "trips"].iloc[0] == 10
    assert csv_bytes(rank).startswith(b"\xef\xbb\xbf")

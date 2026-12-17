"""Evita invertir laborables y domingos al reordenar el calendario."""

from commalaga.analysis import compare_days


def test_calendar_order_does_not_change_results(sample_flows, sample_zones):
    calendar = {
        "2023-03-05": "Festivo / domingo",
        "2023-03-01": "Laborable",
        "2023-03-02": "Laborable",
    }
    result = compare_days(sample_flows, sample_zones, "29067", calendar)
    row = result.set_index("zone_id").loc["29001"]
    assert row.to_capital_work == 10
    assert row.to_capital_holiday == 5
    assert row.change_pct == -50

import pytest
from commalaga.analysis import capital_flows
from commalaga.visualization import flow_map, style_chart


def test_map_has_real_outline_flow_and_capital(sample_flows, sample_zones):
    fig = flow_map(sample_zones, capital_flows(sample_flows, "29067"), "29067")
    assert len(fig.data) == 3 and len(fig.layout.annotations) == 1
    assert fig.layout.yaxis.scaleanchor == "x"
    assert style_chart(fig).layout.height == 360
    with pytest.raises(ValueError):
        flow_map(sample_zones, capital_flows(sample_flows, "29067"), "99999")


def test_empty_map_selection_still_shows_territory(sample_flows, sample_zones):
    ranking = capital_flows(sample_flows, "29067").iloc[:0]
    assert len(flow_map(sample_zones, ranking, "29067").data) == 2

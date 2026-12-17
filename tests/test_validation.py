import numpy as np
import pandas as pd
import pytest
from commalaga.validation import validate_flows


def test_valid_contract_preserves_zone_ids(sample_flows):
    f = sample_flows.copy()
    f.loc[0, "origin"] = "29082_AM"
    assert "29082_AM" in validate_flows(f).origin.values


@pytest.mark.parametrize(
    "column,value",
    [
        ("hour", 24),
        ("hour", 1.5),
        ("trips", -1),
        ("trip_km", np.inf),
        ("trips", "mal"),
        ("origin", ""),
        ("date", "2023-99-99"),
    ],
)
def test_rejects_bad_values(sample_flows, column, value):
    f = sample_flows.astype(object)
    f.loc[0, column] = value
    with pytest.raises(ValueError):
        validate_flows(f)


def test_empty_null_duplicates_and_missing_columns(sample_flows):
    f = sample_flows.copy()
    f.loc[0, "trips"] = np.nan
    for bad in [
        f,
        sample_flows.iloc[:0],
        sample_flows.drop(columns="trips"),
        pd.concat([sample_flows, sample_flows.iloc[[0]]]),
    ]:
        with pytest.raises(ValueError):
            validate_flows(bad)

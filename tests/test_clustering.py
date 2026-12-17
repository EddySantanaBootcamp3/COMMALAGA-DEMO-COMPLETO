import numpy as np
import pandas as pd
import pytest
from commalaga.clustering import FEATURES, build_features, cluster_profiles


def test_features_exclude_capital_and_unobserved(sample_flows, sample_zones):
    from commalaga.analysis import compare_days

    c = compare_days(
        sample_flows,
        sample_zones,
        "29067",
        {
            "2023-03-01": "Laborable",
            "2023-03-02": "Laborable",
            "2023-03-05": "Festivo / domingo",
        },
    )
    f = build_features(c, "29067")
    assert f.zone_id.tolist() == ["29001"]
    assert np.isfinite(f[FEATURES]).all().all()


def test_two_real_patterns_are_recovered_and_seeded():
    # Datos sintéticos solo para un test, nunca para el análisis presentado.
    rng = np.random.default_rng(42)
    x = np.vstack([rng.normal(-3, 0.1, (10, 4)), rng.normal(3, 0.1, (10, 4))])
    f = pd.DataFrame(x, columns=FEATURES)
    f["zone_id"] = [str(i) for i in range(20)]
    result, scores = cluster_profiles(f)
    assert len(result) == 20 and len(scores) == 8
    assert scores.iloc[0].silhouette > 0.9
    assert scores.iloc[0].k == 2
    assert result.iloc[:10].cluster.nunique() == 1
    assert result.iloc[10:].cluster.nunique() == 1
    assert result.iloc[0].cluster != result.iloc[-1].cluster


def test_insufficient_or_constant_profiles():
    for n in [2, 8]:
        with pytest.raises(ValueError):
            cluster_profiles(pd.DataFrame(np.ones((n, 4)), columns=FEATURES))

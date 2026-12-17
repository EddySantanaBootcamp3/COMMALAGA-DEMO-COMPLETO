"""Datos pequeños, independientes de Internet y distintos de la instantánea real."""

import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import Polygon


@pytest.fixture
def sample_flows():
    # 29001 tiene un destino exterior: debe entrar en el denominador.
    rows = [
        ["2023-03-01", "29001", "29067", 8, 20, 200],
        ["2023-03-01", "29001", "28079", 9, 80, 800],
        ["2023-03-01", "29001", "29001", 10, 500, 500],
        ["2023-03-01", "29067", "29001", 17, 10, 100],
        ["2023-03-02", "29001", "29067", 8, 0, 0],
        ["2023-03-02", "29001", "28079", 9, 100, 1000],
        ["2023-03-05", "29001", "29067", 8, 5, 50],
        ["2023-03-05", "29001", "28079", 9, 45, 450],
        ["2023-03-05", "29067", "29001", 17, 5, 50],
    ]
    return pd.DataFrame(
        rows, columns=["date", "origin", "destination", "hour", "trips", "trip_km"]
    )


@pytest.fixture
def sample_zones():
    rows = [
        ("29001", "Zona A", "Málaga"),
        ("29067", "Málaga", "Málaga"),
        ("29002", "Zona sin viajes", "Málaga"),
    ]
    return gpd.GeoDataFrame(
        rows,
        columns=["zone_id", "name", "province"],
        geometry=[
            Polygon(
                [
                    (-4 + i * 0.01, 36),
                    (-3.995 + i * 0.01, 36),
                    (-3.995 + i * 0.01, 36.005),
                    (-4 + i * 0.01, 36.005),
                ]
            )
            for i in range(3)
        ],
        crs=4326,
    )

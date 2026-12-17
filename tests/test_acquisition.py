import gzip
import json
import os
from pathlib import Path
from unittest.mock import MagicMock
import geopandas as gpd
import pandas as pd
import pytest
import requests
from shapely.geometry import Polygon
from commalaga import acquisition as a


def test_aggregation_sums_segments_and_keeps_external_destinations(tmp_path):
    p = tmp_path / "raw.csv.gz"
    with gzip.open(p, "wt") as f:
        f.write(
            "fecha|periodo|origen|destino|viajes|viajes_km\n20230301|08|29001|28079|1.5|10\n20230301|08|29001|28079|2.5|20\n20230301|08|01001|01002|100|100\n"
        )
    out = a.aggregate_raw(p)
    assert len(out) == 1 and out.trips.iloc[0] == 4 and out.trip_km.iloc[0] == 30
    assert out.destination.iloc[0] == "28079"
    with pytest.raises(ValueError):
        a.aggregate_raw(p, prefixes=["29 OR 1=1"])


def test_download_cache_offline_error_and_atomic_write(tmp_path, monkeypatch):
    p = tmp_path / "file"
    p.write_bytes(b"old")
    assert a.download("https://example.test", p, offline=True)["sha256"] == a.sha256(p)
    assert a.download("https://example.test", p)["status"] == "cache_fresh"
    with pytest.raises(FileNotFoundError):
        a.download("https://example.test", tmp_path / "absent", offline=True)
    os.utime(p, (0, 0))
    session = MagicMock()
    session.get.side_effect = requests.ConnectionError("offline")
    monkeypatch.setattr(a.requests, "Session", lambda: session)
    assert a.download("https://example.test", p)["status"] == "cache_stale"
    assert p.read_bytes() == b"old"
    with pytest.raises(requests.ConnectionError):
        a.download("https://example.test", tmp_path / "absent")
    session.get.side_effect = None
    response = session.get.return_value.__enter__.return_value
    response.iter_content.return_value = iter([b"new"])
    assert a.download("https://example.test", p)["status"] == "downloaded"
    assert p.read_bytes() == b"new"
    response.iter_content.return_value = iter([])
    assert (
        a.download("https://example.test", p, max_age_hours=0)["status"]
        == "cache_stale"
    )


def write_geography(folder):
    shapes = [
        Polygon([(0, 0), (1, 0), (1, 1), (0, 1)]),
        Polygon([(1, 0), (2, 0), (2, 1), (1, 1)]),
    ]
    g = gpd.GeoDataFrame(
        {
            "cod_mun": ["29001", "29002"],
            "nombre": ["A", "B"],
            "provincia": ["Málaga", "Málaga"],
        },
        geometry=shapes,
        crs=4326,
    )
    g.to_file(folder / "dera.geojson", driver="GeoJSON")
    (folder / "relation.csv").write_text(
        "municipio_ine|municipio_mitma\n29001|29001_AM\n29002|29001_AM\n"
    )
    (folder / "names.csv").write_text("ID|name\n29001_AM|A y B\n")


def test_geography_dissolves_official_groups(tmp_path):
    write_geography(tmp_path)
    zones, report = a.prepare_geography(
        tmp_path / "dera.geojson", tmp_path / "relation.csv", tmp_path / "names.csv"
    )
    assert len(zones) == 1 and zones.municipality_count.iloc[0] == 2
    assert zones.members.iloc[0] == "A, B"
    assert report["unmapped"] == []
    (tmp_path / "names.csv").write_text("ID|name\n29099|Wrong\n")
    with pytest.raises(ValueError):
        a.prepare_geography(
            tmp_path / "dera.geojson", tmp_path / "relation.csv", tmp_path / "names.csv"
        )


def test_ambiguous_relation_is_rejected(tmp_path):
    write_geography(tmp_path)
    with (tmp_path / "relation.csv").open("a") as f:
        f.write("29001|29002\n")
    with pytest.raises(ValueError):
        a.prepare_geography(
            tmp_path / "dera.geojson", tmp_path / "relation.csv", tmp_path / "names.csv"
        )


def test_pipeline_manifest_and_hashes_offline(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    write_geography(raw)
    for date in ["20230301", "20230305"]:
        with gzip.open(raw / (date + ".csv.gz"), "wt") as f:
            f.write(
                f"fecha|periodo|origen|destino|viajes|viajes_km\n{date}|08|29001_AM|29067|12.5|35\n"
            )
    calendar = {"2023-03-01": "Laborable", "2023-03-05": "Festivo / domingo"}
    manifest = a.run_pipeline(raw, tmp_path / "out", calendar, offline=True)
    assert manifest["rows"] == 2 and manifest["is_synthetic"] is False
    assert manifest["outputs"]["flows.csv.gz"] == a.sha256(
        tmp_path / "out/flows.csv.gz"
    )
    assert "29067" in manifest["unmapped_flow_zones"]
    assert (
        json.loads((tmp_path / "out/manifest.json").read_text())["calendar"] == calendar
    )
    assert "2023-03/20230301" in a.official_od_url("2023-03-01")
    # Un archivo con fecha discordante debe fallar, sin producir una entrega engañosa.
    with gzip.open(raw / "20230305.csv.gz", "wt") as f:
        f.write(
            "fecha|periodo|origen|destino|viajes|viajes_km\n20230301|08|29001_AM|29067|1|1\n"
        )
    with pytest.raises(ValueError):
        a.run_pipeline(raw, tmp_path / "bad", calendar, offline=True)

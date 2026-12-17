"""Descarga verificable, lectura por SQL y cruce territorial oficial.

Los ficheros nacionales son grandes. DuckDB los lee sin cargar todas sus filas
en un DataFrame; solo se conservan flujos relacionados con las dos provincias.
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import time

import duckdb
import geopandas as gpd
import pandas as pd
import requests
from shapely import make_valid

from .validation import validate_flows

BASE = "https://movilidad-opendata.mitma.es"
DERA = "https://www.ideandalucia.es/services/DERA_g13_limites_administrativos/wfs"
LAYER = "DERA_g13_limites_administrativos:g13_01_TerminoMunicipal"


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def download(url, target, *, offline=False, max_age_hours=24):
    """Reutiliza la caché; nunca sustituye un archivo válido por una descarga rota.

    Devuelve procedencia y estado explícitos. Si falla la red, una copia previa
    se puede usar, pero se marca como cache_stale para que no parezca actual.
    """
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    exists = target.is_file() and target.stat().st_size > 0
    fresh = exists and time.time() - target.stat().st_mtime < max_age_hours * 3600
    status = "cache_offline" if offline else "cache_fresh"
    if offline and not exists:
        raise FileNotFoundError(f"No hay copia local: {target.name}")
    if not offline and not fresh:
        partial = target.with_suffix(target.suffix + ".part")
        session = requests.Session()
        # Reintentos acotados solo en descargas GET idempotentes.
        retry = requests.adapters.Retry(
            total=2, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504]
        )
        session.mount("https://", requests.adapters.HTTPAdapter(max_retries=retry))
        try:
            with session.get(url, stream=True, timeout=(15, 120)) as response:
                response.raise_for_status()
                with partial.open("wb") as handle:
                    for block in response.iter_content(1024 * 1024):
                        handle.write(block)
            if partial.stat().st_size == 0:
                raise ValueError("La descarga está vacía.")
            partial.replace(target)
            status = "downloaded"
        except (requests.RequestException, ValueError):
            partial.unlink(missing_ok=True)
            if not exists:
                raise
            status = "cache_stale"
        finally:
            session.close()
    return {
        "file": target.name,
        "url": url,
        "status": status,
        "bytes": target.stat().st_size,
        "sha256": sha256(target),
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }


def official_od_url(date):
    parsed = pd.to_datetime(date, format="%Y-%m-%d", errors="raise")
    return f"{BASE}/estudios_basicos/por-municipios/viajes/ficheros-diarios/{parsed:%Y-%m}/{parsed:%Y%m%d}_Viajes_municipios.csv.gz"


def aggregate_raw(path, prefixes=("29", "41")):
    """Suma segmentos demográficos y de actividad sin eliminar filas legítimas.

    Se conservan destinos de fuera de la provincia para calcular el denominador
    de dependencia. El sufijo _AM se mantiene: quitarlo falsearía la unidad.
    """
    if not prefixes or any(not p.isdigit() or len(p) != 2 for p in prefixes):
        raise ValueError("Los prefijos provinciales deben tener dos cifras.")
    terms = " OR ".join(
        [f"starts_with(origen, '{p}') OR starts_with(destino, '{p}')" for p in prefixes]
    )
    with duckdb.connect() as connection:
        connection.execute("SET threads=2")
        connection.execute("SET memory_limit='1GB'")
        # La ruta es un parámetro: no se interpola en el SQL.
        query = f"""
            SELECT substr(fecha,1,4)||'-'||substr(fecha,5,2)||'-'||substr(fecha,7,2) AS date,
                   origen AS origin, destino AS destination,
                   CAST(periodo AS INTEGER) AS hour,
                   SUM(CAST(viajes AS DOUBLE)) AS trips,
                   SUM(CAST(viajes_km AS DOUBLE)) AS trip_km
            FROM read_csv(?, delim='|', header=true, all_varchar=true)
            WHERE {terms}
            GROUP BY fecha, origen, destino, periodo
        """
        frame = connection.execute(query, [str(path)]).df()
    return validate_flows(frame)


def prepare_geography(dera_path, relation_path, names_path):
    """Une INE→zona MITMA y disuelve los polígonos de municipios agrupados."""
    municipalities = gpd.read_file(dera_path).to_crs(25830)
    municipalities = municipalities[
        municipalities.cod_mun.str[:2].isin(["29", "41"])
    ].copy()
    if municipalities.empty or municipalities.cod_mun.duplicated().any():
        raise ValueError("Cartografía vacía o códigos INE repetidos.")
    relation = pd.read_csv(relation_path, sep="|", dtype=str)
    relation = relation[["municipio_ine", "municipio_mitma"]].drop_duplicates()
    relation = relation[relation.municipio_ine.isin(municipalities.cod_mun)]
    if relation.municipio_ine.duplicated().any():
        raise ValueError("Un municipio se vincula a varias zonas MITMA.")
    joined = municipalities.merge(
        relation,
        left_on="cod_mun",
        right_on="municipio_ine",
        how="left",
        validate="one_to_one",
    )
    unmapped = joined.loc[joined.municipio_mitma.isna(), ["cod_mun", "nombre"]].to_dict(
        "records"
    )
    joined = joined.dropna(subset=["municipio_mitma"]).copy()
    joined["geometry"] = joined.geometry.map(make_valid)
    # 100 m en EPSG:25830: simplificación para visualización, no límite legal.
    joined["geometry"] = joined.geometry.simplify(100, preserve_topology=True)
    zones = joined.dissolve(
        by="municipio_mitma", aggfunc={"provincia": "first"}
    ).reset_index()
    zones = zones.rename(
        columns={"municipio_mitma": "zone_id", "provincia": "province"}
    )
    labels = pd.read_csv(names_path, sep="|", dtype=str)[["ID", "name"]]
    zones = zones.merge(
        labels, left_on="zone_id", right_on="ID", how="left", validate="one_to_one"
    ).drop(columns="ID")
    if zones.name.isna().any():
        raise ValueError("Faltan nombres oficiales de zonas MITMA.")
    zones["members"] = zones.zone_id.map(
        joined.groupby("municipio_mitma").nombre.apply(lambda v: ", ".join(sorted(v)))
    )
    zones["municipality_count"] = zones.zone_id.map(
        joined.groupby("municipio_mitma").size()
    )
    # Punto interior representativo: evita centrar flujos fuera de polígonos cóncavos.
    points = zones.representative_point().to_crs(4326)
    zones["lon"], zones["lat"] = points.x, points.y
    return zones.to_crs(4326), {
        "municipalities": len(municipalities),
        "zones": len(zones),
        "unmapped": unmapped,
    }


def run_pipeline(raw_dir, output_dir, calendar, *, offline=False):
    """Genera una instantánea pequeña y un manifiesto con hashes de las fuentes."""
    raw_dir, output_dir = Path(raw_dir), Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    records, pieces = [], []
    geography_url = (
        requests.Request(
            "GET",
            DERA,
            params={
                "service": "WFS",
                "version": "2.0.0",
                "request": "GetFeature",
                "typeNames": LAYER,
                "outputFormat": "application/json",
                "srsName": "EPSG:4326",
                "CQL_FILTER": "provincia IN ('Málaga','Sevilla')",
            },
        )
        .prepare()
        .url
    )
    resources = {
        "dera.geojson": geography_url,
        "relation.csv": BASE + "/zonificacion/relacion_ine_zonificacionMitma.csv",
        "names.csv": BASE
        + "/zonificacion/zonificacion_municipios/nombres_municipios.csv",
    }
    for name, url in resources.items():
        records.append(download(url, raw_dir / name, offline=offline))
    zones, geography_report = prepare_geography(
        raw_dir / "dera.geojson", raw_dir / "relation.csv", raw_dir / "names.csv"
    )
    for date in calendar:
        target = raw_dir / (date.replace("-", "") + ".csv.gz")
        records.append(download(official_od_url(date), target, offline=offline))
        daily = aggregate_raw(target)
        if set(daily.date) != {date}:
            raise ValueError(f"El archivo no corresponde a la fecha solicitada: {date}")
        pieces.append(daily)
    flows = validate_flows(pd.concat(pieces, ignore_index=True))
    # Reducir tamaño sin perder información numérica apreciable; tres decimales
    # coincide con la precisión publicada por la fuente para los viajes.
    flows.to_csv(
        output_dir / "flows.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
        float_format="%.3f",
    )
    zones.to_file(output_dir / "zones.geojson", driver="GeoJSON")
    source_zones = set(flows.origin) | set(flows.destination)
    missing = sorted(
        z for z in source_zones if z[:2] in {"29", "41"} and z not in set(zones.zone_id)
    )
    manifest = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "calendar": calendar,
        "scope": "Málaga y Sevilla; todos los destinos de las salidas y orígenes de las entradas",
        "sources": records,
        "geography": geography_report,
        "unmapped_flow_zones": missing,
        "rows": len(flows),
        "is_synthetic": False,
        "od_version": "2, antes del cambio metodológico de julio de 2025",
    }
    manifest["outputs"] = {
        p.name: sha256(p)
        for p in [output_dir / "flows.csv.gz", output_dir / "zones.geojson"]
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return manifest

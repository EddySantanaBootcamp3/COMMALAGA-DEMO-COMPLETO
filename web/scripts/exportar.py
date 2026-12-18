"""Exporta indicadores, cartografía y documentos desde la referencia Python."""

import ast, base64, hashlib, html, json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Dentro del repositorio, web/ comparte el motor Python de la carpeta superior.
PROJECT = (
    ROOT.parent
    if (ROOT.parent / "src/commalaga").is_dir()
    else ROOT.parent / "COMMALAGA-DEMO-COMPLETO"
)
sys.path[:0] = [str(ROOT / ".deps"), str(PROJECT / "src"), str(PROJECT)]
import geopandas as gpd
import numpy as np
import pandas as pd
import mistune
from bs4 import BeautifulSoup
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, AgglomerativeClustering
from commalaga.analysis import municipal_metrics, compare_days, select_days
from commalaga.clustering import build_features, FEATURES


def records(frame):
    return json.loads(
        frame.to_json(orient="records", force_ascii=False, double_precision=8)
    )


def joined(value):
    return "".join(value) if isinstance(value, list) else str(value)


def map_zones(frame):
    p = frame.to_crs(25830)
    xmin, ymin, xmax, ymax = p.total_bounds
    scale = min(820 / (xmax - xmin), 510 / (ymax - ymin))
    left = (900 - (xmax - xmin) * scale) / 2
    top = (590 - (ymax - ymin) * scale) / 2

    def xy(x, y):
        return round(left + (x - xmin) * scale, 2), round(
            590 - top - (y - ymin) * scale, 2
        )

    zones = []
    for r in p.itertuples():
        rings = []
        for polygon in (
            list(r.geometry.geoms)
            if r.geometry.geom_type == "MultiPolygon"
            else [r.geometry]
        ):
            if polygon.geom_type != "Polygon":
                continue
            for ring in [polygon.exterior, *polygon.interiors]:
                rings.append(
                    "M"
                    + "L".join(
                        f"{x},{y}" for x, y in [xy(a, b) for a, b in ring.coords]
                    )
                    + "Z"
                )
        point = r.geometry.representative_point()
        x, y = xy(point.x, point.y)
        zones.append(
            dict(
                id=r.zone_id,
                name=r.name,
                members=r.members,
                municipalities=int(r.municipality_count),
                path="".join(rings),
                x=x,
                y=y,
            )
        )
    return zones


def main():
    manifest = json.loads((PROJECT / "data/processed/manifest.json").read_text())
    for name, digest in manifest["outputs"].items():
        assert (
            hashlib.sha256((PROJECT / "data/processed" / name).read_bytes()).hexdigest()
            == digest
        )
    flows = pd.read_csv(
        PROJECT / "data/processed/flows.csv.gz",
        dtype={"origin": str, "destination": str},
    )
    all_zones = gpd.read_file(PROJECT / "data/processed/zones.geojson")
    dates = list(manifest["calendar"])
    data = {
        "calendar": manifest["calendar"],
        "manifest": manifest,
        "provinces": {},
        "summary": json.loads((PROJECT / "informes/resumen.json").read_text()),
        "quality": json.loads((PROJECT / "informes/ci_github.json").read_text()),
        "docs": {},
        "code": [],
        "notebooks": {},
    }
    for key, name, capital in [
        ("malaga", "Málaga", "29067"),
        ("sevilla", "Sevilla", "41091"),
    ]:
        z = all_zones[all_zones.province == name]
        comparison = compare_days(flows, z, capital, manifest["calendar"])
        metrics = {
            short: records(
                municipal_metrics(
                    select_days(flows, manifest["calendar"], label), z, capital
                )
            )
            for short, label in [
                ("work", "Laborable"),
                ("holiday", "Festivo / domingo"),
            ]
        }
        grouped = (
            flows[
                (flows.origin.isin(z.zone_id))
                & (flows.destination == capital)
                & (flows.origin != capital)
            ]
            .groupby(["origin", "date", "hour"])
            .trips.sum()
        )
        hours = {
            code: [
                [round(float(grouped.get((code, date, h), 0)), 6) for h in range(24)]
                for date in dates
            ]
            for code in z.zone_id
        }
        f = build_features(comparison, capital)
        x = StandardScaler().fit_transform(f[FEATURES])
        scores = pd.read_csv(PROJECT / f"informes/{key}_modelos.csv")
        models = []
        for score in records(scores):
            k = int(score["k"])
            m = (
                KMeans(n_clusters=k, n_init=20, random_state=42)
                if score["algorithm"] == "KMeans"
                else AgglomerativeClustering(n_clusters=k)
            )
            labels = m.fit_predict(x) + 1
            models.append(
                {
                    **score,
                    "key": score["algorithm"] + "-" + str(k),
                    "labels": {
                        code: int(label) for code, label in zip(f.zone_id, labels)
                    },
                }
            )
        data["provinces"][key] = {
            "name": name,
            "capital": capital,
            "zones": map_zones(z),
            "metrics": metrics,
            "comparison": records(comparison),
            "hourly": hours,
            "features": records(f),
            "models": models,
        }
        comparison.to_csv(
            ROOT / f"dist/downloads/{key}_comparacion.csv",
            index=False,
            encoding="utf-8-sig",
        )
        for suffix in ["modelos", "segmentos"]:
            shutil.copy2(
                PROJECT / f"informes/{key}_{suffix}.csv",
                ROOT / f"dist/downloads/{key}_{suffix}.csv",
            )
        notebook = json.loads((PROJECT / f"notebooks/{key}_eda.ipynb").read_text())
        parts = []
        md = mistune.create_markdown(escape=True, plugins=["table"])
        for c in notebook["cells"]:
            if c["cell_type"] == "markdown":
                parts.append(md(joined(c["source"])))
                continue
            parts.append(
                "<details><summary>Ver celda de código "
                + str(c.get("execution_count", ""))
                + "</summary><pre><code>"
                + html.escape(joined(c["source"]))
                + "</code></pre></details>"
            )
            for out in c.get("outputs", []):
                assert out["output_type"] != "error"
                d = out.get("data", {})
                if "image/png" in d:
                    parts.append(
                        '<figure><img alt="Figura del EDA ejecutado" src="data:image/png;base64,'
                        + joined(d["image/png"])
                        + '"></figure>'
                    )
                elif "text/html" in d:
                    parts.append(
                        '<div class="table-scroll">' + joined(d["text/html"]) + "</div>"
                    )
                elif "text/plain" in d:
                    parts.append(
                        '<pre class="output">'
                        + html.escape(joined(d["text/plain"]))
                        + "</pre>"
                    )
                elif out["output_type"] == "stream":
                    parts.append(
                        '<pre class="output">'
                        + html.escape(joined(out["text"]))
                        + "</pre>"
                    )
        data["notebooks"][key] = "\n".join(parts)
        shutil.copy2(
            PROJECT / f"notebooks/{key}_eda.ipynb",
            ROOT / f"dist/downloads/{key}_eda.ipynb",
        )
    md = mistune.create_markdown(escape=True, plugins=["table", "task_lists"])
    for name in [
        "fuentes",
        "metodologia",
        "modelo_ml",
        "manual_usuario",
        "manual_diseno",
        "accesibilidad",
        "arquitectura",
        "mapa_archivos",
        "instalacion",
        "uso_ia",
    ]:
        text = (PROJECT / f"docs/{name}.md").read_text()
        data["docs"][name] = {
            "title": text.splitlines()[0].lstrip("# "),
            "html": md(text),
        }
    data["docs"]["diccionario_datos"] = {
        "title": "Diccionario de datos",
        "html": pd.read_csv(PROJECT / "docs/diccionario_datos.csv").to_html(
            index=False, border=0
        ),
    }
    entries = [
        (
            "adquisicion",
            "Descargar y agregar",
            "src/commalaga/acquisition.py",
            "aggregate_raw",
        ),
        (
            "territorio",
            "Unir la cartografía",
            "src/commalaga/acquisition.py",
            "prepare_geography",
        ),
        (
            "dependencia",
            "Calcular la dependencia",
            "src/commalaga/analysis.py",
            "municipal_metrics",
        ),
        ("comparacion", "Comparar días", "src/commalaga/analysis.py", "compare_days"),
        (
            "aprendizaje",
            "Ajustar y comparar ML",
            "src/commalaga/clustering.py",
            "cluster_profiles",
        ),
        (
            "test",
            "Proteger el denominador con una prueba",
            "tests/test_analysis.py",
            "test_dependency_uses_external_destinations_and_excludes_intra",
        ),
    ]
    for slug, title, file, function in entries:
        text = (PROJECT / file).read_text()
        node = next(
            n
            for n in ast.walk(ast.parse(text))
            if isinstance(n, ast.FunctionDef) and n.name == function
        )
        data["code"].append(
            dict(
                id=slug,
                title=title,
                file=file,
                line=node.lineno,
                code="\n".join(text.splitlines()[node.lineno - 1 : node.end_lineno]),
                url=f"https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO/blob/c776aaca1901e081508eec1445ed36658aee1c8f/{file}#L{node.lineno}-L{node.end_lineno}",
            )
        )
    # Las cuatro fotos aprobadas se versionan; la referencia original es opcional.
    reference = (
        ROOT.parent / "sources/reference-live/COMMALAGA-Demo-Graficos-Vivos.html"
    )
    if reference.is_file():
        original = BeautifulSoup(reference.read_text(), "html.parser")
        for index, img in enumerate(original.select(".hero-gallery img")):
            if index >= 2:
                (ROOT / f"dist/assets/hero_{index}.jpg").write_bytes(
                    base64.b64decode(img["src"].split(",", 1)[1])
                )
    for file in ["manifest.json", "zones.geojson"]:
        shutil.copy2(PROJECT / "data/processed" / file, ROOT / "dist/data" / file)
    serialized = json.dumps(
        data, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).replace("</", "<\\/")
    (ROOT / "dist/js/data.js").write_text(
        "window.COMMALAGA={data:" + serialized + "};\n"
    )
    (ROOT / "dist/data/web-data.json").write_text(
        json.dumps(data, ensure_ascii=False, allow_nan=False)
    )
    print(
        "Datos exportados: 149 zonas, cuatro fechas, modelos, documentos y notebooks ejecutados."
    )


if __name__ == "__main__":
    main()

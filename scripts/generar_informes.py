"""Regenera tablas y hallazgos desde la instantánea, sin descargar datos."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import geopandas as gpd
import pandas as pd
from config import ROOT, PROCESSED, PROVINCES
from commalaga.analysis import compare_days
from commalaga.clustering import build_features, cluster_profiles


def main():
    output = ROOT / "informes"
    output.mkdir(exist_ok=True)
    flows = pd.read_csv(
        PROCESSED / "flows.csv.gz", dtype={"origin": str, "destination": str}
    )
    zones = gpd.read_file(PROCESSED / "zones.geojson")
    manifest = json.loads((PROCESSED / "manifest.json").read_text())
    summary, paragraphs = {}, [
        "# Resultados de la instantánea",
        "",
        "Medias diarias de dos laborables y dos domingos de marzo de 2023. No describen la movilidad actual ni todos los festivos.",
        "",
    ]
    for key, settings in PROVINCES.items():
        z = zones[zones.province == settings["name"]]
        comparison = compare_days(flows, z, settings["capital"], manifest["calendar"])
        comparison.to_csv(output / f"{key}_comparacion.csv", index=False)
        clusters, scores = cluster_profiles(
            build_features(comparison, settings["capital"])
        )
        clusters.to_csv(output / f"{key}_segmentos.csv", index=False)
        scores.to_csv(output / f"{key}_modelos.csv", index=False)
        top = comparison.sort_values("to_capital_work", ascending=False).iloc[0]
        best = scores.iloc[0]
        summary[key] = {
            "zones": len(z),
            "municipalities": int(z.municipality_count.sum()),
            "top_zone": top["name"],
            "top_workday_trips": float(top.to_capital_work),
            "top_dependency_pct": float(top.dependency_pct),
            "top_holiday_trips": float(top.to_capital_holiday),
            "best_algorithm": best.algorithm,
            "best_k": int(best.k),
            "silhouette": float(best.silhouette),
            "ml_zones": len(clusters),
        }
        paragraphs += [
            f"## {settings['name']}",
            "",
            f"{len(z)} zonas MITMA cubren {int(z.municipality_count.sum())} municipios.",
            "",
            f"El mayor origen hacia la capital en los laborables observados es **{top['name']}**, con **{top.to_capital_work:,.1f} viajes/día**, frente a **{top.to_capital_holiday:,.1f}** en los domingos. Su dependencia es **{top.dependency_pct:.1f} %** de las salidas interzonales publicadas.",
            "",
            f"El candidato ML con mayor silueta es **{best.algorithm}, k={int(best.k)}**, con silueta **{best.silhouette:.3f}** sobre {len(clusters)} zonas. Esta separación es moderada; revisar perfiles y estabilidad antes de darles utilidad operativa.",
            "",
            "Utilidad: estudiar el corredor que aparece en cabeza, contrastando capacidad, horarios y modo. No se recomienda una inversión ni una frecuencia a partir de este dato aislado.",
            "",
        ]
    paragraphs += [
        "## Interpretación conjunta",
        "",
        "Comparar dependencia y volumen permite distinguir zonas pequeñas muy vinculadas a la capital de corredores de gran volumen. Los grupos ML orientan preguntas; no aportan verdad externa ni explican causas. Las dos provincias tienen distinto número y tamaño de zonas, por lo que comparar sus sumas sin contexto sería engañoso.",
    ]
    (output / "resultados.md").write_text("\n".join(paragraphs), encoding="utf-8")
    (output / "resumen.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

"""Crea y ejecuta dos notebooks equivalentes con datos reales de cada provincia."""

import sys
from pathlib import Path
import nbformat as nbf
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output

ROOT = Path(__file__).resolve().parents[1]


def execute_locally(notebook):
    """Ejecuta cada celda con IPython y guarda sus salidas, sin abrir sockets.

    Útil en entornos sin servidor Jupyter. Las celdas también se pueden volver
    a ejecutar normalmente desde Jupyter o VS Code en cada ordenador.
    """
    import os
    import io
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from IPython.display import display, Image

    previous = Path.cwd()
    shell = InteractiveShell.instance()
    shell.user_ns["display"] = display

    def show_figures():
        for number in plt.get_fignums():
            buffer = io.BytesIO()
            plt.figure(number).savefig(
                buffer, format="png", dpi=130, bbox_inches="tight"
            )
            display(Image(data=buffer.getvalue()))
            plt.close(number)

    plt.show = show_figures
    os.chdir(ROOT)
    try:
        count = 0
        for cell in notebook.cells:
            if cell.cell_type != "code":
                continue
            count += 1
            with capture_output() as captured:
                result = shell.run_cell(cell.source, store_history=True)
            if result.error_before_exec or result.error_in_exec:
                raise RuntimeError(
                    f"Falló la celda {count}: {captured.stdout}\n{captured.stderr}"
                ) from (result.error_before_exec or result.error_in_exec)
            cell.execution_count = count
            cell.outputs = []
            if captured.stdout:
                cell.outputs.append(
                    nbf.v4.new_output("stream", name="stdout", text=captured.stdout)
                )
            if captured.stderr:
                cell.outputs.append(
                    nbf.v4.new_output("stream", name="stderr", text=captured.stderr)
                )
            for output in captured.outputs:
                cell.outputs.append(
                    nbf.v4.new_output(
                        "display_data", data=output.data, metadata=output.metadata
                    )
                )
    finally:
        os.chdir(previous)


def build(province, name):
    cells = []

    def md(text):
        cells.append(nbf.v4.new_markdown_cell(text))

    def code(text):
        cells.append(nbf.v4.new_code_cell(text))

    md(
        f"# COMMALAGA · EDA y segmentación de {name}\n\nVersión individual de Eddy Santana Batista, con asistencia de IA documentada. EDA ejecutado y reproducible para esta provincia.\n\n**Pregunta:** ¿qué zonas merecen un estudio de servicio hacia la capital y qué perfiles de movilidad comparten?\n\nSe analizan 1, 2, 5 y 12 de marzo de 2023. Los dos últimos son domingos, no una muestra de todos los festivos. Datos estimados oficiales de Transportes y cartografía DERA; no se usan los flujos simulados del prototipo de Carol."
    )
    code(
        f"""from pathlib import Path
import sys, json
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
root = Path.cwd()
if root.name == "notebooks": root = root.parent
sys.path.insert(0, str(root)); sys.path.insert(0, str(root / "src"))
from config import PROVINCES, PROCESSED
from commalaga.validation import validate_flows
from commalaga.acquisition import sha256
from commalaga.analysis import compare_days, municipal_metrics, select_days, hourly_profile
from commalaga.clustering import build_features, cluster_profiles, FEATURES
province = "{province}"
settings = PROVINCES[province]
plt.rcParams.update({{"figure.figsize": (10, 4), "axes.spines.top": False, "axes.spines.right": False}})"""
    )
    md(
        "## 1. Procedencia e integridad\n\nComprobamos las sumas SHA-256 antes de calcular indicadores. Las URLs nacionales, fechas y procesos están en el manifiesto. La cartografía actual es una aproximación visual al territorio histórico; su fecha también se declara."
    )
    code(
        """manifest = json.loads((PROCESSED / "manifest.json").read_text())
for filename, expected in manifest["outputs"].items():
    assert sha256(PROCESSED / filename) == expected, filename
flows = validate_flows(pd.read_csv(PROCESSED / "flows.csv.gz", dtype={"origin": str, "destination": str}))
all_zones = gpd.read_file(PROCESSED / "zones.geojson")
zones = all_zones[all_zones.province == settings["name"]].copy()
local = flows[flows.origin.isin(zones.zone_id)].copy()
print("Fechas:", manifest["calendar"])
print("Filas nacionales filtradas:", len(flows), "Filas con origen local:", len(local))
print("Zonas:", len(zones), "Municipios:", zones.municipality_count.sum())
pd.DataFrame(manifest["sources"])[["file", "url", "status", "sha256"]]"""
    )
    md(
        "## 2. Calidad y cobertura\n\nLa clave es fecha–origen–destino–hora después de sumar las dimensiones publicadas. Una ausencia no se convierte automáticamente en una observación cero. Se revisan duplicados, ausentes, geometrías y zonas sin correspondencia."
    )
    code(
        """quality = pd.DataFrame({"nulos": local.isna().sum(), "tipo": local.dtypes.astype(str)})
display(quality)
print("Duplicados de clave:", local.duplicated(["date", "origin", "destination", "hour"]).sum())
print("Geometrías válidas:", zones.geometry.is_valid.all())
print("Zonas sin correspondencia:", manifest["unmapped_flow_zones"])
display(local[["trips", "trip_km"]].describe(percentiles=[.5, .9, .99]))
display(zones[["zone_id", "name", "members", "municipality_count"]].head(10))"""
    )
    md(
        "## 3. Distribución y tiempo\n\nLos flujos tienen tamaños muy distintos. Se usa una escala logarítmica para explorar la asimetría, sin borrar extremos por ser grandes. Los totales son salidas interzonales, no personas ni vehículos."
    )
    code(
        """import numpy as np
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
axes[0].hist(np.log1p(local.trips), bins=40, color="#0F5C5C")
axes[0].set(xlabel="log(1 + viajes)", ylabel="Filas horarias", title="Distribución de los flujos")
inter = local[local.origin != local.destination]
daily = inter.groupby("date").trips.sum()
axes[1].bar(daily.index, daily.values, color=["#0F5C5C", "#0F5C5C", "#8B4F00", "#8B4F00"])
axes[1].tick_params(axis="x", rotation=35)
axes[1].set(ylabel="Viajes/día", title="Salidas de las zonas de la provincia")
plt.tight_layout(); plt.show()"""
    )
    md(
        "## 4. Indicadores y criterios de negocio\n\nEl denominador de dependencia incluye destinos externos a la provincia y excluye viajes intrazonales. Se comparan medias de días, no sumas de tamaños distintos. El candidato dormitorio es una regla descriptiva de dependencia, no un diagnóstico de empleo."
    )
    code(
        """work = select_days(flows, manifest["calendar"], "Laborable")
metrics = municipal_metrics(work, zones, settings["capital"])
comparison = compare_days(flows, zones, settings["capital"], manifest["calendar"])
ranking = comparison[comparison.zone_id != settings["capital"]].sort_values("to_capital_work", ascending=False)
display(ranking[["zone_id", "name", "to_capital_work", "to_capital_holiday", "dependency_pct", "change_pct"]].head(10).round(2))
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
top = ranking.head(8).sort_values("to_capital_work")
axes[0].barh(top["name"], top.to_capital_work, color="#0F5C5C")
axes[0].set(xlabel="Viajes medios/día", title="Principales orígenes hacia la capital")
axes[1].scatter(ranking.to_capital_work, ranking.to_capital_holiday, color="#0F5C5C")
limit = max(ranking.to_capital_work.max(), ranking.to_capital_holiday.max())
axes[1].plot([0, limit], [0, limit], "--", color="#8B4F00")
axes[1].set(xlabel="Laborable", ylabel="Domingo", title="Comparación de medias")
plt.tight_layout(); plt.show()"""
    )
    md(
        "## 5. Segmentación no supervisada\n\nStandardScaler equilibra las escalas. Se excluyen capital y filas incompletas. Se comparan KMeans y jerárquico Ward con k=2…5; selección por silueta, revisión con codo, Davies–Bouldin y ARI entre semillas. No hay variable objetivo ni accuracy. El ajuste y la evaluación son internos: no prueban rendimiento futuro."
    )
    code(
        """features = build_features(comparison, settings["capital"])
clusters, scores = cluster_profiles(features)
display(scores.round(4))
display(clusters.groupby("cluster")[FEATURES].median().round(3))
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for algorithm in scores.algorithm.unique():
    group = scores[scores.algorithm == algorithm].sort_values("k")
    axes[0].plot(group.k, group.silhouette, marker="o", label=algorithm)
axes[0].set(xlabel="k", ylabel="Silueta", title="Validación interna"); axes[0].legend()
km = scores[scores.algorithm == "KMeans"].sort_values("k")
axes[1].plot(km.k, km.inertia, marker="o", color="#0F5C5C")
axes[1].set(xlabel="k", ylabel="Inercia", title="Método del codo")
plt.tight_layout(); plt.show()"""
    )
    md(
        "## 6. Hallazgos, límites y decisión\n\nLa prioridad es una pregunta de negocio que se pueda investigar, no una recomendación de inversión automática. La segmentación y la regla de dependencia son métodos diferentes."
    )
    code(
        """top = ranking.iloc[0]
best = scores.iloc[0]
print(f"Mayor origen observado: {top['name']}, {top.to_capital_work:,.1f} viajes/día laborable.")
print(f"Dependencia: {top.dependency_pct:.1f} %. Domingos: {top.to_capital_holiday:,.1f} viajes/día.")
print(f"Segmentación seleccionada: {best.algorithm}, k={int(best.k)}, silueta={best.silhouette:.3f}.")
print("Decisión propuesta: contrastar el corredor con capacidad, horarios, modo y costes antes de recomendar servicio.")
print("Límites: cuatro días históricos, unidades agrupadas, sesgo de fuente y falta de validación externa.")"""
    )
    md(
        "## 7. Fuentes y siguientes mejoras\n\n- Transportes: https://movilidad-opendata.mitma.es/RSS.xml\n- DERA / IECA: https://www.juntadeandalucia.es/datosabiertos/portal/dataset/datos-espaciales-de-referencia-andalucia-dera\n- Diccionario: ../docs/diccionario_datos.csv\n\nAmpliar semanas y estaciones, verificar calendario local, validar segmentos en otro periodo, incorporar GTFS/capacidad/costes si existen datos y licencias apropiadas. Esta referencia no contiene afirmaciones de ahorro, emisiones o mejoras de servicio que no se hayan medido."
    )
    notebook = nbf.v4.new_notebook(
        cells=cells,
        metadata={
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            }
        },
    )
    execute_locally(notebook)
    path = ROOT / "notebooks" / f"{province}_eda.ipynb"
    nbf.write(notebook, path)
    print("Ejecutado:", path.name, flush=True)


if __name__ == "__main__":
    for province, name in [("malaga", "Málaga"), ("sevilla", "Sevilla")]:
        build(province, name)

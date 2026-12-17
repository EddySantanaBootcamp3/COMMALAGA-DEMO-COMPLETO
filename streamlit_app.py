"""Inicio de la app. Cada pantalla se explica en su archivo de views/."""

import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
import streamlit as st

from config import PROCESSED, PROVINCES, ROOT
from commalaga.acquisition import sha256
from commalaga.analysis import compare_days, municipal_metrics, select_days
from commalaga.validation import validate_flows
from ui import apply_identity, header
from views import comparison, defense, explorer, machine_learning, method

st.set_page_config(
    page_title="COMMALAGA · Movilidad Málaga–Sevilla",
    page_icon="assets/logo.svg",
    layout="wide",
)
apply_identity()


@st.cache_data(show_spinner="Comprobando los datos de la demo…")
def load_snapshot(folder):
    """Carga una sola vez y rechaza archivos distintos de los revisados."""
    folder = Path(folder)
    manifest = json.loads((folder / "manifest.json").read_text())
    for name, expected in manifest["outputs"].items():
        if sha256(folder / name) != expected:
            raise ValueError(f"El archivo {name} no coincide con su manifiesto.")
    flows = pd.read_csv(
        folder / "flows.csv.gz", dtype={"origin": str, "destination": str}
    )
    return validate_flows(flows), gpd.read_file(folder / "zones.geojson"), manifest


with st.sidebar:
    st.image(str(ROOT / "assets/logo.svg"), width=205)
    st.caption("OBSERVATORIO DE MOVILIDAD")
    st.divider()
    province = st.selectbox(
        "Provincia", list(PROVINCES), format_func=lambda key: PROVINCES[key]["name"]
    )
    section = st.radio(
        "Sección",
        [
            "Explorador",
            "Comparativa",
            "Machine Learning",
            "Fuentes y método",
            "Autor y defensa",
        ],
    )
    day_type = st.selectbox("Tipo de día", ["Laborable", "Festivo / domingo"])
    top_n = st.slider("Top N de orígenes", 1, 25, 10)
    threshold = st.slider("Dependencia mínima de la capital (%)", 0, 100, 0, step=5)
    st.caption(
        "Top N y umbral se aplican al explorador. Comparativa y ML utilizan todas "
        "las zonas; el perfil horario muestra todos los orígenes provinciales."
    )
    st.divider()
    st.caption("MARZO DE 2023 · MUESTRA HISTÓRICA")
    st.caption("Datos locales. Sin descargas durante la demo.")
    st.markdown(
        "[Código y manuales](https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO)"
    )

header(province, compact=section != "Explorador")
try:
    flows, all_zones, manifest = load_snapshot(str(PROCESSED))
except (OSError, ValueError, KeyError) as error:
    st.error(f"No se puede abrir la instantánea: {error}")
    st.info(
        "Restaura data/processed desde GitHub o reconstruye los datos con el pipeline."
    )
    st.code("python app.py", language="bash")
    st.stop()

settings = PROVINCES[province]
capital = settings["capital"]
calendar = manifest["calendar"]
zones = all_zones[all_zones.province == settings["name"]].copy()
st.html('<div id="explorador"></div>')

# Solo se calcula lo que necesita la pantalla elegida.
if section == "Explorador":
    selected = select_days(flows, calendar, day_type)
    metrics = municipal_metrics(selected, zones, capital)
    st.caption("FECHAS DEL FILTRO: " + " · ".join(sorted(selected.date.unique())))
    explorer.render(
        flows, zones, selected, metrics, capital, settings, province, top_n, threshold
    )
elif section == "Comparativa":
    result = compare_days(flows, zones, capital, calendar)
    comparison.render(
        flows,
        result,
        zones,
        capital,
        calendar,
        zones.set_index("zone_id").name.to_dict(),
        province,
    )
elif section == "Machine Learning":
    result = compare_days(flows, zones, capital, calendar)
    machine_learning.render(result, capital, province)
elif section == "Fuentes y método":
    method.render(zones, manifest)
else:
    defense.render()

st.html('<div id="metodo"></div>')
with st.expander("Cómo leer estos resultados"):
    st.write(
        "Viajes estimados publicados por Transportes, no personas únicas. "
        "Medias de cuatro días históricos, dos laborables y dos domingos. "
        "Los límites DERA se agrupan mediante la relación INE–MITMA. "
        "Las flechas son conexiones entre zonas, no rutas por carretera."
    )
    st.markdown(
        "[Método completo y límites](https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO/blob/main/docs/metodologia.md)"
    )
st.html(
    '<footer class="cm-foot"><div><strong>COMMALAGA</strong><br>'
    "Movilidad Málaga–Sevilla</div><div>Eddy Santana Batista<br>"
    "Proyecto formativo · Datos abiertos</div></footer>"
)

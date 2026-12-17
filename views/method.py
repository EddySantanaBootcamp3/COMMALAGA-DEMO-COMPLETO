"""Procedencia, unidades territoriales y diccionario de datos."""

import json
import pandas as pd
import streamlit as st
from config import ROOT


def render(zones, manifest):
    st.subheader("Datos trazables, decisiones explicables")
    st.write(
        "Los viajes son estimaciones oficiales agregadas a partir de telefonía móvil. Una fila representa viajes, no personas únicas, pasajeros de autobús ni vehículos."
    )
    st.markdown(
        "**Proceso:** descarga nacional → agregación de dimensiones → conservación de entradas y salidas de ambas provincias → validación → unión INE/zona MITMA → indicadores → gráficos y segmentación."
    )
    st.markdown(
        "**Unidad territorial:** los códigos `_AM` son agrupaciones. Sus polígonos son la unión de municipios DERA. No se reparten los viajes entre municipios sin observación individual."
    )
    st.markdown(
        "**Uso de negocio:** priorizar corredores para estudiar frecuencias y coordinar servicios. Para decidir inversiones hacen falta horarios, capacidad, modo de transporte, costes y validación con operadores."
    )
    st.info(
        "La instantánea usa marzo de 2023 y cartografía descargada en diciembre de 2026. Es un análisis histórico ilustrativo; los límites actuales pueden diferir de los del periodo. No se mezclan series anteriores y posteriores al cambio metodológico de julio de 2025."
    )
    st.dataframe(
        zones[["zone_id", "name", "members", "municipality_count"]],
        hide_index=True,
        width="stretch",
    )
    with st.expander("Manifiesto: fechas, archivos, procedencia y SHA-256"):
        st.json(manifest)
    dictionary = pd.read_csv(ROOT / "docs/diccionario_datos.csv")
    st.dataframe(dictionary, hide_index=True, width="stretch")
    st.markdown(
        "[Fuentes, licencias y limitaciones](https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO/blob/main/docs/fuentes.md)"
    )
    st.download_button(
        "Descargar manifiesto JSON",
        json.dumps(manifest, ensure_ascii=False, indent=2),
        "manifest.json",
        "application/json",
    )

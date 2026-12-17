"""Segmentación explicable con métricas de validación interna."""

import plotly.express as px
import streamlit as st
from commalaga.analysis import csv_bytes
from commalaga.clustering import build_features, cluster_profiles, FEATURES
from commalaga.visualization import style_chart, PETROL
from views.common import table_labels


@st.cache_data(show_spinner="Comparando perfiles de movilidad…")
def segment(features):
    """Reutiliza el ajuste mientras no cambien los datos, sin volver a entrenar al navegar."""
    return cluster_profiles(features)


def render(comparison, capital, province):
    st.subheader("Perfiles de movilidad · segmentación exploratoria")
    st.write(
        "Agrupa zonas con patrones parecidos para preparar estudios de servicio diferenciados. No predice demanda futura ni decide dónde invertir automáticamente."
    )
    features = build_features(comparison, capital)
    try:
        clusters, scores = segment(features)
    except ValueError as error:
        st.info(str(error))
        st.stop()
    best = scores.iloc[0]
    cols = st.columns(3)
    cols[0].metric(
        "Mejor candidato interno", f"{best.algorithm} · {int(best.k)} grupos"
    )
    cols[1].metric("Silueta (−1 a 1)", f"{best.silhouette:.3f}")
    cols[2].metric("Zonas con datos completos", len(clusters))
    st.caption(
        "Selección por mayor silueta entre KMeans y Ward, k=2…5, sobre variables estandarizadas. Es validación interna, no porcentaje de acierto."
    )
    plot = clusters.copy()
    plot["Grupo"] = plot.cluster.astype(str)
    fig = px.scatter(
        plot,
        x="dependency_pct",
        y="outbound_change_pct",
        color="Grupo",
        hover_name="name",
        color_discrete_sequence=[PETROL, "#8B4F00", "#183B6B", "#8B3E5B", "#356B1D"],
        labels={
            "dependency_pct": "Dependencia de capital (%)",
            "outbound_change_pct": "Cambio de salidas festivo/laborable (%)",
        },
    )
    st.plotly_chart(style_chart(fig, 400), width="stretch", key="clusters")
    left, right = st.columns(2)
    with left:
        st.markdown("**Comparación de algoritmos**")
        st.dataframe(scores, hide_index=True, width="stretch")
    with right:
        km = scores[scores.algorithm == "KMeans"].sort_values("k")
        st.plotly_chart(
            style_chart(
                px.line(
                    km,
                    x="k",
                    y="inertia",
                    markers=True,
                    labels={"k": "Número de grupos", "inertia": "Inercia (codo)"},
                    color_discrete_sequence=[PETROL],
                )
            ),
            width="stretch",
            key="elbow",
        )
    st.markdown("**Qué distingue a cada grupo**")
    profiles = clusters.groupby("cluster")[FEATURES].median().round(3)
    st.dataframe(profiles, width="stretch")
    st.caption(
        "Variables: dependencia, cambio de salidas, entradas/salidas y log(1 + salidas). ARI mide estabilidad ante semillas; no prueba utilidad externa. La muestra histórica y los agrupamientos _AM condicionan los perfiles."
    )
    st.dataframe(
        table_labels(clusters[["zone_id", "name", "cluster"]]),
        hide_index=True,
        width="stretch",
    )
    st.download_button(
        "Descargar segmentos CSV",
        csv_bytes(clusters),
        f"{province}_segmentos.csv",
        "text/csv",
    )

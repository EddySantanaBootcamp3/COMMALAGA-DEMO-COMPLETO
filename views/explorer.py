"""Mapa, ranking, dependencia y perfil horario."""

import pandas as pd
import plotly.express as px
import streamlit as st
from commalaga.analysis import capital_flows, csv_bytes, hourly_profile
from commalaga.visualization import flow_map, style_chart, PETROL
from views.common import table_labels, number


def render(
    flows, zones, selected, metrics, capital, settings, province, top_n, threshold
):
    st.subheader(f"Flujos hacia {settings['name']}")
    st.write(
        "Identifica los corredores con más desplazamientos y las zonas con mayor dependencia de la capital."
    )
    candidates = metrics[
        (metrics.zone_id != capital) & (metrics.dependency_pct >= threshold)
    ].copy()
    candidates = candidates.sort_values(
        ["to_capital", "zone_id"], ascending=[False, True]
    ).head(top_n)
    ranking = capital_flows(selected, capital)
    ranking = ranking[ranking.origin.isin(candidates.zone_id)]
    columns = st.columns(3)
    columns[0].metric(
        "Viajes hacia la capital · selección/día", number(candidates.to_capital.sum())
    )
    columns[1].metric("Zonas en la selección", len(candidates))
    median = candidates.dependency_pct.median()
    columns[2].metric(
        "Dependencia mediana · selección",
        "Sin datos" if pd.isna(median) else f"{number(median)} %",
    )
    if candidates.empty:
        st.info(
            "No hay zonas para este umbral. Reduce la dependencia mínima para ampliar la selección."
        )
    left, right = st.columns([1.25, 1])
    with left:
        st.markdown("**01 · Conectividad territorial**")
        st.plotly_chart(
            flow_map(zones, ranking, capital),
            width="stretch",
            key="flow_map",
            config={"displaylogo": False},
        )
        st.caption(
            "Grosor proporcional a √viajes. Flechas: origen → capital. Líneas rectas entre puntos interiores de zonas; no son rutas ni transbordos. Mapa local sin teselas."
        )
    with right:
        st.markdown("**02 · Ranking de orígenes**")
        plot_data = candidates.sort_values("to_capital")
        figure = px.bar(
            plot_data,
            x="to_capital",
            y="name",
            orientation="h",
            labels={"to_capital": "Viajes medios/día", "name": "Zona"},
            color_discrete_sequence=[PETROL],
        )
        st.plotly_chart(
            style_chart(figure, 450),
            width="stretch",
            key="rank",
            config={"displaylogo": False},
        )
    st.markdown("**03 · Candidatos a zona dormitorio**")
    st.write(
        "El umbral es una regla descriptiva: viajes interzonales hacia la capital / todas las salidas interzonales publicadas. Una dependencia alta por sí sola no prueba un motivo laboral."
    )
    cards = st.columns(3)
    for index, row in enumerate(
        candidates.sort_values("dependency_pct", ascending=False).head(3).itertuples()
    ):
        cards[index].metric(
            row.name,
            f"{number(row.dependency_pct)} %",
            help="Porcentaje de salidas interzonales publicadas que termina en la capital. No demuestra el motivo laboral del viaje.",
        )
    shown = candidates.merge(zones[["zone_id", "members"]], on="zone_id")
    st.dataframe(table_labels(shown), hide_index=True, width="stretch")
    st.download_button(
        "Descargar selección CSV",
        csv_bytes(table_labels(shown)),
        f"{province}_seleccion.csv",
        "text/csv",
    )
    st.markdown("**04 · Ritmo horario hacia la capital**")
    st.caption(
        "Este gráfico representa todos los orígenes de la provincia, con independencia del Top N. Las 24 horas proceden del archivo original."
    )
    local_origins = selected[selected.origin.isin(zones.zone_id)]
    hours = hourly_profile(local_origins, capital)
    st.plotly_chart(
        style_chart(
            px.line(
                hours,
                x="hour",
                y="trips",
                markers=True,
                labels={"hour": "Hora de inicio", "trips": "Viajes medios/día"},
                color_discrete_sequence=[PETROL],
            )
        ),
        width="stretch",
        key="hours",
    )
    with st.expander("Consultar y descargar los flujos que forman el mapa"):
        detail = selected[
            (selected.origin.isin(candidates.zone_id))
            & (selected.destination == capital)
        ]
        st.dataframe(detail, hide_index=True, width="stretch")
        st.download_button(
            "Descargar flujos horarios CSV",
            csv_bytes(detail),
            f"{province}_flujos_filtrados.csv",
            "text/csv",
        )

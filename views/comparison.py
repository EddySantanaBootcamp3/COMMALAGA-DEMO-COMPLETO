"""Comparación entre tipos de día y evolución por zona."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from commalaga.analysis import csv_bytes
from commalaga.visualization import style_chart, PETROL
from views.common import table_labels


def render(flows, comparison, zones, capital, calendar, names, province):
    st.subheader("Laborables frente a festivos / domingos")
    st.write(
        "Comparamos medias diarias de dos laborables y dos domingos. Esta muestra no permite separar estacionalidad ni generalizar a todos los festivos."
    )
    view = comparison[comparison.zone_id != capital].copy()
    left, right = st.columns(2)
    with left:
        fig = px.scatter(
            view,
            x="to_capital_work",
            y="to_capital_holiday",
            hover_name="name",
            color_discrete_sequence=[PETROL],
            labels={
                "to_capital_work": "Laborable · viajes/día",
                "to_capital_holiday": "Festivo/domingo · viajes/día",
            },
        )
        limit = max(view.to_capital_work.max(), view.to_capital_holiday.max())
        fig.add_trace(
            go.Scatter(
                x=[0, limit],
                y=[0, limit],
                mode="lines",
                line=dict(color="#8B4F00", dash="dash"),
                name="Sin cambio",
            )
        )
        st.plotly_chart(style_chart(fig), width="stretch", key="comparison")
    with right:
        chosen = st.selectbox(
            "Zona para estudiar su evolución",
            list(view.zone_id),
            format_func=lambda code: names[code],
        )
        daily = (
            flows[(flows.origin == chosen) & (flows.destination == capital)]
            .groupby("date")
            .trips.sum()
            .reindex(calendar.keys(), fill_value=0)
            .rename_axis("date")
            .reset_index()
        )
        daily["Tipo"] = daily.date.map(calendar)
        st.plotly_chart(
            style_chart(
                px.bar(
                    daily,
                    x="date",
                    y="trips",
                    color="Tipo",
                    color_discrete_sequence=[PETROL, "#8B4F00"],
                    labels={"date": "Día observado", "trips": "Viajes/día"},
                )
            ),
            width="stretch",
            key="daily",
        )
    cols = [
        "zone_id",
        "name",
        "to_capital_work",
        "to_capital_holiday",
        "change_pct",
        "rank_work",
        "rank_holiday",
        "rank_change",
    ]
    out = table_labels(view[cols].sort_values("to_capital_work", ascending=False))
    st.dataframe(out, hide_index=True, width="stretch")
    st.caption(
        "Cambio % = (media festiva − media laborable) / media laborable × 100. Si la base es cero, el cambio queda sin calcular. Un cambio de ranking no implica una causa."
    )
    st.download_button(
        "Descargar comparación CSV",
        csv_bytes(out),
        f"{province}_comparativa.csv",
        "text/csv",
    )

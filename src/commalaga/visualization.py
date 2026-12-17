"""Gráficos compartidos. El mapa no depende de teselas ni servicios externos."""

import html
import math
import plotly.graph_objects as go

PETROL, LIME, ORANGE = "#0F5C5C", "#8CCD00", "#FFB400"


def flow_map(zones, ranking, capital):
    """Límites DERA proyectados y conexiones rectas de origen a destino.

    El grosor codifica viajes y las flechas indican dirección; no se calcula
    una ruta por carretera ni un tiempo de viaje a partir de estas líneas.
    """
    projected = zones.to_crs(25830)
    points = projected.representative_point()
    by_id = {z: (p.x / 1000, p.y / 1000) for z, p in zip(zones.zone_id, points)}
    fig = go.Figure()
    xs, ys = [], []
    for geom in projected.geometry:
        parts = list(geom.geoms) if geom.geom_type == "MultiPolygon" else [geom]
        for polygon in parts:
            if polygon.geom_type != "Polygon":
                continue
            coords = list(polygon.exterior.coords)
            xs.extend([p[0] / 1000 for p in coords] + [None])
            ys.extend([p[1] / 1000 for p in coords] + [None])
    fig.add_trace(
        go.Scatter(
            x=xs,
            y=ys,
            mode="lines",
            line=dict(color="#638A8A", width=0.6),
            hoverinfo="skip",
            showlegend=False,
        )
    )
    names = zones.set_index("zone_id").name.to_dict()
    if capital not in by_id:
        raise ValueError("La capital no está en la cartografía seleccionada.")
    end = by_id[capital]
    max_value = max(1, ranking.trips.max()) if len(ranking) else 1
    for row in ranking.itertuples():
        if row.origin not in by_id:
            continue
        start = by_id[row.origin]
        width = 1 + 6 * math.sqrt(row.trips / max_value)
        label = f"{html.escape(names.get(row.origin, row.origin))} → {html.escape(names[capital])}<br>{row.trips:,.1f} viajes/día"
        fig.add_trace(
            go.Scatter(
                x=[start[0], end[0]],
                y=[start[1], end[1]],
                mode="lines+markers",
                line=dict(color=LIME, width=width),
                marker=dict(size=[7, 0], color=ORANGE),
                text=[label, label],
                hovertemplate="%{text}<extra></extra>",
                showlegend=False,
            )
        )
        # Flecha cerca del destino, sin tapar la capital.
        mid = (0.88 * end[0] + 0.12 * start[0], 0.88 * end[1] + 0.12 * start[1])
        tail = (0.80 * end[0] + 0.20 * start[0], 0.80 * end[1] + 0.20 * start[1])
        fig.add_annotation(
            x=mid[0],
            y=mid[1],
            ax=tail[0],
            ay=tail[1],
            xref="x",
            yref="y",
            axref="x",
            ayref="y",
            showarrow=True,
            arrowhead=2,
            arrowwidth=1.5,
            arrowcolor=LIME,
            text="",
        )
    fig.add_trace(
        go.Scatter(
            x=[end[0]],
            y=[end[1]],
            mode="markers+text",
            text=[names[capital]],
            textposition="top center",
            marker=dict(size=12, color=ORANGE),
            textfont=dict(color="white"),
            name="Capital",
        )
    )
    fig.update_layout(
        height=450,
        margin=dict(l=5, r=5, t=10, b=5),
        plot_bgcolor="#0B363F",
        paper_bgcolor="#0B363F",
        font=dict(family="Manrope, sans-serif"),
        dragmode="pan",
        showlegend=False,
        xaxis=dict(visible=False),
        yaxis=dict(visible=False, scaleanchor="x", scaleratio=1),
    )
    return fig


def style_chart(fig, height=360):
    """Estilo común y etiquetas legibles en los gráficos analíticos."""
    fig.update_layout(
        height=height,
        font=dict(family="Manrope, sans-serif", color="#112B39"),
        paper_bgcolor="white",
        plot_bgcolor="white",
        margin=dict(l=15, r=15, t=30, b=20),
        legend_title_text="",
    )
    fig.update_xaxes(gridcolor="#E0EAEB")
    fig.update_yaxes(gridcolor="#E0EAEB")
    return fig

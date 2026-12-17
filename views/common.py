"""Nombres legibles y formatos comunes para las pantallas."""

import pandas as pd


def table_labels(frame):
    return frame.rename(
        columns={
            "zone_id": "Código zona",
            "name": "Zona",
            "province": "Provincia",
            "origin": "Origen",
            "destination": "Destino",
            "trips": "Viajes/día",
            "outbound": "Salidas/día",
            "inbound": "Entradas/día",
            "to_capital": "Hacia capital/día",
            "dependency_pct": "Dependencia (%)",
            "net_inbound": "Saldo entradas/día",
            "observed_days": "Días observados",
            "members": "Municipios incluidos",
            "to_capital_work": "Capital · laborable",
            "to_capital_holiday": "Capital · festivo/domingo",
            "change_pct": "Cambio (%)",
            "rank_work": "Puesto laborable",
            "rank_holiday": "Puesto festivo/domingo",
            "rank_change": "Mejora de posición",
            "cluster": "Grupo",
        }
    )


def number(value, digits=1):
    """Formato español, sin convertir un dato ausente en cero."""
    if pd.isna(value):
        return "Sin datos"
    return f"{value:,.{digits}f}".replace(",", "_").replace(".", ",").replace("_", ".")

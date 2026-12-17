"""Contrato de datos: un flujo por fecha, zona de origen, destino y hora."""

import numpy as np
import pandas as pd

KEY = ["date", "origin", "destination", "hour"]
COLUMNS = KEY + ["trips", "trip_km"]


def validate_flows(frame: pd.DataFrame) -> pd.DataFrame:
    """Rechaza datos ambiguos en lugar de corregirlos silenciosamente."""
    missing = set(COLUMNS) - set(frame.columns)
    if missing:
        raise ValueError(f"Faltan columnas: {sorted(missing)}")
    out = frame[COLUMNS].copy()
    if out.empty or out.isna().any().any():
        raise ValueError("El conjunto está vacío o contiene valores ausentes.")
    for column in ["origin", "destination"]:
        out[column] = out[column].astype(str)
        # Se conservan las agrupaciones municipales y las zonas externas.
        if out[column].str.strip().eq("").any():
            raise ValueError("Zona de origen o destino vacía.")
    dates = pd.to_datetime(out["date"], format="%Y-%m-%d", errors="coerce")
    if dates.isna().any():
        raise ValueError("Fecha inválida; utilizar AAAA-MM-DD.")
    out["date"] = dates.dt.strftime("%Y-%m-%d")
    for column in ["hour", "trips", "trip_km"]:
        out[column] = pd.to_numeric(out[column], errors="coerce")
        if not np.isfinite(out[column]).all():
            raise ValueError(f"Valores no numéricos o infinitos en {column}.")
    if ((out["hour"] < 0) | (out["hour"] > 23) | (out["hour"] % 1 != 0)).any():
        raise ValueError("La hora debe ser un entero de 0 a 23.")
    if (out[["trips", "trip_km"]] < 0).any().any():
        raise ValueError("No se admiten viajes o distancias negativas.")
    if out.duplicated(KEY).any():
        raise ValueError(
            "Hay flujos duplicados; agregar las dimensiones antes de validar."
        )
    out["hour"] = out["hour"].astype(int)
    return out.sort_values(KEY).reset_index(drop=True)

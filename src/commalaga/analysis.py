"""Indicadores de negocio con denominadores explícitos y medias por día observado."""

import numpy as np
import pandas as pd


def select_days(flows, calendar, day_type):
    """Filtra fechas por su clasificación explícita, sin inferir fiestas locales."""
    dates = [d for d, kind in calendar.items() if kind == day_type]
    return flows[flows["date"].isin(dates)].copy()


def municipal_metrics(flows, zones, capital):
    """Salidas hacia cualquier zona nacional; excluye los viajes intrazonales.

    Una zona agrupada _AM no se reparte artificialmente entre sus municipios.
    Las zonas sin salidas conservan NaN en la dependencia: no equivalen a 0 %.
    """
    days = flows["date"].nunique()
    if not days:
        raise ValueError("No hay días observados para calcular indicadores.")
    inter = flows[flows.origin != flows.destination]
    out = zones[["zone_id", "name", "province"]].copy().set_index("zone_id")
    out["outbound"] = (
        inter.groupby("origin").trips.sum().reindex(out.index, fill_value=0) / days
    )
    out["inbound"] = (
        inter.groupby("destination").trips.sum().reindex(out.index, fill_value=0) / days
    )
    toward = inter[inter.destination == capital].groupby("origin").trips.sum()
    out["to_capital"] = toward.reindex(out.index, fill_value=0) / days
    out["dependency_pct"] = 100 * out.to_capital / out.outbound.replace(0, np.nan)
    out.loc[out.index == capital, "dependency_pct"] = np.nan
    out["net_inbound"] = out.inbound - out.outbound
    out["observed_days"] = days
    return out.reset_index()


def capital_flows(flows, capital, day_count=None):
    """Ranking por media diaria; un día con cero viajes también entra en la media."""
    days = day_count or flows.date.nunique()
    out = flows[(flows.destination == capital) & (flows.origin != capital)]
    result = out.groupby("origin", as_index=False).trips.sum()
    result["trips"] /= max(1, days)
    return result.sort_values(["trips", "origin"], ascending=[False, True])


def compare_days(flows, zones, capital, calendar):
    """Compara medias, no sumas de tipos de día con distinto número de fechas."""
    # Los nombres son explícitos: reordenar el calendario no invierte la comparación.
    work = select_days(flows, calendar, "Laborable")
    holiday = select_days(flows, calendar, "Festivo / domingo")
    left = municipal_metrics(work, zones, capital)
    right = municipal_metrics(holiday, zones, capital)
    out = left.merge(
        right[["zone_id", "to_capital", "outbound"]],
        on="zone_id",
        suffixes=("_work", "_holiday"),
    )
    out["change_pct"] = (
        100
        * (out.to_capital_holiday - out.to_capital_work)
        / out.to_capital_work.replace(0, np.nan)
    )
    out["outbound_change_pct"] = (
        100
        * (out.outbound_holiday - out.outbound_work)
        / out.outbound_work.replace(0, np.nan)
    )
    out["rank_work"] = out.to_capital_work.rank(method="min", ascending=False)
    out["rank_holiday"] = out.to_capital_holiday.rank(method="min", ascending=False)
    out["rank_change"] = out.rank_work - out.rank_holiday
    return out


def hourly_profile(flows, capital):
    """Perfil de entradas reales, completando las 24 horas con ceros observados."""
    selected = flows[(flows.destination == capital) & (flows.origin != capital)]
    values = selected.groupby("hour").trips.sum().reindex(range(24), fill_value=0)
    return (values / max(1, flows.date.nunique())).rename_axis("hour").reset_index()


def csv_bytes(frame):
    """CSV UTF-8 con BOM, legible en Excel y con códigos territoriales intactos."""
    return frame.to_csv(index=False).encode("utf-8-sig")

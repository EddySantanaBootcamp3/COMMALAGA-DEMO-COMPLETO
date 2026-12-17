"""Fechas y provincias del estudio. Cambiar aquí antes de ejecutar el pipeline."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROVINCES = {
    "malaga": {
        "name": "Málaga",
        "prefix": "29",
        "capital": "29067",
        "owner": "Eddy Santana Batista",
    },
    "sevilla": {
        "name": "Sevilla",
        "prefix": "41",
        "capital": "41091",
        "owner": "Eddy Santana Batista",
    },
}

# Muestra histórica deliberada: dos laborables y dos domingos del mismo mes.
# No representa toda la movilidad actual ni todos los tipos de festivo.
STUDY_DAYS = {
    "2023-03-01": "Laborable",
    "2023-03-02": "Laborable",
    "2023-03-05": "Festivo / domingo",
    "2023-03-12": "Festivo / domingo",
}
PROCESSED = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw"

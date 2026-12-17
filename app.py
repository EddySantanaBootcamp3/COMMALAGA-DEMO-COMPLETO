"""Entrada del pipeline exigida en el briefing: python app.py."""

import argparse
from config import RAW, PROCESSED, STUDY_DAYS
from commalaga.acquisition import run_pipeline

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Reprocesar solo las descargas ya guardadas",
    )
    args = parser.parse_args()
    result = run_pipeline(RAW, PROCESSED, STUDY_DAYS, offline=args.offline)
    print(
        f"Listo: {result['rows']:,} flujos agregados. Revisar data/processed/manifest.json."
    )

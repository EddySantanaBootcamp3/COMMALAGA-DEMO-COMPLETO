"""Comprueba la integridad y los enlaces locales antes de preparar la entrega."""

import json
import re
from pathlib import Path
from urllib.parse import unquote

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]


def main():
    errors = []
    for path in ROOT.rglob("*.md"):
        if any(part.startswith(".") for part in path.relative_to(ROOT).parts):
            continue
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text()):
            if target.startswith(("http", "#", "mailto:")):
                continue
            destination = path.parent / unquote(target.split("#", 1)[0])
            if not destination.exists():
                errors.append(f"{path.relative_to(ROOT)}: {target}")
    for name in ["EMPEZAR-AQUI.html", "presentacion/presentacion.html"]:
        path = ROOT / name
        for target in re.findall(r'(?:src|href)="([^"]+)"', path.read_text()):
            if target.startswith(("http", "#", "data:")):
                continue
            if not (path.parent / unquote(target)).exists():
                errors.append(f"{name}: {target}")
    for path in (ROOT / "notebooks").glob("*.ipynb"):
        notebook = json.loads(path.read_text())
        cells = [cell for cell in notebook["cells"] if cell["cell_type"] == "code"]
        if not cells or any(cell["execution_count"] is None for cell in cells):
            errors.append(f"Notebook sin ejecutar: {path.name}")
        if any(
            output["output_type"] == "error"
            for cell in cells
            for output in cell["outputs"]
        ):
            errors.append(f"Notebook con error: {path.name}")
    for name, count in [
        ("docs/plan_distribucion.pdf", 3),
        ("presentacion/presentacion.pdf", 12),
    ]:
        if len(PdfReader(ROOT / name).pages) != count:
            errors.append(f"Páginas inesperadas: {name}")
    if errors:
        raise SystemExit("\n".join(errors))
    print("Enlaces locales, notebooks ejecutados y páginas PDF: correctos.")


if __name__ == "__main__":
    main()

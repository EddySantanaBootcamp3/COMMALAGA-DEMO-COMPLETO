"""Fija enlaces de defensa a funciones de una versión concreta del código."""

import ast, html, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
commit = sys.argv[1]
if not re.fullmatch(r"[0-9a-f]{40}", commit):
    raise SystemExit("Se requiere el SHA completo del commit del código revisado.")
entries = [
    ("Descarga y agregación", "src/commalaga/acquisition.py", "aggregate_raw"),
    (
        "Unión de municipios y zonas",
        "src/commalaga/acquisition.py",
        "prepare_geography",
    ),
    ("Dependencia y denominador", "src/commalaga/analysis.py", "municipal_metrics"),
    ("Comparación entre tipos de día", "src/commalaga/analysis.py", "compare_days"),
    ("Segmentación y validación", "src/commalaga/clustering.py", "cluster_profiles"),
    (
        "Prueba contra una dependencia inflada",
        "tests/test_analysis.py",
        "test_dependency_uses_external_destinations_and_excludes_intra",
    ),
]
links = []
for label, file, function in entries:
    tree = ast.parse((ROOT / file).read_text())
    node = next(
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.FunctionDef) and n.name == function
    )
    url = f"https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO/blob/{commit}/{file}#L{node.lineno}-L{node.end_lineno}"
    links.append((label, url, file))
md = [
    "# Enlaces al código para la defensa",
    "",
    f"Versión revisada: `{commit}`. Estos enlaces no cambian cuando avanza main.",
    "",
    "| Fragmento | Archivo y líneas |",
    "|---|---|",
]
md += [f"| {label} | [{file}]({url}) |" for label, url, file in links]
md += [
    "",
    "Sin Internet: abrir los mismos archivos en el editor de la copia local. La línea puede desplazarse si se modifica el código; conservar la versión revisada para el ensayo.",
]
(ROOT / "presentacion/enlaces_codigo.md").write_text("\n".join(md), encoding="utf-8")
p = ROOT / "presentacion/presentacion.html"
page = p.read_text()
markup = (
    '<div id="code-links">'
    + "".join(
        f'<a class="code-item" target="_blank" rel="noopener" href="{html.escape(url)}">{html.escape(label)}</a>'
        for label, url, file in links
    )
    + "</div>"
)
page = re.sub(r'<div id="code-links">.*?</div>', lambda _: markup, page, flags=re.S)
p.write_text(page)
print("Enlaces fijados a", commit)

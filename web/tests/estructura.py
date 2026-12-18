"""Verifica enlaces locales, copia autónoma y sintaxis de scripts incrustados."""

from pathlib import Path
import subprocess, sys, tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".deps"))
from bs4 import BeautifulSoup

live = BeautifulSoup((ROOT / "dist/index.html").read_text(), "html.parser")
off = BeautifulSoup(
    (ROOT / "dist/downloads/COMMALAGA-Proyecto-Completo.html").read_text(),
    "html.parser",
)
for tag in live.select("[src],link[href],a[href]"):
    value = tag.get("src") or tag.get("href")
    if not value or value.startswith(("https:", "http:", "data:", "#")):
        continue
    assert (ROOT / "dist" / value).is_file(), value
ids = lambda page: {e["id"] for e in page.select("[id]")}
assert ids(live) - {"download-offline"} == ids(
    off
), "La copia autónoma ha perdido una sección"
assert not off.select("script[src],link[rel=stylesheet]")
for image in off.select("img[src]"):
    assert image["src"].startswith("data:"), image["src"]
for script in (ROOT / "dist/js").glob("*.js"):
    subprocess.run(["node", "--check", str(script)], check=True)
with tempfile.TemporaryDirectory() as temporary:
    for index, tag in enumerate(off.select("script")):
        path = Path(temporary) / f"inline-{index}.js"
        path.write_text(tag.string or tag.get_text())
        subprocess.run(["node", "--check", str(path)], check=True)
print("Enlaces, secciones, imágenes incluidas y sintaxis de todos los scripts: OK.")

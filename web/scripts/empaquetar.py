"""Crea una copia HTML autónoma con mapas, fuentes, datos y descargas."""

import base64, json, mimetypes, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".deps"))
from bs4 import BeautifulSoup

DIST = ROOT / "dist"


def data_url(path):
    return (
        "data:"
        + (mimetypes.guess_type(path.name)[0] or "application/octet-stream")
        + ";base64,"
        + base64.b64encode(path.read_bytes()).decode()
    )


assets = {
    f"assets/{p.name}": data_url(p)
    for p in (DIST / "assets").iterdir()
    if p.suffix in [".svg", ".jpg", ".ttf"]
}
page = BeautifulSoup((DIST / "index.html").read_text(), "html.parser")
page.select_one("#download-offline").decompose()
style = (DIST / "css/site.css").read_text()
for key, value in assets.items():
    style = style.replace("../" + key, value)
css = page.new_tag("style")
css.string = style
page.select_one("link[rel=stylesheet]").replace_with(css)
for node in page.select("[src],link[rel=icon]"):
    key = "src" if node.has_attr("src") else "href"
    if node.get(key) in assets:
        node[key] = assets[node[key]]
# Los scripts se insertan al final: defer no aplaza los scripts inline.
sources = [tag["src"] for tag in page.select("script[src]")]
for tag in page.select("script[src]"):
    tag.decompose()
for name in sources:
    code = (DIST / name).read_text()
    if name == "js/data.js":
        code += (
            "\nwindow.COMMALAGA.assets="
            + json.dumps(assets, separators=(",", ":"))
            + ";"
        )
    else:
        for key, url in assets.items():
            if key.endswith((".jpg", ".svg")):
                code = code.replace(key, url)
    script = page.new_tag("script")
    script.string = re.sub(r"</script", r"<\\/script", code, flags=re.I)
    page.body.append(script)
# Descargas pequeñas incluidas. El ZIP de Python conserva su enlace externo.
files = {}
for path in (
    list((DIST / "downloads").iterdir())
    + list((DIST / "data").iterdir())
    + [DIST / "assets/ATRIBUCIONES.md"]
):
    if path.suffix in [".html", ".zip"] or path.name == "web-data.json":
        continue
    key = path.relative_to(DIST).as_posix()
    files[key] = {
        "name": path.name,
        "mime": mimetypes.guess_type(path.name)[0] or "application/octet-stream",
        "bytes": base64.b64encode(path.read_bytes()).decode(),
    }
for anchor in page.select('a[href="downloads/COMMALAGA-DEMO-COMPLETO.zip"]'):
    anchor["href"] = (
        "https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO/archive/refs/heads/main.zip"
    )
    anchor["target"] = "_blank"
    anchor["rel"] = "noopener"
    anchor.attrs.pop("download", None)
script = page.new_tag("script")
script.string = (
    """/* Descargas disponibles sin conexión. */
(() => {const files="""
    + json.dumps(files, separators=(",", ":"))
    + """;document.addEventListener('click',event=>{const a=event.target.closest('a[href]');const item=a&&files[a.getAttribute('href')];if(!item)return;event.preventDefault();const bytes=Uint8Array.from(atob(item.bytes),c=>c.charCodeAt(0));window.COMMALAGA.download(item.name,bytes,item.mime);},true);})();"""
)
page.body.append(script)
text = str(page)
(DIST / "downloads/COMMALAGA-Proyecto-Completo.html").write_text(text)
print(
    "HTML autónomo:",
    len(text.encode()),
    "bytes;",
    len(files),
    "descargas incorporadas.",
)

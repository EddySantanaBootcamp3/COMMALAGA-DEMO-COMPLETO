"""Presentación local HTML con navegación por teclado y resultados reproducibles."""

from pathlib import Path
import json, html, re
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
output = ROOT / "presentacion"
coverage = json.loads((ROOT / "informes/cobertura.json").read_text())["totals"][
    "percent_covered"
]
passed = re.search(r"(\d+) passed", (ROOT / "informes/pruebas.txt").read_text()).group(
    1
)
summary = json.loads((ROOT / "informes/resumen.json").read_text())
font = FontProperties(fname=ROOT / "assets/Manrope-Regular.ttf")


def format_number(value, digits=0):
    """Separadores españoles en cifras y porcentajes de la defensa."""
    return f"{value:,.{digits}f}".replace(",", "_").replace(".", ",").replace("_", ".")


for key in ["malaga", "sevilla"]:
    data = (
        pd.read_csv(ROOT / f"informes/{key}_comparacion.csv")
        .sort_values("to_capital_work", ascending=False)
        .head(6)
        .sort_values("to_capital_work")
    )
    fig, ax = plt.subplots(figsize=(11, 3.8))
    ax.barh(data["name"], data.to_capital_work, color="#0F5C5C")
    for i, v in enumerate(data.to_capital_work):
        ax.text(
            v + 500,
            i,
            f"{format_number(v, 0)}",
            va="center",
            fontproperties=font,
            fontsize=12,
        )
    for label in ax.get_yticklabels() + ax.get_xticklabels():
        label.set_fontproperties(font)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: format_number(value)))
    ax.set_xlabel("Viajes medios por día laborable", fontproperties=font)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, data.to_capital_work.max() * 1.23)
    fig.tight_layout()
    fig.savefig(output / f"{key}_ranking.svg", bbox_inches="tight")
    plt.close(fig)
slides = [
    {
        "title": "Inteligencia de movilidad para Málaga y Sevilla",
        "subtitle": "Eddy Santana Batista · Versión individual",
        "body": '<p class="lead">Flujos hacia las capitales y perfiles territoriales</p><p>Análisis reproducible y aplicación Streamlit</p>',
        "cover": True,
        "source": "Fotografía: Daniel Capilla, Wikimedia Commons, CC BY-SA 4.0. Encuadre adaptado",
    },
    {
        "title": "Qué corredores conviene estudiar primero",
        "subtitle": "Una herramienta para analistas y planificación de transporte",
        "body": '<p class="lead">Volumen y dependencia responden preguntas diferentes</p><div class="cols"><div><h3>Volumen</h3><p>Localizar los orígenes con más viajes hacia la capital.</p></div><div><h3>Dependencia</h3><p>Medir qué parte de todas las salidas termina en la capital.</p></div></div><p>Contrastar después capacidad, horarios, modo y costes antes de recomendar servicio.</p>',
        "source": "Preguntas de negocio del proyecto. No se calcula ahorro ni inversión óptima",
    },
    {
        "title": "Cuatro fechas reales y dos provincias",
        "subtitle": "1 y 2 de marzo de 2023, laborables. 5 y 12, domingos",
        "body": '<div class="numbers"><div><b>471.893</b><span>filas horarias agregadas</span></div><div><b>209</b><span>municipios DERA</span></div><div><b>149</b><span>zonas MITMA</span></div></div><p>58 zonas de Málaga y 91 de Sevilla. Las agrupaciones _AM conservan sus municipios y su unidad de observación.</p><p>La muestra histórica y la cartografía descargada en 2026 limitan la generalización.</p>',
        "source": "Transportes, matrices municipales v2 y relación INE–MITMA. IECA, DERA. Manifiesto de la instantánea",
    },
    {
        "title": "Cómo preparamos y comprobamos los datos",
        "subtitle": "Una misma lógica para las dos provincias",
        "body": "<table><tr><th>Etapa</th><th>Comprobación</th></tr><tr><td>Descargar</td><td>Fuente oficial, fecha y SHA-256</td></tr><tr><td>Agregar dimensiones</td><td>Sumar viajes legítimos por fecha, zona y hora</td></tr><tr><td>Unir territorio</td><td>Relación INE–MITMA y disolución de polígonos _AM</td></tr><tr><td>Calcular</td><td>Denominador con todos los destinos interzonales</td></tr></table>",
        "source": "src/commalaga/acquisition.py, validation.py y analysis.py",
    },
    {
        "title": "Málaga: Alhaurín de la Torre encabeza el ranking",
        "subtitle": f"{format_number(summary['malaga']['top_workday_trips'], 0)} viajes/día hacia la capital en los laborables observados",
        "body": '<img class="chart" src="malaga_ranking.svg" alt="Ranking de seis zonas de Málaga por viajes medios hacia la capital"><p>Dependencia de Alhaurín de la Torre: 64,7 % de sus salidas interzonales publicadas.</p>',
        "source": "Transportes, medias de 1 y 2 de marzo de 2023. Cálculo reproducible en malaga_eda.ipynb",
    },
    {
        "title": "Sevilla: Dos Hermanas concentra más viajes",
        "subtitle": f"{format_number(summary['sevilla']['top_workday_trips'], 0)} viajes/día hacia la capital en los laborables observados",
        "body": '<img class="chart" src="sevilla_ranking.svg" alt="Ranking de seis zonas de Sevilla por viajes medios hacia la capital"><p>Dependencia de Dos Hermanas: 49,8 % de sus salidas interzonales publicadas.</p>',
        "source": "Transportes, medias de 1 y 2 de marzo de 2023. Cálculo reproducible en sevilla_eda.ipynb",
    },
    {
        "title": "Los domingos reducen los flujos de estos dos orígenes",
        "subtitle": "Comparación entre medias, con dos fechas de cada tipo",
        "body": f"""<table><tr><th>Origen</th><th>Laborable</th><th>Domingo</th><th>Cambio</th></tr><tr><td>Alhaurín de la Torre</td><td>{format_number(summary['malaga']['top_workday_trips'], 0)}</td><td>{format_number(summary['malaga']['top_holiday_trips'], 0)}</td><td>{format_number(100*(summary['malaga']['top_holiday_trips']/summary['malaga']['top_workday_trips']-1), 1)} %</td></tr><tr><td>Dos Hermanas</td><td>{format_number(summary['sevilla']['top_workday_trips'], 0)}</td><td>{format_number(summary['sevilla']['top_holiday_trips'], 0)}</td><td>{format_number(100*(summary['sevilla']['top_holiday_trips']/summary['sevilla']['top_workday_trips']-1), 1)} %</td></tr></table><p>Unidad: viajes medios/día hacia la capital. Esta comparación no demuestra el motivo de los desplazamientos.</p>""",
        "source": "Transportes, fechas 1, 2, 5 y 12 de marzo de 2023. informes/*_comparacion.csv",
    },
    {
        "title": "Machine Learning para explorar perfiles similares",
        "subtitle": "Estandarización y comparación de KMeans con Ward",
        "body": f"""<table><tr><th>Provincia</th><th>Candidato</th><th>Grupos</th><th>Silueta</th></tr><tr><td>Málaga</td><td>{summary['malaga']['best_algorithm']}</td><td>{summary['malaga']['best_k']}</td><td>{format_number(summary['malaga']['silhouette'], 3)}</td></tr><tr><td>Sevilla</td><td>{summary['sevilla']['best_algorithm']}</td><td>{summary['sevilla']['best_k']}</td><td>{format_number(summary['sevilla']['silhouette'], 3)}</td></tr></table><p>Variables: dependencia, cambio de salidas, entradas/salidas y logaritmo de volumen.</p><p>La separación interna es moderada. Falta validación en otros periodos y con operadores.</p>""",
        "source": "K=2…5, StandardScaler. informes/*_modelos.csv. Codo, Davies–Bouldin y ARI complementan silueta",
    },
    {
        "title": "Qué hemos probado y qué falta revisar",
        "subtitle": "La cobertura corresponde al núcleo Python",
        "body": f'<div class="numbers"><div><b>{passed}</b><span>pruebas ejecutadas</span></div><div><b>{format_number(coverage, 2)} %</b><span>cobertura del núcleo</span></div></div><p>Casos límite: bases cero, destinos externos, _AM, geometrías, caché y archivos corruptos.</p><p>La app recorre ambas provincias y todas sus secciones. Queda el ensayo visual y de accesibilidad en el equipo real.</p>',
        "source": "informes/cobertura.json y tests. La cobertura no certifica WCAG ni toda la interfaz",
    },
    {
        "title": "Demo en directo",
        "subtitle": "La instantánea evita descargas externas durante la exposición",
        "body": '<p class="lead"><a class="button" href="http://localhost:8501" target="_blank" rel="noopener">Abrir Streamlit local</a></p><p>Málaga: Top 5, umbral 40 %, mapa y CSV.</p><p>Sevilla: comparación de días y segmentación ML.</p><p>Volver a la presentación para mostrar el código y explicar las decisiones.</p>',
        "source": "Ejecutar antes: streamlit run streamlit_app.py. Este enlace abre la app en el ordenador del presentador",
    },
    {
        "title": "El código que sostiene los resultados",
        "subtitle": "Enlaces directos y versión fija para la defensa",
        "body": '<div id="code-links"><p>Ver enlaces_codigo.md junto a esta presentación.</p></div><p>Mostrar el denominador, la unión territorial y una prueba que detecta un error real.</p>',
        "source": "Código en GitHub y copia local del repositorio. La referencia incluye asistencia de IA documentada",
    },
    {
        "title": "Próximo paso: contrastar el servicio real",
        "subtitle": "Del corredor observado a una evaluación operativa",
        "body": '<p class="lead">Ampliar periodos y contrastar los perfiles con capacidad, horarios, modos y costes</p><p>Validar estabilidad temporal y explicar incertidumbre antes de recomendar cambios de transporte.</p><h3>Preguntas</h3><p>Eddy Santana Batista · Málaga y Sevilla.</p>',
        "source": "Limitaciones y mejoras de docs/metodologia.md e informes/resultados.md",
    },
]
# Conservar los accesos permanentes al regenerar la presentación.
link_file = output / "enlaces_codigo.md"
if link_file.exists():
    links = re.findall(
        r"\| ([^|]+) \| \[[^]]+\]\((https://[^)]+)\)", link_file.read_text()
    )
    if links:
        markup = '<div id="code-links">'
        for label, url in links:
            markup += f'<a class="code-item" target="_blank" rel="noopener" href="{html.escape(url)}">{html.escape(label.strip())}</a>'
        markup += "</div>"
        slides[10]["body"] = (
            markup
            + "<p>Mostrar el denominador, la unión territorial y una prueba que detecta un error real.</p>"
        )

parts = []
for index, slide in enumerate(slides):
    classes = "slide"
    if slide.get("cover"):
        classes += " cover"
    if index == 0:
        classes += " active"
    parts.append(
        f'<section class="{classes}" aria-label="Diapositiva {index + 1}">'
        f'<p class="eyebrow">COMMALAGA / {index + 1:02d}</p>'
        f'<h1>{html.escape(slide["title"])}</h1>'
        f'<p class="subtitle">{html.escape(slide["subtitle"])}</p>'
        f'<div class="body">{slide["body"]}</div>'
        '<img class="logo" src="../assets/logo.svg" alt="COMMALAGA">'
        f'<div class="source">{html.escape(slide["source"])}</div></section>'
    )
page = (
    '<!doctype html><html lang="es"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width, initial-scale=1">'
    '<title>COMMALAGA · Presentación</title><link rel="stylesheet" href="estilo.css">'
    "</head><body><main>" + "".join(parts) + "</main>"
    '<nav aria-label="Navegación de diapositivas"><button id="prev">Anterior</button>'
    '<span id="position" aria-live="polite"></span><button id="next">Siguiente</button></nav>'
    '<script src="navegacion.js"></script></body></html>'
)
(output / "presentacion.html").write_text(page, encoding="utf-8")
(output / "contenido.json").write_text(
    json.dumps(slides, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("Presentación HTML generada: 12 diapositivas")

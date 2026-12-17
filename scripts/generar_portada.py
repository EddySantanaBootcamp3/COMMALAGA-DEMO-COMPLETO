"""Portada local para encontrar la aplicación y todos los entregables."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO"


def format_number(value):
    return f"{value:,.1f}".replace(",", "_").replace(".", ",").replace("_", ".")


def main():
    summary = json.loads((ROOT / "informes/resumen.json").read_text())
    logo = (ROOT / "assets/logo.svg").read_text()
    cards = []
    for key, name in [("malaga", "Málaga"), ("sevilla", "Sevilla")]:
        data = summary[key]
        cards.append(
            f"""
        <article class="result-card">
          <p class="eyebrow">{name} / hacia la capital</p>
          <h3>{data['top_zone']}</h3>
          <div class="result-number">{format_number(data['top_workday_trips'])}<span>viajes / día laborable</span></div>
          <p>Dependencia de la capital: <strong>{format_number(data['top_dependency_pct'])} %</strong></p>
          <img src="presentacion/{key}_ranking.svg" alt="Ranking de seis zonas de {name} por viajes medios hacia la capital">
          <a href="{REPO}/blob/main/notebooks/{key}_eda.ipynb">Abrir EDA ejecutado de {name} →</a>
        </article>"""
        )
    page = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>COMMALAGA · Entrega individual</title>
<link rel="stylesheet" href="assets/identity.css"><link rel="stylesheet" href="assets/entrega.css"></head>
<body><a class="skip-link" href="#entrega">Saltar a los entregables</a><div class="page">
<header class="cm-top"><a href="#inicio" aria-label="COMMALAGA, inicio">{logo}</a><span>INTELIGENCIA DE MOVILIDAD · ANDALUCÍA</span></header>
<section class="cm-hero" id="inicio"><div class="cm-photo" style="background-image:url('assets/hero_0.jpg')"></div><div class="cm-fade"></div>
<div class="cm-copy"><p class="cm-eyebrow">OBSERVATORIO DE MOVILIDAD · ANDALUCÍA</p>
<h1>Inteligencia de movilidad para Málaga y Sevilla.</h1><p>Analiza los desplazamientos y la dependencia territorial para planificar con datos.</p>
<div class="cm-actions"><a class="cm-button" href="#entrega">Explorar la entrega →</a><a class="cm-outline" href="docs/plan_distribucion.pdf">Ver dossier</a></div></div>
<a class="cm-credit" href="https://commons.wikimedia.org/wiki/File:Muelle_Dos%2C_Alcazaba%2C_and_Gibralfaro_seen_from_M%C3%A1laga_bay.jpg">Daniel Capilla · CC BY-SA 4.0 · encuadre ajustado</a></section>
<div class="cm-rail"><span><b>01</b> Conectividad territorial</span><span><b>02</b> Comparación de días</span><span><b>03</b> Perfiles de movilidad</span></div>
<main><section class="intro" id="entrega"><div><p class="eyebrow">PROYECTO COMPLETO / EDDY SANTANA BATISTA</p><h2>Una pregunta de negocio.<br>Un proceso que se puede explicar.</h2></div><p>Localizar corredores y distinguir volumen de dependencia para orientar un estudio de servicio. Un mismo motor de datos, dos territorios y resultados reproducibles.</p></section>
<section class="access-grid" aria-label="Abrir los entregables">
<article><span class="step">01 / APLICACIÓN</span><h3>Explora los datos.</h3><p>En la carpeta descargada, haz doble clic en <strong>ABRIR-WINDOWS.bat</strong>. Instala Python 3.11 o 3.12 antes de la primera apertura.</p><a class="cm-button" href="http://localhost:8501" target="_blank" rel="noopener">Abrir Streamlit local →</a><small>Requiere que la aplicación esté arrancada en este ordenador.</small></article>
<article><span class="step">02 / PRESENTACIÓN</span><h3>Cuenta el resultado.</h3><p>Doce diapositivas, guion individual de 30 minutos y enlaces directos al código. Flechas del teclado para navegar.</p><a class="cm-outline" href="presentacion/presentacion.html">Abrir presentación →</a><a href="presentacion/presentacion.pdf">Copia PDF para la demo</a></article>
<article><span class="step">03 / DOCUMENTACIÓN</span><h3>Encuentra cada parte.</h3><p>El dossier organiza las ramas, entregables y resultados. Los manuales y fuentes se leen en GitHub o en la copia local.</p><a class="cm-outline" href="docs/plan_distribucion.pdf">Abrir dossier →</a><a href="{REPO}/blob/main/docs/mapa_archivos.md">Mapa del código</a></article>
</section>
<section class="data-strip" aria-label="Cobertura de datos"><div><strong>4</strong><span>fechas observadas</span></div><div><strong>149</strong><span>zonas MITMA</span></div><div><strong>209</strong><span>municipios DERA</span></div><div><strong>471.893</strong><span>filas horarias agregadas</span></div></section>
<section><p class="eyebrow">RESULTADOS / UNA MISMA LÓGICA</p><h2>Dos capitales. Dos recorridos completos.</h2><p class="section-note">Medias de los días 1 y 2 de marzo de 2023. Cada ranking considera todos los orígenes de su provincia, excluida la capital.</p><div class="results">{''.join(cards)}</div></section>
<section class="method-note"><p class="eyebrow">DATOS TRAZABLES / LÍMITES EXPLÍCITOS</p><h2>Primero observar.<br>Después contrastar el servicio.</h2><p>Los viajes son estimaciones oficiales publicadas por Transportes, no personas únicas. La dependencia usa todas las salidas interzonales nacionales. Las zonas _AM conservan sus municipios agrupados.</p><p>Se comparan dos laborables y dos domingos de marzo de 2023. La cartografía DERA se descargó en 2026. La muestra histórica y la separación moderada del ML requieren más periodos y validación externa antes de recomendar inversiones.</p><a href="{REPO}/blob/main/docs/metodologia.md">Leer método y límites →</a></section>
</main><footer class="cm-foot"><div><strong>COMMALAGA</strong><br>Eddy Santana Batista · Versión individual · Asistencia de IA documentada</div><div><a href="{REPO}">Repositorio y tareas</a><br><a href="assets/ATRIBUCIONES.md">Fuentes visuales y atribuciones</a></div></footer>
</div></body></html>"""
    (ROOT / "EMPEZAR-AQUI.html").write_text(page, encoding="utf-8")
    print("Portada local generada")


if __name__ == "__main__":
    main()

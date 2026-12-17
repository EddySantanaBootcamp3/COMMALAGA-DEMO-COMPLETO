"""Logo, fotografía y tipografía originales de la identidad de Eddy."""

import base64
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).parent / "assets"


def data_url(name, mime):
    """Incrusta los activos para que la portada no dependa de la red."""
    encoded = base64.b64encode((ASSETS / name).read_bytes()).decode()
    return f"data:{mime};base64,{encoded}"


def apply_identity():
    regular = data_url("Manrope-Regular.ttf", "font/ttf")
    bold = data_url("Manrope-Bold.ttf", "font/ttf")
    css = (ASSETS / "identity.css").read_text()
    st.html(
        f"<style>@font-face{{font-family:Manrope;src:url({regular});font-weight:400}}"
        f"@font-face{{font-family:Manrope;src:url({bold});font-weight:700}}{css}</style>"
    )


def header(province, compact=False):
    """La portada clara conserva la última composición del prototipo original."""
    logo = (ASSETS / "logo.svg").read_text()
    name = "Málaga" if province == "malaga" else "Sevilla"
    st.html(
        f'<header class="cm-top"><a href="#inicio" aria-label="COMMALAGA, inicio">{logo}</a>'
        '<span>INTELIGENCIA DE MOVILIDAD<span class="cm-top-dot"> · </span>ANDALUCÍA</span></header>'
    )
    if compact:
        st.html(
            f'<div class="cm-section-label" id="inicio">ANÁLISIS TERRITORIAL <span> / {name}</span></div>'
        )
        return
    photo = data_url(
        "hero_0.jpg" if province == "malaga" else "hero_1.jpg", "image/jpeg"
    )
    author = (
        "Daniel Capilla · CC BY-SA 4.0"
        if province == "malaga"
        else "S. Hoya · CC BY-SA 2.0"
    )
    link = (
        "https://commons.wikimedia.org/wiki/File:Muelle_Dos%2C_Alcazaba%2C_and_Gibralfaro_seen_from_M%C3%A1laga_bay.jpg"
        if province == "malaga"
        else "https://commons.wikimedia.org/wiki/File:Plaza_de_Espa%C3%B1a_de_Sevilla%282%29.jpg"
    )
    st.html(
        f"""
        <section class="cm-hero" id="inicio">
          <div class="cm-photo" style="background-image:url('{photo}')"></div>
          <div class="cm-fade"></div>
          <div class="cm-copy">
            <p class="cm-eyebrow">OBSERVATORIO DE MOVILIDAD · ANDALUCÍA</p>
            <h1>Inteligencia de movilidad para Málaga y Sevilla.</h1>
            <p>Analiza los desplazamientos y la dependencia territorial para planificar con datos.</p>
            <div class="cm-actions"><a class="cm-button" href="#explorador">Explorar análisis →</a>
            <a class="cm-outline" href="#metodo">Nuestra metodología</a></div>
          </div>
          <a class="cm-credit" href="{link}">{author} · encuadre ajustado</a>
        </section>
        <div class="cm-rail"><span><b>01</b> Conectividad territorial</span>
        <span><b>02</b> Comparación de días</span><span><b>03</b> Perfiles de movilidad</span></div>
    """
    )

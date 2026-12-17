"""Dossier individual de tres páginas, con cifras leídas de los informes."""

import io
import json
import re
from pathlib import Path

import fitz
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
INK = colors.HexColor("#112B39")
PETROL = colors.HexColor("#0F5C5C")
WIDTH = A4[0] - 88


def paragraph(text, size=9, bold=False, color=INK):
    style = ParagraphStyle(
        "COMMALAGA",
        fontName="ManropeBold" if bold else "ManropeRegular",
        fontSize=size,
        leading=size * 1.45,
        textColor=color,
        spaceAfter=8,
    )
    return Paragraph(text, style)


def table(rows, widths, header=True):
    result = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#DCE7E5")),
        (
            "ROWBACKGROUNDS",
            (0, 1),
            (-1, -1),
            [colors.white, colors.HexColor("#F3F8F5")],
        ),
    ]
    if header:
        commands.append(("BACKGROUND", (0, 0), (-1, 0), PETROL))
    result.setStyle(TableStyle(commands))
    return result


def title(text, subtitle):
    return [
        paragraph(text, 26, True),
        paragraph(subtitle, 11, color=PETROL),
        Spacer(1, 12),
    ]


def footer(canvas, doc):
    canvas.setStrokeColor(colors.HexColor("#DCE7E5"))
    canvas.line(44, 44, A4[0] - 44, 44)
    canvas.setFont("ManropeRegular", 8)
    canvas.setFillColor(PETROL)
    canvas.drawString(
        44, 29, "COMMALAGA   |   Eddy Santana Batista   |   Versión individual"
    )
    canvas.drawRightString(A4[0] - 44, 29, str(doc.page))


def main():
    for weight in ["Regular", "Bold"]:
        pdfmetrics.registerFont(
            TTFont("Manrope" + weight, str(ROOT / f"assets/Manrope-{weight}.ttf"))
        )
    summary = json.loads((ROOT / "informes/resumen.json").read_text())
    coverage = json.loads((ROOT / "informes/cobertura.json").read_text())["totals"][
        "percent_covered"
    ]
    tests = re.search(
        r"(\d+) passed", (ROOT / "informes/pruebas.txt").read_text()
    ).group(1)
    logo_doc = fitz.open(stream=(ROOT / "assets/logo.svg").read_bytes(), filetype="svg")
    logo = logo_doc[0].get_pixmap(matrix=fitz.Matrix(3, 3), alpha=True).tobytes("png")
    story = [
        Image(io.BytesIO(logo), width=251, height=33, hAlign="LEFT"),
        Spacer(1, 28),
    ]
    story += title(
        "Movilidad que se puede<br/>explicar con datos.",
        "Dossier de entrega · Málaga y Sevilla",
    )
    story += [
        paragraph("Eddy Santana Batista", 14, True),
        paragraph(
            "Versión individual completa · Python y Streamlit. Entrega indicada: 27 de enero de 2027."
        ),
        Spacer(1, 10),
    ]
    story += [
        Image(
            str(ROOT / "assets/hero_0.jpg"),
            width=WIDTH,
            height=184,
            kind="proportional",
        ),
        Spacer(1, 15),
    ]
    story += [
        paragraph("Una misma pregunta, dos territorios", 15, True, PETROL),
        paragraph(
            "¿Qué zonas concentran viajes hacia la capital y cuáles presentan mayor dependencia? Volumen y proporción permiten priorizar corredores para estudiar servicio; no sustituyen horarios, capacidad ni costes."
        ),
    ]
    story += [
        paragraph("471.893 filas · 4 fechas · 149 zonas · 209 municipios", 13, True),
        paragraph(
            "Transportes: 1, 2, 5 y 12 de marzo de 2023. IECA / DERA: límites municipales agrupados por la relación INE–MITMA. Muestra histórica; estimaciones de viajes, no personas únicas."
        ),
        PageBreak(),
    ]

    story += title(
        "Todo tiene su lugar.",
        "Una responsabilidad: Eddy · Un motor común · Dos recorridos completos",
    )
    rows = [
        [
            paragraph("Bloque / rama", bold=True, color=colors.white),
            paragraph("Evidencia principal", bold=True, color=colors.white),
        ]
    ]
    items = [
        (
            "Datos · datos",
            "Descarga oficial, caché y SHA-256; agregación; cruce y disolución DERA.",
        ),
        (
            "Indicadores · analisis",
            "Medias diarias, denominador nacional, comparación y KMeans/Ward.",
        ),
        (
            "Interfaz · diseno",
            "Pantallas pequeñas, logo y fotos originales, Manrope y portada clara.",
        ),
        (
            "Pruebas · calidad",
            f"{tests} pruebas y {coverage:.2f} % de cobertura de sentencias del núcleo Python.",
        ),
        (
            "Documentos · documentacion",
            "Manuales, diccionario, fuentes, dossier, presentación y guion.",
        ),
        (
            "Málaga · malaga",
            "58 zonas, 103 municipios; EDA, resultados y segmentos propios.",
        ),
        (
            "Sevilla · sevilla",
            "91 zonas, 106 municipios; mismo recorrido y fórmulas compartidas.",
        ),
        (
            "Entrega · main",
            "Integración comprobada. Ramas provinciales preparadas para continuar.",
        ),
    ]
    rows += [[paragraph(a, bold=True), paragraph(b)] for a, b in items]
    story += [
        table(rows, [165, WIDTH - 165]),
        Spacer(1, 17),
        paragraph("Cómo se mantiene sencillo", 15, True, PETROL),
    ]
    story += [
        paragraph(
            "El núcleo Python calcula; views organiza las pantallas; ui y assets definen el aspecto. Los notebooks y documentos se generan desde las mismas tablas. El mapa de archivos indica qué abrir para explicar cada decisión."
        ),
        paragraph("Tareas con evidencia", 15, True, PETROL),
        paragraph(
            "8 bloques por provincia y 6 transversales. Todos corresponden a Eddy en esta copia. Las Issues enlazan archivos y criterios verificables; no implican participación ni aprobación de Carol."
        ),
        paragraph(
            '<link href="https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO" color="#0F5C5C">Abrir repositorio, historial y tareas en GitHub</link>'
        ),
        PageBreak(),
    ]

    story += title(
        "Resultados y defensa.",
        "Negocio primero · Método después · Código con evidencia",
    )
    rows = [
        [
            paragraph("Origen", bold=True, color=colors.white),
            paragraph("Laborable / día", bold=True, color=colors.white),
            paragraph("Dependencia", bold=True, color=colors.white),
        ]
    ]
    for key in ["malaga", "sevilla"]:
        item = summary[key]
        volume = (
            f"{item['top_workday_trips']:,.1f}".replace(",", "_")
            .replace(".", ",")
            .replace("_", ".")
        )
        rows.append(
            [
                paragraph(item["top_zone"], bold=True),
                paragraph(volume),
                paragraph(f"{item['top_dependency_pct']:.1f} %".replace(".", ",")),
            ]
        )
    story += [
        table(rows, [215, 145, WIDTH - 360]),
        Spacer(1, 14),
        paragraph("Guion individual · 30 minutos", 15, True, PETROL),
    ]
    story += [
        paragraph(
            "0–6 min: negocio y resultados. 6–15: datos, limpieza y ML. 15–20: demo local. 20–26: funciones clave y un test. 26–30: mejoras y preguntas."
        ),
        paragraph(
            "La instantánea evita descargas durante la exposición. El PDF, los notebooks y los CSV sirven de respaldo. Los enlaces permanentes abren las funciones del código revisado."
        ),
        paragraph("Entrega local", 15, True, PETROL),
        paragraph(
            "Abrir EMPEZAR-AQUI.html y, para la app, ABRIR-WINDOWS.bat. Destino solicitado: C:\\Users\\PC\\Documents\\COMMALAGA-SEVILLA\\COMMALAGA-DEMO-COMPLETO. El instalador conserva destinos no vacíos. Este entorno no ha escrito en el disco C: ni ha ejecutado Windows."
        ),
        paragraph("Límites y preparación personal", 15, True, PETROL),
        paragraph(
            "Cuatro fechas no representan la movilidad actual. DERA se descargó en 2026; no es una réplica de límites de 2023. El ML presenta separación interna moderada y requiere validación externa. No se declaran causas, rutas reales ni inversión óptima."
        ),
        paragraph(
            "Revisar teclado, zoom, pantalla y lectura de tablas en el equipo de presentación. La cobertura solo mide el núcleo Python y no certifica WCAG. Implementación asistida por IA, con procedencia y validaciones documentadas.",
            8,
        ),
    ]
    SimpleDocTemplate(
        str(ROOT / "docs/plan_distribucion.pdf"),
        pagesize=A4,
        title="COMMALAGA · Dossier individual",
        author="Eddy Santana Batista",
        leftMargin=44,
        rightMargin=44,
        topMargin=42,
        bottomMargin=60,
    ).build(story, onFirstPage=footer, onLaterPages=footer)
    print("Dossier individual generado")


if __name__ == "__main__":
    main()

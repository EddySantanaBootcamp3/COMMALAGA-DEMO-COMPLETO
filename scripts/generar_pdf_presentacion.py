"""Copia PDF de la presentación para exponer sin depender del navegador."""

import html
import io
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import fitz
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1280, 720
INK, PETROL = "#112B39", "#0F5C5C"


def clean(markup):
    return html.unescape(re.sub(r"<[^>]+>", " ", markup)).strip()


def text(page, value, x, top, width, size=21, bold=False, color=INK):
    """Dibuja desde arriba y devuelve el espacio libre que queda debajo."""
    style = ParagraphStyle(
        "slide",
        fontName="ManropeBold" if bold else "ManropeRegular",
        fontSize=size,
        leading=size * 1.28,
        textColor=colors.HexColor(color),
    )
    paragraph = Paragraph(html.escape(value), style)
    _, height = paragraph.wrap(width, HEIGHT)
    paragraph.drawOn(page, x, top - height)
    return top - height - 16


def svg_image(path):
    document = fitz.open(stream=path.read_bytes(), filetype="svg")
    return ImageReader(
        io.BytesIO(
            document[0].get_pixmap(matrix=fitz.Matrix(2, 2), alpha=True).tobytes("png")
        )
    )


def draw_table(page, markup, top):
    node = ET.fromstring(markup)
    rows = [
        [clean(ET.tostring(cell, encoding="unicode")) for cell in row]
        for row in node.findall("tr")
    ]
    result = Table(rows, colWidths=[(WIDTH - 136) / len(rows[0])] * len(rows[0]))
    result.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "ManropeRegular"),
                ("FONTNAME", (0, 0), (-1, 0), "ManropeBold"),
                ("FONTSIZE", (0, 0), (-1, -1), 18),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor(INK)),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PETROL)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("TOPPADDING", (0, 0), (-1, -1), 18),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 18),
                ("LINEBELOW", (0, 0), (-1, -1), 0.6, colors.HexColor("#DCE7E5")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    _, height = result.wrap(WIDTH - 136, HEIGHT)
    result.drawOn(page, 68, top - height)
    return top - height - 20


def main():
    for weight in ["Regular", "Bold"]:
        pdfmetrics.registerFont(
            TTFont("Manrope" + weight, str(ROOT / f"assets/Manrope-{weight}.ttf"))
        )
    slides = json.loads((ROOT / "presentacion/contenido.json").read_text())
    logo = svg_image(ROOT / "assets/logo.svg")
    page = canvas.Canvas(
        str(ROOT / "presentacion/presentacion.pdf"), pagesize=(WIDTH, HEIGHT)
    )
    page.setTitle("COMMALAGA · Movilidad Málaga–Sevilla")
    page.setAuthor("Eddy Santana Batista")
    for index, slide in enumerate(slides):
        page.setFillColor(colors.HexColor("#FAFDFC"))
        page.rect(0, 0, WIDTH, HEIGHT, fill=1, stroke=0)
        if slide.get("cover"):
            from PIL import Image as PillowImage

            with PillowImage.open(ROOT / "assets/hero_0.jpg") as photo:
                photo_width = HEIGHT * photo.width / photo.height
            page.saveState()
            clip = page.beginPath()
            clip.rect(570, 0, 710, HEIGHT)
            page.clipPath(clip, stroke=0)
            page.drawImage(
                str(ROOT / "assets/hero_0.jpg"),
                570 + (710 - photo_width) / 2,
                0,
                photo_width,
                HEIGHT,
            )
            page.restoreState()
            page.setFillColor(colors.white)
            diagonal = page.beginPath()
            diagonal.moveTo(0, 0)
            diagonal.lineTo(720, 0)
            diagonal.lineTo(900, HEIGHT)
            diagonal.lineTo(0, HEIGHT)
            diagonal.close()
            page.drawPath(diagonal, fill=1, stroke=0)
        page.setFillColor(colors.HexColor("#8CCD00"))
        page.rect(0, HEIGHT - 6, WIDTH, 6, fill=1, stroke=0)
        text(page, f"COMMALAGA / {index + 1:02d}", 68, 665, 1000, 12, True, "#315C42")
        cover = slide.get("cover", False)
        top = text(
            page,
            slide["title"],
            68,
            610,
            680 if cover else 1144,
            52 if cover else 37,
            True,
        )
        top = text(
            page,
            slide["subtitle"],
            68,
            top - 4,
            650 if cover else 1144,
            20,
            color=PETROL,
        )
        body = slide["body"]
        image = re.search(r'<img[^>]+src="([^"]+)"', body)
        if image:
            chart = svg_image(ROOT / "presentacion" / image.group(1))
            chart_height = min(330, top - 155)
            page.drawImage(
                chart,
                170,
                top - chart_height,
                940,
                chart_height,
                preserveAspectRatio=True,
                anchor="c",
                mask="auto",
            )
            top -= chart_height + 12
        for table_markup in re.findall(r"<table>.*?</table>", body, re.S):
            top = draw_table(page, table_markup, top - 4)
        numbers = re.findall(r"<b>(.*?)</b><span>(.*?)</span>", body)
        if numbers:
            for position, (value, label) in enumerate(numbers):
                left = 68 + position * 375
                text(page, clean(value), left, top - 15, 350, 50, True, PETROL)
                text(page, clean(label), left, top - 85, 350, 18)
            top -= 145
        if 'id="code-links"' in body:
            path = ROOT / "presentacion/enlaces_codigo.md"
            entries = re.findall(
                r"\| ([^|]+) \| \[[^]]+\]\((https://[^)]+)\)", path.read_text()
            )
            for label, url in entries:
                before = top
                top = text(
                    page, "→ " + label.strip(), 68, top - 2, 1110, 21, True, PETROL
                )
                page.linkURL(url, (68, top + 8, 1180, before), relative=0)
        else:
            for tag, markup in re.findall(r"<(p|h3)[^>]*>(.*?)</\1>", body, re.S):
                value = clean(markup)
                top = text(
                    page,
                    value,
                    68,
                    top - 4,
                    630 if cover else 1144,
                    22 if tag == "h3" else 20,
                    tag == "h3",
                )
        # Un fallo de maquetación se detecta al generar, antes de entregar.
        if top < 72:
            raise ValueError(
                f"El contenido desborda la diapositiva {index + 1}: revisar tamaño y espacios."
            )
        page.drawImage(logo, 68, 26, 185, 25, mask="auto")
        text(page, slide["source"], 285, 51, 900, 10, color="#435769")
        page.showPage()
    page.save()
    print("Presentación PDF generada: 12 páginas")


if __name__ == "__main__":
    main()

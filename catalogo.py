"""Genera un catálogo A4 desde la hoja Productos."""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import math
import re

import pandas as pd
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth

BASE = Path(__file__).resolve().parent
TINTA, PAPEL, COBRE = "#173D39", "#FAF7F1", "#924222"
CAMPOS = "Referencia Modelo Acabado Ancho Fondo Alto Tarifa Descuento".split()


def precio(tarifa, descuento):
    """El descuento se guarda como porcentaje Excel (0,15 equivale a 15 %)."""
    return (Decimal(str(tarifa)) * (1 - Decimal(str(descuento)))).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP)


def euros(valor):
    return f"{valor:,.2f}".translate(str.maketrans(",.", ".,")) + " €"


def leer(base):
    tabla = pd.read_excel(base / "tarifa.xlsx", sheet_name="Productos", header=2)[CAMPOS]
    if tabla.empty or tabla.isna().any().any() or tabla.Referencia.duplicated().any():
        raise ValueError("Comprueba las filas vacías, campos incompletos o referencias duplicadas.")
    for col in CAMPOS[3:]:
        tabla[col] = pd.to_numeric(tabla[col], errors="raise")
        if not tabla[col].map(math.isfinite).all():
            raise ValueError(col)
    if (tabla[CAMPOS[3:7]] <= 0).any().any() or not tabla.Descuento.between(0, 1).all():
        raise ValueError("Medidas y tarifa positivas. Descuento entre 0 % y 100 %.")
    productos = list(tabla.itertuples(index=False))
    for p in productos:
        if not re.fullmatch(r"[A-Z0-9-]{1,14}", str(p.Referencia)):
            raise ValueError(f"Referencia incorrecta: {p.Referencia}")
        with Image.open(base / "imagenes" / f"{p.Referencia}.jpg") as foto:
            if foto.width != foto.height:
                raise ValueError(f"Se necesita una foto cuadrada para {p.Referencia}")
            foto.verify()
    return productos


def generar(base=BASE):
    productos = leer(base)
    indices = math.ceil(len(productos) / 7)
    pdf = Canvas(str(base / "catalogo.pdf"), pagesize=(595, 842), invariant=1)
    pdf.setTitle("Narea | Mobiliario de baño · Colección 2027")
    pdf.setAuthor("Sebastián Merlo Pradas")

    def texto(x, y, cadena, tam=11, fuente="Helvetica", color=TINTA, limite=515):
        while stringWidth(cadena, fuente, tam) > limite and tam > 9:
            tam -= 1
        if stringWidth(cadena, fuente, tam) > limite:
            raise ValueError(f"Acorta el texto: {cadena}")
        pdf.setFillColor(HexColor(color))
        pdf.setFont(fuente, tam)
        pdf.drawString(x, y, cadena)

    def pagina(numero, seccion):
        pdf.setFillColor(HexColor(PAPEL))
        pdf.rect(0, 0, 595, 842, stroke=0, fill=1)
        texto(40, 800, "N A R E A", 14, "Helvetica-Bold")
        texto(395, 800, seccion, 10, limite=156)
        pdf.setStrokeColor(HexColor("#C4C9BD"))
        pdf.line(40, 57, 555, 57)
        texto(40, 34, "Sebastián Merlo Pradas    /    Catálogo de demostración    /    Datos ficticios", 9)
        texto(534, 34, f"{numero:02}", 10, "Helvetica-Bold")

    def foto(p, x, y, lado):
        pdf.drawImage(str(base / "imagenes" / f"{p.Referencia}.jpg"), x, y, lado, lado)

    pagina(1, "COLECCIÓN    /    2027")
    foto(productos[0], 40, 249, 515)
    texto(40, 159, "Narea", 90, "Times-Roman")
    texto(42, 105, "Mobiliario de baño", 26, "Times-Italic", COBRE)
    pdf.showPage()

    for bloque in range(indices):
        pagina(2 + bloque, "ÍNDICE    /    2027")
        texto(40, 722, "La colección", 46, "Times-Roman")
        texto(40, 690, "Selecciona un modelo para ir a su ficha. Medidas en centímetros.", 12)
        for j, p in enumerate(productos[bloque * 7:bloque * 7 + 7]):
            i = bloque * 7 + j
            y = 597 - 80 * j
            foto(p, 40, y, 65)
            texto(128, y + 36, str(p.Modelo), 23, "Times-Roman", limite=320)
            texto(128, y + 13, f"{p.Acabado}    /    Ancho {p.Ancho:g} cm", limite=340)
            texto(506, y + 25, f"{2 + indices + i:02}", 16, "Helvetica-Bold", COBRE)
            pdf.linkAbsolute("", str(i), (40, y, 555, y + 65))
        texto(40, 79, "Imágenes generadas con IA. Precios de ejemplo en euros, sin IVA.", 10)
        pdf.showPage()

    for i, p in enumerate(productos):
        pdf.bookmarkPage(str(i))
        pdf.addOutlineEntry(str(p.Modelo), str(i))
        pagina(2 + indices + i, f"REF.    /    {p.Referencia}")
        foto(p, 40, 265, 515)
        texto(40, 207, str(p.Modelo), 48, "Times-Roman", limite=490)
        texto(40, 177, f"Mueble suspendido   /   {p.Acabado}   /   {p.Ancho:g} × {p.Fondo:g} × {p.Alto:g} cm", 13)
        texto(40, 154, "Ancho × fondo × alto. Solo mueble, sin lavabo, grifería ni accesorios.", 10)
        for x, titulo, valor in [(40, "TARIFA", euros(p.Tarifa)),
                                 (226, "DESCUENTO", f"{p.Descuento * 100:g} %".replace(".", ",")),
                                 (384, "NETO SIN IVA", euros(precio(p.Tarifa, p.Descuento)))]:
            texto(x, 113, titulo, 10, "Helvetica-Bold")
            texto(x, 81, valor, 23, "Helvetica-Bold", COBRE, 162)
        pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    generar()
    print("Catálogo actualizado:", BASE / "catalogo.pdf")

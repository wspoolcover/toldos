# -*- coding: utf-8 -*-
"""
Vista previa (NO es FreeCAD): dibuja la misma geometria de ventanas_spec.py en SVG y PDF
para comprobar medidas y disposicion sin abrir FreeCAD.

  python3 previsualizar.py       ->  vista-previa/Vxx.svg y vista-previa/croquis_ventanas_preview.pdf   (espanol)
  python3 previsualizar.py ro    ->  vista-previa/Cerere_Oferta_Tamplarie_Mojacar_RO.pdf               (rumano, solo PDF)
"""
import os
import sys

from reportlab.graphics import renderPDF, renderSVG
from reportlab.graphics.shapes import Drawing, Group, Line, Rect, String
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

import traduccion_ro
import ventanas_spec as spec

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "vista-previa")
PW, PH = 842, 595                                   # A4 apaisado en puntos

RELLENO = {"marco": HexColor(spec.COLOR_PVC[1]), "vacio": white, "vidrio": HexColor("#E6F3FB"),
           "metal": HexColor("#D9D9D9")}
TRAZO = {                                           # (color, grosor)
    "Marco": (HexColor("#03283A"), 1.2), "Hojas": (HexColor("#03283A"), 0.9),
    "Vidrio": (HexColor("#5A8FAE"), 0.6), "Apertura": (HexColor("#222222"), 0.9),
    "Herrajes": (HexColor("#C0392B"), 1.0),
}
COTA = HexColor("#444444")


def _fuentes(idioma):
    """Rumano necesita ă ș ț (no estan en Helvetica/WinAnsi): se usa DejaVu Sans."""
    if idioma == "ro":
        base = "/usr/share/fonts/truetype/dejavu/"
        pdfmetrics.registerFont(TTFont("DejaVu", base + "DejaVuSans.ttf"))
        pdfmetrics.registerFont(TTFont("DejaVu-Bold", base + "DejaVuSans-Bold.ttf"))
        return "DejaVu", "DejaVu-Bold"
    return "Helvetica", "Helvetica-Bold"


def dibujar(v, idioma="es", caja=None):
    """`caja`: lista de (texto, negrita) que se dibuja en un recuadro arriba a la derecha (precios)."""
    T = traduccion_ro.tr if idioma == "ro" else (lambda s: s)
    F, FB = _fuentes(idioma)
    capas, cotas, textos = spec.generar(v)
    w, h = v["ancho"], v["alto"]
    d = Drawing(PW, PH)
    d.add(Rect(0, 0, PW, PH, fillColor=white, strokeColor=None))

    # Cabecera
    d.add(String(30, PH - 36, "%s  -  %s" % (v["ref"], T(v["nombre"])), fontName=FB, fontSize=16))
    d.add(String(30, PH - 54, traduccion_ro.CABECERA[idioma] % (v["uds"], spec.cm(w), spec.cm(h)),
                 fontName=F, fontSize=10))
    y_txt = PH - 70
    for linea in spec.GENERAL + list(v["notas"]):
        d.add(String(30, y_txt, T(linea), fontName=F, fontSize=8, fillColor=HexColor("#555555")))
        y_txt -= 11

    if caja:
        ancho_caja, alto_linea = 232, 13
        alto_caja = alto_linea * len(caja) + 8
        x0 = PW - 30 - ancho_caja
        y0 = PH - 22 - alto_caja
        d.add(Rect(x0, y0, ancho_caja, alto_caja, fillColor=HexColor("#F3F8FB"),
                   strokeColor=HexColor("#5A8FAE"), strokeWidth=0.8))
        for i, (texto, negrita) in enumerate(caja):
            d.add(String(x0 + 8, y0 + alto_caja - 14 - i * alto_linea, texto,
                         fontName=FB if negrita else F, fontSize=9 if not negrita else 9.5,
                         fillColor=HexColor("#03283A")))

    # Area de dibujo (deja sitio a las cotas)
    margen = 420
    area_x0, area_x1, area_y0, area_y1 = 30, PW - 30, 30, y_txt - 10
    s = min((area_x1 - area_x0) / (w + 2 * margen), (area_y1 - area_y0) / (h + 2 * margen))
    tx = area_x0 + ((area_x1 - area_x0) - s * w) / 2.0
    ty = area_y0 + ((area_y1 - area_y0) - s * h) / 2.0

    def X(x): return tx + x * s
    def Y(y): return ty + y * s

    # Rellenos (en orden de capa) y despues los trazos
    for capa in spec.CAPAS:
        for p in capas[capa]:
            if p[0] == "rect" and p[5]:
                d.add(Rect(X(p[1]), Y(p[2]), (p[3] - p[1]) * s, (p[4] - p[2]) * s,
                           fillColor=RELLENO[p[5]], strokeColor=None))
    for capa in spec.CAPAS:
        color, grosor = TRAZO[capa]
        for (a, b, c, e) in spec.segmentos_de_capa(capas[capa]):
            d.add(Line(X(a), Y(b), X(c), Y(e), strokeColor=color, strokeWidth=grosor))

    for t in textos:
        x, y, texto, tam = t[:4]
        if len(t) > 4 and t[4] == "aviso":              # nota para el fabricante: roja, alineada a la izquierda
            d.add(String(X(x), Y(y), T(texto), fontName=FB if texto.startswith("ATENCI") else F, fontSize=10,
                         textAnchor="start", fillColor=HexColor("#B3261E")))
            continue
        d.add(String(X(x), Y(y), T(texto), fontName=F, fontSize=tam, textAnchor="middle",
                     fillColor=HexColor("#333333")))

    # Cotas
    def tick(px, py):
        d.add(Line(px - 3, py - 3, px + 3, py + 3, strokeColor=COTA, strokeWidth=0.8))

    for (tipo, a, b, pos, ref, texto) in cotas:
        if tipo == "H":
            d.add(Line(X(a), Y(ref) - 2 * (1 if pos < ref else -1), X(a), Y(pos) + (4 if pos < ref else -4),
                       strokeColor=COTA, strokeWidth=0.4))
            d.add(Line(X(b), Y(ref) - 2 * (1 if pos < ref else -1), X(b), Y(pos) + (4 if pos < ref else -4),
                       strokeColor=COTA, strokeWidth=0.4))
            d.add(Line(X(a), Y(pos), X(b), Y(pos), strokeColor=COTA, strokeWidth=0.7))
            tick(X(a), Y(pos)); tick(X(b), Y(pos))
            d.add(String((X(a) + X(b)) / 2.0, Y(pos) - 11, texto, fontSize=10, textAnchor="middle",
                         fontName=FB, fillColor=COTA))
        else:
            sg = 1 if pos > ref else -1
            d.add(Line(X(ref) + 2 * sg, Y(a), X(pos) + 4 * sg, Y(a), strokeColor=COTA, strokeWidth=0.4))
            d.add(Line(X(ref) + 2 * sg, Y(b), X(pos) + 4 * sg, Y(b), strokeColor=COTA, strokeWidth=0.4))
            d.add(Line(X(pos), Y(a), X(pos), Y(b), strokeColor=COTA, strokeWidth=0.7))
            tick(X(pos), Y(a)); tick(X(pos), Y(b))
            etiqueta = String(0, 0, texto, fontSize=10, textAnchor="middle", fontName=FB, fillColor=COTA)
            d.add(Group(etiqueta, transform=(0, 1, -1, 0, X(pos) - 6 * sg - (4 if sg < 0 else 0), (Y(a) + Y(b)) / 2.0)))
    return d


def main():
    os.makedirs(SALIDA, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "ro":
        ruta = os.path.join(SALIDA, "Cerere_Oferta_Tamplarie_Mojacar_RO.pdf")
        pdf = canvas.Canvas(ruta, pagesize=(PW, PH))
        pdf.setTitle("Cerere ofertă - tâmplărie PVC - Mojácar")
        for v in spec.VENTANAS:
            renderPDF.draw(dibujar(v, "ro"), pdf, 0, 0)
            pdf.showPage()
        pdf.save()
        print("PDF en rumano:", ruta)
        return
    pdf = canvas.Canvas(os.path.join(SALIDA, "croquis_ventanas_preview.pdf"), pagesize=(PW, PH))
    pdf.setTitle("Croquis ventanas Cristobal (vista previa)")
    for v in spec.VENTANAS:
        d = dibujar(v)
        renderSVG.drawToFile(d, os.path.join(SALIDA, "%s.svg" % v["ref"]))
        renderPDF.draw(d, pdf, 0, 0)
        pdf.showPage()
    pdf.save()
    print("Vista previa escrita en", SALIDA)


if __name__ == "__main__":
    main()

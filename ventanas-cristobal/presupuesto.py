# -*- coding: utf-8 -*-
"""
Presupuesto de ventanas (Mojacar): pagina resumen con precios + los 7 croquis, cada uno con su recuadro de precio.

  python3 presupuesto.py   ->  presupuesto/Presupuesto_Ventanas_Mojacar.pdf

Los precios salen de precios_proveedores.py (proveedor elegido en PROVEEDOR_BASE), tal como los ofrece el
proveedor: SIN margen, SIN IVA, SIN premarco. Para tener la columna "con instalacion" hay que rellenar
INSTALACION_EUR_UD (EUR por unidad y por posicion; "*" vale para todas). Vacio = pendiente (la hoja sale como borrador).
"""
import os
import sys
import textwrap

sys.dont_write_bytecode = True

from reportlab.graphics import renderPDF
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle

import precios_proveedores as precios
import previsualizar
import ventanas_spec as spec

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "presupuesto")
PW, PH = previsualizar.PW, previsualizar.PH

PROVEEDOR_BASE = "optimedia"          # el mas barato de los tres, con el color exacto (Brillantblau)
FECHA = "11/12/2026"
INSTALACION_EUR_UD = {}               # ej.: {"*": 60.0} o {"V01": 55.0, "V02": 90.0, ...}
POSICIONES_A_CONFIRMAR = ("V03", "V05", "V06")   # fijo inferior del proveedor base: 15 cm de cristal en vez de 20

AZUL = HexColor("#03283A")


def eur(x):
    return ("{:,.2f}".format(x)).replace(",", "X").replace(".", ",").replace("X", ".") + " €"


def instalacion(ref):
    return INSTALACION_EUR_UD.get(ref, INSTALACION_EUR_UD.get("*"))


def filas():
    """Una fila por posicion con precios redondeados a cent. (PU x uds = total, sin diferencias de cent.)."""
    out = []
    for v in spec.VENTANAS:
        ref, uds = v["ref"], v["uds"]
        pu = round(precios.precio_linea(PROVEEDOR_BASE, ref) / uds, 2)
        ins = instalacion(ref)
        out.append({
            "ref": ref, "nombre": v["nombre"], "uds": uds,
            "medidas": "%s x %s" % (spec.cm(v["ancho"]), spec.cm(v["alto"])),
            "pu": pu, "total": round(pu * uds, 2),
            "ins": ins, "total_con": None if ins is None else round((pu + ins) * uds, 2),
            "a_confirmar": ref in POSICIONES_A_CONFIRMAR,
        })
    return out


def caja_precio(f):
    asterisco = " (*)" if f["a_confirmar"] else ""
    lineas = [("Precio sin instalación%s" % asterisco, True),
              ("%s x %d ud = %s" % (eur(f["pu"]), f["uds"], eur(f["total"])), False)]
    if f["ins"] is None:
        lineas.append(("Con instalación: pendiente", False))
    else:
        lineas += [("Con instalación: %s x %d ud" % (eur(f["pu"] + f["ins"]), f["uds"]), True),
                   ("= %s" % eur(f["total_con"]), False)]
    lineas.append(("No incluye premarco ni IVA", False))
    if f["a_confirmar"]:
        lineas.append(("(*) fijo inferior con 15 cm de cristal: a confirmar", False))
    return lineas


def pagina_resumen(pdf, rows):
    F, FB = "Helvetica", "Helvetica-Bold"
    pendiente = any(r["ins"] is None for r in rows)
    pdf.setFillColor(AZUL)
    pdf.setFont(FB, 20)
    pdf.drawString(30, PH - 42, "PRESUPUESTO - VENTANAS DE PVC")
    pdf.setFont(F, 10)
    pdf.drawString(30, PH - 60, "Vivienda en Mojácar (Almería)  -  Cliente: Cristóbal  -  Fecha: %s" % FECHA)
    pdf.drawString(30, PH - 74, "Grupo WS Cover S.L.U. - WS Ventanas  -  Albox (Almería)  -  Tel. +34 667 48 03 63")
    if pendiente:
        pdf.setFillColor(HexColor("#C0392B"))
        pdf.setFont(FB, 11)
        pdf.drawRightString(PW - 30, PH - 42, "BORRADOR - falta el precio de instalación")
    pdf.setFillColor(HexColor("#333333"))
    pdf.setFont(F, 8.5)
    for i, linea in enumerate(spec.GENERAL):
        pdf.drawString(30, PH - 92 - i * 11, linea.replace("PVC VEKA Softline 76 - ", "Color: "))

    est = ParagraphStyle("c", fontName=F, fontSize=8.5, leading=10)
    estb = ParagraphStyle("b", fontName=FB, fontSize=8.5, leading=10)
    cab = ["Pos.", "Descripción", "Uds.", "Medidas (cm)\nancho x alto", "P.U. sin\ninstalación",
           "Total sin\ninstalación", "Instalación\npor ud", "Total con\ninstalación"]
    datos = [cab]
    for r in rows:
        datos.append([r["ref"], Paragraph(r["nombre"] + (" (*)" if r["a_confirmar"] else ""), est), str(r["uds"]),
                      r["medidas"], eur(r["pu"]), eur(r["total"]),
                      "pendiente" if r["ins"] is None else eur(r["ins"]),
                      "pendiente" if r["total_con"] is None else eur(r["total_con"])])
    t_sin = round(sum(r["total"] for r in rows), 2)
    t_con = None if pendiente else round(sum(r["total_con"] for r in rows), 2)
    datos.append(["", Paragraph("TOTAL (17 unidades) - IVA no incluido", estb), str(sum(r["uds"] for r in rows)),
                  "", "", eur(t_sin), "", "pendiente" if t_con is None else eur(t_con)])
    anchos = [34, 316, 34, 82, 74, 84, 74, 84]
    tabla = Table(datos, colWidths=anchos, repeatRows=1)
    tabla.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, 0), FB, 8.5), ("FONT", (0, 1), (-1, -1), F, 8.5),
        ("FONT", (0, -1), (-1, -1), FB, 9),
        ("BACKGROUND", (0, 0), (-1, 0), AZUL), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (2, 0), (2, -1), "CENTER"), ("ALIGN", (3, 0), (3, -1), "CENTER"),
        ("ALIGN", (4, 0), (-1, -1), "RIGHT"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, HexColor("#9FB6C3")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, HexColor("#F3F8FB")]),
        ("BACKGROUND", (0, -1), (-1, -1), HexColor("#DCEAF2")),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    ancho, alto = tabla.wrapOn(pdf, PW - 60, PH)
    y_tabla = PH - 112 - alto
    tabla.drawOn(pdf, 30, y_tabla)

    obs = ["No incluye premarco.",
           "Precios en euros, sin IVA. Suministro de la carpintería; el precio \"con instalación\" suma la colocación en obra.",
           "Transporte hasta la obra (Mojácar): pendiente de confirmar, no incluido en los totales.",
           "Batientes y fijos: PVC VEKA 76 MD foliado \"Brillantblau\" (azul brillante) por dentro y por fuera. "
           "Cristal doble 24 mm (Ar + bajo emisivo; 28 mm laminado en los fijos V04).",
           "(*) Correderas V03, V05 y V06 (Cortizo C70): fijo inferior como ventana independiente acoplada, con 26 cm en total y "
           "15 cm de cristal (el croquis pide 20 cm de cristal); V03 queda en 126 cm de alto. Pendiente de confirmar."]
    y = y_tabla - 18
    pdf.setFont(FB, 9); pdf.setFillColor(AZUL)
    pdf.drawString(30, y, "Observaciones")
    pdf.setFont(F, 8.5); pdf.setFillColor(HexColor("#333333"))
    for linea in obs:
        for i, trozo in enumerate(textwrap.wrap(linea, 165)):
            y -= 12
            pdf.drawString(36 if i == 0 else 43, y, ("- " if i == 0 else "") + trozo)
    pdf.showPage()
    return t_sin, t_con


def main():
    os.makedirs(SALIDA, exist_ok=True)
    ruta = os.path.join(SALIDA, "Presupuesto_Ventanas_Mojacar.pdf")
    pdf = canvas.Canvas(ruta, pagesize=(PW, PH))
    pdf.setTitle("Presupuesto ventanas PVC - Mojacar")
    rows = filas()
    t_sin, t_con = pagina_resumen(pdf, rows)
    for v, r in zip(spec.VENTANAS, rows):
        renderPDF.draw(previsualizar.dibujar(v, caja=caja_precio(r)), pdf, 0, 0)
        pdf.showPage()
    pdf.save()
    print("Presupuesto:", ruta)
    print("Total sin instalacion: %s | con instalacion: %s" % (
        eur(t_sin), "pendiente" if t_con is None else eur(t_con)))


if __name__ == "__main__":
    main()

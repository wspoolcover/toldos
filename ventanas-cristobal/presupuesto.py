# -*- coding: utf-8 -*-
"""
Presupuesto de ventanas (Mojacar): pagina resumen con precios + los 7 croquis, cada uno con su recuadro de precio.

  python3 presupuesto.py   ->  presupuesto/Presupuesto_Ventanas_Mojacar.pdf

Los costes salen de precios_proveedores.py (proveedor elegido en PROVEEDOR_BASE) y se pasan a precio de VENTA con la
regla de reglas_precio.py: (coste + transporte) x 1,30 + instalacion por ventana. Obra nueva = premarco obligatorio:
mientras reglas_precio.PREMARCO_EUR_UD este vacio la hoja sale como BORRADOR. Precios SIN IVA.
El PDF del cliente nunca muestra costes del proveedor ni el margen.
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
import reglas_precio as regla
import previsualizar
import ventanas_spec as spec

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "presupuesto")
PW, PH = previsualizar.PW, previsualizar.PH

PROVEEDOR_BASE = "optimedia"          # el mas barato de los tres, con el color exacto (Brillantblau)
FECHA = "12/12/2026"
POSICIONES_A_CONFIRMAR = ("V03", "V05", "V06")   # fijo inferior del proveedor base: 15 cm de cristal en vez de 20

AZUL = HexColor("#03283A")


def eur(x):
    return ("{:,.2f}".format(x)).replace(",", "X").replace(".", ",").replace("X", ".") + " €"


def filas():
    """Una fila por posicion a precio de VENTA, redondeada a cent. (PU x uds = total, sin diferencias de cent.)."""
    costes = {v["ref"]: round(precios.precio_linea(PROVEEDOR_BASE, v["ref"]) / v["uds"], 2) for v in spec.VENTANAS}
    k = regla.factor_venta(sum(costes[v["ref"]] * v["uds"] for v in spec.VENTANAS))
    out = []
    for v in spec.VENTANAS:
        ref, uds = v["ref"], v["uds"]
        pu = round(costes[ref] * k, 2)
        ins = regla.INSTALACION_TARIFA[ref]
        out.append({
            "ref": ref, "nombre": v["nombre"], "uds": uds,
            "medidas": "%s x %s" % (spec.cm(v["ancho"]), spec.cm(v["alto"])),
            "pu": pu, "total": round(pu * uds, 2),
            "ins": ins, "total_con": round((pu + ins) * uds, 2),
            "a_confirmar": ref in POSICIONES_A_CONFIRMAR,
        })
    return out


def premarco_pendiente():
    return regla.OBRA_NUEVA and not regla.PREMARCO_EUR_UD


def caja_precio(f):
    asterisco = " (*)" if f["a_confirmar"] else ""
    lineas = [("Suministro%s (transporte incluido)" % asterisco, True),
              ("%s x %d ud = %s" % (eur(f["pu"]), f["uds"], eur(f["total"])), False),
              ("Con instalación: %s x %d ud" % (eur(f["pu"] + f["ins"]), f["uds"]), True),
              ("= %s" % eur(f["total_con"]), False)]
    if premarco_pendiente():
        lineas.append(("Premarco (obra nueva): precio pendiente", False))
    lineas.append(("IVA no incluido", False))
    if f["a_confirmar"]:
        lineas.append(("(*) fijo inferior con 15 cm de cristal: a confirmar", False))
    return lineas


def pagina_resumen(pdf, rows):
    F, FB = "Helvetica", "Helvetica-Bold"
    pendiente = premarco_pendiente()
    pdf.setFillColor(AZUL)
    pdf.setFont(FB, 20)
    pdf.drawString(30, PH - 42, "PRESUPUESTO - VENTANAS DE PVC")
    pdf.setFont(F, 10)
    pdf.drawString(30, PH - 60, "Vivienda en Mojácar (Almería)  -  Cliente: Cristóbal  -  Fecha: %s" % FECHA)
    pdf.drawString(30, PH - 74, "Grupo WS Cover S.L.U. - WS Ventanas  -  Albox (Almería)  -  Tel. +34 667 48 03 63")
    if pendiente:
        pdf.setFillColor(HexColor("#C0392B"))
        pdf.setFont(FB, 11)
        pdf.drawRightString(PW - 30, PH - 42, "BORRADOR - falta el precio del premarco")
    pdf.setFillColor(HexColor("#333333"))
    pdf.setFont(F, 8.5)
    for i, linea in enumerate(spec.GENERAL):
        pdf.drawString(30, PH - 92 - i * 11, linea.replace("PVC VEKA Softline 76 - ", "Color: "))

    est = ParagraphStyle("c", fontName=F, fontSize=8.5, leading=10)
    estb = ParagraphStyle("b", fontName=FB, fontSize=8.5, leading=10)
    cab = ["Pos.", "Descripción", "Uds.", "Medidas (cm)\nancho x alto", "P.U.\nsuministro",
           "Total\nsuministro", "Instalación\npor ud", "Total con\ninstalación"]
    datos = [cab]
    for r in rows:
        datos.append([r["ref"], Paragraph(r["nombre"] + (" (*)" if r["a_confirmar"] else ""), est), str(r["uds"]),
                      r["medidas"], eur(r["pu"]), eur(r["total"]),
                      eur(r["ins"]), eur(r["total_con"])])
    t_sin = round(sum(r["total"] for r in rows), 2)
    t_con = round(sum(r["total_con"] for r in rows), 2)
    datos.append(["", Paragraph("TOTAL (17 unidades) - IVA no incluido", estb), str(sum(r["uds"] for r in rows)),
                  "", "", eur(t_sin), "", eur(t_con)])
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

    obs = ["Obra nueva: la carpintería se monta sobre premarco. El precio del premarco está pendiente y no figura en los totales."
           if pendiente else "Obra nueva: precios con premarco incluido.",
           "Precios en euros, sin IVA. El suministro incluye el transporte hasta la obra (Mojácar); el precio \"con instalación\" "
           "suma la colocación en obra.",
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
    print("Total suministro (transporte incl.): %s | con instalacion: %s | premarco: %s" % (
        eur(t_sin), eur(t_con), "pendiente" if premarco_pendiente() else "incluido"))


if __name__ == "__main__":
    main()

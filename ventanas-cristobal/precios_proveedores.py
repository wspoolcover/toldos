# -*- coding: utf-8 -*-
"""
Precios recibidos de los proveedores rumanos (ofertas de diciembre 2026) para el proyecto de Mojacar.

Todos los importes son EUR, sin IVA (0 % intracomunitario), SIN montaje/instalacion y SIN premarco.
`lineas` = importe de cada posicion (ud x precio unitario) a precio de lista, tal como figura en la oferta.
`factor` = descuentos de la oferta acumulados (p. ej. 15 % + 5 % -> 0,85 * 0,95).
`extras` = conceptos que la oferta suma aparte (embalaje, transporte), ya con su importe final.

Ejecutar `python3 precios_proveedores.py` comprueba que las cuentas de cada oferta cuadran con
los totales impresos en los PDF originales.
"""
import sys

sys.dont_write_bytecode = True

PROVEEDORES = {
    "optimedia": {
        "nombre": "Optimedia (Oradea)",
        "oferta": "WS Cover- Mojacar.pdf (04/12/2026) + WS Cover- Mojacar Slide mod 1.pdf (11/12/2026)",
        "sistema": "V01, V02, V04, V07: VEKA 76 MD (OptiFusion) - V03, V05, V06: Cortizo C70 corredera + ventana fija inferior acoplada",
        "color": 'Blanco foliado "Brillantblau" int./ext. (= VEKA "Azul brillante")',
        "incoterm": "EXW Oradea; embalaje incluido",
        "plazo": "5 semanas",
        "validez": "30 dias naturales (hasta 03/01/2027), firmada y devuelta en 10 dias",
        "lineas": {"V01": 2039.82, "V02": 5402.26, "V04": 749.72, "V07": 246.04,
                   "V03": 964.77, "V05": 1433.78, "V06": 999.20},   # correderas: oferta "Slide mod 1" (11/12)
        "factor": 0.70,                       # "Additional discount 30 %" en ambos PDF
        "extras": [],                         # transporte a Mojacar: NO incluido
        "total_oferta": 5906.49 + 2378.43,    # 5.906,49 (batientes/fijos) + 2.378,43 (correderas con fijo inferior)
        "notas": [
            "Correderas V03, V05, V06: Cortizo C70 + ventana fija inferior independiente acoplada (perfil de acople).",
            "El fijo mide 26 cm en total con cristal de 15 cm (pedido: cristal de 20 cm): lo hicieron con el minimo que pueden fabricar.",
            "V03 sale de 126 cm de alto (998 corredera + 260 fijo + 2 acople), no 125.",
            "Soldadura Graf no disponible en esas posiciones; herraje plateado (no hay herraje de color en PVC).",
            "Transporte a Mojacar no incluido (EXW).",
        ],
    },
    "madrugada": {
        "nombre": "Madrugada (Bihor)",
        "oferta": "957533 WS Cover Mojacar Oferta Uw.pdf (03/12/2026)",
        "sistema": "greenEvolution 76 Premium MD (corredera con fijo inferior)",
        "color": "Stahlblau RAL 5011 (azul acero oscuro; no tienen azul claro)",
        "incoterm": "Transporte 1.000 EUR incluido en la oferta; pago en RON al cambio BNR",
        "plazo": "6-8 semanas laborables",
        "validez": "7 dias desde 03/12/2026 (hasta 10/12/2026)",
        "lineas": {"V01": 1488.80, "V02": 4780.04, "V03": 947.81, "V04": 487.98,
                   "V05": 1428.62, "V06": 990.74, "V07": 176.53},
        "factor": 0.85,                       # 15 % sobre carpinteria y 15 % sobre paquete termoizolante
        "extras": [("Transporte", 1000.00)],
        "total_oferta": 9755.44,
        "notas": [
            "V05 ofertada con 2 hojas (no tienen corredera de 3 carriles); fijo inferior con cristal de 23 cm.",
            "Cristal de control solar (SUN 35) y color Stahlblau, mas oscuro que el pedido.",
        ],
    },
    "termoplast": {
        "nombre": "Termoplast (REHAU)",
        "oferta": "Grupo Wscover S.l.u. Nueva oferta.pdf (05/12/2026)",
        "sistema": "REHAU Synego MD (batientes/fijos) y Slinova D (correderas)",
        "color": "Foliado 'Non-STANDARD' (por concretar con ellos)",
        "incoterm": "Embalaje 438,53 + transporte especial 1.500 EUR incluidos en el total",
        "plazo": "no indicado",
        "validez": "7 dias desde 05/12/2026 (hasta 12/12/2026); el 5 % promocional, hasta fin de ano",
        "lineas": {"V01": 1663.30, "V02": 4643.89, "V03": 903.09, "V04": 597.79,
                   "V05": 1648.98, "V06": 946.11, "V07": 199.12},
        "factor": 0.85 * 0.95,                # 15 % descuento + 5 % promocional
        "extras": [("Embalaje", 438.53), ("Transporte especial", 1500.00)],
        "total_oferta": 10499.87,
        "notas": [
            "Las correderas V03, V05 y V06 salen marcadas 'fuera de garantia' (altura fuera de limites).",
            "Fijo inferior con cristal de 14 cm (no 20) y color por confirmar.",
        ],
    },
}

REFS = ["V01", "V02", "V03", "V04", "V05", "V06", "V07"]


def precio_linea(prov, ref):
    """Importe de la posicion tras descuentos (sin embalaje/transporte)."""
    p = PROVEEDORES[prov]
    return round(p["lineas"][ref] * p["factor"], 2)


def total(prov, con_extras=True):
    p = PROVEEDORES[prov]
    t = round(sum(p["lineas"].values()) * p["factor"], 2)
    if con_extras:
        t += sum(e[1] for e in p["extras"])
    return round(t, 2)


def verificar():
    ok = True
    for prov, p in PROVEEDORES.items():
        calculado = total(prov)
        dif = round(calculado - p["total_oferta"], 2)
        marca = "OK " if abs(dif) <= 0.05 else "DIF"
        ok &= abs(dif) <= 0.05
        print("%s %-11s total calculado %9.2f  oferta %9.2f  dif %5.2f" % (
            marca, prov, calculado, p["total_oferta"], dif))
    return ok


if __name__ == "__main__":
    sys.exit(0 if verificar() else 1)

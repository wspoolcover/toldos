# -*- coding: utf-8 -*-
"""
Regla de precio de VENTA de ventanas (WS Ventanas) - dictada por Florin el 12/12/2026.

  PVP al cliente = (coste del proveedor + transporte) x (1 + MARGEN) + instalacion por ventana (+ premarco en obra nueva)

Valores y estado:
  MARGEN_SOBRE_COSTE   30 %: "nosotros ganamos el 30 % de la ventana". Se aplica sobre el coste (x1,30).
                       PENDIENTE de confirmar si es sobre coste (x1,30) o sobre venta (/0,70).
  TRANSPORTE_EUR       2.000 EUR a coste (regla del 27-11 que figura en el Drive). Se reparte entre las lineas en
                       proporcion al coste y lleva el mismo margen. PENDIENTE: precio real del proveedor.
  INSTALACION_TARIFA   EUR por unidad y posicion, tarifas por pieza de la "Regla de precios v3" del Drive (25-11),
                       que figura como PROPUESTA sin aprobar. La clasificacion por posicion la hizo Claude:
                       normal 175, balconera 250, grande 300, corredera grande 450. NO incluye el "fijo por obra"
                       de 450 EUR de esa propuesta (Florin pidio solo precio por ventana).
  PREMARCO             Obra nueva: SIEMPRE premarco. Obra vieja: no se puede poner premarco (y cambia el montaje:
                       p. ej. retirada de la ventana antigua). Precio del premarco: pendiente (hay que pedirlo).
"""

MARGEN_SOBRE_COSTE = 0.30
TRANSPORTE_EUR = 2000.0

INSTALACION_TARIFA = {
    "V01": 175.0,   # ventana normal (1,30 m2)
    "V02": 250.0,   # balconera
    "V03": 300.0,   # corredera + fijo, 2,52 m2: grande
    "V04": 175.0,   # fijo normal (1,89 m2, 2,10 m de alto)
    "V05": 450.0,   # corredera grande (2,80 m de ancho, 3 hojas)
    "V06": 300.0,   # corredera 2,73 m2: grande
    "V07": 175.0,   # ventana normal
}

OBRA_NUEVA = True          # Mojacar: obra nueva -> premarco obligatorio
PREMARCO_EUR_UD = {}       # EUR de venta por unidad y posicion; vacio = pendiente


def factor_venta(coste_total):
    """Multiplicador que pasa el coste unitario del proveedor a precio de venta (transporte incluido)."""
    return (coste_total + TRANSPORTE_EUR) / coste_total * (1.0 + MARGEN_SOBRE_COSTE)

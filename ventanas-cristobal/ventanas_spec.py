# -*- coding: utf-8 -*-
"""
Ventanas de Cristobal (Mojacar) - PVC VEKA Softline 76, azul claro.
Solicitud de presupuesto a Sanaluz.

Este modulo NO depende de FreeCAD. Define las ventanas y calcula su geometria 2D;
la usan tanto `crear_croquis_freecad.py` (FreeCAD) como `previsualizar.py` (SVG/PDF).

Convenciones
  - Unidades: mm.  Origen: esquina inferior izquierda del marco.  Y hacia arriba.
  - Vista INTERIOR (como marca la hoja de pedido).
  - Las medidas del pedido son del marco exterior (ancho x alto).
  - MARCO / HOJA son anchos visibles ORIENTATIVOS, solo para dibujar el croquis.

Primitivas de cada capa
  ('rect', x0, y0, x1, y1, relleno)   relleno: 'marco' | 'vacio' | 'vidrio' | 'metal' | None (solo la vista previa lo usa)
  ('seg',  x0, y0, x1, y1)
Textos: (x, y, texto, tamano) o (x, y, texto, tamano, "aviso").  Cotas: (tipo, a, b, pos, ref, texto) con tipo 'H' o 'V'.
  "aviso" = nota para el fabricante: texto rojo, alineado a la izquierda en x (por debajo del croquis).

REGLA DEL PEDIDO (confirmada por el cliente): cuando un fijo inferior se pide "de N cm de CRISTAL", N es la altura
VISIBLE del cristal (marco inferior y travesano van aparte). Ademas de dibujarlo y acotarlo, `_corredera` anade
siempre la nota "ATENCION - NOTA PARA EL FABRICANTE" debajo del croquis (FreeCAD y PDF es/ro).
"""

MARCO = 70            # ancho visto del marco (mm)
HOJA = 60             # ancho visto de la hoja (mm)
HOLGURA_FIJO = 15     # holgura marco/travesano -> cristal del fijo (mm)
CAPAS = ("Marco", "Hojas", "Vidrio", "Apertura", "Herrajes")

# --------------------------------------------------------------------------------------
# DATOS DEL PEDIDO  (cm del pedido -> mm aqui)
# --------------------------------------------------------------------------------------
# "Azul claro" pedido: de la carta de colores VEKA (foliados) el azul mas claro es "Azul brillante".
# Los otros azules (Azul acero, Azul cobalto) son oscuros. #096691 = color medido en la muestra del PDF.
COLOR_PVC = ("Azul brillante", "#096691")

GENERAL = [
    "PVC VEKA Softline 76 - foliado VEKA \"%s\" (azul claro)" % COLOR_PVC[0],
    "Vidrio basico - herraje basico - apertura interior - vista interior",
]

NOTA_BATIENTE_2H = [
    "Hoja derecha oscilobatiente (con manilla).",
    "Hoja izquierda abatible (bisagras a la izquierda), sin manilla: se abre con una",
    "palanca fina de hoja pasiva en el montante central, oculta con la hoja derecha cerrada.",
]

VENTANAS = [
    dict(ref="V01", nombre="Ventana pasillo y dormitorios calle", tipo="oscilo2",
         ancho=1000, alto=1300, uds=4, manilla_y=650,           # 2 pasillo + 2 dormitorios
         notas=NOTA_BATIENTE_2H),
    dict(ref="V02", nombre="Balconera", tipo="oscilo2",
         ancho=1150, alto=2100, uds=7, manilla_y=1000,
         notas=NOTA_BATIENTE_2H),
    dict(ref="V03", nombre="Corredera 2 hojas + fijo inferior", tipo="corredera",
         hojas=2, ancho=2000, alto=1250, fijo=200, uds=1,
         notas=["Cada hoja con su propia manilla.",
                "Fijo inferior: cristal de 20 cm, marco aparte. Altura total 125 con marcos."]),
    dict(ref="V04", nombre="Fijo", tipo="fijo",
         ancho=900, alto=2100, uds=2, notas=[]),
    dict(ref="V05", nombre="Dormitorio inferior 1 - corredera 3 hojas", tipo="corredera",
         hojas=3, ancho=2800, alto=1400, fijo=200, uds=1,
         notas=["Marco de 3 carriles (3 guias): cada hoja corre por su propio carril.",
                "Hojas izquierda y derecha con su propia manilla; la hoja central corre",
                "hacia los dos lados (sin manilla). Fijo inferior: cristal de 20 cm, marco aparte.",
                "Altura total 140 con marcos."]),
    dict(ref="V06", nombre="Dormitorio inferior 2 - corredera 2 hojas", tipo="corredera",
         hojas=2, ancho=1950, alto=1400, fijo=200, uds=1,
         notas=["Ambas hojas con su propia manilla.",
                "Fijo inferior: cristal de 20 cm, marco aparte. Altura total 140 con marcos."]),
    dict(ref="V07", nombre="Cocina", tipo="oscilo1",
         ancho=750, alto=850, uds=1, manilla_y=425,
         notas=["Oscilobatiente de 1 hoja, apertura hacia la izquierda vista desde el interior:",
                "bisagras a la izquierda, manilla a la derecha."]),
]


# --------------------------------------------------------------------------------------
# Utilidades de geometria
# --------------------------------------------------------------------------------------
def cm(mm):
    """Texto en cm, como en la hoja de pedido (1000 -> '100', 1950 -> '195')."""
    return "%g" % round(mm / 10.0, 1)


def _rect(x0, y0, x1, y1, relleno=None):
    return ("rect", x0, y0, x1, y1, relleno)


def _seg(x0, y0, x1, y1):
    return ("seg", x0, y0, x1, y1)


def rect_a_segmentos(x0, y0, x1, y1):
    """Orden fijo: inferior, derecho, superior, izquierdo (lo usan las restricciones de FreeCAD)."""
    return [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]


def segmentos_de_capa(primitivas):
    """Expande rect->4 segmentos y quita duplicados exactos (sin importar el sentido)."""
    segs, vistos = [], set()
    for p in primitivas:
        nuevos = rect_a_segmentos(*p[1:5]) if p[0] == "rect" else [tuple(p[1:5])]
        for (a, b, c, d) in nuevos:
            pa, pb = (round(a, 3), round(b, 3)), (round(c, 3), round(d, 3))
            clave = (pa, pb) if pa <= pb else (pb, pa)
            if pa != pb and clave not in vistos:
                vistos.add(clave)
                segs.append((a, b, c, d))
    return segs


def _giro(x_bisagra, x_manilla, y0, y1):
    """Simbolo de hoja abatible: dos lineas desde las esquinas del lado de la manilla
    hasta el punto medio del lado de las bisagras (trazo continuo = abre hacia el interior)."""
    ym = (y0 + y1) / 2.0
    return [_seg(x_manilla, y0, x_bisagra, ym), _seg(x_manilla, y1, x_bisagra, ym)]


def _basculante(x0, x1, y0, y1):
    """Simbolo de oscilo (basculante): desde las esquinas superiores al centro del lado inferior."""
    xm = (x0 + x1) / 2.0
    return [_seg(x0, y1, xm, y0), _seg(x1, y1, xm, y0)]


def _manilla(xc, yc, ancho=24, alto=130):
    return _rect(xc - ancho / 2.0, yc - alto / 2.0, xc + ancho / 2.0, yc + alto / 2.0, "metal")


def _flecha(xc, yc, largo, hacia_derecha):
    s = 1 if hacia_derecha else -1
    xa, xb = xc - s * largo / 2.0, xc + s * largo / 2.0
    return [_seg(xa, yc, xb, yc), _seg(xb, yc, xb - s * 50, yc + 30), _seg(xb, yc, xb - s * 50, yc - 30)]


def _flecha_doble(xc, yc, largo):
    """Flecha con punta en los dos extremos: la hoja corre hacia los dos lados."""
    xa, xb = xc - largo / 2.0, xc + largo / 2.0
    return [_seg(xa, yc, xb, yc),
            _seg(xa, yc, xa + 50, yc + 30), _seg(xa, yc, xa + 50, yc - 30),
            _seg(xb, yc, xb - 50, yc + 30), _seg(xb, yc, xb - 50, yc - 30)]


def _vacia():
    return {c: [] for c in CAPAS}


def _cotas_generales(w, h):
    return [("H", 0, w, -170, 0, cm(w)), ("V", 0, h, w + 170, w, cm(h))]


# --------------------------------------------------------------------------------------
# Tipos de ventana
# --------------------------------------------------------------------------------------
def _hoja_batiente(capas, xa, xb, y0, y1, bisagra, oscilo, manilla_y=None):
    """Hoja batiente (xa..xb) con bisagras en 'izq' o 'der'. La manilla va en el lado opuesto."""
    gx0, gx1, gy0, gy1 = xa + HOJA, xb - HOJA, y0 + HOJA, y1 - HOJA
    capas["Hojas"].append(_rect(xa, y0, xb, y1, "marco"))
    capas["Vidrio"].append(_rect(gx0, gy0, gx1, gy1, "vidrio"))
    if bisagra == "der":
        capas["Apertura"] += _giro(gx1, gx0, gy0, gy1)
        x_man = xa + HOJA / 2.0
    else:
        capas["Apertura"] += _giro(gx0, gx1, gy0, gy1)
        x_man = xb - HOJA / 2.0
    if oscilo:
        capas["Apertura"] += _basculante(gx0, gx1, gy0, gy1)
    if manilla_y is not None:
        capas["Herrajes"].append(_manilla(x_man, manilla_y))


def _oscilobatiente(v):
    w, h = v["ancho"], v["alto"]
    x0, x1, y0, y1 = MARCO, w - MARCO, MARCO, h - MARCO
    capas, textos = _vacia(), []
    capas["Marco"] += [_rect(0, 0, w, h, "marco"), _rect(x0, y0, x1, y1, "vacio")]   # el 1.o debe ser el exterior
    if v["tipo"] == "oscilo2":
        xm = w / 2.0
        _hoja_batiente(capas, xm, x1, y0, y1, "der", True, v["manilla_y"])      # derecha: oscilobatiente
        _hoja_batiente(capas, x0, xm, y0, y1, "izq", False)                      # izquierda: abatible
        # Palanca de hoja pasiva: fina, en el montante central de la hoja izquierda,
        # tapada por la hoja derecha al cerrar. Suelta los pasadores arriba y abajo.
        ym, xp = v["manilla_y"], xm - HOJA / 2.0
        capas["Herrajes"].append(_rect(xp - 7, ym - 50, xp + 7, ym + 50, "metal"))
        textos.append((xm - HOJA - 150, ym - 15, "palanca pasiva", 6.5))
    else:
        _hoja_batiente(capas, x0, x1, y0, y1, "izq", True, v["manilla_y"])      # bisagra izq., manilla dcha.
    return capas, _cotas_generales(w, h), textos


def _fijo(v):
    w, h = v["ancho"], v["alto"]
    capas, g = _vacia(), HOLGURA_FIJO
    capas["Marco"] += [_rect(0, 0, w, h, "marco"), _rect(MARCO, MARCO, w - MARCO, h - MARCO, "vacio")]
    capas["Vidrio"].append(_rect(MARCO + g, MARCO + g, w - MARCO - g, h - MARCO - g, "vidrio"))
    return capas, _cotas_generales(w, h), [(w / 2.0, h / 2.0, "FIJO", 12)]


def aviso_fijo(fijo, alto):
    """Nota para el fabricante bajo el croquis: el fijo es de `fijo` mm de CRISTAL (no de ventana). Lineas fijas
    (traduccion_ro las tiene literales)."""
    n, tot = cm(fijo), cm(alto)
    lineas = [
        "ATENCI\u00d3N - NOTA PARA EL FABRICANTE",
        "El fijo inferior ha de tener %s cm de CRISTAL (altura visible del cristal)." % n,
        "No son %s cm de ventana: marco inferior y travesa\u00f1o van aparte. Altura total %s cm con marcos." % (n, tot),
    ]
    return [(0, -290 - 75 * i, t, 9, "aviso") for i, t in enumerate(lineas)]


def _corredera(v):
    w, h, n, fijo = v["ancho"], v["alto"], v["hojas"], v["fijo"]
    capas = _vacia()
    # Fijo inferior: `fijo` es la altura del CRISTAL (20 cm); marco inferior y travesano van aparte.
    # La altura total `h` es la del pedido y incluye todos los marcos.
    tr0 = MARCO + float(fijo)                          # techo del cristal fijo = base del travesano
    tr1 = tr0 + MARCO
    capas["Marco"] += [_rect(0, 0, w, h, "marco"),
                       _rect(MARCO, MARCO, w - MARCO, h - MARCO, "vacio"),
                       _rect(MARCO, tr0, w - MARCO, tr1, "marco")]
    capas["Vidrio"].append(_rect(MARCO, MARCO, w - MARCO, tr0, "vidrio"))
    textos = [(w / 2.0, MARCO + fijo / 2.0 - 4, "FIJO - cristal %s cm" % cm(fijo), 9)]

    ly0, ly1 = tr1, h - MARCO
    ancho_util = w - 2 * MARCO
    lw = (ancho_util + (n - 1) * HOJA) / float(n)      # las hojas se solapan un montante (HOJA)
    ymid = (ly0 + ly1) / 2.0
    for i in range(n):
        xa = MARCO + i * (lw - HOJA)
        xb = xa + lw
        capas["Hojas"].append(_rect(xa, ly0, xb, ly1, "marco"))
        capas["Vidrio"].append(_rect(xa + HOJA, ly0 + HOJA, xb - HOJA, ly1 - HOJA, "vidrio"))
        if i == 0:                                      # hoja izquierda: manilla a la izquierda, desliza a la derecha
            capas["Herrajes"].append(_manilla(xa + HOJA / 2.0, ymid))
            capas["Apertura"] += _flecha((xa + xb) / 2.0, ly0 + 0.3 * (ly1 - ly0), min(300, lw / 2.0), True)
        if i == n - 1:                                  # hoja derecha: manilla a la derecha, desliza a la izquierda
            capas["Herrajes"].append(_manilla(xb - HOJA / 2.0, ymid))
            capas["Apertura"] += _flecha((xa + xb) / 2.0, ly0 + 0.3 * (ly1 - ly0), min(300, lw / 2.0), False)
        if 0 < i < n - 1:                               # hoja central: carril propio, corre hacia los dos lados
            capas["Apertura"] += _flecha_doble((xa + xb) / 2.0, ly0 + 0.3 * (ly1 - ly0), min(400, lw / 2.0))
    cotas = _cotas_generales(w, h) + [("V", MARCO, tr0, -170, 0, cm(fijo))]    # cota del cristal fijo
    textos += aviso_fijo(fijo, h)
    return capas, cotas, textos


_TIPOS = {"oscilo1": _oscilobatiente, "oscilo2": _oscilobatiente, "corredera": _corredera, "fijo": _fijo}


def generar(v):
    """-> (capas, cotas, textos) de la ventana `v` (ver docstring del modulo)."""
    return _TIPOS[v["tipo"]](v)

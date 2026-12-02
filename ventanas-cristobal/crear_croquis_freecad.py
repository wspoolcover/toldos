# -*- coding: utf-8 -*-
"""
Crea en FreeCAD los croquis de las ventanas de Cristobal (ver ventanas_spec.py).

  Por linea de comandos:   freecadcmd crear_croquis_freecad.py
  Desde la interfaz:       Macro > Macros... > (elegir este archivo) > Ejecutar

Resultado: `Ventanas_Cristobal.FCStd` junto a este script, con un grupo por ventana (V01..V07)
y, dentro, un Sketch por capa: Marco, Hojas, Vidrio, Apertura, Herrajes. En el sketch "Marco" el
rectangulo exterior lleva restricciones con nombre (Ancho, Alto) y esta anclado al origen.
Las cotas (Draft) se muestran en mm.

AVISO: este script se escribio SIN poder ejecutarlo (en el entorno de desarrollo no habia
FreeCAD). Si FreeCAD da algun error, el mensaje dira en que ventana/paso fallo.
"""
import os
import sys

import FreeCAD
import Part
import Sketcher

V = FreeCAD.Vector

try:
    AQUI = os.path.dirname(os.path.abspath(__file__))
except NameError:                                   # algunas formas de ejecutar no definen __file__
    AQUI = os.environ.get("VENTANAS_DIR", os.getcwd())
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)

import ventanas_spec as spec                        # noqa: E402

SALIDA = os.path.join(AQUI, "Ventanas_Cristobal.FCStd")
ANCHO_FILA = 9000      # mm: ancho maximo de cada fila de ventanas en el plano
SEPARACION = 1400      # mm entre ventanas

# Color de linea de cada capa (solo con interfaz grafica). El marco, en azul claro como el PVC pedido.
COLORES = {
    "Marco": (0.45, 0.70, 0.90),
    "Hojas": (0.25, 0.55, 0.80),
    "Vidrio": (0.55, 0.80, 0.90),
    "Apertura": (0.10, 0.10, 0.10),
    "Herrajes": (0.80, 0.20, 0.10),
}


def _restricciones_marco(sk, w, h):
    """El rectangulo exterior son los 4 primeros segmentos (inf, dcho, sup, izq)."""
    C = Sketcher.Constraint
    sk.addConstraint(C("Coincident", 0, 2, 1, 1))
    sk.addConstraint(C("Coincident", 1, 2, 2, 1))
    sk.addConstraint(C("Coincident", 2, 2, 3, 1))
    sk.addConstraint(C("Coincident", 3, 2, 0, 1))
    sk.addConstraint(C("Horizontal", 0))
    sk.addConstraint(C("Horizontal", 2))
    sk.addConstraint(C("Vertical", 1))
    sk.addConstraint(C("Vertical", 3))
    sk.addConstraint(C("Coincident", 0, 1, -1, 1))              # esquina inferior izquierda = origen
    i_ancho = sk.addConstraint(C("DistanceX", 0, 1, 0, 2, float(w)))
    i_alto = sk.addConstraint(C("DistanceY", 1, 1, 1, 2, float(h)))
    sk.renameConstraint(i_ancho, "Ancho")
    sk.renameConstraint(i_alto, "Alto")


def _crear_sketch(doc, grupo, nombre, segs, origen):
    sk = doc.addObject("Sketcher::SketchObject", nombre)
    sk.Placement = FreeCAD.Placement(V(origen[0], origen[1], 0), FreeCAD.Rotation())
    if segs:
        sk.addGeometry([Part.LineSegment(V(a, b, 0), V(c, d, 0)) for (a, b, c, d) in segs], False)
    grupo.addObject(sk)
    return sk


def _color(sk, capa):
    if FreeCAD.GuiUp:
        try:
            sk.ViewObject.LineColor = COLORES[capa]
            sk.ViewObject.LineWidth = 2
        except Exception as e:                      # color es solo estetico
            FreeCAD.Console.PrintWarning("No se pudo colorear %s: %s\n" % (sk.Name, e))


def _texto(doc, lineas, x, y):
    try:
        import Draft
        crear = getattr(Draft, "make_text", None) or getattr(Draft, "makeText")
        return crear(lineas, V(x, y, 0))
    except Exception as e:
        FreeCAD.Console.PrintWarning("No se pudo crear el texto %r: %s\n" % (lineas, e))


def _cota(doc, c, origen):
    tipo, a, b, pos, ref, texto = c
    ox, oy = origen
    if tipo == "H":
        p1, p2, p3 = V(ox + a, oy + ref, 0), V(ox + b, oy + ref, 0), V(ox + (a + b) / 2.0, oy + pos, 0)
    else:
        p1, p2, p3 = V(ox + ref, oy + a, 0), V(ox + ref, oy + b, 0), V(ox + pos, oy + (a + b) / 2.0, 0)
    try:
        import Draft
        crear = getattr(Draft, "make_dimension", None) or getattr(Draft, "makeDimension")
        return crear(p1, p2, p3)
    except Exception as e:
        FreeCAD.Console.PrintWarning("Cota Draft no disponible (%s); se escribe como texto.\n" % e)
        return _texto(doc, [texto + " cm"], p3.x, p3.y)


def construir_ventana(doc, v, origen):
    capas, cotas, textos = spec.generar(v)
    grupo = doc.addObject("App::DocumentObjectGroup", v["ref"])
    grupo.Label = "%s - %s" % (v["ref"], v["nombre"])
    for capa in spec.CAPAS:
        segs = spec.segmentos_de_capa(capas[capa])
        sk = _crear_sketch(doc, grupo, "%s_%s" % (v["ref"], capa), segs, origen)
        sk.Label = "%s %s" % (v["ref"], capa)
        if capa == "Marco":
            try:
                _restricciones_marco(sk, v["ancho"], v["alto"])
            except Exception as e:
                FreeCAD.Console.PrintWarning("%s: restricciones del marco no aplicadas: %s\n" % (v["ref"], e))
        _color(sk, capa)
    ox, oy = origen
    for (x, y, texto, _tam) in textos:
        _texto(doc, [texto], ox + x, oy + y)
    for c in cotas:
        _cota(doc, c, origen)
    ficha = ["%s - %s" % (v["ref"], v["nombre"]),
             "%d ud(s) - %s x %s cm (ancho x alto)" % (v["uds"], spec.cm(v["ancho"]), spec.cm(v["alto"]))]
    _texto(doc, ficha, ox, oy - 520)


def main():
    doc = FreeCAD.newDocument("Ventanas_Cristobal")
    x = y = fila_alto = 0.0
    for v in spec.VENTANAS:
        if x > 0 and x + v["ancho"] > ANCHO_FILA:   # nueva fila (hacia abajo)
            x, y, fila_alto = 0.0, y - (fila_alto + SEPARACION + 700), 0.0
        try:
            construir_ventana(doc, v, (x, y))
        except Exception as e:
            raise RuntimeError("Fallo al construir %s (%s): %s" % (v["ref"], v["nombre"], e))
        x += v["ancho"] + SEPARACION
        fila_alto = max(fila_alto, v["alto"])
    doc.recompute()
    doc.saveAs(SALIDA)
    FreeCAD.Console.PrintMessage("Guardado: %s\n" % SALIDA)
    if FreeCAD.GuiUp:
        import FreeCADGui
        FreeCADGui.SendMsgToActiveView("ViewFit")


main()   # sin guarda __name__: FreeCAD ejecuta los macros con otro nombre de modulo

# -*- coding: utf-8 -*-
"""
Crea en FreeCAD los croquis de las ventanas de Cristobal (ver ventanas_spec.py).

  Por linea de comandos:   freecadcmd crear_croquis_freecad.py
  Desde la interfaz:       Macro > Macros... > (elegir este archivo) > Ejecutar

Resultado: `Ventanas_Cristobal.FCStd` junto a este script, con un grupo por ventana (V01..V07)
y, dentro, un Sketch por capa: Marco, Hojas, Vidrio, Apertura, Herrajes. En el sketch "Marco" el
rectangulo exterior lleva restricciones con nombre (Ancho, Alto) y esta anclado al origen.
Las cotas (Draft) se muestran en mm.

Probado con FreeCAD 26.3 (build 2026.09, conda-forge): 7 grupos, 35 sketches, sin objetos
invalidos. FreeCAD puede escribir avisos "Failed to make face for sketch" en la consola: son
inofensivos (los sketches de hojas y simbolos tienen lineas que se cruzan y no forman una cara).

Los colores de linea (marco y hojas en el azul VEKA pedido) solo se guardan si el archivo se
genera CON la interfaz de FreeCAD (macro desde la GUI). Con `freecadcmd` el archivo sale igual
pero sin colores (todo en el color por defecto).
"""
import os
import sys

sys.dont_write_bytecode = True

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

def _rgb(hexa):
    return tuple(int(hexa[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


# Color de linea de cada capa (solo se guarda si el archivo se genera con la interfaz grafica).
# Marco y hojas: el color del PVC pedido (VEKA "Azul brillante", ver ventanas_spec.COLOR_PVC).
COLORES = {
    "Marco": _rgb(spec.COLOR_PVC[1]),
    "Hojas": _rgb(spec.COLOR_PVC[1]),
    "Vidrio": (0.35, 0.65, 0.85),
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
            vo = sk.ViewObject
            if hasattr(vo, "AutoColor"):
                vo.AutoColor = False                # con AutoColor activo FreeCAD no guarda LineColor
            vo.LineColor = COLORES[capa]
            vo.LineWidth = 2
        except Exception as e:                      # color es solo estetico
            FreeCAD.Console.PrintWarning("No se pudo colorear %s: %s\n" % (sk.Name, e))


def _texto(doc, lineas, x, y):
    try:
        import Draft
        crear = getattr(Draft, "make_text", None) or getattr(Draft, "makeText")
        return crear(lineas, V(x, y, 0))
    except Exception as e:
        FreeCAD.Console.PrintWarning("No se pudo crear el texto %r: %s\n" % (lineas, e))


def _estilo_aviso(obj):
    """Nota para el fabricante: texto grande y rojo (el tamano por defecto de Draft, 3,5 mm, no se ve en un croquis de metros)."""
    if obj is not None and FreeCAD.GuiUp:
        try:
            vo = obj.ViewObject
            vo.FontSize = 45
            vo.TextColor = (0.70, 0.15, 0.12)
        except Exception as e:
            FreeCAD.Console.PrintWarning("No se pudo dar estilo a la nota %s: %s\n" % (obj.Name, e))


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
    for t in textos:
        x, y, texto = t[:3]
        obj = _texto(doc, [texto], ox + x, oy + y)
        if len(t) > 4 and t[4] == "aviso":
            _estilo_aviso(obj)
            grupo.Label2 = "NOTA PARA EL FABRICANTE: el fijo inferior ha de ser de cristal (ver texto bajo el croquis)"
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

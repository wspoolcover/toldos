# Ventanas Cristóbal (Mojácar) – reglas de trabajo

Croquis de ventanas en FreeCAD + vista previa PDF (ES) + solicitud de presupuesto en rumano (RO) + presupuesto
con precios de proveedores. Todo sale de un único modelo: `ventanas_spec.py`.

## Regla permanente: "fijo inferior = N cm de CRISTAL"

Cuando el usuario diga que el fijo inferior (corredera + fijo) ha de tener **N cm de cristal**:

1. Dibujar en FreeCAD el cristal visible de N cm con su cota; el marco inferior y el travesaño van aparte
   (la altura total de la ventana incluye los marcos).
2. **Siempre**, además, poner debajo del croquis una nota interna:
   `ATENCIÓN - NOTA PARA EL FABRICANTE: el fijo inferior ha de tener N cm de CRISTAL`
   (en rojo; en FreeCAD, en la vista previa ES, en el PDF RO y en el presupuesto).
   Es automática: `ventanas_spec.aviso_fijo()` la genera para toda corredera con fijo inferior
   (estilo `"aviso"`); la traducción rumana está en `traduccion_ro.py`.
3. Llevar la misma indicación a los correos a proveedores (Optimedia leyó "20 cm" como altura TOTAL del
   fijo y entregó 15 cm de cristal; Madrugada da 23 cm de cristal, Termoplast 14 cm).

## Flujo de generación

- FreeCAD: `QT_QPA_PLATFORM=offscreen freecad <wrapper>` en modo GUI (el modo `freecadcmd` no guarda
  colores/estilos en GuiDocument.xml). Verificar después geometría == `ventanas_spec`.
- `python3 previsualizar.py` → `vista-previa/` (PDF ES, SVG por ventana, PDF rumano).
- `python3 presupuesto.py` → `presupuesto/Presupuesto_Ventanas_Mojacar.pdf`.
- `python3 precios_proveedores.py` → comprueba que las ofertas de los proveedores cuadran con sus totales.
- Toda cadena nueva en español que llegue al PDF rumano necesita su entrada en `traduccion_ro.py`
  (`tr()` lanza `KeyError` si falta).
- No subir `__pycache__` ni copias `.FCBak`.

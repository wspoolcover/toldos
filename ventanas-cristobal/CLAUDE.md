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

## Regla de precios de venta (dictada por Florin el 12/12/2026) - `reglas_precio.py`

- PVP al cliente = (coste del proveedor + transporte) x 1,30 + instalación por ventana (+ premarco en obra nueva).
  "Nosotros ganamos el 30 % de la ventana" -> se aplica x1,30 sobre el coste (PENDIENTE confirmar si es sobre coste
  o sobre venta, /0,70). El transporte se suma al coste antes del margen (2.000 EUR provisional = cifra de la regla
  del 27-11 del Drive, hasta tener el precio real del proveedor).
- Instalación: tarifa por pieza (`INSTALACION_TARIFA`): normal 175, balconera 250, grande 300, corredera grande 450.
  Sale de la "Regla de precios v3" del Drive, que es una PROPUESTA sin aprobar; la clasificación por posición la hizo
  Claude. No lleva el "fijo por obra" de 450 EUR.
- Premarco: **obra nueva = siempre premarco** (Mojácar es obra nueva). **Obra vieja = no se puede poner premarco** y
  cambia el montaje (p. ej. retirada de la ventana antigua). Mientras `PREMARCO_EUR_UD` esté vacío, el presupuesto
  sale como BORRADOR "falta el precio del premarco".
- El PDF del cliente nunca muestra costes del proveedor ni el margen. Precios sin IVA.
- Las reglas del Drive no coinciden entre sí (27-11: (compra + 2.000) / 0,60; v3: suministro x 1,65): al fijar los
  precios en el Drive, dejar una sola regla.

## Flujo de generación

- FreeCAD: `QT_QPA_PLATFORM=offscreen freecad <wrapper>` en modo GUI (el modo `freecadcmd` no guarda
  colores/estilos en GuiDocument.xml). Verificar después geometría == `ventanas_spec`.
- `python3 previsualizar.py` → `vista-previa/` (PDF ES, SVG por ventana, PDF rumano).
- `python3 presupuesto.py` → `presupuesto/Presupuesto_Ventanas_Mojacar.pdf`.
- `python3 precios_proveedores.py` → comprueba que las ofertas de los proveedores cuadran con sus totales.
- Toda cadena nueva en español que llegue al PDF rumano necesita su entrada en `traduccion_ro.py`
  (`tr()` lanza `KeyError` si falta).
- No subir `__pycache__` ni copias `.FCBak`.

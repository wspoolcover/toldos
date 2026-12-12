# -*- coding: utf-8 -*-
"""
Traduccion al rumano de los textos del croquis. Clave = cadena EXACTA de ventanas_spec; valor = rumano.
`tr()` falla con KeyError si falta una traduccion: asi nunca sale una pagina a medio traducir.
"""

RO = {
    # --- nombres de las ventanas
    "Ventana pasillo y dormitorios calle": "Fereastră hol și dormitoare (spre stradă)",
    "Balconera": "Ușă de balcon",
    "Corredera 2 hojas + fijo inferior": "Fereastră glisantă cu 2 canate + parte fixă inferioară",
    "Fijo": "Fix",
    "Dormitorio inferior 1 - corredera 3 hojas": "Dormitor inferior 1 - glisantă cu 3 canate",
    "Dormitorio inferior 2 - corredera 2 hojas": "Dormitor inferior 2 - glisantă cu 2 canate",
    "Cocina": "Bucătărie",

    # --- lineas generales
    'PVC VEKA Softline 76 - foliado VEKA "Azul brillante" (azul claro)':
        "PVC VEKA Softline 76 - albastru deschis: foliat VEKA „Azul brillante”",
    "Vidrio basico - herraje basico - apertura interior - vista interior":
        "Geam de bază - feronerie de bază - deschidere spre interior - vedere din interior",

    # --- notas de V01 y V02
    "Hoja derecha oscilobatiente (con manilla).":
        "Canatul din dreapta oscilo-batant (cu mâner).",
    "Hoja izquierda abatible (bisagras a la izquierda), sin manilla: se abre con una":
        "Canatul din stânga batant (balamale în stânga), fără mâner: se deschide cu o",
    "palanca fina de hoja pasiva en el montante central, oculta con la hoja derecha cerrada.":
        "manetă subțire de canat pasiv, pe montantul central, ascunsă când canatul din dreapta este închis.",

    # --- notas de V03, V05, V06, V07
    "Cada hoja con su propia manilla.":
        "Fiecare canat cu mânerul său.",
    "Fijo inferior: cristal de 20 cm, marco aparte. Altura total 125 con marcos.":
        "Parte fixă inferioară: geam de 20 cm, tocul separat. Înălțime totală 125 cm, cu tocuri.",
    "Marco de 3 carriles (3 guias): cada hoja corre por su propio carril.":
        "Toc cu 3 șine (3 ghidaje): fiecare canat culisează pe șina sa.",
    "Hojas izquierda y derecha con su propia manilla; la hoja central corre":
        "Canatele din stânga și din dreapta cu mâner propriu; canatul central culisează",
    "hacia los dos lados (sin manilla). Fijo inferior: cristal de 20 cm, marco aparte.":
        "în ambele sensuri (fără mâner). Parte fixă inferioară: geam de 20 cm, tocul separat.",
    "Altura total 140 con marcos.":
        "Înălțime totală 140 cm, cu tocuri.",
    "Ambas hojas con su propia manilla.":
        "Ambele canate cu mâner propriu.",
    "Fijo inferior: cristal de 20 cm, marco aparte. Altura total 140 con marcos.":
        "Parte fixă inferioară: geam de 20 cm, tocul separat. Înălțime totală 140 cm, cu tocuri.",
    "Oscilobatiente de 1 hoja, apertura hacia la izquierda vista desde el interior:":
        "Oscilo-batantă cu un canat, deschidere spre stânga văzută din interior:",
    "bisagras a la izquierda, manilla a la derecha.":
        "balamale în stânga, mâner în dreapta.",

    # --- textos dentro del dibujo
    "FIJO": "FIX",
    "FIJO - cristal 20 cm": "FIX - geam 20 cm",
    "palanca pasiva": "manetă pasivă",

    # --- nota para el fabricante (fijo inferior: 20 cm de CRISTAL)
    "ATENCI\u00d3N - NOTA PARA EL FABRICANTE": "ATEN\u021aIE - NOT\u0102 PENTRU PRODUC\u0102TOR",
    "El fijo inferior ha de tener 20 cm de CRISTAL (altura visible del cristal).":
        "Partea fix\u0103 inferioar\u0103 trebuie s\u0103 aib\u0103 20 cm de GEAM (\u00een\u0103l\u021bimea vizibil\u0103 a geamului).",
    "No son 20 cm de ventana: marco inferior y travesa\u00f1o van aparte. Altura total 125 cm con marcos.":
        "Nu sunt 20 cm de fereastr\u0103: tocul inferior \u0219i traversa sunt separate. \u00cen\u0103l\u021bime total\u0103 125 cm, cu tocuri.",
    "No son 20 cm de ventana: marco inferior y travesa\u00f1o van aparte. Altura total 140 cm con marcos.":
        "Nu sunt 20 cm de fereastr\u0103: tocul inferior \u0219i traversa sunt separate. \u00cen\u0103l\u021bime total\u0103 140 cm, cu tocuri.",
}

CABECERA = {
    "es": "%d ud(s)   -   %s x %s cm (ancho x alto)   -   vista interior",
    "ro": "%d buc.   -   %s x %s cm (lățime x înălțime)   -   vedere din interior",
}


def tr(texto):
    return RO[texto]

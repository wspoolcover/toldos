"""Juego de planos actual del cortijo en un solo PDF, en vectorial: pdf/Planos_cortijo.pdf
Hojas: H-1 obra real (muros y zunchos), H-2 zunchos en el suelo, H-3 planta baja, H-4 planta alta (propuesta), H-5 vista 3D.
Vuelve a ejecutar los scripts de cada plano, así que el PDF siempre sale de los datos actuales.
Esquema a escala aproximada: no sustituye al proyecto visado ni a un levantamiento topográfico."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.figure as mf
import matplotlib.image as mpimg
from matplotlib.backends.backend_pdf import PdfPages

FECHA = "30-11-2026"
HOJAS = {"plano_realidad_27nov.png": ("H-1", "Obra real: muros por espesor, tabiques y zunchos"),
         "cimentacion_zunchos_en_obra.png": ("H-2", "Zunchos que hay en el suelo, con el largo de cada uno"),
         "distribucion_deseada_27nov.png": ("H-3", "Planta baja: distribución deseada"),
         "planta_alta_27nov.png": ("H-4", "Planta alta: PROPUESTA, pendiente del croquis del propietario")}
TOTAL = 6
pdf = PdfPages("pdf/Planos_cortijo.pdf")
_orig = mf.Figure.savefig
paginas = [1]


def _cajetin(fig, cod, tit, n):
    fig.text(0.99, 0.004, f"{cod}  {tit}   ·   Cortijo de Albox (Pol. 33, parc. 198)   ·   {FECHA}   ·   hoja {n} de {TOTAL}   ·   esquema a escala aproximada, no sustituye al proyecto visado",
             ha="right", va="bottom", fontsize=7.5, color="#333", bbox=dict(fc="white", ec="#999", lw=.6, pad=3))


def _guarda(self, fname, *a, **k):
    _orig(self, fname, *a, **k)
    if str(fname) in HOJAS:
        cod, tit = HOJAS[str(fname)]
        paginas[0] += 1
        _cajetin(self, cod, tit, paginas[0])
        pdf.savefig(self, bbox_inches="tight", facecolor="white")


mf.Figure.savefig = _guarda


def portada():
    fig = plt.figure(figsize=(8.27, 11.69)); fig.patch.set_facecolor("white")
    ax = fig.add_axes([0.08, 0.05, 0.84, 0.90]); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.text(0, .97, "Cortijo de Albox", fontsize=26, weight="bold", va="top")
    ax.text(0, .925, f"Planos de la obra y de la distribución deseada  ·  {FECHA}", fontsize=12, va="top", color="#444")
    ax.text(0, .89, "Polígono 33, parcela 198 · finca de unos 1.317 m² · Albox (Almería)", fontsize=10, va="top", color="#444")
    filas = [("H-1", "Obra real", "Muros de 14 y 29 cm, tabiques de 7 cm y zunchos, con las cifras del croquis del propietario (27-11-2026)."),
             ("H-2", "Zunchos en el suelo", "Largo de cada zuncho (unos 81,5 m en total) y posición de los pilares marcados."),
             ("H-3", "Planta baja", "Dormitorio suite, vestidor, baño, oficina, cocina, baño grande, comedor-distribuidor, escalera y salón: 120,3 m² útiles."),
             ("H-4", "Planta alta (propuesta)", "3 dormitorios, 2 baños y terraza sobre el salón. Primera propuesta: el propietario ha dicho que la distribución de arriba es diferente y falta su croquis."),
             ("H-5", "Vista 3D de las dos plantas", "Planta baja, forjado, planta alta cortada a 1,3 m y terraza sobre el salón.")]
    y = .82
    for cod, tit, txt in filas:
        ax.text(0, y, cod, fontsize=12, weight="bold", va="top"); ax.text(.07, y, tit, fontsize=12, weight="bold", va="top")
        import textwrap
        ax.text(.07, y - .028, "\n".join(textwrap.wrap(txt, 95)), fontsize=9.5, va="top", color="#222"); y -= .095
    ax.text(0, y - .01, "Leyenda de los planos", fontsize=12, weight="bold", va="top")
    leyenda = ["Azul con rayado: ladrillo de 14 cm.   Azul macizo: ladrillo de 29 cm.   Fino con borde: tabique de 7 cm (diseño).",
               "Verde: zunchos en el suelo.   Sur arriba, como en los planos del proyecto y en el croquis del propietario.",
               "Cotas interiores entre caras de muro. Puertas, ventanas y mobiliario son de diseño; la posición del zuncho central N-S es aproximada."]
    ax.text(0, y - .04, "\n".join(leyenda), fontsize=9, va="top", color="#222", linespacing=1.6)
    y -= .17
    ax.text(0, y, "Qué no son estos planos", fontsize=12, weight="bold", va="top")
    nota = ["No son un proyecto de ejecución ni sustituyen a las láminas PL-04 a PL-11 visadas (arquitecto Andrés Oller, 22-09-2025).",
            "No hay cálculo de estructura: lo que se dice de vigas, viguetas y dinteles es una comprobación geométrica que debe confirmar el técnico.",
            "No hay estudio geotécnico ni levantamiento topográfico. Las medidas salen del croquis del propietario.",
            "Archivos de trabajo: DXF y STEP (se abre en FreeCAD) en la misma carpeta del repositorio."]
    ax.text(0, y - .035, "\n".join(nota), fontsize=9, va="top", color="#222", linespacing=1.6)
    fig.text(0.99, 0.004, f"Cortijo de Albox   ·   {FECHA}   ·   hoja 1 de {TOTAL}", ha="right", va="bottom", fontsize=7.5, color="#333")
    pdf.savefig(fig); plt.close(fig)


def hoja_3d():
    img = mpimg.imread("dos_plantas_3d.png")
    fig = plt.figure(figsize=(11.5, 11.5)); ax = fig.add_axes([0.02, 0.05, 0.96, 0.88]); ax.imshow(img); ax.axis("off")
    fig.suptitle("Vista 3D de las dos plantas (la planta alta es la propuesta pendiente)", fontsize=12, weight="bold", x=0.02, ha="left", y=0.97)
    _cajetin(fig, "H-5", "Vista 3D de las dos plantas", TOTAL)
    pdf.savefig(fig, facecolor="white"); plt.close(fig)


if __name__ == "__main__":
    import plano_realidad, zunchos_en_obra, distribucion_deseada, planta_alta
    portada()
    plano_realidad.main()
    zunchos_en_obra.dibujar()
    distribucion_deseada.dibujo()
    planta_alta.dibujo(planta_alta.apoyo())
    hoja_3d()
    pdf.close()
    print("pdf/Planos_cortijo.pdf listo")

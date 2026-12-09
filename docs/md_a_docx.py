"""Convierte docs/GUIA_FUNCIONAMIENTO.md en un documento Word (docs/GUIA_FUNCIONAMIENTO.docx).

Uso (desde la raíz del proyecto):
    python -m pip install -e ".[docs]"
    python docs/md_a_docx.py        (o: make docs)

Solo entiende el Markdown sencillo que usa la guía:
títulos (#, ##, ###), listas (- y 1.), tablas (|), bloques de código (```), **negrita** y `código`.
"""

import re
from pathlib import Path

from docx import Document
from docx.shared import Pt

CARPETA = Path(__file__).resolve().parent
ENTRADA = CARPETA / "GUIA_FUNCIONAMIENTO.md"
SALIDA = CARPETA / "GUIA_FUNCIONAMIENTO.docx"


def anadir_texto(parrafo, texto: str, tamano: int | None = None) -> None:
    """Escribe el texto en un párrafo respetando **negrita** y `código`."""
    for trozo in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", texto):
        if not trozo:
            continue
        if trozo.startswith("**") and trozo.endswith("**"):
            run = parrafo.add_run(trozo[2:-2])
            run.bold = True
        elif trozo.startswith("`") and trozo.endswith("`"):
            run = parrafo.add_run(trozo[1:-1])
            run.font.name = "Consolas"
        else:
            run = parrafo.add_run(trozo)
        if tamano:
            run.font.size = Pt(tamano)


def anadir_codigo(doc, lineas: list[str]) -> None:
    """Un bloque de código: una línea por párrafo, con letra de ancho fijo."""
    for linea in lineas:
        parrafo = doc.add_paragraph()
        parrafo.paragraph_format.space_after = Pt(0)
        run = parrafo.add_run(linea if linea else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(8)
    doc.add_paragraph()  # espacio después del bloque


def celdas_de(linea: str) -> list[str]:
    """Separa una fila de tabla Markdown en sus celdas."""
    return [celda.strip() for celda in linea.strip().strip("|").split("|")]


def anadir_tabla(doc, filas: list[list[str]]) -> None:
    columnas = max(len(fila) for fila in filas)
    tabla = doc.add_table(rows=0, cols=columnas)
    tabla.style = "Table Grid"
    for numero, fila in enumerate(filas):
        celdas = tabla.add_row().cells
        for celda, texto in zip(celdas, fila):
            anadir_texto(celda.paragraphs[0], texto, tamano=9)
            if numero == 0:  # la primera fila es la cabecera
                for run in celda.paragraphs[0].runs:
                    run.bold = True
    doc.add_paragraph()  # espacio después de la tabla


def convertir(entrada: Path, salida: Path) -> None:
    doc = Document()
    lineas = entrada.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lineas):
        linea = lineas[i]

        if linea.startswith("```"):  # bloque de código hasta el siguiente ```
            i += 1
            bloque = []
            while i < len(lineas) and not lineas[i].startswith("```"):
                bloque.append(lineas[i])
                i += 1
            anadir_codigo(doc, bloque)
            i += 1  # salta la línea de cierre
            continue

        if linea.startswith("|"):  # tabla: todas las líneas seguidas que empiezan por |
            filas = []
            while i < len(lineas) and lineas[i].startswith("|"):
                es_separador = re.fullmatch(r"\|[\s\-:|]+\|", lineas[i].strip())
                if not es_separador:
                    filas.append(celdas_de(lineas[i]))
                i += 1
            anadir_tabla(doc, filas)
            continue

        if linea.startswith("### "):
            doc.add_heading(linea[4:], level=2)
        elif linea.startswith("## "):
            doc.add_heading(linea[3:], level=1)
        elif linea.startswith("# "):
            doc.add_heading(linea[2:], level=0)
        elif linea.lstrip().startswith("- "):
            anadir_texto(doc.add_paragraph(style="List Bullet"), linea.lstrip()[2:])
        elif re.match(r"\d+\. ", linea):
            anadir_texto(doc.add_paragraph(style="List Number"), re.sub(r"^\d+\. ", "", linea))
        elif linea.strip():
            anadir_texto(doc.add_paragraph(), linea)
        i += 1

    doc.save(salida)


if __name__ == "__main__":
    convertir(ENTRADA, SALIDA)
    print(f"Documento creado: {SALIDA}")

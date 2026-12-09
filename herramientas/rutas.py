"""Localiza los libros de la biblioteca y escribe config/rutas_locales.json.

Uso:  python herramientas/rutas.py [carpeta_libros]

Los libros NO se suben a GitHub (están protegidos por derechos de autor):
viven en Google Drive y este script solo guarda sus rutas en un archivo
local que está en .gitignore.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_POR_DEFECTO = Path(r"G:\Mi unidad\1. UNIVERSIDADES\Dolor\Libros")
SALIDA = RAIZ / "config" / "rutas_locales.json"

# Código del prompt maestro -> fragmento que identifica el archivo
CODIGOS = {
    "WM": "Wall y Melzack",              # 5.ª ed. en español (2006/2007): Anexo A, semanas 2 a 16
    "WM6": "Textbook of Pain",           # 6.ª ed. en inglés (2013), la más reciente: semana 1 en adelante
    "RAM": "Toma de Decisiones en el Tratamiento del Dolor",
    "GUE": "Infiltraciones Ecoguiadas",
    "MOI": "Manual del dolor",
    "SCH": "Chronic Pain Management Guidelines",
    "AMSK": "Evidence-based management of acute musculoskeletal pain",
    "PAR": "Chronic Pain Rehabilitation",
    "BEN": "Essentials of Pain Medicine",  # Benzon, Raja et al., 3.ª ed. en inglés (2011)
}


def paginas(ruta: Path) -> int | None:
    try:
        import pymupdf
        pymupdf.TOOLS.mupdf_display_errors(False)
    except ImportError:
        return None
    with pymupdf.open(ruta) as doc:
        return doc.page_count


def main() -> None:
    carpeta = Path(sys.argv[1]) if len(sys.argv) > 1 else CARPETA_POR_DEFECTO
    if not carpeta.is_dir():
        sys.exit(f"No encuentro la carpeta de libros: {carpeta}")

    # Busca también en subcarpetas (p. ej. «Wall and Melzack’s Textbook of Pain/»)
    archivos = sorted(p for p in carpeta.rglob("*") if p.is_file() and p.suffix.lower() in {".pdf", ".epub"})
    libros = {}
    for codigo, clave in CODIGOS.items():
        # Si hay duplicados (p. ej. «(1).pdf»), se queda con el nombre más corto
        candidatos = sorted((p for p in archivos if clave.lower() in p.name.lower()),
                            key=lambda p: len(p.name))
        if not candidatos:
            print(f"  {codigo:5} NO ENCONTRADO ({clave})")
            continue
        ruta = candidatos[0]
        n = paginas(ruta)
        libros[codigo] = {"ruta": str(ruta), "paginas_pdf": n}
        extra = f" (+{len(candidatos) - 1} duplicado)" if len(candidatos) > 1 else ""
        print(f"  {codigo:5} {n or '-':>5} págs  {ruta.name[:70]}{extra}")

    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(json.dumps({"carpeta": str(carpeta), "libros": libros},
                                 ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nGuardado en {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()

"""Localiza los libros de la biblioteca y escribe config/rutas_locales.json.

Uso:  python herramientas/rutas.py [carpeta_libros]

Los libros NO se suben a GitHub (están protegidos por derechos de autor):
viven en Google Drive y este script solo guarda sus rutas en un archivo
local que está en .gitignore.
"""
from __future__ import annotations

import json
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_POR_DEFECTO = Path(r"G:\Mi unidad\1. UNIVERSIDADES\Dolor\Libros")
SALIDA = RAIZ / "config" / "rutas_locales.json"

# Código del prompt maestro -> fragmento(s) que identifican el archivo. Se comparan sin
# mayúsculas, con «_» y «-» como espacios y en Unicode NFC. Varios fragmentos = alternativas
# (p. ej. el nombre que tiene hoy el archivo y el título del libro, por si se renombra).
CODIGOS: dict[str, str | tuple[str, ...]] = {
    # Biblioteca principal
    "WM": "Wall y Melzack",              # 5.ª ed. en español (2006/2007): Anexo A, semanas 2 a 16
    "WM6": "Textbook of Pain",           # 6.ª ed. en inglés (2013): semana 1 en adelante
    "BON": "Bonica",                     # Bonica's Management of Pain, 5.ª ed. (2019): el tratado más reciente
    "RAM": "Toma de Decisiones en el Tratamiento del Dolor",
    "GUE": "Infiltraciones Ecoguiadas",
    "MOI": "Manual del dolor",
    "SCH": "Chronic Pain Management Guidelines",
    "AMSK": "Evidence-based management of acute musculoskeletal pain",
    "PAR": "Chronic Pain Rehabilitation",
    "BEN": "Essentials of Pain Medicine",  # Benzon, Raja et al., 3.ª ed. en inglés (2011)
    "FUN": "Fundamentals of Pain Medicine",  # Cheng y Rosenquist (2018)
    "PENG": ("Ultrasound for Interventional Pain", "Sem título"),  # Peng et al. (2020); el archivo se llama «Sem título»
    "DIW": "Atlas Of Pain Medicine Procedures",  # Diwan y Staats (2015)
    "VZ": "Evidence-based Interventional Pain",  # Van Zundert et al. (2012)
    "HAY": ("Interdisciplinary Case-Based", "Interdisciplinary Cas"),  # Hayek et al. (2015)
    # Biblioteca complementaria (usos puntuales; ver prompt, sección 4)
    "VAD": "Essentials of Pain Management",  # Vadivelu, Urman y Hines (2011)
    "ASS": "Nerve Compression Syndromes",    # Assmus y Antoniadis (2024)
    "RUS": "Examination of Peripheral Nerve Injuries",  # Russell, 2.ª ed. (2015)
    "FIL": "Medical Acupuncture",            # Filshie, White y Cummings, 2.ª ed. (2016)
    "ROM": "Auricular Acupuncture",          # Romoli (2010)
    "JOS": "Botulinum Toxin in Painful",     # Jost, ed. (Karger, 2003)
    "JOSA": "Atlas Ilustrado de Injeção",    # Jost, atlas en portugués (escaneado, sin texto)
    "ODD": "Botulinum Toxin Injection Guid", # Odderson (2008)
    "TS": "Trigger Point",                   # Travell y Simons, láminas (extracto de 25 págs.)
    "BPI": "BPI UserGuide",                  # Cleeland, guía del Brief Pain Inventory (2009)
    "INS": "Insônia",                        # Associação Brasileira do Sono (2019)
    "ROT": "manual rotacao opioides",        # Pedro y Silva, 3.ª ed. (Portugal, 2017)
    "GES": "drogasdor gest lact",            # Zakka, Teixeira y Yeng (2013)
    "CUR": "Current Diagnóstico e Tratamento da Dor",  # Von Roenn et al., trad. al portugués (2009)
    "SBA": ("Dor e Cuidados Paliativos", "1_5179642911578390623"),  # SBA (2018)
    "SBAG": "anestesiologia dor e medicina paliativa",  # SBA, para pregrado (2018)
    "FIPP": "INTERVENCIONISTA DOR",          # Stogicza et al. (2020), traducción automática al portugués
    "ANT": "Management of Antithrombotic Therapy",  # UW Medicine (2018), anestesia regional
    "KOV": "Cuadernos de Terapia Neural",    # Koval (2016)
}


def normal(texto: str) -> str:
    texto = unicodedata.normalize("NFC", texto).lower().replace("_", " ").replace("-", " ")
    return " ".join(texto.split())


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
    for codigo, claves in CODIGOS.items():
        claves = (claves,) if isinstance(claves, str) else claves
        clave = claves[0]
        # Si hay duplicados (p. ej. «(1).pdf»), se queda con el nombre más corto
        candidatos = sorted((p for p in archivos if any(normal(c) in normal(p.name) for c in claves)),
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

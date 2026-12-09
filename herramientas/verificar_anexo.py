"""Verifica contra los PDF las figuras y páginas de prompt/anexo-a.md.

Uso:  python herramientas/verificar_anexo.py [--semana N]

- Figuras y tablas numeradas (WM, WM6, BON, BEN, GUE, FUN, PENG, DIW, VZ, HAY…): busca «Fig. X.Y», «Figure X-Y»,
  «FIGURE X.Y», «TABLE X–Y» o «Tabela X.Y» en la página indicada (±1) y, si no está, dice en qué página del PDF aparece su leyenda.
- Algoritmos de RAM y fichas de MOI: comprueba que la página exista y que contenga
  alguna palabra clave del nombre (verificación aproximada; revisar a ojo los «?»).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

import pymupdf

pymupdf.TOOLS.mupdf_display_errors(False)

RAIZ = Path(__file__).resolve().parent.parent
ANEXO = RAIZ / "prompt" / "anexo-a.md"
CONFIG = RAIZ / "config" / "rutas_locales.json"
VACIAS = {"de", "del", "la", "las", "los", "el", "y", "e", "en", "por", "con", "para",
          "algoritmo", "tabla", "paciente", "dolor", "potencial"}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def filas(codigos: set[str]):
    semana = None
    for linea in ANEXO.read_text(encoding="utf-8").splitlines():
        m = re.match(r"## Semana (\d+)", linea)
        if m:
            semana = int(m.group(1))
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) == 4 and celdas[0] in codigos:
            yield semana, *celdas


def paginas_de(texto: str) -> list[int]:
    return [int(x) for x in re.findall(r"\d+", texto)]


def texto_pag(doc, n):
    return doc[n - 1].get_text() if 1 <= n <= doc.page_count else ""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--semana", type=int)
    args = ap.parse_args()

    libros = json.loads(CONFIG.read_text(encoding="utf-8"))["libros"]
    docs: dict[str, pymupdf.Document] = {}
    cache: dict[str, list[str]] = {}
    problemas = 0

    for semana, libro, item, pags, _ in filas(set(libros)):
        if args.semana and semana != args.semana:
            continue
        doc = docs.setdefault(libro, pymupdf.open(libros[libro]["ruta"]))
        paginas = paginas_de(pags)
        figs = re.findall(r"(\d+[.-]\d+)", item) if item.startswith(("Fig", "Tabla")) else []
        tipo, prefijo = ("Tabla", r"(?:Tabla|Table|Tabela)") if item.startswith("Tabla") else ("Fig.", r"Fig(?:ura|ure)?\.?")

        if figs:
            for i, fig in enumerate(figs):
                p = paginas[min(i, len(paginas) - 1)]
                a, b = re.split(r"[.-]", fig)
                sep = r"\." if "." in fig else r"\s*[-–]\s*"
                patron = re.compile(rf"{prefijo}\s*{a}{sep}{b}(?!\d)", re.I)
                if any(patron.search(texto_pag(doc, q)) for q in (p, p - 1, p + 1)):
                    exacta = bool(patron.search(texto_pag(doc, p)))
                    print(f"  OK   S{semana:02d} {libro} {tipo} {fig} pág. {p}" + ("" if exacta else " (±1)"))
                    continue
                textos = cache.setdefault(libro, [pg.get_text() for pg in doc])
                leyenda = re.compile(rf"{prefijo}\s*{a}{sep}{b}\s*[•·.]", re.I)
                donde = [i + 1 for i, t in enumerate(textos) if leyenda.search(t)] or \
                        [i + 1 for i, t in enumerate(textos) if patron.search(t)][:5]
                print(f"  XX   S{semana:02d} {libro} {tipo} {fig} pág. {p}: no aparece; está en {donde or 'no encontrada'}")
                problemas += 1
        else:
            claves = [w for w in re.findall(r"\w+", norm(item.split(":", 1)[-1])) if w not in VACIAS and len(w) > 3]
            for p in paginas:
                vecinas = norm(texto_pag(doc, p) + texto_pag(doc, p - 1))
                if not vecinas:
                    print(f"  XX   S{semana:02d} {libro} {item} pág. {p}: página inexistente o sin texto")
                    problemas += 1
                elif any(c[:6] in vecinas for c in claves):
                    print(f"  OK   S{semana:02d} {libro} {item} pág. {p}")
                else:
                    print(f"  ?    S{semana:02d} {libro} {item} pág. {p}: no encuentro {claves}")
                    problemas += 1

    print(f"\n{problemas} por revisar")
    sys.exit(1 if problemas else 0)


if __name__ == "__main__":
    main()

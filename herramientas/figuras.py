"""Buscar y extraer figuras de los libros (páginas PDF, no impresas).

Requiere haber corrido antes:  python herramientas/rutas.py

Buscar dónde está una figura o un término:
    python herramientas/figuras.py buscar WM "Figura 20-1"
    python herramientas/figuras.py buscar GUE "hombro" --max 20

Extraer una página a PNG (200 ppp) en privado/figuras/:
    python herramientas/figuras.py extraer WM 412 --semana 5 --nombre Fig20-1
    python herramientas/figuras.py extraer WM 412 --semana 5 --nombre Fig20-1 --recorte 0.05 0.10 0.95 0.60

--recorte x0 y0 x1 y1 en fracciones de la página (0 a 1).

Las imágenes quedan en privado/ (fuera de GitHub). Ver CLAUDE.md, «Imágenes y derechos».
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pymupdf

pymupdf.TOOLS.mupdf_display_errors(False)

RAIZ = Path(__file__).resolve().parent.parent
CONFIG = RAIZ / "config" / "rutas_locales.json"
SALIDA = RAIZ / "privado" / "figuras"


def abrir(codigo: str) -> pymupdf.Document:
    if not CONFIG.exists():
        sys.exit("Falta config/rutas_locales.json: corre primero  python herramientas/rutas.py")
    libros = json.loads(CONFIG.read_text(encoding="utf-8"))["libros"]
    codigo = codigo.upper()
    if codigo not in libros:
        sys.exit(f"Código desconocido: {codigo}. Disponibles: {', '.join(libros)}")
    return pymupdf.open(libros[codigo]["ruta"])


def buscar(args) -> None:
    doc = abrir(args.libro)
    hallados = 0
    for i, pagina in enumerate(doc, start=1):
        texto = pagina.get_text()
        pos = texto.lower().find(args.texto.lower())
        if pos < 0:
            continue
        contexto = " ".join(texto[max(0, pos - 60): pos + 120].split())
        print(f"pág. PDF {i:>5}: …{contexto}…")
        hallados += 1
        if hallados >= args.max:
            print(f"(se muestran {args.max}; usa --max para ver más)")
            break
    if not hallados:
        print("Sin coincidencias.")


def extraer(args) -> None:
    doc = abrir(args.libro)
    if not 1 <= args.pagina <= doc.page_count:
        sys.exit(f"La página debe estar entre 1 y {doc.page_count}")
    pagina = doc[args.pagina - 1]
    clip = None
    if args.recorte:
        r = pagina.rect
        x0, y0, x1, y1 = args.recorte
        clip = pymupdf.Rect(r.x0 + x0 * r.width, r.y0 + y0 * r.height,
                            r.x0 + x1 * r.width, r.y0 + y1 * r.height)
    pix = pagina.get_pixmap(dpi=args.ppp, clip=clip)
    nombre = args.nombre or f"p{args.pagina}"
    destino = SALIDA / f"S{args.semana:02d}_{args.libro.upper()}_{nombre}.png"
    destino.parent.mkdir(parents=True, exist_ok=True)
    pix.save(destino)
    print(f"Guardada: {destino.relative_to(RAIZ)}  ({pix.width}×{pix.height})")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="accion", required=True)

    b = sub.add_parser("buscar")
    b.add_argument("libro")
    b.add_argument("texto")
    b.add_argument("--max", type=int, default=30)
    b.set_defaults(func=buscar)

    e = sub.add_parser("extraer")
    e.add_argument("libro")
    e.add_argument("pagina", type=int, help="página del archivo PDF (1 = primera)")
    e.add_argument("--semana", type=int, required=True)
    e.add_argument("--nombre", help="p. ej. Fig20-1")
    e.add_argument("--recorte", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"))
    e.add_argument("--ppp", type=int, default=200)
    e.set_defaults(func=extraer)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

"""Extraer de los libros las lecturas de la preparación previa (parte B) de cada semana.

Lee datos/lecturas.json y los libros (config/rutas_locales.json) y deja en privado/lecturas/:

    index.html                       accesos rápidos a todo (ábrelo con doble clic)
    sNN/SNN_paquete.pdf              portada (qué leer, minutos, preguntas guía) + todas las lecturas
    sNN/N_LIBRO_tema.pdf             cada lectura por separado
    sNN/N_LIBRO_tema_completo.pdf    capítulo completo, cuando la lectura lo ofrece como opcional
    sNN/N_LIBRO_tema_ES-publicada.pdf  versión publicada en español, si la hay ("espanol" en lecturas.json)
    sNN/N_LIBRO_tema_guia-ES.html|pdf  guía de lectura en español, si existe privado/guias/sNN/LIBRO_tema.html
    sNN/SNN_guias-ES.pdf             todas las guías de la semana en un PDF

Las guías son resúmenes propios en español (no traducciones: los libros tienen derechos de autor).
Se escriben a mano en privado/guias/sNN/<archivo>.html (solo el cuerpo, desde <h1>); esta
herramienta les pone encabezado, estilo y aviso, y las convierte en HTML y PDF.

Cada PDF lleva marcadores y conserva la numeración del libro: el visor muestra «WM6 342»,
la misma página PDF que citan la clase y el Anexo A.

Además copia los PDF de cada semana a Google Drive, junto a los libros:
    <carpeta de libros>/../Lecturas/SNN - Tema/
Así se abren con un clic desde la parte A de cada clase (enlace "drive" en datos/lecturas.json),
también desde el celular, y solo con la cuenta del docente. --solo-local omite esta copia.

Uso:
    python herramientas/lecturas.py            # todas las semanas de datos/lecturas.json
    python herramientas/lecturas.py 1 3        # solo esas semanas
    python herramientas/lecturas.py --abrir    # y abre el índice en el navegador
    python herramientas/lecturas.py --solo-local   # sin copiar a Google Drive

Requiere haber corrido antes  python herramientas/rutas.py
privado/ está fuera de Git: nada de esto se publica (ver CLAUDE.md, «Imágenes y derechos»).
"""
from __future__ import annotations

import argparse
import html
import io
import json
import os
import re
import shutil
import sys
from datetime import date
from pathlib import Path

import pymupdf

pymupdf.TOOLS.mupdf_display_errors(False)

RAIZ = Path(__file__).resolve().parent.parent
CONFIG = RAIZ / "config" / "rutas_locales.json"
LECTURAS = RAIZ / "datos" / "lecturas.json"
TEMARIO = RAIZ / "datos" / "temario.json"
SALIDA = RAIZ / "privado" / "lecturas"
GUIAS = RAIZ / "privado" / "guias"
SITIO = "https://jboglop.github.io/dolor/"

# En los EPUB la paginación depende del formato: los capítulos se ubican por el texto
# con que empieza la página («CHAPTER 2 …»). El índice interno del EPUB no es fiable.
INICIO_SECCION = re.compile(r"^(CHAPTER|STEP|EPILOGUE|ENDNOTES)\b")
INICIO_CAPITULO = re.compile(r"^CHAPTER (\d+)\b")
GENERADO = re.compile(r"^(\d+_.+|S\d\d_paquete|S\d\d_guias-ES)\.(pdf|html)$")

_abiertos: dict[str, pymupdf.Document] = {}


def cargar(ruta: Path) -> dict:
    return json.loads(ruta.read_text(encoding="utf-8"))


def config() -> dict:
    if not CONFIG.exists():
        sys.exit("Falta config/rutas_locales.json: corre primero  python herramientas/rutas.py")
    return cargar(CONFIG)


def libros() -> dict:
    return config()["libros"]


def carpeta_drive(n: int, tema: str) -> Path:
    """Lecturas/SNN - Tema, al lado de la carpeta de libros (Google Drive)."""
    limpio = re.sub(r'\s*[<>:"/\\|?*]\s*', " - ", tema).strip(" .-")
    return Path(config()["carpeta"]).parent / "Lecturas" / f"S{n:02d} - {limpio}"


def copiar_a_drive(n: int, tema: str, origen: Path) -> Path:
    destino = carpeta_drive(n, tema)
    destino.mkdir(parents=True, exist_ok=True)
    for viejo in destino.iterdir():  # solo lo que esta herramienta copió antes
        if viejo.is_file() and GENERADO.match(viejo.name):
            viejo.unlink()
    for pdf in sorted(origen.glob("*.pdf")):
        shutil.copy2(pdf, destino / pdf.name)
    return destino


def abrir(codigo: str) -> pymupdf.Document:
    """El libro como PDF. Los EPUB se convierten una vez, en memoria."""
    if codigo not in _abiertos:
        datos = libros()
        if codigo not in datos:
            sys.exit(f"Código de libro desconocido: {codigo}. Disponibles: {', '.join(datos)}")
        doc = pymupdf.open(datos[codigo]["ruta"])
        if not doc.is_pdf:
            doc = pymupdf.open("pdf", doc.convert_to_pdf())
        _abiertos[codigo] = doc
    return _abiertos[codigo]


def es_epub(codigo: str) -> bool:
    return not libros()[codigo]["ruta"].lower().endswith(".pdf")


def fusionar(rangos: list[list[int]]) -> list[list[int]]:
    salida: list[list[int]] = []
    for a, b in sorted(rangos):
        if salida and a <= salida[-1][1] + 1:
            salida[-1][1] = max(salida[-1][1], b)
        else:
            salida.append([a, b])
    return salida


def rangos_de_capitulos(doc: pymupdf.Document, capitulos: list[int]) -> list[list[int]]:
    inicios: dict[int, int] = {}
    cortes: list[int] = []
    for i, pagina in enumerate(doc, start=1):
        texto = " ".join(pagina.get_text().split())
        if INICIO_SECCION.match(texto):
            cortes.append(i)
            m = INICIO_CAPITULO.match(texto)
            if m:
                inicios.setdefault(int(m.group(1)), i)
    rangos = []
    for c in capitulos:
        if c not in inicios:
            sys.exit(f"No encontré la página donde empieza el capítulo {c}.")
        ini = inicios[c]
        fin = next((p - 1 for p in cortes if p > ini), doc.page_count)
        rangos.append([ini, fin])
    return fusionar(rangos)


def rangos_de(lectura: dict) -> list[list[int]]:
    doc = abrir(lectura["libro"])
    if "capitulos" in lectura:
        return rangos_de_capitulos(doc, lectura["capitulos"])
    rangos = fusionar([list(r) for r in lectura["paginas"]])
    for a, b in rangos:
        if not 1 <= a <= b <= doc.page_count:
            sys.exit(f"{lectura['libro']}: páginas {a}–{b} fuera del libro (1–{doc.page_count}).")
    return rangos


def texto_paginas(rangos: list[list[int]]) -> str:
    partes = [f"{a}–{b}" if a != b else str(a) for a, b in rangos]
    return ("pág. " if len(partes) == 1 and "–" not in partes[0] else "págs. ") + " y ".join(partes)


def insertar(dest: pymupdf.Document, codigo: str, rangos: list[list[int]], titulo: str,
             nivel: int, toc: list, etiquetas: list) -> None:
    src = abrir(codigo)
    toc.append([nivel, titulo, dest.page_count + 1])
    for a, b in rangos:
        if len(rangos) > 1:
            toc.append([nivel + 1, f"Págs. {a}–{b}", dest.page_count + 1])
        etiquetas.append({"startpage": dest.page_count, "prefix": f"{codigo} ",
                          "style": "D", "firstpagenum": a})
        dest.insert_pdf(src, from_page=a - 1, to_page=b - 1)


def guardar(dest: pymupdf.Document, ruta: Path, titulo: str, toc: list, etiquetas: list) -> None:
    dest.set_toc(toc)
    dest.set_page_labels(etiquetas)
    dest.set_metadata({"title": titulo, "subject": "Maestría en Dolor · uso personal, no se publica",
                       "creator": "herramientas/lecturas.py"})
    try:
        dest.save(ruta, garbage=3, deflate=True)
    except Exception as e:  # p. ej., el PDF está abierto en el visor
        sys.exit(f"No pude guardar {ruta.name}: {e}\n¿Está abierto en el visor? Ciérralo y repite.")


CSS_PORTADA = """
* { font-family: sans-serif; }
body { font-size: 10.5pt; line-height: 1.35; color: #1f2328; }
.etq { font-size: 8.5pt; color: #b4432f; font-weight: bold; letter-spacing: 1pt; }
h1 { font-size: 19pt; margin: 4pt 0 2pt 0; }
.sub { color: #5d6470; margin: 0 0 12pt 0; }
h2 { font-size: 12pt; margin: 14pt 0 4pt 0; color: #b4432f; }
table { border-collapse: collapse; width: 100%; }
th, td { border: 0.6pt solid #c9c4ba; padding: 3pt 5pt; vertical-align: top; text-align: left; }
th { background-color: #f1ede6; font-size: 9.5pt; }
td { font-size: 9.5pt; }
.num { text-align: right; }
li { margin-bottom: 3pt; }
.nota { font-size: 8.5pt; color: #5d6470; margin-top: 16pt; }
a { color: #2d5f9a; }
"""


def portada(dest: pymupdf.Document, n: int, tema: str, semana: dict, filas: list[dict]) -> None:
    total = sum(f["minutos"] for f in filas if not f.get("opcional"))
    e = html.escape
    tabla = "".join(
        f"<tr><td>{i}</td><td><b>{e(f['libro'])}</b> · {e(f['titulo'])}</td>"
        f"<td>{e(f['que_leer'])}</td><td>{e(f['paginas_txt'])}</td>"
        f"<td class='num'>{'opc.' if f.get('opcional') else f['minutos']}</td></tr>"
        for i, f in enumerate(filas, start=1))
    preguntas = "".join(f"<li>{e(p)}</li>" for p in semana.get("preguntas", []))
    recursos = "".join(
        f"<li>{e(r['titulo'])}<br/><a href='{e(r['url'])}'>{e(r['url'])}</a></li>"
        for r in semana.get("recursos", []))
    espanol = []
    if any(f.get("guia") for f in filas):
        espanol.append(f"guías de lectura propias en S{n:02d}_guias-ES.pdf (resúmenes, no traducciones)")
    publicadas = [str(f["n"]) for f in filas if f.get("espanol_pdf")]
    if publicadas:
        espanol.append(f"versión publicada en español de la{'s' if len(publicadas) > 1 else ''} "
                       f"lectura{'s' if len(publicadas) > 1 else ''} {' y '.join(publicadas)} (archivos *_ES-publicada.pdf)")
    en_espanol = f"<p><b>En español:</b> {'; '.join(espanol)}.</p>" if espanol else ""
    cuerpo = f"""
<p class="etq">MAESTRÍA EN DOLOR · PREPARACIÓN PREVIA (AULA INVERTIDA)</p>
<h1>Semana {n} · {e(tema)}</h1>
<p class="sub">{sum(1 for f in filas if not f.get('opcional'))} lecturas · {total} minutos en total · clase: {e(SITIO)}semanas/s{n:02d}/</p>
<table><tr><th>#</th><th>Lectura</th><th>Qué leer</th><th>Páginas</th><th class="num">Min</th></tr>{tabla}</table>
{en_espanol}
{"<h2>Preguntas guía</h2><ol>" + preguntas + "</ol>" if preguntas else ""}
{"<h2>" + ("Recursos abiertos" if len(semana.get("recursos", [])) > 1 else "Recurso abierto") + "</h2><ul>" + recursos + "</ul>" if recursos else ""}
<p class="nota">Las páginas son del archivo PDF del libro: el visor las muestra igual (p. ej., «WM6 342»).
Usa los marcadores del PDF para saltar entre lecturas. Copia de uso personal: no se publica ni se distribuye.
Generado el {date.today().isoformat()} con herramientas/lecturas.py.</p>
"""
    pag = dest.new_page(width=612, height=792)  # carta
    pag.insert_htmlbox(pymupdf.Rect(50, 50, 562, 752), cuerpo, css=CSS_PORTADA)


CSS_GUIA = """
* { font-family: sans-serif; }
body { font-size: 10.5pt; line-height: 1.4; color: #1f2328; }
.etq { font-size: 8pt; color: #b4432f; font-weight: bold; letter-spacing: 1pt; margin: 0; }
h1 { font-size: 17pt; margin: 4pt 0 2pt 0; }
.sub { color: #5d6470; margin: 0 0 6pt 0; font-size: 9.5pt; }
.aviso { font-size: 8.5pt; color: #5d6470; margin: 4pt 0 6pt 0; }
.es { font-size: 9pt; background-color: #f1ede6; padding: 4pt 6pt; margin: 4pt 0 8pt 0; }
h2 { font-size: 12.5pt; margin: 12pt 0 4pt 0; color: #b4432f; }
h3 { font-size: 10.5pt; margin: 8pt 0 3pt 0; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0; }
th, td { border: 0.6pt solid #c9c4ba; padding: 3pt 5pt; vertical-align: top; text-align: left; font-size: 9.5pt; }
th { border-bottom: 1.2pt solid #b4432f; }  /* sin fondo: MuPDF lo repite en la página siguiente si la tabla se parte */
li { margin-bottom: 2pt; }
"""


def cuerpo_guia(fragmento: str, n: int, fila: dict) -> str:
    """Encabezado, aviso y versión en español alrededor de la guía escrita a mano."""
    if "</h1>" not in fragmento:
        sys.exit(f"La guía de {fila['archivo']} debe empezar con un <h1>.")
    e = html.escape
    sub = f"{e(fila['libro'])} · {e(fila['titulo'])} · {e(fila['paginas_txt'])}"
    sub += "" if fila.get("opcional") else f" · {fila['minutos']} min"
    cabeza = (f"<p class='sub'>{sub}</p>"
              "<p class='aviso'>Guía de lectura del equipo docente, en español. Es un resumen propio, "
              "no una traducción: el detalle está en el original. Uso personal: no se publica ni se distribuye.</p>")
    if "espanol" in fila:
        es = fila["espanol"]
        pags = texto_paginas(fusionar([list(r) for r in es["paginas"]]))
        cabeza += (f"<p class='es'><b>Versión publicada en español:</b> {e(es['libro'])} · {e(es['titulo'])}, "
                   f"{e(pags)} (archivo {e(fila['espanol_pdf'])}).</p>")
    etq = f"<p class='etq'>GUÍA DE LECTURA EN ESPAÑOL · SEMANA {n} · LECTURA {fila['n']}</p>"
    pie = f"<p class='aviso'>Generado el {date.today().isoformat()} con herramientas/lecturas.py.</p>"
    return etq + fragmento.replace("</h1>", "</h1>" + cabeza, 1) + pie


def pagina_guia(cuerpo: str, titulo: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo)}</title>
<style>{CSS_GUIA}
body {{ max-width: 46rem; margin: 2rem auto; padding: 0 1rem; font-size: 11pt; }}
</style>
</head>
<body>
{cuerpo}
</body>
</html>
"""


def html_a_pdf(cuerpo: str, ruta: Path, titulo: str) -> None:
    """Convierte la guía en un PDF tamaño carta, con tantas páginas como haga falta."""
    buf = io.BytesIO()
    escritor = pymupdf.DocumentWriter(buf)
    hoja = pymupdf.paper_rect("letter")
    historia = pymupdf.Story(html=cuerpo, user_css=CSS_GUIA)
    mas = True
    while mas:
        dispositivo = escritor.begin_page(hoja)
        mas, _ = historia.place(hoja + (50, 50, -50, -50))
        historia.draw(dispositivo)
        escritor.end_page()
    escritor.close()
    doc = pymupdf.open("pdf", buf.getvalue())
    for i, pag in enumerate(doc, start=1):
        pag.insert_text((50, hoja.height - 22), f"{titulo} · pág. {i} de {doc.page_count}",
                        fontsize=7, color=(0.45, 0.45, 0.45))
    guardar(doc, ruta, titulo, [[1, titulo, 1]], [])


def extraer_semana(n: int, semana: dict, tema: str) -> list[dict]:
    carpeta = SALIDA / f"s{n:02d}"
    carpeta.mkdir(parents=True, exist_ok=True)
    for viejo in carpeta.iterdir():  # solo lo que esta herramienta generó antes
        if viejo.is_file() and GENERADO.match(viejo.name):
            viejo.unlink()

    filas = []
    for i, lectura in enumerate(semana["lecturas"], start=1):
        codigo = lectura["libro"]
        rangos = rangos_de(lectura)
        txt = texto_paginas(rangos)
        if "capitulos" in lectura:
            txt = f"caps. {'–'.join(str(c) for c in (lectura['capitulos'][0], lectura['capitulos'][-1]))} ({txt} de la conversión del EPUB)"
        fila = dict(lectura, rangos=rangos, paginas_txt=txt, n=i,
                    archivo_pdf=f"{i}_{lectura['archivo']}.pdf", epub=es_epub(codigo))

        dest, toc, etq = pymupdf.open(), [], []
        insertar(dest, codigo, rangos, f"{codigo} · {lectura['titulo']}", 1, toc, etq)
        guardar(dest, carpeta / fila["archivo_pdf"], f"S{n:02d} · {codigo} · {lectura['titulo']}", toc, etq)

        if "completo" in lectura:
            a, b = lectura["completo"]
            fila["completo_pdf"] = f"{i}_{lectura['archivo']}_completo.pdf"
            dest, toc, etq = pymupdf.open(), [], []
            insertar(dest, codigo, [[a, b]], f"{codigo} · {lectura['titulo']} (completo)", 1, toc, etq)
            guardar(dest, carpeta / fila["completo_pdf"],
                    f"S{n:02d} · {codigo} · {lectura['titulo']} (completo)", toc, etq)

        extras = ""
        if "espanol" in lectura:  # versión publicada en español (otro libro de la biblioteca)
            es = lectura["espanol"]
            fila["espanol_pdf"] = f"{i}_{lectura['archivo']}_ES-publicada.pdf"
            dest, toc, etq = pymupdf.open(), [], []
            insertar(dest, es["libro"], fusionar([list(r) for r in es["paginas"]]),
                     f"{es['libro']} · {es['titulo']}", 1, toc, etq)
            guardar(dest, carpeta / fila["espanol_pdf"], f"S{n:02d} · {es['libro']} · {es['titulo']}", toc, etq)
            extras += " + versión publicada en español"

        fuente = GUIAS / f"s{n:02d}" / f"{lectura['archivo']}.html"
        if fuente.exists():  # guía de lectura propia, en español
            fila["guia"] = f"{i}_{lectura['archivo']}_guia-ES"
            cuerpo = cuerpo_guia(fuente.read_text(encoding="utf-8"), n, fila)
            (carpeta / f"{fila['guia']}.html").write_text(
                pagina_guia(cuerpo, f"Guía en español · {codigo} · {lectura['titulo']}"), encoding="utf-8")
            html_a_pdf(cuerpo, carpeta / f"{fila['guia']}.pdf", f"S{n:02d} · Guía {i} · {codigo}")
            extras += " + guía en español"
        filas.append(fila)
        print(f"  {fila['archivo_pdf']:<34} {codigo} {txt}{extras}")

    dest, toc, etq = pymupdf.open(), [], []
    portada(dest, n, tema, semana, filas)
    toc.append([1, "Portada: qué leer y preguntas guía", 1])
    etq.append({"startpage": 0, "prefix": "Portada", "style": ""})
    for f in filas:
        insertar(dest, f["libro"], f["rangos"], f"{f['n']}. {f['libro']} · {f['titulo']}", 1, toc, etq)
    guardar(dest, carpeta / f"S{n:02d}_paquete.pdf", f"Semana {n} · {tema} · lecturas", toc, etq)
    print(f"  S{n:02d}_paquete.pdf{'':<20} portada + {len(filas)} lecturas, {dest.page_count} págs.")

    con_guia = [f for f in filas if f.get("guia")]
    if con_guia:
        dest, toc = pymupdf.open(), []
        for f in con_guia:
            toc.append([1, f"{f['n']}. {f['libro']} · {f['titulo']}", dest.page_count + 1])
            dest.insert_pdf(pymupdf.open(carpeta / f"{f['guia']}.pdf"))
        guardar(dest, carpeta / f"S{n:02d}_guias-ES.pdf", f"Semana {n} · {tema} · guías de lectura en español", toc, [])
        print(f"  S{n:02d}_guias-ES.pdf{'':<19} {len(con_guia)} guías en español, {dest.page_count} págs.")
    return filas


CSS_INDICE = """
body { padding-bottom: 3rem; }
.semana { background: var(--tarjeta); border: 1px solid var(--linea); border-radius: 12px; padding: 1.2rem 1.4rem; margin: 1.5rem 0; }
.semana h2 { margin: 0 0 .3rem; font-size: 1.3rem; }
.semana .meta { color: var(--suave); font-size: .9rem; margin: 0 0 1rem; }
.boton { display: inline-block; background: var(--acento); color: #fff; text-decoration: none; font-weight: 600;
         padding: .55rem 1rem; border-radius: 8px; margin: 0 .5rem .5rem 0; }
.boton.sec { background: transparent; color: var(--acento); border: 1px solid var(--acento); }
table { width: 100%; border-collapse: collapse; margin: .8rem 0; font-size: .92rem; }
th, td { border-bottom: 1px solid var(--linea); padding: .5rem .4rem; text-align: left; vertical-align: top; }
th { color: var(--suave); font-weight: 600; font-size: .82rem; }
td.num { text-align: right; white-space: nowrap; }
td.pags { white-space: nowrap; }
td a { color: var(--acento); font-weight: 600; text-decoration: none; }
td a:hover, .lista a:hover { text-decoration: underline; }
.peq { font-size: .82rem; color: var(--suave); }
.peq a { color: var(--suave); }
h3 { font-size: 1rem; margin: 1.2rem 0 .4rem; }
.lista a { color: var(--acento); }
.falta { color: var(--acento); font-weight: 600; }
.peq.es { margin-top: .2rem; }
.peq.es a { color: var(--acento); font-weight: 600; }
"""


def indice(espec: dict, temario: dict) -> Path:
    e = html.escape
    temas = {s["n"]: s["tema"] for s in temario["semanas"]}
    rutas = libros()
    bloques = []
    for clave in sorted(espec["semanas"], key=int):
        n = int(clave)
        semana = espec["semanas"][clave]
        carpeta = SALIDA / f"s{n:02d}"
        paquete = carpeta / f"S{n:02d}_paquete.pdf"
        filas = []
        for i, lec in enumerate(semana["lecturas"], start=1):
            pdf = f"s{n:02d}/{i}_{lec['archivo']}.pdf"
            libro = Path(rutas[lec["libro"]]["ruta"])
            if libro.suffix.lower() == ".pdf":
                pag = (lec.get("paginas") or [[1]])[0][0]
                enlace_libro = f"<a href='{e(libro.as_uri())}#page={pag}'>abrir el libro en la pág. {pag}</a>"
            else:
                enlace_libro = f"<a href='{e(libro.as_uri())}'>abrir el libro (EPUB)</a>"
            completo = (f" · <a href='s{n:02d}/{i}_{e(lec['archivo'])}_completo.pdf'>capítulo completo</a>"
                        if "completo" in lec else "")
            if "paginas" in lec:
                pags = texto_paginas(fusionar([list(r) for r in lec["paginas"]]))
            else:
                pags = "caps. " + ", ".join(str(c) for c in lec["capitulos"])
            espanol = []
            guia = f"s{n:02d}/{i}_{lec['archivo']}_guia-ES"
            if (SALIDA / f"{guia}.html").exists():
                espanol.append(f"<a href='{e(guia)}.html'>guía de lectura</a> "
                               f"(<a href='{e(guia)}.pdf'>PDF</a>)")
            if "espanol" in lec and (carpeta / f"{i}_{lec['archivo']}_ES-publicada.pdf").exists():
                es = lec["espanol"]
                espanol.append(f"<a href='s{n:02d}/{i}_{e(lec['archivo'])}_ES-publicada.pdf'>versión publicada</a> "
                               f"({e(es['libro'])}, {e(texto_paginas(fusionar([list(r) for r in es['paginas']])))})")
            en_espanol = (f"<div class='peq es'>En español: {' · '.join(espanol)}</div>" if espanol else "")
            filas.append(
                f"<tr><td><a href='{e(pdf)}'>{e(lec['libro'])} · {e(lec['titulo'])}</a>"
                f"<div class='peq'>{e(lec['que_leer'])}</div>"
                f"<div class='peq'>{enlace_libro}{completo}</div>{en_espanol}</td>"
                f"<td class='pags'>{e(pags)}</td><td class='num'>{'opcional' if lec.get('opcional') else str(lec['minutos']) + ' min'}</td></tr>")
        total = sum(l["minutos"] for l in semana["lecturas"] if not l.get("opcional"))
        recursos = "".join(f"<li><a href='{e(r['url'])}'>{e(r['titulo'])}</a></li>"
                           for r in semana.get("recursos", []))
        preguntas = "".join(f"<li>{e(p)}</li>" for p in semana.get("preguntas", []))
        boton = (f"<a class='boton' href='s{n:02d}/S{n:02d}_paquete.pdf'>Abrir el paquete de la semana (PDF)</a>"
                 if paquete.exists() else
                 f"<p class='falta'>Sin extraer: corre  python herramientas/lecturas.py {n}</p>")
        if (carpeta / f"S{n:02d}_guias-ES.pdf").exists():
            boton += f"<a class='boton sec' href='s{n:02d}/S{n:02d}_guias-ES.pdf'>Guías en español (PDF)</a>"
        if semana.get("drive"):
            boton += f"<a class='boton sec' href='{e(semana['drive'])}'>Carpeta en Google Drive</a>"
        bloques.append(f"""
<section class="semana" id="s{n:02d}">
  <h2>Semana {n} · {e(temas.get(n, ''))}</h2>
  <p class="meta">{sum(1 for l in semana['lecturas'] if not l.get('opcional'))} lecturas · {total} minutos de preparación previa</p>
  {boton}<a class="boton sec" href="{SITIO}semanas/s{n:02d}/#b">Ver la clase en el sitio</a>
  <table><tr><th>Lectura</th><th>Páginas PDF</th><th class="num">Tiempo</th></tr>{''.join(filas)}</table>
  {"<h3>" + ("Recursos abiertos" if len(semana.get("recursos", [])) > 1 else "Recurso abierto") + "</h3><ul class='lista'>" + recursos + "</ul>" if recursos else ""}
  {"<h3>Preguntas guía</h3><ol>" + preguntas + "</ol>" if preguntas else ""}
</section>""")

    pagina = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lecturas · Dolor crónico en el adulto (privado)</title>
<link rel="stylesheet" href="../../assets/css/estilo.css">
<style>{CSS_INDICE}</style>
</head>
<body>
<header class="portada"><div class="envoltura">
  <div class="etiqueta">Privado · solo en este equipo · no está en GitHub</div>
  <h1>Lecturas de preparación previa</h1>
  <p class="bajada">Extraídas de los libros con <code>herramientas/lecturas.py</code>. Cada semana tiene un paquete
  (portada con qué leer y preguntas guía, más todas las lecturas) y cada lectura por separado.
  En el visor, la numeración de páginas es la del libro.</p>
  <p class="bajada">«En español»: guías de lectura escritas por el equipo docente (resúmenes propios, no
  traducciones) y, cuando existe, la versión publicada en español del mismo capítulo.</p>
</div></header>
<main class="envoltura">
{''.join(bloques)}
<p class="peq">Las semanas aparecen aquí a medida que se agregan a <code>datos/lecturas.json</code>.
Para regenerar: <code>python herramientas/lecturas.py</code>. Portal público: <a href="{SITIO}">{SITIO}</a>.
Actualizado el {date.today().isoformat()}.</p>
</main>
</body>
</html>
"""
    ruta = SALIDA / "index.html"
    ruta.write_text(pagina, encoding="utf-8")
    return ruta


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("semanas", nargs="*", type=int, help="números de semana (por defecto, todas)")
    p.add_argument("--abrir", action="store_true", help="abrir el índice al terminar")
    p.add_argument("--solo-local", action="store_true", help="no copiar los PDF a Google Drive")
    args = p.parse_args()

    espec = cargar(LECTURAS)
    temario = cargar(TEMARIO)
    temas = {s["n"]: s["tema"] for s in temario["semanas"]}
    pedidas = args.semanas or sorted(int(k) for k in espec["semanas"])
    for n in pedidas:
        if str(n) not in espec["semanas"]:
            sys.exit(f"La semana {n} no tiene lecturas en datos/lecturas.json.")
        print(f"Semana {n} · {temas.get(n, '')}")
        extraer_semana(n, espec["semanas"][str(n)], temas.get(n, ""))
        if not args.solo_local:
            destino = copiar_a_drive(n, temas.get(n, ""), SALIDA / f"s{n:02d}")
            print(f"  Copia en Drive: {destino}")
            if not espec["semanas"][str(n)].get("drive"):
                print('  (falta el enlace "drive" de esta carpeta en datos/lecturas.json)')

    ruta = indice(espec, temario)
    print(f"\nÍndice: {ruta}")
    if args.abrir:
        os.startfile(ruta)  # noqa: S606 (Windows)


if __name__ == "__main__":
    main()

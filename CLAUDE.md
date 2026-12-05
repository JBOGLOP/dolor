# Proyecto «dolor» — curso de Maestría en Dolor

Sitio público: https://jboglop.github.io/dolor/ (GitHub Pages, rama `main`, raíz).
Repositorio: https://github.com/JBOGLOP/dolor

## Qué es

Construcción, semana a semana, del curso «Dolor crónico en el adulto: bases, evaluación y
tratamiento integral» (16 semanas × 180 min). Fase 1: proyecto de aprendizaje propio de Jorge
con Claude. Fase 2: se ofrece como módulo a una institución educativa.

**Las instrucciones docentes están en [prompt/prompt-maestro.md](prompt/prompt-maestro.md)**
(secciones 1 a 11). Léelas antes de producir cualquier material. Los comandos
(`CLASE n`, `DIAPOSITIVAS n`, `TALLER n`, `EVALUACIÓN n`, `AJUSTA n: …`, etc.) están en la sección 8.

Pendiente: el **Anexo A – Lecturas e imágenes** (páginas PDF por semana) todavía no está en el
repositorio; va en `prompt/anexo-a.md`. Mientras falte, toda figura y página se verifica en el
PDF con `herramientas/figuras.py buscar` antes de citarla.

## Estructura

```
index.html               Portal: lee datos/temario.json
datos/temario.json       16 semanas; "estado": "pendiente" | "publicada"
assets/css/estilo.css    Estilo común
assets/img/sNN/          Imágenes PUBLICABLES (esquemas propios redibujados)
semanas/sNN/             Material de cada semana (ver semanas/README.md)
prompt/                  Prompt maestro y anexos
herramientas/rutas.py    Localiza los libros -> config/rutas_locales.json (local)
herramientas/figuras.py  Busca texto/figuras en un libro y extrae páginas a PNG
privado/                 Recortes de los libros y borradores (NO se sube)
```

## Libros (locales, nunca en Git)

Carpeta: `G:\Mi unidad\1. UNIVERSIDADES\Dolor\Libros`. Códigos y páginas PDF totales:
WM 1247 · RAM 326 · GUE 233 · MOI 181 · SCH 300 · AMSK 259 · PAR 212 (EPUB).
Todos tienen capa de texto. Si cambia la carpeta: `python herramientas/rutas.py "<carpeta>"`.

## Imágenes y derechos (regla del repositorio)

El repositorio y el sitio son **públicos**. Por eso:

- Los PDF/EPUB y los recortes originales de los libros van solo en `privado/` (ignorado por Git).
- En el sitio público: esquemas **redibujados** por nosotros (SVG/HTML) con «Adaptado de: …» y la
  cita completa, o fichas de imagen (libro – figura – página PDF).
- Las imágenes originales (ecografías, fotos de posición) se usan en las diapositivas que el
  docente proyecta desde su equipo, no se publican.
- Cuando el curso pase a una institución, revisar con ella el uso de material protegido.

## Convenciones

- Español de Colombia; término en inglés entre paréntesis la primera vez.
- Lenguaje centrado en la persona (ver prompt, sección 7).
- Nada inventado: referencias, DOI, figuras, páginas y cifras verificadas o marcadas
  «[verificar …]».
- Al publicar una semana: crear `semanas/sNN/index.html` y cambiar su `estado` a `"publicada"`
  en `datos/temario.json`.
- Python: usar `python` (3.14) con PyMuPDF (`import pymupdf`). En la consola usar
  `PYTHONIOENCODING=utf-8` si salen errores de codificación.

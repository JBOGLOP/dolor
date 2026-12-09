# Proyecto «dolor» — curso de Maestría en Dolor

Sitio público: https://jboglop.github.io/dolor/ (GitHub Pages, rama `main`, raíz).
Repositorio: https://github.com/JBOGLOP/dolor

## Qué es

Construcción, semana a semana, del curso «Dolor crónico en el adulto: bases, evaluación y
tratamiento integral» (16 semanas × 180 min). Fase 1: proyecto de aprendizaje propio de Jorge
con Claude. Fase 2: se ofrece como módulo a una institución educativa.

**Las instrucciones docentes están en [prompt/prompt-maestro.md](prompt/prompt-maestro.md)**
y en el Anexo A. Léelos antes de producir cualquier material. Los comandos
(`CLASE n`, `DIAPOSITIVAS n`, `TALLER n`, `EVALUACIÓN n`, `AJUSTA n: …`, etc.) están en la sección 8.

El prompt completo son tres archivos:

- [prompt/prompt-maestro.md](prompt/prompt-maestro.md): secciones 1 a 11.
- [prompt/anexo-a.md](prompt/anexo-a.md): lecturas e imágenes por semana (páginas PDF). Las 137
  figuras y algoritmos se verificaron contra los PDF el 2026-12-05 con
  `herramientas/verificar_anexo.py`. Volver a correrlo si se edita el anexo.
- [prompt/fundamento-curricular.md](prompt/fundamento-curricular.md): de dónde sale el temario
  (no es instrucción; contexto para Jorge y para la propuesta institucional).

Origen: documento «Prompt maestro – Docente de Maestría en Dolor» en claude.ai
(https://claude.ai/artifact/V15htkFXTvmX3oZ1zTd7Jx), con tres pestañas. **Desde ahora la versión de
trabajo es la del repositorio.**

Figuras fuera del Anexo A: verificarlas en el PDF con `herramientas/figuras.py buscar` antes de
citarlas. Ojo: en RAM el algoritmo de biorretroalimentación se titula «Biofeedback».

## Estructura

```
index.html               Portal: lee datos/temario.json
datos/temario.json       16 semanas; "estado": "pendiente" | "publicada"
datos/lecturas.json      Lecturas de la parte B por semana (libro, páginas PDF, minutos, preguntas)
assets/css/estilo.css    Estilo común
assets/img/sNN/          Imágenes PUBLICABLES (esquemas propios redibujados)
semanas/sNN/             Material de cada semana (ver semanas/README.md)
prompt/                  Prompt maestro y anexos
herramientas/rutas.py    Localiza los libros -> config/rutas_locales.json (local)
herramientas/figuras.py  Busca texto/figuras en un libro y extrae páginas a PNG
herramientas/verificar_anexo.py  Comprueba figuras y páginas del Anexo A contra los PDF
herramientas/lecturas.py Extrae las lecturas de la parte B a privado/lecturas/ (PDF + índice local)
privado/                 Recortes, lecturas extraídas y borradores (NO se sube)
privado/lecturas/index.html  Accesos rápidos a las lecturas (atajo en el escritorio de Jorge)
privado/guias/sNN/       Guías de lectura en español escritas por nosotros (fuente de las *_guia-ES)
```

## Libros (locales, nunca en Git)

Carpeta: `G:\Mi unidad\1. UNIVERSIDADES\Dolor\Libros` (rutas.py busca también en subcarpetas; Wall y Melzack
está en `Wall and Melzack’s Textbook of Pain\`). Códigos y páginas PDF totales:
principal: WM6 1506 · BON 6053 · WM 1247 · BEN 685 · RAM 326 · GUE 233 · MOI 181 · SCH 300 · AMSK 259 · PAR 212 (EPUB) ·
FUN 346 · PENG 360 · DIW 1550 · VZ 238 · HAY 457; complementaria (prompt, sección 4): VAD · ASS · RUS · FIL · ROM ·
JOS · JOSA · ODD · TS · BPI · INS · ROT · GES · CUR · SBA · SBAG · FIPP · ANT · KOV.
Todos tienen capa de texto salvo JOSA (escaneado). Si cambia la carpeta: `python herramientas/rutas.py "<carpeta>"`.
Si Jorge agrega libros, darles código en `CODIGOS` de rutas.py (admite varios fragmentos del nombre: PENG se llama
«Sem título.pdf»), clasificarlos en la sección 4 del prompt y mapearlos en el Anexo A como se hizo el 2026-12-09.

**WM6** (6.ª ed. en inglés, 2013) es la edición de referencia: no hay 7.ª a diciembre de 2026. **WM** (5.ª ed. en
español) queda como apoyo en español. La semana 1 ya usa WM6; al construir cada clase siguiente, buscar el capítulo
equivalente en WM6 (la numeración cambia: epidemiología WM 76 → WM6 16; Fig. 58.1 → Fig. 61-1) y revisar si sus
autores publicaron después sobre el tema (como en la parte H de `semanas/s01/`). La 6.ª ed. retiró el capítulo de
fisioterapia (WM 40). En WM6 las figuras se citan «Figure 16-1» y la página PDF difiere de la impresa.

**BEN** (*Essentials of Pain Medicine*, Benzon, Raja et al.) es la 3.ª ed. (2011); existen la 4.ª (2018) y la 5.ª
(2026). Si Jorge consigue la 5.ª, rehacer el mapeo de BEN en el Anexo A. Es material clínico e intervencionista de 2011: sus dosis
y guías van con «Antes / Hoy». Leyendas «FIGURE 4-1» y «TABLE 4–1» (guion largo); en el anexo se escriben «Fig. 4-1» y «Tabla 4-1».

**BON** (*Bonica's Management of Pain*, Ballantyne, Fishman y Rathmell) es la 5.ª ed. (2019), el tratado más reciente de la
biblioteca; existe la 6.ª (2026). Al construir cada clase, leer su capítulo junto al de WM6 (el Anexo A ya los asigna) y
preferir el más reciente en lo clínico. Es una conversión de libro electrónico: 6.053 páginas PDF cortas; leyendas
«FIGURE 2.1» y «TABLE 2.4» (en el anexo, «Fig. 2.1» y «Tabla 2.4»). FIPP es una traducción automática al portugués: citar
el original en inglés. ROT y GES son patrocinados por laboratorios; KOV y ROM, solo para lectura crítica.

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
- Clasificación: Colombia está en transición de la CIE-10 a la CIE-11 (Res. 1442 de 2024 y 1657 de 2025).
  Toda clase, taller o evaluación que clasifique un dolor da **las dos**: categoría CIE-11 y código CIE-10
  para el RIPS, como contraste y evolución (ver prompt, sección 4). Códigos CIE-10 de la OMS (no CIE-10-CM:
  G89 no existe); se pueden consultar en `https://icd.who.int/browse10/2019/en/JsonGetChildrenConcepts?ConceptId=R52`.
- Al publicar una semana: crear `semanas/sNN/index.html` y cambiar su `estado` a `"publicada"`
  en `datos/temario.json`. Agregar sus lecturas de la parte B a `datos/lecturas.json` y correr
  `python herramientas/lecturas.py N` (deja el paquete en `privado/lecturas/sNN/`). En EPUB (PAR)
  se indican capítulos, no páginas: la herramienta los ubica por el texto «CHAPTER n».
  La herramienta copia además los PDF a Google Drive (`Dolor\Lecturas\SNN - Tema`, junto a los
  libros; carpeta privada, solo la cuenta de Jorge). Cuando Drive la sincronice, buscar el enlace
  de esa carpeta, ponerlo como `"drive"` en `datos/lecturas.json` y en el recuadro «Para el
  docente» de la parte A de la clase (como en `semanas/s01/`). Revisar que la carpeta no herede
  permisos compartidos.
- Lecturas en español (para Jorge): por cada lectura en inglés, una **guía de lectura** propia en
  `privado/guias/sNN/<archivo>.html` (solo el cuerpo, desde `<h1>`): qué dice cada parte con nuestras
  palabras, datos y figuras clave, vocabulario inglés–español, «Léalo con ojo crítico» y el vínculo con
  la clase. **No son traducciones**: los capítulos tienen derechos de autor y traducirlos completos los
  reproduce aunque sea en privado; la guía debe ser bastante más corta que el original y verificarse
  contra su texto. Si el capítulo existe publicado en español en la biblioteca (casi siempre en WM,
  5.ª ed.), agregarlo como `"espanol"` en `datos/lecturas.json`. `lecturas.py` genera
  `N_*_guia-ES.html|pdf`, `SNN_guias-ES.pdf` y `N_*_ES-publicada.pdf`, y los enlaza en el índice privado.
- Python: usar `python` (3.14) con PyMuPDF (`import pymupdf`). En la consola usar
  `PYTHONIOENCODING=utf-8` si salen errores de codificación.

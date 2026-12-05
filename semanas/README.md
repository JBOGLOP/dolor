# Semanas

Una carpeta por semana: `s01/` … `s16/`. Cada una se crea cuando empezamos a construirla.

| Archivo | Comando del prompt | Contenido |
| --- | --- | --- |
| `index.html` | `CLASE n` | Paquete completo, partes A a H (página pública de la semana) |
| `diapositivas.html` | `DIAPOSITIVAS n` | Presentación para proyectar |
| `guion.md` | `GUION n` | Guion docente minuto a minuto (uso del docente) |
| `taller.html` | `TALLER n` | Práctica con guía docente y rúbrica |
| `caso.html` | `CASO n` | Caso clínico por etapas |
| `evaluacion.md` | `EVALUACIÓN n` | 10 preguntas + abierta + clave |
| `resumen.html` | `RESUMEN n` | Resumen de 1 a 2 páginas para el estudiante |

Las imágenes publicables de la semana van en `assets/img/sNN/`; los recortes originales de los
libros, en `privado/figuras/` (fuera de Git).

Al terminar una semana, cambia su `estado` a `"publicada"` en `datos/temario.json` para que
aparezca enlazada en el portal.

# Presentación tipo tesis de posgrado: comando y botón del visor PDF

Objetivo: que un comando y un botón del visor PDF construyan, desde la corrida activa, una presentación HTML con la estructura de una sustentación de posgrado y el estilo del deck PIML del laboratorio.
Rama: `feat/presentacion-tesis`. Entrega: `ask-on-risk`, un commit por tarea. Pruebas: `PYTHONPATH=src python3 -m unittest`, `npm test` (jsdom).

## Specs

- **S1.** «constirye comando dentro del proyecto y boton en el panel de previsualización del pdf que construya una presentacion del proyecto tipo tesis posgrado».
  - Comando `/propuesta-presentacion` y botón «Presentación tesis» en la barra del visor PDF.
  - El botón funciona sin agente: si no hay contenido redactado, arma un borrador desde el manuscrito y lo dice en pantalla. El comando redacta el contenido.
  - El botón «Presentación» de cinco diapositivas no cambia (supuesto).
- **S2.** «mira […] la presentación de tesis de doctorado de […]. explora su estrucutra y estilo y genera un plan para dicha estructura».
  - La estructura sale de la sustentación (ver «Plan de estructura») y se adapta a los tres flujos y a las dos modalidades de tesis.
- **S3.** «para el esitlo usa el estilo de la presentación de pinns que esta en github lia unal, para que se pueda generar en html».
  - Tokens, riel de módulos, tarjetas y pie de `LIAUNAL/presentacion-piml`; la salida es HTML.
- **S4.** «mira tambien el manejo de librerias y ecuacion latex como en pinns».
  - MathJax 3.2.2 propio, sin CDN, con la misma configuración; ecuaciones literales del documento; composición solo de la diapositiva actual y sus vecinas (±2).

## Plan de estructura

Referencia: sustentación doctoral en Beamer, 125 páginas: 91 principales y 34 de respaldo. Cada módulo abre con el índice resaltado; aquí esa función la cumple el riel superior.

| Módulo | En la sustentación de referencia | Fuente base / SGR | Fuente tesis |
|---|---|---|---|
| Portada | título, autor, directores, escudo, fecha | `datos_proyecto.tex` o `main.tex` | `datos_proyecto.tex` |
| Contenido | índice único | generado | generado |
| Motivación | contexto, tecnología, proyecto marco | `02_` | `51_` |
| Problema | una lámina por subproblema y la pregunta destacada | `03_`, árbol de problemas | `52_`, `estructura.json` |
| Estado del arte | mapa de métodos con la limitación de cada familia, una por subproblema; cierra con hipótesis | `04_`, `05_`, figuras | `53_`, `54_` |
| Objetivos | general; específicos | `06_`, `07_` | `55_`, `estructura.json` |
| Aportes | diagrama del marco completo | figura metodológica, novedad | `56_` |
| Datos | conjuntos y adquisición | bloque de datos de `10_` | `57_` |
| Propuesta y resultados | por aporte: marco con el bloque resaltado, arquitectura, formulación, montaje experimental, resultados, ablación | `10_` por objetivo | `60_` (propuesta) o `70_` a `79_` (final) |
| Resultados esperados y cronograma | no aplica (tesis final) | `11_`, `14_` | `61_`, `62_` (propuesta) |
| Productos | artículos, eventos, software, movilidad | `15_` | `63_` (final) |
| Conclusiones y trabajo futuro | conclusiones ligadas a su objetivo; tres líneas futuras | no aplica | `64_` (final) |
| Cierre y referencias | agradecimientos; solo las obras citadas en el deck | `refs.bib` | `refs.bib` |
| Respaldo | validación, fundamentos, amenazas a la validez | ecuaciones y figuras no usadas | igual |

Un módulo sin fuente se omite o se marca pendiente; nunca se inventa contenido.

## Tasks

| ID | Specs | Ruta | Estado | Commit |
|---|---|---|---|---|
| T1 | S2, S3, S4 | inline | hecha | `10fac3c` |
| T2 | S1, S2 | inline | hecha | `0130528` |
| T3 | S1 | inline | hecha | `d551d28` |

- T1: `scripts/presentacion.py` (borrador, validar, construir) y `scripts/assets/presentacion/` (CSS, JS, MathJax).
- T2: comando `/propuesta-presentacion`, referencia del redactor, ports, kit y documentación.
- T3: botón, endpoint, i18n y pruebas del tablero.

## Log

Las citas omiten con […] un nombre propio y el origen del archivo de referencia: el repositorio es público.

- **L1** (2026-12-27), pedido original: «revisa el estado actual y constirye comando dentro del proyecto y boton en el panel de previsualización del pdf que construya una presentacion del proyecto tipo tesis posgrado. mira […] la presentación de tesis de doctorado de […]. explora su estrucutra y estilo y genera un plan para dicha estructura. para el esitlo usa el estilo de la presentación de pinns que esta en github lia unal, para que se pueda generar en html. mira tambien el manejo de librerias y ecuacion latex como en pinns».
- **L2:** PIML usa React, ReactFlow y MathJax `tex-chtml` con carpeta de fuentes. El kit es Python sin dependencias, así que se conserva la misma versión de MathJax con el componente `tex-svg-full`: un solo archivo, sin fuentes aparte, que permite entregar la presentación como un único HTML sin conexión. Los diagramas son las figuras ya renderizadas de la corrida.
- **L3** (2026-12-27), verificación: Python, 108 módulos y 2233 pruebas; jsdom, 474 de 474; ports y kit sin desvío. `test_interrupt_stops_the_running_command_and_keeps_the_session` falla, también en `main`, solo cuando el proceso hereda SIGINT ignorado (suite lanzada con `&`); en un proceso normal pasa en las dos ramas. En Chrome, sobre una copia de la corrida activa: el botón abre 36 diapositivas, sin desbordes a 1600x900, 1280x720 ni 1024x768, y las ecuaciones de prueba se componen sin errores.
- **L4:** sin comprobar con datos reales: la redacción con `/propuesta-presentacion` (despacha al `redactor`) y una tesis en modalidad final, cubierta solo por la prueba con datos de ejemplo. RDD está apagado: no hubo revisión nativa.
- Riesgo: ninguno (archivos y rutas nuevos; el botón «Presentación» y su ruta no cambian).

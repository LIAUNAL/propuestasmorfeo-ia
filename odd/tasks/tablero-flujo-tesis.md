# Tablero, diagrama y estructura de secciones del flujo tesis

Rama `feat/tablero-flujo-tesis`. Entrega: un PR con merge y release, autorizados en L1.
Pruebas: `uv run python -m unittest discover tests -p "test_*.py"` y `npm test`.

## Specs

- S1. «quita los nombres de […]»: ningún archivo versionado nombra a la autora de la tesis de
  referencia. El historial de git no se reescribe.
- S2. «asegurate de que el flujo archify este actualizado para cuando es proyecto de tesis»: en un
  proyecto `tesis`, «Flujo general» muestra un diagrama con las fases T0 a T10, las compuertas GT1 a
  GT12 y las dos modalidades. El diagrama de los demás flujos corrige lo que quedó viejo.
- S3. «la estrucura de escritura de cada seccion tambien este actualizada»: en una tesis, «Ver» en la
  columna Estructura muestra la sección de tesis correcta, leída de `guiaTesis_Agente.md`, con sus
  conexiones. Ninguna sección muestra la estructura de otra.
- S4. «asegurate de que el morfeo ui este actualizado para los nuevos flujos»: el tablero no ofrece
  en una tesis piezas que solo sirven para una propuesta de financiación y sus textos hablan de tesis.
- S5. «mergea ramas, worktrees», «borra ramas y worktress»: se borra lo que ya está completo en
  `main`. Lo que solo exista fuera de git no se borra sin una respuesta del usuario.

## Tasks

| ID | Specs | Ruta | Estado | Commit |
|---|---|---|---|---|
| T1 Quitar los nombres | S1 | inline | hecho | e51f8ea |
| T2 Estructura de escritura de cada sección de tesis | S3 | inline | hecho: RED 5 de 6 en JS, GREEN | 23540b5 |
| T3 Diagrama Archify de la tesis y puesta al día del general | S2 | inline | hecho: RED 1 de 3, GREEN; Archify `finalize` pasa en los dos | 2bc9a8b |
| T4 Resto del tablero y recetas de la tesis | S4 | inline | hecho: RED 3 en anotaciones, GREEN | 7590f66 |
| T5 PR, merge, release y limpieza | S5 | inline | PR #37 en `main`; v0.14.0 | este commit |

## Log

- L1 (2026-12-28), pedido original: «quita los nombres de […], mergea ramas, worktrees, luego
  asegurate de que el flujo archify este actualizado para cuando es proyecto de tesis y la estrucura
  de escritura de cada seccion tambien este actualizada, asegurate de que el morfeo ui este
  actualizado para los nuevos flujos, luego comit, mergea, push, release, borra ramas y worktress».
- L2: evidencia. `openSectionStructure('52_problem_statement')` cae en la §3 de la propuesta, porque
  `SECTIONS_STRUCTURE_DATA` no tiene los archivos 46 a 90. `/api/flow` sirve el mismo diagrama en
  los tres flujos; ese diagrama habla de 11 subagentes (hoy son 18).
- L3: las ramas remotas están completas en `main`. La carpeta de worktree `review-slice` también;
  `precadena-panel` guarda cuatro commits de una función SGR que git ya no tiene.
- L4: el tablero auditaba el inglés con las reglas del español. «Humanizar» cambiaba «e.g. the» por
  «e. G. The» y `2010--2020` por `2010, 2020`; un comentario del revisor insertaba oraciones en
  español. Ahora manda el idioma del manuscrito, y en inglés las instrucciones que piden redactar
  esperan al agente.
- L5: suites completas en local: 2249 pruebas de Python y 481 de interfaz, sin fallos. En el
  navegador, las 16 secciones de una tesis de ejemplo abren su propio bloque, en español e inglés.
  Risk: none.

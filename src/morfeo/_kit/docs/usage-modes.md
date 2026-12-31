# Cómo usar el marco

Guía de operador: qué flujo elegir, cómo arrancar una propuesta y cómo avanzar
hasta el PDF. Los comandos de terminal están en [`marco-cli.md`](marco-cli.md) y
el detalle interno del pipeline en [`operacion-pipeline.md`](operacion-pipeline.md).

Recorrido con una propuesta real: [guía interactiva](https://liaunal.github.io/propuestasmorfeo-ia/). Los borradores,
el flujo de regalías y la tesis están en [Otros caminos](https://liaunal.github.io/propuestasmorfeo-ia/#otros-1).

---

## 1. Elegir el flujo

El flujo se fija al crear el proyecto y no cambia después.

| Flujo | Para qué | Cómo se crea | Unidades | Compuertas |
|---|---|---|---|---|
| `base` | Propuesta de investigación aplicada en IA | `morfeo init <dir>` | 17 | 14 |
| `sgr` | Proyecto del Sistema General de Regalías, con la metodología MGA | `morfeo init <dir> --sgr` | 25 | 22 |
| `propuesta` | Propuesta de tesis de posgrado | `morfeo init <dir> --flujo tesis --modalidad propuesta` | 10 | 9 |
| `final` | Tesis terminada, con un capítulo por paper | `morfeo init <dir> --flujo tesis --modalidad final` | 11 | 10 |

`propuesta` y `final` son las dos modalidades del flujo `tesis`. El flujo base se
escribe en español o en inglés (`--lang`), el SGR solo en español y la tesis solo
en inglés.

Una **unidad** es un paso del pipeline. Una **compuerta** es el punto donde el
`revisor` da su veredicto y tú apruebas antes de seguir. La compuerta G0.5 solo
corre si hay términos de referencia (TDR).

---

## 2. De la idea al PDF

```bash
morfeo init ~/propuestas/mi-propuesta --title "Título"
cd ~/propuestas/mi-propuesta
morfeo ui           # tablero, en una terminal
claude              # asistente, en otra terminal
```

```text
/propuesta-init <idea>     crea y activa proposals/<run-id>/
/propuesta-insumos         prepara las zonas de insumos/
                           (copia aquí el TDR, los papers y el borrador)
/propuesta-analizar        clasifica los insumos y resuelve la compuerta G0.5
/propuesta-continuar       avanza una unidad; repítelo hasta que termine
```

```bash
morfeo compile             # main.pdf
morfeo compile --docx      # main.docx
```

Cada comando termina diciendo cuál sigue. El tablero ofrece lo mismo con el botón
«Siguiente», y `morfeo status` lo muestra en la terminal.

**En una sola sesión:** `/propuesta <idea>` recorre el mismo pipeline sin parar
entre unidades. Se detiene igual en cada compuerta.

---

## 3. Preparar los insumos

Los insumos viven dentro de la corrida, en `proposals/<run-id>/insumos/`. Ninguno
se comparte con otra corrida ni se versiona en git.

| Carpeta | Qué poner | Para qué sirve |
|---|---|---|
| `tdr/` | Términos de referencia o bases | Fijan la estructura, los topes, la duración y los criterios |
| `draft/` | Propuesta previa | Semilla del problema, o base de una reconstrucción (§5) |
| `background/` | Papers, datos y notas | Contexto |
| `doc-secciones/` | Lista de secciones obligatorias | Necesaria si el TDR no las enumera |
| `ideas/` | `idea.md` u otras notas | Semilla científica, que se adapta al TDR |
| `evaluaciones/` | Conceptos de jurados, en `ronda-N/<jurado>/` | Los lee `/propuesta-reconstruir` |

También se pueden dejar los archivos sueltos en `insumos/`: el agente
`insumos-observador` recorre la carpeta completa. Un nombre claro, como
`TDR-MinCiencias-2026.pdf`, ayuda a clasificarlos; si queda alguna duda, te
pregunta.

**De dónde sale la idea.** Primero, del texto que escribas en el comando; si no
hay, de `ideas/idea.md`; y si ese archivo sigue vacío, el asistente te la pide.

**Cómo se leen los archivos.** `scripts/pdf_to_md.py` convierte los PDF a
Markdown y aplica OCR solo a las páginas escaneadas. Los DOCX, PPTX y XLSX pasan
por `markitdown`. El resultado queda en `artefactos/insumos.md`.

---

## 4. Qué te van a preguntar

El intake pregunta solo lo que no pueda resolver con tu mensaje o tus archivos:

1. La idea de investigación.
2. Cuál archivo es el TDR y cuál el borrador, si hay duda.
3. Si existe un borrador previo, cuando no encuentra ninguno.
4. Si ajusta la guía al TDR (compuerta G0.5).
5. La duración y el tope, si el TDR no los trae.
6. Las personas del equipo. Nunca se inventan.

Si el TDR no enumera sus secciones y no aportas esa lista, G0.5 queda bloqueada.
Puedes agregar el documento o seguir con la guía base.

---

## 5. Partir de un borrador

| Situación | Camino |
|---|---|
| Quieres una propuesta nueva que aproveche un texto anterior | Déjalo en `insumos/draft/` y sigue el pipeline normal: el borrador orienta el problema y las secciones se escriben de nuevo |
| Quieres rearmar y mejorar una propuesta ya escrita | `/propuesta-reconstruir`: la reconstruye con citas del borrador, la juzga y propone un plan de mejora que apruebas |
| Debes responder a los jurados | Deja los conceptos en `insumos/evaluaciones/` y usa `/propuesta-reconstruir aplicar`; luego, `/propuesta-reconstruir carta` arma la respuesta punto por punto |

El borrador puede ser PDF, DOCX, TEX, MD o TXT.

---

## 6. Trabajar con varias propuestas

Un proyecto puede tener muchas corridas, pero solo una está activa: la que
apunta `proposals/.current-run`.

```text
/propuesta-limpiar          cierra la corrida activa; su carpeta queda intacta
/propuesta-init <idea>      crea la siguiente
```

El identificador se deriva de la fecha y la idea (`2026-07-siun-alianzas`). Para
elegirlo, escribe `run-id=<valor>` antes de la idea, solo con minúsculas, números
y guiones. Al cambiar de propuesta conviene abrir una sesión nueva del asistente.

Para compartir una corrida usa `morfeo export` y `morfeo import`.

---

## 7. Comandos de apoyo

No hacen parte del pipeline: ninguno aprueba compuertas ni mueve el paso
siguiente.

| Comando | Qué entrega |
|---|---|
| `/propuesta-convocatorias` | Convocatorias afines a la idea, en el tablero |
| `/propuesta-novedad` | Pilares de novedad e hipótesis |
| `/propuesta-juez-avance <etapa>` | Puntaje, fortalezas y debilidades hasta esa etapa |
| `/propuesta-juez` | Puntaje estimado con la rúbrica de la convocatoria (SGR) |
| `/propuesta-traducir <en\|es>` | Versión del manuscrito en el otro idioma |
| `/propuesta-presentacion` | Presentación HTML de sustentación |

---

## 8. Asistentes compatibles

| Asistente | Carpeta | Cómo se abre |
|---|---|---|
| Claude Code (principal) | `.claude/` | `claude` |
| OpenCode | `.opencode/` | `opencode` |
| Pi | `.pi/` | `pi`; la primera vez, confía en el proyecto |
| Google Antigravity | `.agent/` | `agy` |

Los cuatro usan los mismos comandos y necesitan una sesión interactiva, porque
las compuertas esperan tu respuesta. `.opencode/`, `.pi/` y `.agent/` se generan
desde `.claude/`; no los edites a mano.

---

## 9. Bibliografía

1. Los agentes buscan en catálogos reales (Consensus, OpenAlex, Crossref,
   Semantic Scholar, PubMed y arXiv).
2. Cada obra queda en una ficha en `artefactos/scoping/papers/`.
3. Se comprueba que exista antes de entrar a `redaccion/refs.bib`. Si no se puede
   confirmar, se descarta.
4. Las citas van en formato APA autor-año.
5. `scripts/check_run.py` verifica los mínimos de la guía: 13 referencias en §2,
   39 en §4 y 65 en total.

La tesis tiene sus propios mínimos, definidos en `guiaTesis_Agente.md`.

---

## 10. Lo que Morfeo no hace

| Expectativa | Realidad |
|---|---|
| Correr todo sin supervisión | Siempre hay compuertas que apruebas tú |
| Redactar desde `morfeo` en la terminal | La redacción ocurre en el asistente; `morfeo` administra el proyecto |
| Seguir editando el PDF o DOCX que trajiste | Las secciones se escriben en LaTeX, en `redaccion/sections/` |
| Cambiar el flujo de un proyecto creado | Crea otro proyecto con el flujo correcto |
| Usar Codex | No está soportado |

---

## 11. Para profundizar

- Fases en un diagrama: [`pipeline-flow.md`](pipeline-flow.md)
- Reglas del marco y agentes: [`AGENTS.md`](../AGENTS.md)
- Qué pide cada sección: `guiaProyectosIA_Agente.md`,
  `guiaProyectosIA_Agente_Regalias.md` y `guiaTesis_Agente.md`
- Programas necesarios: [`REQUIREMENTS.md`](../REQUIREMENTS.md)

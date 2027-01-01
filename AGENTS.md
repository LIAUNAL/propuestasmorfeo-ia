# Playbook: Marco de Redacción de Propuestas de Investigación en IA

Este playbook rige el comportamiento de todos los agentes del marco multi-agente
de redacción de propuestas.

**Runtime canónico: Claude Code.** El **asistente primario de Claude Code**
es el dispatcher real del pipeline: usa la herramienta `Task` para despachar
cada fase al subagente correspondiente definido en `.claude/agents/`.

**Slash commands:**

| Comando | Rol |
|---------|-----|
| `/propuesta-init` | Crea y activa la carpeta de la corrida (`proposals/<run-id>/`) |
| `/propuesta-insumos` | Zonas de depósito en `insumos/` (incl. `ideas/`) |
| `/propuesta-analizar` | Intake (Fase 0 + G0.5) desde args o `ideas/`; para antes del scoping |
| `/propuesta-continuar` | Una unidad del pipeline (`next_step`) |
| `/propuesta` | Pipeline completo en una sesión |
| `/propuesta-exportar` | Exporta la corrida a .tar.gz o .zip |
| `/propuesta-limpiar` | Cierra la corrida activa |
| `/propuesta-juez` | Juez SGR: puntaje, alertas y acciones (asesor) |
| `/propuesta-juez-avance` | Juez de avance por etapa (`arbol`, `novedad`, `final`, `borrador`) |
| `/propuesta-juez-final` | Juez final base y tesis (asesor) |
| `/propuesta-novedad` | Pilares de novedad e hipótesis para el tablero (asesor) |
| `/propuesta-presentacion` | Presentación HTML (asesor) |
| `/propuesta-reconstruir` | Rearma un borrador: juez, plan y carta |
| `/propuesta-convocatorias` | Convocatorias afines al tablero |
| `/propuesta-traducir` | Traducción del manuscrito (`en` o `es`, asesor) |
| `/compilar-pdf` | Compila la corrida activa a PDF (`redaccion/build.sh`) |
| `/compilar-docx` | Exporta la corrida activa a Word (`redaccion/build.sh --docx`) |

Cuerpo del pipeline: `.claude/commands/propuesta.md`. Tabla de unidades y
control de ejecución: `.claude/commands/_propuesta-steps.md`. El archivo
`.claude/agents/coordinador-propuesta.md` es la **referencia canónica** del
pipeline y de las dependencias de despacho —no es un subagente activo, porque
los subagentes de Claude Code no pueden invocar a otros subagentes. El agente
**Revisor** valida en cada **puerta de revisión (gate)** antes de avanzar.

## Proyecto portable

Cuando el CWD contiene `.marco/version`, el runtime está dentro de un
proyecto portable creado con `marco init`. En ese modo:

- **`RUN_ROOT` se resuelve igual que en el repo** (ver regla 7): el proyecto
  portable trae su propio `plantilla/`, `scripts/init-run.sh` y `proposals/`,
  así que las corridas viven en `proposals/<run-id>/` con las mismas cuatro
  subcarpetas.
- **`/propuesta-init`** crea la corrida ahí igual que en el repo, y
  **`/propuesta-insumos`** re-siembra las zonas de depósito dentro de
  `insumos/`. Usá `marco init` solo para crear el proyecto portable en sí.

Referencia completa del CLI en
[`docs/marco-cli.md`](docs/marco-cli.md).

### Flujo SGR (`morfeo init --sgr`)

Un proyecto creado con `--sgr` guarda `"flujo": "sgr"` en
`.morfeo/config.json` (sin la clave, el flujo es `base`). El flujo base sigue
igual; el SGR le suma el complemento `guiaProyectosIA_Agente_Regalias.md`
(metodología MGA del DNP para el Sistema General de Regalías), que el dispatcher
inyecta como bloques `### SGR §N` en los fragmentos de guía, y las Fases 6.3 y
6.47 con los anexos MGA. Los árboles de problemas y de objetivos siguen la MGA
en **ambos** flujos (guía, §3); en el SGR, además, §6 y §7 copian literalmente
el árbol de objetivos.

En el SGR, después de G1a, la compuerta GCausas (unidad `fase1a_sgr`) convierte
los tres subproblemas en las causas directas del árbol, redactadas en lenguaje
MGA. El operador elige el modo plantilla de IA aplicada (levantamiento de
datos, plataforma y modelos, apropiación) o el modo exploratorio, en el que el
investigador propone tres causas raíz desde la idea y el estado del arte.

En el SGR, el planteamiento del problema (§3) sigue la «Estructura de §3» de
la guía SGR, la misma de `artefactos/mga_resumido.md`: Problema central,
Descripción de la situación existente (con un párrafo por causa directa) y
Magnitud del problema con su tabla de indicadores. El panel Secciones del
tablero muestra, en cada sección de un proyecto SGR, el bloque `### SGR §N` de
la guía del proyecto (servido por `/api/guide/sgr`), el mismo que el
dispatcher inyecta.

Reglas por convocatoria: `artefactos/convocatoria.json`. La prosa SGR va en
tercera persona, sin primera persona; cada bloque `### SGR` trae su parte
«Redacción», el léxico por sección vive en `scripts/sgr/lexico_sgr.json` (lo
verifica `scripts/estilo_sgr.py`) y `revisor-estilo-sgr` (skill `estilo-sgr`)
reemplaza a `grant-flow-auditor` antes de cada `revisor`.

### Flujo tesis (`morfeo init --flujo tesis --modalidad propuesta|final`)

Tesis de posgrado, **siempre en inglés**. Guía: `guiaTesis_Agente.md`; fases y
recetas: `.claude/commands/_tesis-steps.md`; plantilla: `plantilla-tesis/`; datos:
`artefactos/tesis/estructura.json`, que `scripts/tesis.py` verifica. En la
modalidad `final`, cada objetivo toma un paper de papersmith, que Morfeo solo lee;
los que faltan se planean en T3. No rigen las 18 secciones ni el TRL (reglas 3 a 5,
salvo el mapeo 1:1 entre subproblemas y objetivos), ni los pisos de la regla 6:
manda su guía. Detalle en `docs/operacion-pipeline.md`.

## Reglas globales

1. **Idioma:** Los *system prompts* de los agentes están en inglés; la
   **salida del documento (propuesta) se redacta en el idioma de la corrida**,
   `LANG`: `es` por defecto o `en` (`morfeo config lang`; el SGR, solo `es`; la tesis,
   solo `en`). El
   dispatcher pasa `LANG` a cada agente; en inglés rigen las skills `-en` y
   `scripts/estilo_en.py`.
2. **Insumos:** La propuesta se construye desde un prompt/idea del usuario más
   PDFs, papers, enlaces o información relevante que este aporte. Los archivos
   fuente (PDFs, papers, propuestas previas, documentos de referencia) se
   guardan en `insumos/` de la corrida (ver regla 7), planos o repartidos en
   zonas de depósito (`tdr/`, `draft/`, `background/`, `doc-secciones/`,
   `ideas/`) que `/propuesta-insumos` prepara. El agente
   **Insumos-Observador** los descubre de forma recursiva y extrae/estructura
   esos insumos en un contexto compartido (`idea-seed` para notas en `ideas/`).
3. **Enfoque:** Productos/servicios de IA con innovación investigativa,
   transferencia tecnológica clara, productos tangibles con **TRL 6 o 7**.
4. **Estructura:** La propuesta tiene 18 secciones canónicas: las 16 de la
   `guiaProyectosIA_Agente.md` más la articulación con comunidades
   (`17_articulacion_comunidades.tex`) y la apropiación social
   (`18_apropiacion_social.tex`), apartados o y p del TDR. No omitas ni
   renumeres secciones. Orden impreso, fijado por `plantilla/main.tex`:
   front-matter sin numerar, §2 a §15, los archivos 17_ y 18_, y la
   bibliografía (archivo 16_) al final del documento; los números de la guía
   nombran archivos y responsabilidades, no la numeración que imprime LaTeX. **Regla de no
   inclusión de §1 en el cuerpo de `main.tex`:** El título y la identificación
   institucional se compilan exclusivamente en el bloque de encabezado/portada
   (`\begin{center} ... \end{center}`) de `main.tex`. Nunca se incluye una
   sección numerada de cuerpo ni archivo `sections/01_titulo_identificacion.tex`;
   el cuerpo numerado arranca directamente tras el front-matter en §2 Justificación y
   pertinencia (`\setcounter{section}{1}`).
5. **Dependencias cruzadas y articulación institucional (obligatorias):**
   - Los 3 subproblemas (§3) ↔ 3 objetivos específicos (§7), mapeo 1:1.
   - La pregunta de investigación (cierre §3) ↔ objetivo general (§6).
   - La hipótesis (§5) ↔ objetivo general (§6).
   - Metodología (§10) ↔ objetivos específicos (§7), marco conceptual (§8) y
     equipo de trabajo (§9), cadena de valor. El punto 2 de Metodología nombra
     el enfoque/algoritmo por subproblema con razonamiento causa-efecto
     explícito referenciando el marco conceptual (§8).
   - Equipo de trabajo (§9) deriva sus roles de los objetivos específicos
     (§7); nunca de la Metodología (§10).
   - Cronograma de actividades (§14) ↔ fases de la Metodología (§10).
   - Resultados esperados (§11) ↔ productos entregados en hitos del
     cronograma (§14).
   - Presupuesto (§13) ↔ Metodología (§10) y Cronograma (§14): la referencia
     hacia adelante vale, porque ambos citan las mismas fases de Metodología.
   - TRL 6 o 7 debe ser explícito en pertinencia (§2) y resultados esperados
     (§11), y la metodología (§10) muestra la trayectoria; **nunca** se nombra
     en objetivo general (§6) ni en objetivos específicos (§7).
   - Alianzas y cohortes: solo cuando la propuesta declara una alianza
     interinstitucional (por ejemplo, UNAL Sede Manizales con la Universidad
     Tecnológica de Pereira), esa alianza y sus cohortes se articulan de forma
     coherente en §9, §10, §12, §13 y §17. No es un requisito de toda
     propuesta; sale de la idea y los insumos de la corrida.
   - Tabla 4 de productos esperados (§15): Usa `\usepackage{xltabular}` y el
     entorno `xltabular` con encabezados de continuación para evitar
     desbordes de página (`Float too large`).
6. **Calidad bibliográfica:** ≥13 refs Q1/Q2 para §2 Justificación y
   pertinencia (mínimo 6 párrafos); ≥39 refs Q1/Q2 (≤3 años) para §4 Estado
   del arte; ≥65 refs totales para §16 Bibliografía. La guía es la fuente de
   estos pisos y `scripts/check_run.py` los verifica; formato **APA
   author-year únicamente** (natbib+apalike, `\citet{}`/`\citep{}`) — el
   estilo numérico IEEE (`[1]`) está prohibido, conforme a
   `guiaProyectosIA_Agente.md` §16 Bibliografía. Sin tesis; preprints solo de
   labs/líderes reconocidos. En `16_bibliografia.tex`, se incluye `\clearpage`
   y `\renewcommand{\bibsection}{}` para suprimir el título redundante
   "Referencias" que `natbib` inserta por defecto.
7. **Carpeta de proyecto por corrida (`RUN_ROOT`):** cada corrida vive en
   **una sola carpeta**, `proposals/<run-id>/`, creada por `/propuesta-init`
   (que delega en `scripts/init-run.sh`, determinista e idempotente) y
   activada mediante el puntero `proposals/.current-run`. Dentro hay
   exactamente **cuatro subcarpetas**, y nada queda suelto en la raíz de la
   corrida salvo `_run.md`:

   | Subcarpeta | Contenido | La llena |
   |---|---|---|
   | `insumos/` | Insumos del usuario: TDR, papers, propuestas base, documentos de referencia | el usuario |
   | `artefactos/` | Lo generado que no es fuente LaTeX: `estado_propuesta.md`, `insumos.md`, `guia_ajustada_TDR.md`, `pipeline/`, `scoping/papers/`, `vault/` | el pipeline |
   | `grafos/` | Reportes de `codebase-memory`: `papers-graph-report.md`, `vault-graph-report.md` | el dispatcher |
   | `redaccion/` | El proyecto LaTeX: `main.tex`, `sections/`, `refs.bib`, `main.pdf`, `main.docx`, `build.sh`, `scripts/`, `logos/`, `templates/` | el pipeline |

   Toda ruta `insumos/...`, `artefactos/...`, `grafos/...` o `redaccion/...` que
   aparezca en este playbook, en los agentes o en el dispatcher se resuelve
   **dentro de `RUN_ROOT`**, nunca en la raíz del repo; las únicas rutas
   relativas a la raíz son las del framework (`.claude/`, `.opencode/`,
   `.pi/`, `scripts/`, `referencias/`, `guiaProyectosIA_Agente.md`, `AGENTS.md`,
   `plantilla/`, `proposals/`). Archivar una corrida es solo un cambio de estado en su `_run.md` y en el
   registro local `proposals/registry.md`: la carpeta ya **es** el archivo, no
   se copia ni se borra contenido. **Nada bajo `proposals/` se versiona**
   —corridas, registro y puntero incluidos—, así que ni crear ni cerrar una
   corrida produce cambios en git; `scripts/init-run.sh` recrea lo que falte,
   por lo que borrar `proposals/` es seguro. El esqueleto LaTeX versionado vive en `plantilla/` y es lo
   único que `init` copia a `redaccion/`; la raíz del repo nunca recibe
   artefactos de una corrida.
8. **Salida LaTeX:** Cada sección se escribe como archivo `.tex` en
   `redaccion/sections/`; referencias en `redaccion/refs.bib`; ensamblaje en
   `redaccion/main.tex`, que sale de `plantilla/main.tex` e incluye cada
   sección solo si su archivo existe (no se reescribe en cada compuerta).
   Logos vía `fancyhdr`, según la guía: UNAL arriba a la derecha, GCPDS abajo
   a la izquierda y LabIA abajo a la derecha; los agentes no deben
   eliminarlos. El logo de la UTP es opcional: solo lo llevan las propuestas
   con esa alianza, copiando `plantilla/logos-opcionales/logo_utp.png` a
   `redaccion/logos/`. `redaccion/` es la **fuente de
   verdad** dentro de una corrida, pero **no está versionada**: `.tex`/`.bib`/`.pdf`/`.docx`
   y el resto del contenido de la corrida están en `.gitignore` (regla 7): GitHub solo aloja el
   esqueleto del framework, nunca el contenido de una propuesta. La tipografía y la jerarquía de títulos
   están en «Invariantes de estilo del documento».
9. **Espejo `artefactos/vault/`:** `artefactos/vault/secciones/` y
   `artefactos/vault/insumos/` son un espejo Markdown compatible con Obsidian,
   generado a partir de `redaccion/` para navegación y coherencia — **no** se
   versiona por separado ni se trata como fuente de verdad. Ante cualquier
   conflicto entre `artefactos/vault/` y `redaccion/`, `redaccion/` (LaTeX)
   manda.
10. **Grafo de conocimiento (`codebase-memory`):** la capa de grafo es el
   servidor MCP `codebase-memory` declarado en `.mcp.json` (`npx -y
   codebase-memory-mcp@<versión>`), no una CLI ni una API key. El
   dispatcher mantiene dos índices por
   corrida — `<run-id>-papers` sobre `artefactos/scoping/papers` y
   `<run-id>-vault` sobre `artefactos/vault` — y escribe los reportes
   derivados en `grafos/papers-graph-report.md` y
   `grafos/vault-graph-report.md`. Dos restricciones verificadas
   fijan esa forma: `codebase-memory` respeta `.gitignore` (y todo el contenido de
   una corrida está gitignoreado), así que cada corpus se indexa **como raíz
   propia** con `repo_path` absoluto; y las negaciones `!ruta` de `.cbmignore`
   no revierten `.gitignore`, aunque `.cbmignore` sí sirve para excluir ruido
   dentro del corpus. `codebase-memory` no exporta HTML ni crea edges de
   `[[wikilink]]`: el artefacto **citable en las compuertas** es el reporte
   Markdown, los wikilinks rotos se detectan con `Grep`, y el **gemelo visual
   navegable** lo produce el marco con `scripts/graph_html.py` a partir de un
   JSON que escribe el dispatcher (`grafos/<corpus>-graph.html`). El corpus
   de papers es la excepción: su página es la constelación SOTA de
   `scripts/render_atlas.py` (skill `constelacion-sota`), con el visor, la
   interacción y las optimizaciones de papersmith-ai. Detalle
   completo en "Cómo usar `codebase-memory`" de
   `.claude/commands/propuesta.md`.
11. **Captions de tablas y figuras:**
   - Todo caption (`\caption{...}` o `\caption[...]{...}`) debe ser **concreto, informativo y humanizado** aplicando estrictamente la skill `estilo-natural-es`.
   - Se prohíben las descripciones mecánicas o meta-visuales vacías (p. ej., "las barras azules son las actividades y los rombos rojos los hitos" o "las raíces agrupan causas y el tronco el problema central"). En su lugar, el caption debe enunciar el contenido científico y metodológico real: el objeto del estudio, los grupos temáticos, la articulación con los objetivos específicos, las responsabilidades operativas o los mecanismos de transferencia con la comunidad de interés.
   - Prohibición estricta de rayas anglosajonas (` — `) o dobles guiones (`--`).
   - Se mantiene la sintaxis `\caption[Título corto]{Descripción concreta}` para figuras y `\caption{Descripción concreta}` para tablas, conservando siempre las etiquetas `\label{...}` intactas.
   - Esta regla rige para `redactor`, `disenador-tikz`, `revisor-figuras`, `presupuestador`, `coordinador-propuesta`, `grant-flow-auditor` y cualquier agente que proponga o audite tablas y figuras.
12. **Autonomía e independencia de herramientas de memoria externa (Engram):**
   - El marco, sus flujos de trabajo, las skills, las restricciones y los agentes son **100% autónomos y portables en disco** (`insumos/`, `artefactos/`, `redaccion/`, `specs/`).
   - Ninguna fase, comando, validación ni regla exige Engram. Con Engram instalado sirve como caché o espejo pasivo opcional; sin él (otros equipos, Pi, OpenCode, Antigravity o Claude Code sin Engram), el pipeline funciona completo y determinista.

## Roster de agentes (`.claude/agents/`) y modelos por defecto

El marco tiene **19 agentes**, todos definidos en `.claude/agents/` (fuente de
verdad):

| Agente | Modelo por defecto | Rol |
|--------|--------------------|-----|
| `coordinador-propuesta` | sonnet | Referencia canónica del pipeline (no despachable como subagente activo) |
| `investigador` | opus | Subproblemas, pregunta, objetivos, hipótesis, marco conceptual |
| `redactor` | opus | Secciones narrativas (§2, §9–§12, §14–§15, §17–§18 y front-matter) |
| `grant-flow-auditor` | sonnet | Auditoría micro-estilística de prosa: cadencia, voz activa, transiciones y fricción; aplica la skill `estilo-natural-es` |
| `insumos-observador` | sonnet | Ingesta y estructuración de insumos del usuario |
| `bibliografo-propuesta` | sonnet | Bibliografía (§4, §16) |
| `revisor` | sonnet | Validación de coherencia/calidad en cada gate |
| `presupuestador` | sonnet | Presupuesto (§13): tabla de rubros + aritmética + cofinanciación |
| `disenador-tikz` | sonnet | Autoría de la **spec JSON** de los diagramas (nunca del LaTeX) |
| `revisor-figuras` | haiku | Juicio visual (escala, centrado, armonía, etiquetas) sobre el preview PNG ya auditado |
| `revisor-redundancia` | sonnet | Redundancia entre secciones, de solo lectura, sobre el reporte de `scripts/estilo_es.py` |
| `tikz-optimizer` | haiku | Corrección de la spec cuando la auditoría determinista falla |
| `juez-sgr` | opus | Juez final SGR (asesor): puntaje por rúbrica, alertas y acciones |
| `juez-avance` | opus | Juez de avance (asesor) |
| `juez-final` | opus | Juez final (asesor) |
| `revisor-estilo-sgr` | sonnet | Solo SGR: estilo, voz, léxico y redundancia (skill `estilo-sgr`), en lugar de `grant-flow-auditor` |
| `explorador-convocatorias` | sonnet | Convocatorias afines y rol de Colombia (fuera del pipeline) |
| `traductor` | opus | Traduce el manuscrito al otro idioma, bloque por bloque (`scripts/traducir.py`) |
| `revisor-traduccion` | sonnet | Estilo de la traducción sobre su `auditoria.json` (solo lectura) |

No existen agentes llamados `orquestador`, `observador` (a secas) ni
`bibliotecario`.

## Skills del marco (`.claude/skills/`)

Además de los agentes, el marco tiene **skills** (metodologías reutilizables
que un agente carga cuando la tarea lo pide), con la misma fuente de verdad
`.claude/` y el mismo régimen de ports generados:

| Skill | Para qué | La usa |
|-------|----------|--------|
| `estilo-natural-es` | Pulir y humanizar la prosa en español (norma académica culta de Colombia): corrige 35 patrones mecánicos, varía la cadencia, aplica la regla 70/30 de vocabulario y prohíbe rayas (` — `) y dobles guiones (`--`), con fidelidad estricta de cifras, fechas, presupuestos y citas APA autor-año. Sin errores deliberados ni registro coloquial. | `grant-flow-auditor` (antes de cada `revisor`), `redactor`, `investigador` **y el asistente primario en toda prosa en español que redacte** |
| `depuracion-redundancias-es` | Auditar y eliminar redundancias conceptuales, léxicas y estructurales dentro de una misma sección, asegurando que cada párrafo aporte avance argumentativo y articulando la aplicación integral de `estilo-natural-es` (humanización y ritmo). | `grant-flow-auditor`, `redactor`, `investigador` y el asistente primario en revisiones integrales de texto |
| `estilo-natural-en`, `depuracion-redundancias-en` | Contrapartes en inglés de las dos skills en español, para corridas con `LANG=en`: mismas garantías de fidelidad, patrones del inglés académico y puntaje con `scripts/estilo_en.py`. | los mismos agentes, en corridas en inglés |
| `constelacion-sota` | Construir la constelación SOTA de una corrida: un sistema por paper con planetas tipados, cada uno con cita textual del abstract, validada por `scripts/check_atlas.py` y dibujada por `scripts/render_atlas.py` en `grafos/papers-graph.html`, con el estudio por familia en `grafos/papers-constellation-report.md`. Port de `plausibility` de papersmith-ai. | `bibliografo-propuesta` (MODE=atlas, Fases 1a y 1c), en ambos flujos |
| `fundamentos-tesis` | Solo flujo tesis: contrato de notación común, fundamentos por partes (`scripts/tesis_fundamentos.py`) con ficha y diagrama de cada método, y adaptación de cada paper a capítulo sin mover cifras. | `investigador` (T5), `redactor` (T7 final, o T5 en una propuesta con papers) |
| `estilo-sgr` | Solo flujo SGR: voz en tercera persona, patrones por capítulo del Anexo 2, léxico `scripts/sgr/lexico_sgr.json` y redundancia R1–R14; ajusta las dos skills anteriores a la MGA (C1–C18). | `revisor-estilo-sgr` |

La skill canónica vive en `.claude/skills/estilo-natural-es/SKILL.md` y de ahí
se porta de forma determinista: `.pi/skills/` (Pi) y `.agent/skills/`
(Antigravity) los genera `scripts/gen-pi.py` y `scripts/gen-antigravity.py`;
OpenCode la descubre directamente desde `.claude/skills/` (no se duplica en
`.opencode/skills/` para no provocar un aviso de nombre duplicado). Toda skill
nueva se agrega primero en `.claude/skills/`, luego a `scripts/kit-manifest.json`
y a los generadores, y se regeneran los ports con su `--check`.

### La skill `estilo-natural-es` es obligatoria en toda prosa en español

**Alcance.** Pasa por ella cualquier prosa en español que el marco produzca. Eso
incluye las secciones de la propuesta (§1–§18 y el front-matter) y también los
artefactos que el asistente primario redacta por su cuenta: `LEEME`, documentos
de `odd/tasks/`, guías, reportes y notas de corrida. En una corrida en inglés
(`LANG=en`) la misma regla rige con `estilo-natural-en`.

**Mecánica, según quién escriba.**

| Quién escribe | Cómo se aplica |
|---|---|
| `redactor` o `investigador` producen una sección | Redactan aplicando los principios de la skill; `grant-flow-auditor` audita y pule **antes** del `revisor`. El orden no es negociable: si el auditor edita después de un PASS, ese PASS queda invalidado y la revisión se repite sobre el texto final |
| El asistente primario redacta documentación en español | Aplica la skill **antes de escribir**. El texto sale ya pulido, en lugar de corregirse después |

**Qué queda fuera.** Entradas BibTeX, tablas de LaTeX, la tabla de presupuesto
(§13), el Gantt (§14), el código TikZ, las enumeraciones que la guía exige
(objetivos específicos, rubros, productos esperados) y todo texto en inglés. La
skill mejora la cadencia; no reescribe contenido, no inventa datos y no mueve una
cifra, una fecha ni una clave de cita.

**Invariantes de estilo del documento (obligatorios):**
- **Tipografía y jerarquía:** Compilado en `11pt` (`\documentclass[11pt,a4paper]{article}`). Títulos dos tamaños menos, con `sectsty`: título principal en encabezado `\Large\bfseries`, secciones de cuerpo `\large\bfseries` (`\sectionfont`), subsecciones y subsubsecciones `\normalsize\bfseries`.
- **Logos institucionales:** Vía `fancyhdr`: UNAL arriba a la derecha, GCPDS abajo a la izquierda, LabIA abajo a la derecha; UTP opcional arriba a la izquierda.
- **Prohibición de rayas anglosajonas y dobles guiones:** Queda terminantemente prohibido el uso de `--` o ` — ` en la prosa narrativa. Los incisos se resuelven con comas, punto y coma o paréntesis.
- **Formato de citación:** el de la regla 6.
- **Estructura fija:** Los párrafos requeridos por la guía (ej. los 6 de §2) y el mapeo 1:1 (3 subproblemas ↔ 3 objetivos específicos) son inalterables.

## Operación del pipeline (solo para quien despacha)

El flujo por fases con sus compuertas, el bucle de figuras, los anexos
administrativos, el despacho directo de agentes y la tabla de responsables por
sección viven en [`docs/operacion-pipeline.md`](docs/operacion-pipeline.md).
Leelo antes de despachar el pipeline o un agente puntual. Los subagentes no lo
necesitan: reciben en su prompt la sección, el fragmento de guía y las
dependencias que les tocan, y por eso ese material no se repite en cada
llamada.


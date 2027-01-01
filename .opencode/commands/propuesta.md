---
description: Inicia el pipeline multi-agente de redacción de una propuesta de investigación en IA a partir de la idea del usuario y sus insumos.
---
**Nota de ejecución (solo OpenCode):** los gates de aprobación de este pipeline ("NO avances sin aprobación") requieren que la sesión de OpenCode se mantenga activa e interactiva entre fases -- este comando es resumible (el usuario responde en cada gate y el pipeline continúa dentro de la misma sesión), NO soporta una ejecución headless de una sola pasada (por ejemplo, `opencode run` de punta a punta sin sesión persistente), porque ese modo no puede detenerse a esperar la aprobación humana en cada gate.

El usuario quiere redactar una propuesta de investigación en IA siguiendo el
marco multi-agente descrito en `AGENTS.md` y en la referencia canónica del
pipeline, `coordinador-propuesta.md` (documento de referencia del pipeline, no incluido en este puerto). **Tú, el asistente
primario, eres el dispatcher real** de este pipeline: `coordinador-propuesta`
es documentación de referencia, no un subagente activo, porque los subagentes
de OpenCode no pueden invocar a otros subagentes. Usa la herramienta `task` (o la mención `@<agente>`)
para despachar cada fase al subagente correspondiente en `.opencode/agents/` (o mediante la mención `@<agente>`).

**Flujo tesis.** Si `.morfeo/config.json` (o `.marco/config.json`) declara
`"flujo": "tesis"`, las unidades, su orden y sus recetas son las de
`.opencode/commands/_tesis-steps.md` y la guía es `guiaTesis_Agente.md`. De este
archivo aplican la raíz de corrida, el uso de `codebase-memory`, la telemetría, el
bucle de figuras y las reglas de gate; los bloques **Fase …** no se ejecutan.

Entrada del usuario:

$ARGUMENTS

## Raíz de corrida (`RUN_ROOT`) — lee esto antes de escribir cualquier archivo

Todos los artefactos de una corrida viven en **una sola carpeta de proyecto**,
`proposals/<run-id>/`, repartidos en exactamente **cuatro subcarpetas**. Nada
queda suelto en la raíz de la corrida salvo `_run.md`, que describe la carpeta
misma.

| Subcarpeta | Qué contiene | Quién escribe ahí |
|---|---|---|
| `insumos/` | Insumos del usuario: TDR, papers, propuestas base, documentos de referencia. | El usuario. El pipeline solo lee. |
| `artefactos/` | Todo lo que el pipeline genera y **no** es fuente LaTeX: `estado_propuesta.md`, `insumos.md`, `guia_ajustada_TDR.md`, `pipeline/` (log de fases/compuertas), `scoping/papers/` (corpus), `vault/` (espejo Obsidian). | El dispatcher y los subagentes. |
| `grafos/` | Reportes de `codebase-memory`: `papers-graph-report.md`, `vault-graph-report.md` y sus snapshots. | Solo el dispatcher. |
| `redaccion/` | El proyecto LaTeX: `main.tex`, `sections/`, `refs.bib`, `main.pdf`, `main.docx`, más el tooling de build (`build.sh`, `scripts/`, `logos/`, `templates/`). | Los subagentes que escriben secciones. |

En TODO este documento, cualquier ruta que empiece por `insumos/`, `artefactos/`,
`grafos/` o `redaccion/` se resuelve **dentro de `RUN_ROOT`**, no en la raíz
del repo. Las únicas rutas literalmente relativas a la raíz son las del
framework: `.opencode/`, `scripts/`, `guiaProyectosIA_Agente.md`, `AGENTS.md`,
`plantilla/` y `proposals/` (esta última contiene las corridas, su registro
local y el puntero de corrida activa, y no se versiona). Ninguno de los cuatro
nombres de subcarpeta colisiona con un directorio del repo, así que una ruta de
corrida nunca es ambigua.

Resolución de `RUN_ROOT`, en este orden exacto:

1. Si existe `proposals/.current-run`, `RUN_ROOT` = `proposals/<contenido
   de ese archivo>/`. Es el caso normal, y lo escribe `/propuesta-init`.
2. Si no existe, **DETENTE** antes de escribir nada: pídele al usuario que
   corra `/propuesta-init <idea>` (o corre tú mismo
   `scripts/init-run.sh <run-id> "<idea>"` tras resolver el run-id como
   describe la Fase 0) y solo después continúa con la Fase 0. Nunca improvises
   una carpeta de corrida a mano ni escribas artefactos en la raíz del repo.

Cuando una llamada MCP de `codebase-memory` pide un `repo_path` absoluto,
`<RUN_ROOT>` es la ruta absoluta de esa carpeta (p. ej.
`/ruta/al/repo/proposals/2026-09-siun-alianzas`), y los dos corpus son
`<RUN_ROOT>/artefactos/scoping/papers` y `<RUN_ROOT>/artefactos/vault`. Los
nombres de índice se derivan del mismo run-id: `<run-id>-papers` y
`<run-id>-vault`.

**Idioma de redacción (`LANG`).** Con `RUN_ROOT` resuelto, leé el idioma de la
corrida con `python3 scripts/language.py run <RUN_ROOT>`: `es` o `en`, el que
`scripts/init-run.sh` registró en `_run.md` al crearla desde el `"lang"` de
`.morfeo/config.json` (`morfeo config lang`); el flujo SGR es siempre `es` y el
flujo tesis, siempre `en`.
Cada despacho con `task` lleva en su prompt la línea `LANG=<es|en>`, y con
`LANG=en` los artefactos, las fases y el manuscrito se redactan en inglés:
donde esta receta nombra `estilo-natural-es` y `depuracion-redundancias-es`
van `estilo-natural-en` y `depuracion-redundancias-en` (pasá esas rutas de
`SKILL.md`), y donde nombra `scripts/estilo_es.py auditar`/`verificar` va
`scripts/estilo_en.py audit`/`verify` con los mismos argumentos.
`scripts/check_run.py` detecta el idioma por sí solo. La guía
`guiaProyectosIA_Agente.md` sigue en español: los agentes la leen y escriben en
el idioma de la corrida. No se traducen los tokens de compuerta de
`estado_propuesta.md` (`PASS`, `FAIL`, `APROBADA`), los encabezados que un
script lee ni las claves de los JSON. Con `LANG=es` nada cambia.

## Roster de subagentes (`.opencode/agents/`)

`insumos-observador`, `investigador`, `redactor`, `bibliografo-propuesta`,
`disenador-tikz`, `tikz-optimizer`, `revisor-figuras`, `revisor`,
`presupuestador`, `grant-flow-auditor`, `revisor-redundancia`, `juez-sgr`
(solo flujo SGR), `revisor-estilo-sgr` (solo flujo SGR),
`explorador-convocatorias` (fuera del pipeline: lo despacha
`/propuesta-convocatorias`), `juez-avance` (fuera del
pipeline: lo despacha `/propuesta-juez-avance`), `juez-final` (asesor: lo despacha
`/propuesta-juez-final` y el cierre de la Fase 7 del flujo base), `traductor` y
`revisor-traduccion` (fuera del pipeline: los despacha `/propuesta-traducir`).
(No existen `orquestador`, `observador` ni `bibliotecario`: usa siempre
estos 18 nombres reales. `coordinador-propuesta`
existe como documento de referencia del pipeline, no como subagente despachable.)

**Regla del flujo SGR para la auditoría de estilo.** Con `"flujo": "sgr"` en
`.morfeo/config.json` (o `.marco/config.json`), cada despacho de
`grant-flow-auditor` que describe esta receta se hace a `revisor-estilo-sgr`,
en el mismo momento (antes del `revisor`) y con las mismas secciones. Ese
agente aplica `estilo-natural-es` y `depuracion-redundancias-es` con los
ajustes de la DNP (skill `estilo-sgr`): conserva el «se» impersonal, la tercera
persona sobre el proyecto y la repetición literal que la plantilla exige. Con el
flujo `base` nada cambia: sigue `grant-flow-auditor`. El inventario
(`src/morfeo/core/pipeline_units.py`, `AGENT_REPLACEMENTS_FLUJO`) aplica el
mismo reemplazo, así que el tablero muestra el agente que de verdad corre.

## Cómo usar `codebase-memory` (MCP `codebase-memory`)

Este pipeline mantiene vistas de grafo sobre sus propios artefactos (el
corpus de papers de scoping y el mirror Obsidian del vault) con
**codebase-memory**, el servidor MCP `codebase-memory` declarado en
`.mcp.json` (`npx -y codebase-memory-mcp@<versión>`). Indexa cada archivo
Markdown como un nodo `document` y cada encabezado como un nodo de sección.
No hay binario que invocar por Bash ni API key que pedir: son llamadas a
herramientas MCP. No lo confundas con CodeGraph (`codegraph serve --mcp`),
que indexa código fuente, no Markdown, y no expone `index_repository`.
Si en algún punto de esta corrida sientes la tentación de pedirle al usuario
una API key para indexar, es una señal de que estás inventando un flujo que
no existe: detente y usa las herramientas MCP de abajo.

Herramientas que usa el DISPATCHER (nunca un subagente: `revisor` solo tiene
Read/Grep/Glob, sin acceso MCP):

| Herramienta | Para qué |
|---|---|
| `index_repository(repo_path, name, mode)` | Construye o **actualiza** el índice de un corpus. Es incremental: volver a llamarla sobre el mismo `name` reindexa lo que cambió. No existe `--update` ni `--force`. |
| `get_architecture(project, aspects)` | Vista agregada: `clusters` (comunidades temáticas), `hotspots` (nodos centrales), `boundaries`, `structure`, `file_tree`. |
| `search_graph(project, ...)` / `query_graph(project, query)` | Consulta por patrón de nombre, o Cypher de solo lectura para cruces multi-salto. |
| `index_status(project)` / `check_index_coverage(project, paths)` | Frescura del índice y huecos de cobertura. Un resultado limpio significa "sin hueco registrado", nunca "cobertura probada". |
| `delete_project(project)` | Descarta un índice obsoleto (p. ej. cuando una iteración de G1a reemplaza los 5 papers del corpus semilla). |

Reglas duras:

- **Siempre `repo_path` absoluto al directorio del corpus**, nunca la raíz
  del repo. `codebase-memory` respeta `.gitignore`, y todo el contenido de
  una corrida está gitignoreado: indexado desde la raíz, el corpus aparece
  como `not_indexed` con `reason: "gitignore"`. Indexado con el corpus
  **como raíz propia** (`<RUN_ROOT>/artefactos/vault`,
  `<RUN_ROOT>/artefactos/scoping/papers`), el `.gitignore` del repo padre no
  aplica y los archivos sí entran. Las negaciones (`!ruta`) en `.cbmignore`
  **no** revierten una regla de `.gitignore`, así que el corpus-como-raíz es
  la única mecánica válida.
- **Ruido excluido con `.cbmignore`** dentro del corpus (esto sí funciona):
  `artefactos/vault/.cbmignore` excluye `.obsidian/`; `artefactos/scoping/.cbmignore`
  excluye los reportes derivados.
- **Nombres de proyecto estables por corrida**: `<run-id>-papers` para el
  corpus de scoping y `<run-id>-vault` para el mirror Obsidian. Son dos
  índices distintos y nunca se mezclan.
- **La vista HTML la genera el marco, no `codebase-memory`.**
  `codebase-memory` no exporta un grafo navegable. La capa HTML la produce
  `scripts/graph_html.py` a partir de un JSON que el DISPATCHER escribe junto
  al reporte Markdown (ver "Reporte de grafo" abajo). El Markdown sigue siendo
  el artefacto citable en las compuertas; el HTML es su gemelo visual
  autocontenido (sin CDN, abre sin red). Se generan siempre los dos.
- **No hay edges de `[[wikilink]]`.** `codebase-memory` modela carpetas,
  archivos y secciones (encabezados Markdown), no enlaces entre notas. Los
  `[[wikilinks]]` rotos se detectan de forma determinista con `Grep`, no se
  infieren del grafo.

### Reporte de grafo

Tras cada indexado, el DISPATCHER escribe un reporte Markdown con
exactamente estas tres secciones, derivadas de las llamadas MCP:

```markdown
# Reporte de grafo — <corpus> (<run-id>)
Índice: <project> · <N> nodos / <M> edges · frescura: <index_status>
## Nodos centrales
<hotspots y grado, de get_architecture / query_graph>
## Comunidades temáticas
<clusters de get_architecture, con los archivos de cada cluster>
## Preguntas sugeridas
<3-5 preguntas que el DISPATCHER deriva de los dos bloques anteriores>
```

Rutas fijas del reporte: `grafos/papers-graph-report.md` (corpus de
papers) y `grafos/vault-graph-report.md` (mirror del vault).
Ambos son artefactos de corrida, gitignoreados, nunca se commitean.

**Gemelo HTML (obligatorio, paso del DISPATCHER).** Junto con el Markdown, el
DISPATCHER escribe el dato del grafo y renderiza su vista navegable:

1. Escribe `grafos/<corpus>-graph.json` (p. ej. `papers-graph.json`,
   `vault-graph.json`) con este contrato: `corpus`, `run_id`, `title`,
   `generated_at`, `index` (`project`, `nodes`, `edges`, `freshness`),
   `central_nodes` (`note`, `items[]`), `communities` (`note`, `clusters[]`),
   `questions[]`, `nodes[]` (`id`, `label`, `type`, `group`) y `edges[]`
   (`source`, `target`, `type`). Los campos `note` se renderizan verbatim:
   sirven para declarar con honestidad una sección degenerada en vez de
   dejarla muda. El `group` de un nodo es libre y puede reflejar una
   agrupación que NO viene del grafo (p. ej. las subsecciones SOTA del
   bibliógrafo) — el HTML la colorea y la rotula como tal.
2. Ejecuta `scripts/graph_html.py grafos/<corpus>-graph.json`, que escribe
   `grafos/<corpus>-graph.html`: autocontenido, sin CDN, abre sin red, y
   determinista (misma entrada, mismo HTML).
   Excepción: cuando existe `artefactos/scoping/atlas.json`, el HTML del
   corpus de papers es la constelación de `scripts/render_atlas.py` (skill
   `constelacion-sota`); no lo sobrescribas con `graph_html.py`. Para
   `papers` solo se escribe el JSON y el reporte Markdown.
3. Se generan siempre los dos archivos, también al refrescar el índice del
   vault.

**Techo de utilidad del grafo (hallazgo verificado, no lo ignores).** En un
corpus de documentos (p. ej. abstracts en Markdown) `codebase-memory` produce un
grafo **estructural, no semántico**: sin aristas entre documentos, sin hotspots
y sin clusters, de forma **invariante al tamaño del corpus** (verificado a 5 y a
50 papers: los nodos y aristas escalan linealmente y las comunidades detectadas
siguen siendo cero). Tampoco fusiona encabezados homónimos entre archivos. La
vista HTML hace visible esa estructura y su degeneración, pero **no la inventa**;
la agrupación temática real proviene del sub-paso `grouping` del bibliógrafo, y
el reporte y el HTML deben declararlo en sus campos `note` en vez de simular que
existen comunidades.

### Refresh del índice del vault (procedimiento único)

Cada vez que una fase de abajo dice "aplica el procedimiento de Refresh del
índice del vault", el DISPATCHER hace exactamente esto:

1. `index_repository(repo_path="<RUN_ROOT>/artefactos/vault", name="<run-id>-vault",
   mode="fast")` — incremental, sin borrar nada.
2. `get_architecture(project="<run-id>-vault",
   aspects=["clusters","hotspots","boundaries"])`.
3. `Grep` sobre `artefactos/vault/` con el patrón `\[\[([^\]]+)\]\]` y contrasta cada
   destino contra los archivos existentes de `artefactos/vault/secciones/` y
   `artefactos/vault/insumos/`: cada destino sin archivo es un `[[wikilink]]` roto.
4. Reescribe `grafos/vault-graph-report.md` con las tres
   secciones del formato de arriba, más una línea por `[[wikilink]]` roto.

## Instrucciones de inicio

1. Si no hay insumos (PDFs/papers/enlaces) en el mensaje ni en `insumos/`,
   pídelos al usuario antes de avanzar. Los archivos fuente se guardan en
   `insumos/`. Si los hay, despacha con `task` al subagente
   `insumos-observador` (Fase 0) para clasificar (TDR / draft-base /
   background), extraer el TDR si aplica, y estructurar el contexto en
   `artefactos/insumos.md`. Ver el bloque "Fase 0" del pipeline abajo para el
   flujo completo de clasificación, gate de ambigüedad y decisión de ruta.
2. Crea/mantén un registro de estado del documento en
   `artefactos/estado_propuesta.md` con: sección actual, artefactos clave
   (pregunta de investigación, subproblemas, objetivos, hipótesis) y estado de
   cada gate. En esta misma Fase 0 asegúrate también de que existan
   `artefactos/vault/secciones/` y `artefactos/vault/insumos/` (créalos si faltan) — el mirror
   Obsidian de la propuesta (ver "Vault mirror" en `coordinador-propuesta.md`).
   Más adelante (a partir de G1c, ver bloque "Fase 1c" abajo), el dispatcher
   indexa `artefactos/vault/` con `codebase-memory` bajo el nombre de proyecto
   `<run-id>-vault` y escribe el reporte derivado en
   `grafos/vault-graph-report.md` — artefacto de corrida,
   gitignoreado, nunca se commitea, igual que
   `grafos/papers-graph-report.md` de la Fase 1a/1c (son dos índices
   completamente distintos, sobre corpus y reportes distintos).
3. Avanza fase por fase según el pipeline de `coordinador-propuesta.md`
   (resumido abajo). Tras cada gate, presenta al usuario: (a) resumen de lo
   producido, (b) veredicto del `revisor` (o `revisor-figuras` en los bucles
   de figura de las Fases 1, 2 y 5.5), (c) petición de aprobación explícita,
   (d) Costo/tiempo: `<tokens_total>` tokens, `<tool_uses>` tool-calls,
   `<duration_ms>` — o `no medible directamente` (ver "Telemetría de uso por
   fase" abajo para el detalle de cómo se calculan estos valores).
   **NO avances sin aprobación.**
4. Recuerda: toda la salida del documento va en el idioma de la corrida (`LANG`,
   español por defecto); los archivos van en
   `redaccion/sections/*.tex` y `redaccion/refs.bib`; ensambla `redaccion/main.tex`
   al final (Fase 7). También existen `artefactos/vault/secciones/*.md` y
   `artefactos/vault/insumos/*.md`: un mirror visual en Markdown (Obsidian) mantenido por
   los propios agentes que escriben secciones (`insumos-observador`,
   `investigador`, `redactor`, `bibliografo-propuesta`, `presupuestador`) al
   escribir su `.tex` o `.bib` correspondiente — tú no lo regeneras aparte.
5. Consulta `guiaProyectosIA_Agente.md` para las instrucciones párrafo a
   párrafo de cada sección antes de despachar cualquier fase.

## Grafo de coherencia del vault (asesor, NO bloqueante)

A partir de la aprobación de G1c, el DISPATCHER mantiene un índice de ideas
sobre `artefactos/vault/` con `codebase-memory` y lo inyecta como evidencia asesora en
cada `Task → revisor` de las Fases 1-5 y 7 (ver los pasos "[NUEVO]" dentro de
cada fase, abajo). Este índice es DISTINTO del de la Fase 1a/1c (que indexa
`artefactos/scoping/papers/`, el corpus de papers de scoping, bajo el proyecto
`<run-id>-papers`, y reporta en `grafos/papers-graph-report.md`): el índice
de esta sección es el proyecto `<run-id>-vault`, cubre el mirror Obsidian
(`artefactos/vault/secciones/` + `artefactos/vault/insumos/`) y reporta en
`grafos/vault-graph-report.md`. Nunca lo indexa `revisor` (solo
tiene Read/Grep/Glob, sin acceso MCP) — siempre lo dispara el dispatcher, con
el procedimiento "Refresh del índice del vault" definido arriba.

Formato exacto del bloque que el dispatcher inyecta inline en el prompt de
`Task → revisor` (el mismo tag `ASESOR-GRAFO` que usa `revisor.md` en su
HALLAZGOS debe leerse contra este bloque):

```
EVIDENCIA DE GRAFO (asesora, NO bloqueante) — grafos/vault-graph-report.md
Dependencias duras (guia_ajustada_TDR "Nota de trazabilidad"): §3↔§7, §3↔§6, §5↔§6, §10↔§8.
- Presentes: <referencias cruzadas halladas entre notas del vault>
- Ausentes/huérfanas: <p. ej. SP3 sin objetivo enlazado>
- Nodos centrales / comunidades temáticas: <extracto del reporte de grafo>
- [[wikilinks]] rotos: <destinos sin archivo, del chequeo determinista con Grep>
Es pista; tu checklist manual sigue siendo la autoridad del veredicto.
```

Nota de renumeración: el 4º par (antes `§5.3↔§2.1`, Enfoques teóricos ↔
subproblemas) ya no existe como sección propia — `§5.3 Enfoques teóricos` fue
eliminada y su función (nombrar el enfoque/algoritmo por subproblema con
causa-efecto explícito) quedó absorbida en Metodología (§10), punto 1
(Métodos, del desarrollo por objetivo), que referencia el marco conceptual
(§8); de ahí el par `§10↔§8`.

Si el reporte de grafo revela un `[[wikilink]]` roto, una contradicción, o una idea
huérfana frente a uno de los 4 pares de trazabilidad de arriba, el
dispatcher además agrega una fila a `## Hallazgos de coherencia (grafo)` en
`artefactos/estado_propuesta.md` (crea la sección la primera vez que se usa),
con fase, archivo, y tipo de problema. Este hallazgo NUNCA por sí solo hace
que `revisor` cambie su VEREDICTO a FAIL.

## Instrucciones del revisor sobre el PDF (`artefactos/pipeline/instrucciones_revisor_pdf.md`)

El panel de anotaciones del tablero (`morfeo ui`) deja instrucciones cuando el
operador marca un pasaje del PDF con **Comentario**. Un comentario no reescribe
prosa: se registra como instrucción pendiente en
`artefactos/pipeline/instrucciones_revisor_pdf.md`, con la página, el texto ancla
y el archivo de la sección cuando se pudo ubicar. El manuscrito no cambia.

El panel tiene además un campo **Reemplazar por**, y ese sí cambia el manuscrito
en el acto. Cuando el operador lo llena, la marca deja de ser un aviso y pasa a
ser un reemplazo determinista: al pulsar **Ejecutar cambios** el pasaje anclado se
sustituye por ese texto literal en la sección correspondiente y el PDF se
recompila, sin modelo de por medio. Dos validaciones lo gobiernan: el ancla tiene
que ubicarse, o el reemplazo falla con un mensaje claro y no toca nada; y un
reemplazo vacío solo borra si el operador lo confirma, porque sin confirmar se
queda como comentario y viaja a la cola. El registro guarda la métrica del
reemplazo junto a las demás, y una corrida que no cambió la fuente no declara
recompilación.

El panel muestra cuántas instrucciones están pendientes y dice que no cambian
nada hasta que alguien las consuma. Esa cola era invisible, y su invisibilidad es
lo que hacía parecer roto el botón.

Antes de cerrar la siguiente unidad del pipeline, el DISPATCHER lee ese archivo.
Si tiene entradas sin marcar:

1. Las entrega al `redactor`, que las aplica sobre la sección correspondiente.
2. Pasa el resultado por `grant-flow-auditor` (en el flujo SGR,
   `revisor-estilo-sgr`), que pule la cadencia sin mover cifras, citas ni
   estructura.
3. Marca cada casilla como aplicada y anota el veredicto de la compuerta.

Dos reglas que no se negocian. Una instrucción sin ejecutar no se recupera de
ningún otro sitio, así que el archivo se anexa y nunca se reescribe desde cero.
Y una instrucción cuyo ancla no se pudo ubicar se ejecuta igual, buscando el
pasaje por su texto. Las marcas **Tachar** y **Humanizar** sí modifican el
manuscrito en el acto y no pasan por este archivo.

## Registro de pipeline (`artefactos/pipeline/`, distinto de los índices de papers y vault)

Un TERCER registro, independiente de los dos índices, documenta la estructura del
pipeline mismo (fases/compuertas/agentes/artefactos), no el corpus de
papers ni el mirror Obsidian. Corpus y CWD dedicados: `artefactos/pipeline/`
— NUNCA corre desde la raíz del repo.

Corpus: el DISPATCHER escribe/actualiza un archivo `artefactos/pipeline/<NN>-<fase>.md`
por cada evento de fase (p. ej. `00-fase0.md`, `10-fase1a.md`,
`12-fase1c.md`, `20-fase1.md`, ...), más un `artefactos/pipeline/_estado.md`
compacto que espeja la tabla de compuertas en cada actualización (mantiene
el corpus autocontenido bajo el único CWD `artefactos/pipeline/`, ya que
`estado_propuesta.md` vive un nivel arriba). Plantilla mínima por evento:

```markdown
---
fase: <id>
agentes: [<subagente(s)>]
gate: <Gx | none>
veredicto: <PASS | FAIL | pending | n/a>
fecha: <YYYY-MM-DD>
tokens_total: <N | no medible directamente>
tool_uses: <N | no medible directamente>
duration_ms: <N | no medible directamente>
---
# Fase <id> — <nombre>
## Entradas
- <artefacto/sección consumida>
## Salidas
- <sección/artefacto producido>  [[<nota-vault-o-sección>]]
## Dependencias
- <fase previa de la que depende>
## Desglose por despacho (suma = totales del frontmatter)
| # | Agente | MODE/Etiqueta | Tokens | Tool-uses | Duración (ms) |
|---|--------|---------------|--------|-----------|---------------|
| 1 | insumos-observador | — | 12345 | 8 | 45000 |
```

`artefactos/pipeline/_estado.md` mantiene el mismo set de columnas en cada
actualización — encabezado exacto:

```
| Fase | Gate | Veredicto | Fecha | Tokens | Tool-uses | Duración |
```

Cada fila corresponde a un evento de fase; los valores de las 3 columnas
nuevas (`Tokens`, `Tool-uses`, `Duración`) son los mismos totales
acumulados por fase descritos más abajo en "Telemetría de uso por fase" —
nunca se recalculan aparte.

Cuándo actualiza: en CADA transición de compuerta (los mismos puntos donde
el dispatcher voltea `gate_status`, ver "Reglas de gate (obligatorias)"
abajo) — ver el bloque `[NUEVO] DISPATCHER: pipeline-graph` dentro de cada
fase/compuerta. Mecánica: el DISPATCHER únicamente escribe/actualiza el
archivo de evento `.md` y `artefactos/pipeline/_estado.md` — `artefactos/pipeline/`
NO se indexa con `codebase-memory` (no aporta valor consumido; el overhead se
descarta). Nunca lo hace
`revisor` (solo Read/Grep/Glob) — siempre lo hace el dispatcher.

## Telemetría de uso por fase

Tras cada llamado delegado (Task/Agent) que retorna dentro de una fase, lee
el bloque `<usage>` al final de su resultado (`subagent_tokens: N`,
`tool_uses: N`, `duration_ms: N`). ANTES de sumarlo al acumulador de la fase,
agrega una fila a `## Desglose por despacho` del evento de esta fase (ver
plantilla en "Registro de pipeline" arriba) con el ordinal `#` del despacho, el
nombre del agente despachado, su `MODE/Etiqueta`, y los mismos 3 campos
numéricos ya leídos de `<usage>` — reutilizados tal cual, sin ninguna nueva
lectura ni parseo del resultado. Recién después de escribir esa fila, súmalo
al acumulador de esta fase. El acumulador arranca en 0 al iniciar la fase y
acumula TODOS los despachos de la fase, incluidos los re-despachos por FAIL
y los bucles de figura, hasta el cierre de compuerta.

Regla de etiquetado de `## Desglose por despacho`: `#` es un ordinal
monótono de despacho por fase — nunca se reinicia dentro de la misma fase y
avanza también con los re-despachos por FAIL o los reintentos del bucle de
figuras (nunca se salta ni se reutiliza un número; cada despacho, incluido
un re-despacho, ocupa su propia fila). `MODE/Etiqueta` lleva el rol del
despacho dentro de cualquier bucle en curso más el contador de intentos
compartido con el resto del pipeline — p. ej. `tikz-optimizer intento 2/4`,
`MODE=deliverable` — o `—` cuando el agente no tiene MODE ni contador de
intentos aplicable en ese despacho. En el bucle de figuras el contador es por
diagrama: el despacho inicial de `disenador-tikz` (autor de la spec) es el
intento 1, y cada re-despacho a `tikz-optimizer` suma uno más, así que la fila
lleva p. ej. `disenador-tikz árbol de problemas intento 1/4` o
`tikz-optimizer árbol de problemas intento 2/4`. `revisor-figuras` lleva el
MISMO número de intento de la iteración que audita (p. ej. `revisor-figuras
árbol de problemas intento 2/4`), porque comparte el contador único por
diagrama (ver "Bucle de figuras (canónico)"). El paso determinista
`python3 scripts/figura.py` NO es un despacho delegado: es trabajo inline del
dispatcher y no aporta al acumulador de la fase.

Regla de sentinel por despacho: si un despacho puntual retorna sin bloque
`<usage>`, su fila en `## Desglose por despacho` escribe el literal
`no medible directamente` en sus 3 celdas numéricas (Tokens, Tool-uses,
Duración (ms)) — nunca un valor estimado o inferido. La regla de
sentinel/parcial a NIVEL DE FASE (ver debajo: sentinel en los 3 campos si
TODOS los despachos de la fase carecen de `<usage>`, o el sufijo
`(parcial: K/M sin usage)` si solo ALGUNOS carecen de él) queda sin cambios;
la suma de las filas de despacho que sí traen `<usage>` debe seguir
igualando exactamente el total (íntegro o parcial) que se registra a nivel
de fase.

Suma `subagent_tokens`, `tool_uses` y `duration_ms` de todos los despachos
de la fase; `duration_ms` es tiempo de cómputo agregado, no reloj de pared
(no se mide solapamiento entre despachos).

Si la fase no despachó ningún llamado delegado (trabajo puramente inline del
dispatcher, sin ningún despacho — a la fecha ninguna fase del pipeline cae
en este caso, pero la regla debe cubrir cualquier fase futura que sí lo
haga), registra los tres campos (`tokens_total`, `tool_uses`, `duration_ms`) con el
literal `no medible directamente` — nunca un número estimado o inferido. El
trabajo inline vía MCP/Bash (indexado con `codebase-memory`, build de PDF,
pixelshot, cálculo de
run-id, escrituras de pipeline-graph) no está delegado y no aporta a este
acumulador; su costo simplemente no se cuenta, nunca se estima.

Si un llamado delegado retorna sin bloque `<usage>`, su aporte es
desconocido y nunca se fabrica. Si TODOS los llamados delegados de la fase
carecen de `<usage>`, el registro de la fase es el sentinel
`no medible directamente` en los tres campos. Si SOLO ALGUNOS carecen de él,
suma los que sí lo traen y agrega el sufijo `(parcial: K/M sin usage)`
(K = llamados con `<usage>`, M = llamados totales de la fase), para que el
número nunca se presente como completo sin serlo.

Estos totales por fase (numéricos, sentinel, o con sufijo parcial) son los
que se escriben en el frontmatter del evento (`tokens_total`, `tool_uses`,
`duration_ms`), en las 3 columnas nuevas de `_estado.md`, y en el punto (d)
del cierre de compuerta — ver las referencias en cada bloque
`[NUEVO] DISPATCHER: pipeline-graph` de cada fase abajo.

## Formato exacto — inyección de guide_fingerprint hacia insumos-observador

Antes de despachar `Task → insumos-observador` (Fase 0, ver "FINGERPRINT DE
GUÍA BASE" en el bloque "Fase 0" abajo), el DISPATCHER calcula el
fingerprint de la guía BASE y lo inyecta inline en el prompt de esa Task,
como bloque separado que el subagente lee en su propio paso 0 ("Fingerprint
de la guía vigente" en `insumos-observador.md`) ANTES de calcular nada por
su cuenta. Formato exacto — mismo valor que consume el campo
`guide_fingerprint` del payload cacheado (Decisión A / dominio
`insumo-extraction-cache`): 12 hex de sha256, SIEMPRE sobre
`guiaProyectosIA_Agente.md` (nunca sobre una guía ajustada al TDR — en la
Fase 0 esa guía todavía no existe, se genera recién en la Fase 0.5):

```
guide_fingerprint: <12 hex de shasum -a 256 guiaProyectosIA_Agente.md | cut -c1-12>
```

Este es el mismo formato/fórmula que el fallback ya existente de
`insumos-observador.md`, así que no hay divergencia posible entre el valor
inyectado y el autocalculado. Si el dispatcher no logra calcular o inyectar
este bloque por cualquier motivo, simplemente lo omite — el fallback de
`insumos-observador.md` cubre ese caso y la corrida nunca se bloquea.

Nota de reuso: este valor se calcula temprano (Fase 0) porque es solo un
hash de archivo — no depende de haber leído ni troceado la guía. La
PRE-CARGA DE FRAGMENTOS DE GUÍA (inicio de la Fase 1a, más abajo) reutiliza
este mismo valor cuando corresponde, en vez de recalcularlo; ver ese bloque
para las condiciones exactas de reuso vs. recálculo.

## Pipeline (dispatch con `task` fase por fase)

Las recetas de cada fase viven en cuatro fragmentos, uno por tramo del
pipeline, y valen como si estuvieran escritas aquí. Cada bloque **Fase …**
conserva su texto y el orden de ejecución. Las secciones que un bloque cita
por su nombre siguen en este archivo, salvo `## Bucle de figuras
(canónico)`, que tiene fragmento propio.

| Fases | Tramo | Fragmento |
|---|---|---|
| 0, 0.5 | Intake y TDR | `.opencode/commands/_propuesta-fases-0.md` |
| 1a, 1a SGR, 1b, 1b SGR, 1c, 1 | Scoping, árboles y corpus | `.opencode/commands/_propuesta-fases-1.md` |
| 2, 3, 4, 4 SGR, 5, 5 SGR, 5.5, 5.5 SGR | Estado del arte a metodología | `.opencode/commands/_propuesta-fases-2-5.md` |
| 6, 6.3, 6.4, 6.45, 6.46, 6.47, 6.5, 6.9 SGR, 7 | Cierre y revisión final | `.opencode/commands/_propuesta-fases-6-7.md` |

En una sesión completa (`/propuesta`), leé el fragmento entero al entrar a su
tramo. En `/propuesta-continuar`, leé solo el bloque de la unidad.

## Bucle de figuras (canónico)

Lo usan las Fases 1b, 2 y 5.5. Leelo antes de dibujar un diagrama.

| Procedimiento | Fragmento |
|---|---|
| Bucle de figuras | `.opencode/commands/_propuesta-figuras.md` |

## Reglas de dependencia (haz que `revisor` las valide en cada gate)

- 3 subproblemas (§3) ↔ 3 objetivos específicos (§7), mapeo 1:1.
- Pregunta de investigación (cierre §3) ↔ objetivo general (§6). En el flujo SGR
  §3 no cierra con pregunta (guía SGR §3): el cruce es problema central ↔ objetivo general.
- Hipótesis (§5) ↔ objetivo general (§6).
- Metodología (§10) ↔ objetivos específicos (§7), marco conceptual (§8) y
  equipo de trabajo (§9), cadena de valor. El punto 1 (Métodos) del
  desarrollo por objetivo de Metodología nombra el enfoque/algoritmo por
  subproblema con razonamiento causa-efecto explícito referenciando el marco
  conceptual (§8) — función que antes cubría el desaparecido §5.3 Enfoques
  teóricos.
- Metodología (§10) ↔ resultados esperados (§11) y productos esperados
  (§15): el punto 5 (Resultado conceptual esperado) y el punto 6
  (Producto(s) esperado(s)) del desarrollo por objetivo de Metodología son el
  insumo que §11/§15 consolidan y formalizan por fase.
- Equipo de trabajo (§9) deriva sus roles de los objetivos específicos (§7);
  nunca de la Metodología (§10).
- Cronograma de actividades (§14) ↔ fases de la Metodología (§10).
- Resultados esperados (§11) ↔ productos entregados en hitos del cronograma
  (§14) — referencia hacia adelante en el pipeline (§11 se redacta en la
  Fase 6, antes de que §14 exista en la Fase 6.45); se verifica en firme en
  la auditoría final de la Fase 7.
- Presupuesto (§13) ↔ Metodología (§10) y Cronograma (§14) — misma
  referencia hacia adelante, verificada en firme en la Fase 7.
- TRL 6 o 7 debe ser explícito en pertinencia (§2) y resultados esperados
  (§11); **nunca** se nombra en objetivo general (§6) ni en objetivos
  específicos (§7).

## Reglas de clasificación y ambigüedad

- Confirmación obligatoria ante ambigüedad: si `insumos-observador` marca un
  archivo como AMBIGUA para TDR y/o draft-base, el dispatcher DEBE detenerse
  y pedir confirmación al usuario antes de continuar (no autoresolver).
- El draft-base nunca es la única fuente: cuando existe, se complementa —no
  se reemplaza— con el mapa de MODE=explore y el resto de insumos de
  background.
- Sin bypass del gate: ambas rutas (DRAFT-EXISTS y NO-DRAFT) convergen en el
  mismo gate investigador→revisor→usuario existente; ninguna rama lo omite.
- Garantía retrocompatible: si no hay TDR ni archivos candidatos a
  draft-base (todo es background), la clasificación no agrega preguntas de
  confirmación adicionales. El pre-step de `bibliografo-propuesta`
  (MODE=explore) en la Fase 1 sigue siendo obligatorio para ambas rutas,
  incluida esta — no se omite ni se bypassea el gate.

## Reglas de gate (obligatorias)

- Tras cada gate, presenta el veredicto PASS/FAIL del revisor correspondiente
  y espera aprobación explícita del usuario antes de despachar la siguiente
  fase. **Tras cada gate, NO avances sin aprobación.**
- **Mantené el bloque `## Control de ejecución`** en
  `artefactos/estado_propuesta.md` en CADA transición de unidad, con el
  formato y los campos que define `.opencode/commands/_propuesta-steps.md`
  (fuente única): `mode`, `next_step`, `next_command`, `last_completed`,
  `intake_complete`, más `idea`/`idea_source`. En este comando `mode: auto`,
  y `next_step` apunta a la unidad siguiente de la tabla de pasos. No es
  opcional: `/propuesta-continuar` lee exactamente ese `next_step` para saber
  qué sigue, así que una corrida arrancada con `/propuesta` queda reanudable
  por pasos solo si el bloque está al día. Al terminar la Fase 7,
  `next_step: done` y `next_command: (none)`.
- **Auditoría de prosa antes del gate (`grant-flow-auditor`).** Cuando la
  unidad produjo o editó secciones narrativas (`redactor` o `investigador`),
  despachá `grant-flow-auditor` sobre esas secciones ANTES del `revisor`:
  audita micro-estilo (cadencia, voz activa, transiciones, fricción para el
  evaluador), no cumplimiento. Esa auditoría incluye, como paso propio, el
  pulido de prosa que define la skill `estilo-natural-es` (con `LANG=en`,
  `estilo-natural-en`) (desmecanizar enumeraciones y
  aperturas formulaicas, variar longitud de frase y conectores, regla 70/30
  de vocabulario, con fidelidad byte a byte de cifras, fechas y citas). Pasale
  al subagente la ruta exacta de esa skill en el prompt de despacho, y exigile
  que devuelva su bloque de verificación (patrones detectados, tabla de
  cambios e invariantes), sin puntajes propios. El `revisor`
  sigue siendo la autoridad del veredicto PASS/FAIL; el auditor no lo
  reemplaza ni lo bloquea. No aplica a unidades sin prosa nueva (bucles de
  figura, presupuesto, bibliografía). En el flujo SGR este paso lo hace
  `revisor-estilo-sgr` en lugar de `grant-flow-auditor` (ver la regla del
  flujo SGR bajo el roster), con la ruta de la skill `estilo-sgr` en el
  prompt; los hallazgos `sgr-estilo-*` de `check_run.py` le llegan como
  avisos.
- **Puntaje de estilo y fidelidad alrededor del auditor.** Antes de despachar
  `grant-flow-auditor` (en el flujo SGR, `revisor-estilo-sgr`), copiá las secciones de la unidad a
  `artefactos/estilo/antes/` y corré
  `python3 scripts/estilo_es.py auditar <RUN_ROOT> --seccion <N>` (con
  `LANG=en`, `scripts/estilo_en.py`); pasale al auditor los hallazgos del
  reporte. Al terminar, corré
  `python3 scripts/estilo_es.py verificar artefactos/estilo/antes redaccion/sections`
  desde `RUN_ROOT`: si cambió una cifra, cita, etiqueta o la cantidad de
  párrafos, devolvé la unidad al auditor. El índice mide legibilidad y nunca
  reprueba una unidad; solo `verificar` bloquea.
- **Redundancia del documento completo (`revisor-redundancia`).** En la Fase 7,
  antes de G final, y en SGR también al cerrar la Fase 6.47, corré
  `python3 scripts/estilo_es.py auditar <RUN_ROOT> --todo` y despachá
  `revisor-redundancia` con ese reporte. Es de solo lectura: señala cada
  repetición con todas sus ubicaciones, sin elegir cuál copia queda. El autor
  de cada sección decide y `grant-flow-auditor` no se vuelve a despachar por
  esto. Las copias literales que la guía SGR exige ya salen en `exentos`.
- **Consistencia del documento en inglés (`LANG=en`).** En la Fase 7, junto
  con el reporte de redundancia, corré
  `python3 scripts/estilo_en.py consistency <RUN_ROOT>`. Señala las siglas
  usadas antes de definirse, definidas dos veces o nunca, la ortografía
  británica mezclada con la estadounidense (`--variant us|uk` si la
  convocatoria fija una) y los términos escritos de dos formas (*dataset* y
  *data set*). Deja `artefactos/estilo/consistencia.md`; si trae hallazgos,
  despachá `grant-flow-auditor` con ese reporte sobre las secciones que nombra
  y cerrá con `estilo_en.py verify`. El reporte orienta y no reprueba.
- **Convocatoria SGR (solo flujo SGR).** Las reglas de cada convocatoria son
  datos de la corrida. En la Fase 0, con el TDR leído, escribí
  `artefactos/convocatoria.json` (pisos, número de objetivos, tipología y TRL,
  rúbrica de evaluación; el bloque de la guía SGR trae el ejemplo) y, si el TDR
  fija capítulos, `artefactos/estructura_tdr.json` con sus títulos textuales
  desde G0.5, no en la Fase 7. Si el equipo reparte el trabajo en un Excel de
  actividades, corré
  `python3 scripts/matriz_actividades.py importar <RUN_ROOT> <archivo.xlsx>`
  y `paquetes <RUN_ROOT>`: la matriz es la fuente de la metodología, la cadena
  de valor, los productos, el cronograma y los indicadores, y cada investigador
  recibe su paquete en `artefactos/paquetes/`. Sus avisos (tareas de más, meses
  o presupuesto ausentes, textos de relleno) se resuelven con el operador antes
  de redactar esos capítulos.
- **Verificación determinista antes del `revisor` (todas las compuertas).**
  Corré `python3 scripts/check_run.py <RUN_ROOT>` (en la Fase 7, con
  `--final`). Cubre lo que una expresión regular puede probar: rayas y dobles
  guiones en prosa, `\cite{}` genérico, más de 3 claves por cita, claves
  sobreusadas o repetidas en una sección, pisos de referencias, TRL fuera de
  §6/§7 y presente en §2/§11, 3 objetivos específicos, archivo de §1,
  `\setcounter`, `\bibsection`, logos inexistentes, captions de diagrama y
  «Cuadro» en el PDF. Si reporta errores, devolvé la unidad a su autor con
  esa salida antes de gastar un `revisor`. Si sale limpio, pasale la salida
  al `revisor` en el prompt: no tiene que volver a contar esas reglas y se
  concentra en coherencia y calidad.
- En FAIL, vuelve a despachar con `task` al agente responsable de la sección
  con las correcciones exactas del revisor, y repite el gate. **El auditor
  corre una sola vez por unidad**, antes del primer `revisor`: en los
  re-despachos por FAIL el autor aplica `estilo-natural-es` a lo que corrige
  y se repiten solo `check_run.py` y el `revisor`. Volvé a despachar
  `grant-flow-auditor` únicamente si el autor reescribió una sección completa.
  Así un PASS no queda invalidado por un pulido posterior (en la corrida de
  referencia, la Fase 3 necesitó tres `revisor` y la Fase 4 cuatro
  auditorías por ese ciclo).
- No reescribas contenido de sección tú mismo; ese trabajo es de los
  subagentes especialistas.
- Tras el veredicto PASS de cada gate, actualiza tú (el dispatcher) el campo
  `gate_status` de `pending` a `pass` en el frontmatter de la(s) nota(s)
  `artefactos/vault/secciones/*.md` correspondientes a esa fase — el `revisor` solo tiene
  herramientas de lectura (Read/Grep/Glob) y no puede escribir archivos, así
  que esta responsabilidad es tuya, igual que ya lo es para
  `artefactos/estado_propuesta.md`. En FAIL, deja `gate_status` en `pending` (o
  cámbialo a `fail` si el re-despacho vuelve a fallar) hasta que el
  re-despacho apruebe.
- **PDF en cada compuerta de aprobación de usuario; DOCX solo al final
  (regla permanente).** En TODA compuerta que requiera aprobación explícita
  del usuario (cualquier "GATE Task → revisor... → usuario" o compuerta
  interactiva equivalente como G-Presupuesto, en cualquier fase del
  pipeline, no solo Fase 7), el dispatcher ensambla y compila un PDF ANTES
  de presentar el veredicto, para que la aprobación se dé sobre un documento
  real, no solo sobre fragmentos `.tex` o un resumen de texto. Mecánica:
  `redaccion/main.tex` sale de `plantilla/main.tex` al crear la corrida e
  incluye cada sección y cada diagrama solo si su archivo ya existe, así que
  **no se reescribe en cada compuerta**: basta con que el autor haya dejado
  el archivo en `redaccion/sections/` (y el caption de cada diagrama en
  `sections/diag_<nombre>_caption.tex`). Los datos de portada van en
  `redaccion/datos_proyecto.tex`. Luego
  ejecuta `./build.sh` (nunca `./build.sh --docx` en estas compuertas
  intermedias) para producir `redaccion/main.pdf`. Comparte con el usuario la
  ruta del PDF junto con el veredicto del revisor (usa `pixelshot` si quieres
  dar un resumen visual además de la ruta). El `.docx` NUNCA se genera en
  estas compuertas intermedias — se produce UNA sola vez, en la Fase 7
  final, tras la aprobación del documento completo (`./build.sh --docx`, ver
  Fase 7).

Comienza ahora confirmando la idea del usuario y listando los insumos
detectados, luego arranca la Fase 0 despachando `insumos-observador` con
`task`.

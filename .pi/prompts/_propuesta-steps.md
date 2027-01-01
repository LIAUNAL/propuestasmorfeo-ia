# Canonical pipeline step table (SSOT)

**Not a slash command.** Reference fragment for `/propuesta-continuar`,
`/propuesta`, and `/propuesta-analizar`. Full Task recipes, codebase-memory
rules, and gate prose live in `.pi/prompts/propuesta.md`, whose
`## Pipeline` index points each **Fase …** block to its fragment
(`.pi/prompts/_propuesta-fases-*.md`). This file defines **unit ids**,
**order**, and **what each unit covers** so stepped and auto modes cannot
diverge.

Also summarized in the pipeline body of `.pi/prompts/propuesta.md`; the canonical coordinador-propuesta reference document is not part of this port.

## Control de ejecución (`artefactos/estado_propuesta.md`)

Every run that uses analizar / continuar / auto MUST maintain:

```markdown
## Control de ejecución
- mode: stepped | auto
- next_step: <id> | done
- next_command: /propuesta-continuar | (none)
- last_completed: <id or gate id or empty>
- intake_complete: true | false
```

| Field | Meaning |
|-------|---------|
| `mode` | `stepped` after `/propuesta-analizar` or when using continuar; `auto` for `/propuesta` (single-session full pipeline) |
| `next_step` | Unit id to run next (see table below) |
| `next_command` | Usually `/propuesta-continuar` in stepped mode; `(none)` when `done` or in pure auto mid-session |
| `last_completed` | Last finished unit or gate |
| `intake_complete` | `true` after Fase 0 (+ G0.5 if applicable) finished |
| `idea` / `idea_source` | Resolved research idea and source (`arguments` \| `ideas/idea.md` \| `ideas/*` \| `user`) |

**Clearing state:** `/propuesta-limpiar` and ARCHIVADO-Y-REINICIO rewrite
`artefactos/estado_propuesta.md` to empty (0 bytes) — no stale `next_step`.

## Latido de la unidad en curso (`artefactos/pipeline/_en_curso.json`)

`artefactos/pipeline/NN-fase*.md` se escribe **al terminar** cada unidad, así que
por sí solo no puede decir qué está pasando ahora. Para eso el dispatcher
mantiene un latido: al abrir una unidad escribe

```json
{
  "fase": "<id de la unidad>",
  "agentes": ["<subagente>", "..."],
  "skill": "<skill o null>",
  "artefacto_esperado": "<ruta que va a escribir>",
  "inicio": "<ISO-8601>",
  "nota": "<paso en curso, opcional>"
}
```

en `artefactos/pipeline/_en_curso.json`. Antes de cada `subagent_run` de la unidad lo
reescribe con `agentes` y `skill` del despacho que arranca y una `nota` corta
del paso (por ejemplo `"nota": "Task → revisor (G1b)"`), para que el tablero
muestre el avance dentro de la unidad. Lo **borra** al cerrar la unidad, antes
de escribir su `NN-fase*.md`. El tablero lo lee y marca «EN CURSO» sobre esa
unidad, con sus agentes y su skill en el cajón. Un latido que no se borra miente:
si una unidad queda interrumpida, el latido se queda y el operador ve que ahí se
cortó, que es justo lo que hay que ver.

El tablero da una unidad por cumplida solo con tres pruebas: su compuerta en
PASS (o, sin compuerta, su `NN-<id>.md`), `next_step` ya más allá de ella, y sus
artefactos y secciones en disco (`artifacts` y `sections` de cada unidad en
`src/morfeo/core/pipeline_units.py`). Un latido de una unidad ya cumplida, o con
más de 6 h, se muestra como obsoleto y no bloquea el botón «Ejecutar».

## Step sequence (post-intake)

| `next_step` | Unit | Gate | On PASS → next |
|-------------|------|------|----------------|
| `fase1a` | Early scoping (bibliógrafo MODE=scope, codebase-memory scoping, investigador early) | G1a | `fase1a_sgr` (flujo SGR) o `fase1b` (flujo base) |
| `fase1a_sgr` | Solo flujo SGR: causas directas en lenguaje MGA (`artefactos/arboles/causas_directas.md`), modo plantilla de IA aplicada (levantamiento de datos, plataforma y modelos, apropiación) o exploratorio; el flujo base la salta | G causas | `fase1b` |
| `fase1b` | Árbol de problemas (spec + `figura.py`) y árbol de objetivos (`arbol_objetivos.json`) con las reglas MGA, en ambos flujos + revisor | G1b | `fase1b_sgr` (flujo SGR) o `fase1c` (flujo base) |
| `fase1b_sgr` | Solo flujo SGR: alianza y territorio como datos (`artefactos/sgr/alianza.json`, `artefactos/sgr/territorio.json`): insumos-observador extrae las demandas territoriales textuales del TdR y los datos de la alianza, investigador liga cada demanda a causas y objetivos, `alianza_territorio_sgr.py check` limpio + revisor; el usuario la aprueba en la pestaña Alianza y territorio; el flujo base la salta | G territorio | `fase1c` |
| `fase1c` | SOTA corpus expansion + WRITE-REFS + vault codebase-memory once | G1c | `fase1` |
| `fase1` | MGA resumido (`artefactos/mga_resumido.md`) + §3 problema derivada de él + grant-flow-auditor + revisor | G1 | `fase2` |
| `fase2` | §4 SOTA + §5 hipótesis + grant-flow-auditor + spec del mapa SOTA (`figura.py`) + revisor | G2 | `fase3` |
| `fase3` | §2 justificación + grant-flow-auditor + revisor | G3 | `fase4` |
| `fase4` | §6–§7 objetivos + grant-flow-auditor + revisor | G4 | `fase4_sgr` (flujo SGR) o `fase5` (flujo base) |
| `fase4_sgr` | Solo flujo SGR: cadena de valor como datos (`artefactos/sgr/cadena_valor.json`): `cadena_valor_sgr.py init` desde el árbol de objetivos, investigador completa productos DNP y actividades, `check` limpio + revisor; el usuario la aprueba en la pestaña Cadena de valor; el flujo base la salta | G cadena | `fase5` |
| `fase5` | §8 marco + §9 equipo + grant-flow-auditor + revisor | G5 | `fase5_sgr` (flujo SGR) o `fase5_5` (flujo base) |
| `fase5_sgr` | Solo flujo SGR: productos, talento e indicadores como datos (`artefactos/sgr/productos.json`): investigador escribe los productos CTeI (mínimo de la convocatoria y adicionales con su categoría, ligados a los productos de la cadena de valor), la estrategia de divulgación (públicos, medios, productos, responsable, cronograma, costeada) y los indicadores de gestión (supervisión e informes técnico-financieros con periodicidad), redactor los perfiles del talento humano con los mínimos de la convocatoria, revisor-estilo-sgr sobre la introducción de la divulgación, `productos_sgr.py check` limpio, `productos_sgr.py render` (§36 y §37 nunca a mano) + revisor; el usuario lo aprueba en la pestaña Productos e indicadores; el flujo base la salta | G productos | `fase5_5` |
| `fase5_5` | §10 metodología + grant-flow-auditor + spec del diagrama (`figura.py`) + revisor | G5.5 | `fase5_5_sgr` (flujo SGR) o `fase6` (flujo base) |
| `fase5_5_sgr` | Solo flujo SGR: TRL y componentes transversales como datos (`artefactos/sgr/componentes.json`): investigador escribe la ruta y la verificación del TRL, la transferencia y el uso posterior, redactor las introducciones, la apropiación social con sus siete elementos, la sostenibilidad y las medidas diferenciales, revisor-estilo-sgr sobre las introducciones, `componentes_sgr.py check` limpio, `componentes_sgr.py render` (§31 a §35 nunca a mano) + revisor; el usuario lo aprueba en la pestaña TRL y componentes; el flujo base la salta | G componentes | `fase6` |
| `fase6` | §11 resultados + §12 ética + grant-flow-auditor (no own gate) | — | `fase6_3` (flujo SGR) o `fase6_4` (flujo base) |
| `fase6_3` | Solo flujo SGR: anexos 20, 21, 22 y 24 + grant-flow-auditor + revisor; el flujo base la salta | G6.3 | `fase6_4` |
| `fase6_4` | §13 presupuesto + revisor; flujo SGR: presupuestador escribe `artefactos/sgr/presupuesto.json`, `presupuesto_sgr.py check` limpio, `sync-cadena`, `cadena_valor_sgr.py check`, `presupuesto_sgr.py render` (§13 nunca a mano), ítems de transferencia, apropiación social y seguimiento con su `componente` y `componentes_sgr.py check` limpio, ítems de talento iguales al bloque de talento de `productos.json` y `productos_sgr.py check` limpio, `componentes_sgr.py render` y `productos_sgr.py render` tras `sync-cadena` si su archivo existe + revisor; el usuario lo aprueba en la pestaña Presupuesto y cronograma | G budget | `fase6_45` |
| `fase6_45` | §14 cronograma + §15 productos (xltabular) + §16 bib + grant-flow-auditor (no own gate); flujo SGR: investigador escribe `artefactos/sgr/hitos.json` (con los hitos de la ruta del TRL) y las etapas, `cronograma_sgr.py check` limpio y `cronograma_sgr.py render` (§14 nunca a mano); §15 lo genera `productos_sgr.py render` (nunca a mano) | — | `fase6_46` |
| `fase6_46` | §17 articulación con comunidades + §18 apropiación social + grant-flow-auditor + revisor; flujo SGR: redactor escribe solo §17 y §18 se renderiza con `componentes_sgr.py render` desde el bloque de apropiación social (nunca a mano) | G comunidades | `fase6_47` (flujo SGR) o `fase6_5` (flujo base) |
| `fase6_47` | Solo flujo SGR: anexos MGA 19, 23 y 25 (`guiaProyectosIA_Agente_Regalias.md`; 20, 21, 22 y 24 ya van en `fase6_3`), 26 a 28 renderizados con `alianza_territorio_sgr.py render`, 29 idoneidad y trayectoria y 30 fuentes de financiación renderizado con `presupuesto_sgr.py render` + revisor-redundancia + revisor; el flujo base la salta | G anexos | `fase6_5` |
| `fase6_5` | Front-matter (Resumen, Resumen ejecutivo, Palabras clave; sin sección cuerpo de título) + grant-flow-auditor + revisor | G front | `fase6_9_sgr` (flujo SGR) o `fase7` (flujo base) |
| `fase6_9_sgr` | Solo flujo SGR: requisitos habilitantes, licencias y anexos como datos (`artefactos/sgr/requisitos.json`): `requisitos_sgr.py init` (idempotente, nunca sobrescribe) desde los requisitos de la rúbrica de la convocatoria, investigador escribe el bloque de licencias y permisos, redactor su introducción, revisor-estilo-sgr sobre la introducción, el usuario marca cada requisito (estado, responsable, archivo) y declara las cifras de los anexos (SIGP, Anexo 1, Anexo 3, MGA Web) en la pestaña Requisitos y anexos, `requisitos_sgr.py check` limpio, `requisitos_sgr.py render` (§38 y §39 nunca a mano) + revisor; el usuario lo aprueba en la pestaña Requisitos y anexos; el flujo base la salta | G requisitos | `fase7` |
| `fase7` | Final audit + revisor-redundancia + assemble `main.tex` (\setcounter{section}{1}, xltabular, bibliografía limpia); flujo SGR: `requisitos_sgr.py check --final` limpio (un requisito aplicable que no esté `listo` es error), `check_run.py --final` exige §38 y §39, y juez-sgr asesor tras el ensamble (ver «Juez final») | G final | `done` |
| `done` | Pipeline complete | — | print `/compilar-pdf` |

**Flujo SGR: revisor de estilo en lugar del auditor.** Con `"flujo": "sgr"`,
cada fila que nombra `grant-flow-auditor` despacha `revisor-estilo-sgr` en su
lugar (mismo momento: antes del `revisor`). El flujo base sigue con
`grant-flow-auditor`. El inventario de `pipeline_units.py` aplica el mismo
reemplazo (`AGENT_REPLACEMENTS_FLUJO`) solo al flujo SGR.

**Idioma de redacción (`LANG`).** Cada fila despacha sus agentes con
`LANG=<es|en>` en el prompt (`python3 scripts/language.py run <RUN_ROOT>`; el
flujo SGR es siempre `es`). Con `en`, el auditor y los autores aplican
`estilo-natural-en` y `depuracion-redundancias-en` y el puntaje lo da
`scripts/estilo_en.py`; la regla completa está en `## Raíz de corrida` de
`propuesta.md`.

**Pre-intake units** (only in analizar / start of auto, not as `next_step` after
intake):

| Logical unit | Command | Sets after success |
|--------------|---------|-------------------|
| `fase0` | run-id, collision, insumos-observador, INTAKE, TDR/draft routing | (internal) |
| `g0_5` | Optional guide adjusted to TDR | `next_step: fase1a`, `intake_complete: true` |

## Juez final (asesor)

En el flujo SGR, la Fase 7 termina con un paso del agente `juez-sgr`, después
del ensamble, la compilación y la pasada de pixelshot. Estima el puntaje con la
rúbrica de la convocatoria (`scripts/juez_sgr.py preparar` y `calificar`) y deja
la ronda en `artefactos/juez/`. El resultado se presenta en la compuerta G7 con
el total y las acciones prioritarias, pero nunca cambia el veredicto PASS/FAIL
del `revisor` ni bloquea el cierre; si falla, se registra la razón y la unidad
se cierra igual. No es una unidad propia ni un `next_step`: `/propuesta-juez`
lo corre en cualquier momento. La auditoría final del `revisor` lee las
alertas `error` abiertas de `artefactos/juez/evaluacion.json` cuando existe.

En el flujo `base`, el mismo paso lo hace el agente `juez-final` con
`/propuesta-juez-final` y su registro es `artefactos/juez/final.json`; en el flujo
`tesis` corre en la fase T10. En los tres flujos es asesor.

## Stepped vs auto

| Mode | Behavior |
|------|----------|
| **stepped** | `/propuesta-continuar` runs **exactly one** row from the table, then stops and prints the next command |
| **auto** | Loop all rows in one session; stop only at gates that already require user approval |

Units without a formal gate (`fase6`, `fase6_45`) still **stop once** in
stepped mode after the unit finishes, so the operator always re-invokes
`/propuesta-continuar` deliberately.

## Recipe authority

For each unit id, execute the matching **Fase …** block in the fragment
that the `## Pipeline` index of `.pi/prompts/propuesta.md` names for it
(same content as the historical `propuesta.md` pipeline). Do not invent
alternate Task graphs.

**Diagram building is deterministic.** The three figure loops (Fases 1, 2 and
5.5) are defined once in the **"Bucle de figuras (canónico)"** fragment,
`.pi/prompts/_propuesta-figuras.md`, and referenced from each phase; never re-implement them per
phase. Their geometry comes from `scripts/render_tikz.py` (spec JSON → `.tex`),
not from a model drawing LaTeX, and the whole render + compile + autofix +
audit sequence is one command:

```bash
python3 scripts/figura.py <name> --spec specs/<name>.spec.json
```

`<name>` is `arbol_problemas`, `estado_arte` or `metodologico`. The command
exits non-zero if the sequence exceeds its 180 s budget, so a figure can never
silently exceed the 3-minute ceiling.

## Standardized Next Steps Output Banner (`## 🎯 NEXT STEPS`)

Every proposal command and agent execution phase MUST append a standardized `## 🎯 NEXT STEPS` block at the end of its response report.

Format:
```markdown
## 🎯 NEXT STEPS
- **Phase Completed**: [Phase / Step Name]
- **Files Modified**: `redaccion/...`, `artefactos/...`, `grafos/...`
- **Action Required**: Review changes or provide gate approval
- **Next Command**: `/propuesta-continuar` (or compilation instructions if done)
```


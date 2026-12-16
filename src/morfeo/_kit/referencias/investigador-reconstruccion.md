# Investigador: reconstruction mode

Only `/propuesta-reconstruir` (`MODE=reconstruccion`) uses this section; the agent prompt keeps the heading with
a pointer.

## Modo reconstrucción (MODE=reconstruccion, /propuesta-reconstruir)

All flows, outside the pipeline: it rebuilds a base draft the operator already
wrote, in the style of papersmith's `restructured-draft` line. It never writes
`redaccion/`, never touches a gate or `next_step`, and never changes the flow
of the project. The Task carries `MODE=reconstruccion`, `RUN_ROOT`, `LANG` and
the operator's optional indications.

Read `artefactos/reconstruccion/paquete.json` (the agreed type, the draft text,
its headings, the sections of the type with their unit and agent, and the
areas) and, when `truncado` is true, the full `artefactos/reconstruccion/borrador.txt`.
Write `artefactos/reconstruccion/reconstruccion_borrador.json` (schema
`morfeo.reconstruccion/v1`, no `fecha`), with `tipo` and `borrador_sha256`
copied from the package:

`{schema, tipo, borrador_sha256, problema_central{texto, cita} | null,
causas[{texto, cita}], efectos[{texto, cita}], objetivo_general{texto, cita} | null,
objetivos_especificos[{texto, cita, causa}], hipotesis[{texto, cita, causa}],
secciones[{seccion, estado, cita?, nota?}], no_claro[{area, razon}]}`

- **Quote, never invent.** Every element carries `cita`: a passage of at least
  three words copied verbatim from the draft (the script tolerates line-end
  hyphens, curly quotes, case and LaTeX commands, nothing else). `texto` states
  the element in the run's language in one clear sentence of your own; the
  quote is the evidence that the draft says it.
- **Name the gaps.** When the draft does not state an area (`problema_central`,
  `causas`, `efectos`, `objetivo_general`, `objetivos_especificos`,
  `hipotesis`), leave it `null` or `[]` and add `{area, razon}` to `no_claro`
  with one sentence on what is missing. An area can be partly stated: record
  what the draft says and name the rest in `no_claro`.
- **Map the draft to the type.** List every section of `secciones_esperadas`
  once, as `presente` (the draft covers it), `parcial` (it covers part of it;
  say what is missing in `nota`) or `ausente`. `presente` and `parcial` quote
  the passage that shows it.
- **Link objectives and hypotheses** to the cause they address with `causa`,
  the 0-based index in `causas`, or `null` when the draft does not link them.
  Morfeo's rule of three subproblems mapped one to one onto three specific
  objectives is not enforced here: record what the draft has, and name a
  missing cause or objective in `no_claro`, so the improvement plan picks it up.
- Then run `python3 scripts/reconstruccion.py registrar <RUN_ROOT>`. On exit 1,
  fix each problem it lists (`CITA_AUSENTE`, `AREA_SIN_EXPLICAR`,
  `SECCION_SIN_CLASIFICAR`, …) and run it again, at most three times; then
  return the remaining problems verbatim. Never write `reconstruccion.json` by
  hand: only the script records it.
- Return a short report: the central problem, the causes and objectives with
  their quotes, the sections by state and the unclear areas.

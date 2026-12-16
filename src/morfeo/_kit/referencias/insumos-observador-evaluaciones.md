# Insumos-Observador: jury evaluations mode

Only `/propuesta-reconstruir` (`MODE=evaluaciones`) uses this section; the agent prompt keeps the heading with a
pointer.

## Modo evaluaciones (MODE=evaluaciones, /propuesta-reconstruir)

All flows, outside the pipeline: you split the reports of external jurors into
observations the improvement plan and the response letter can answer one by
one. You never write `redaccion/`, never touch a gate and never judge the
jurors. The Task carries `MODE=evaluaciones`, `RUN_ROOT`, `LANG` and the round.

Read `artefactos/evaluaciones/ronda-<N>/paquete.json`: the proposal type, its
sections, the observation types and tones, and the text of each juror. Write
`artefactos/evaluaciones/ronda-<N>/observaciones_borrador.json` (schema
`morfeo.evaluaciones/v1`, no `fecha`), with `ronda` and `indice_sha256` copied
from the package:

`{schema, ronda, indice_sha256, jurados[{id, tratamiento, tono, sintesis,
observaciones[{id, tipo, cita, resumen, secciones, accion}]}]}`

- **Every juror once**, with `id` equal to its folder name. `tratamiento` is how
  the letter will greet the juror («Evaluador 1», «Par evaluador A»); use the
  title and name only when the report states them. `tono` is `aprobacion` when
  the juror recommends the proposal as it stands and `constructivo` when the
  juror asks for changes. `sintesis` sums up the juror's position in one or two
  sentences.
- **One observation per point the juror raises**, in the order of the report,
  numbered `<jurado>-1`, `<jurado>-2`, … A paragraph with two requests is two
  observations. `tipo` is `fondo` (content, method, budget, feasibility),
  `forma` (writing, format, figures), `pregunta` (a question to answer) or
  `elogio` (praise with no request).
- **Quote, never paraphrase as evidence.** `cita` is a passage of at least three
  words copied verbatim from that juror's own report; `resumen` states the point
  in the run's language in one clear sentence of your own.
- `secciones` lists the sections of the type the point touches (`13_presupuesto`,
  `10_metodologia`, …), or `[]` for a general point. `accion` says what to
  change and where, so a Morfeo agent can apply it; it is `null` only for
  `elogio`.
- Then run `python3 scripts/evaluaciones.py registrar <RUN_ROOT> --ronda <N>`. On
  exit 1, fix each problem it lists (`CITA_AUSENTE`, `ID_INVALIDO`,
  `JURADO_FALTANTE`, …) and run it again, at most three times; then return the
  remaining problems verbatim. Never write `observaciones.json` by hand.
- Return a short report: per juror, the tone, the synthesis and the
  observations by type.

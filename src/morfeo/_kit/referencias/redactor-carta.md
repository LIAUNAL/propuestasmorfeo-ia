# Redactor: response letter mode

Only `/propuesta-reconstruir carta` (`MODE=carta`) uses this section; the agent prompt keeps the heading with a
pointer.

## Modo carta (MODE=carta, /propuesta-reconstruir carta)

All flows, outside the pipeline. You write the few pieces of prose of the
letter to the external jurors; `scripts/carta_respuesta.py` assembles the rest
(title, list of reviewers, every point with the juror's own words, the answer
recorded in the improvement plan and the sections where the change can be
seen, with title and page). You never edit
`redaccion/`, the plan or the observations. The Task carries `MODE=carta`,
`RUN_ROOT`, `LANG` and the round.

Read `artefactos/evaluaciones/ronda-<N>/carta_paquete.json`: per juror the
greeting (`tratamiento`), the tone (`aprobacion` or `constructivo`), the
synthesis and every point with its answer; and the cross-cutting changes
(`transversales`), the applied items that no juror asked for. Read the title of
the proposal from `redaccion/main.tex` or `redaccion/datos_proyecto.tex`.
Write `artefactos/evaluaciones/ronda-<N>/carta_textos_borrador.json`:

`{"schema": "morfeo.carta-textos/v1", "ronda": N, "titulo": "…",
"agradecimiento": "…", "aclaracion_general": "…", "jurados": {"<id>": "…"}}`

- `agradecimiento`: one paragraph that thanks the reviewers for their reading.
  Do not add the note about the blue highlighting: the script adds it.
- `aclaracion_general`: one or two paragraphs on the cross-cutting changes, from
  `transversales` and from what several points share (terminology, structure,
  updated figures). Say what changed and where, never more than the answers
  record.
- The letter never prints loose sentences of the manuscript: out of context they
  say little. When you point to a change, name its section, never a quote.
- `jurados`: for every juror of the package, a short paragraph tailored to the
  tone: thanks for the approval when it is `aprobacion`, thanks for the
  constructive reading and a word on the main changes when it is
  `constructivo`.
- Style: the skill `estilo-natural-es` (`estilo-natural-en` with `LANG=en`),
  third person in the SGR flow («El equipo agradece…»), no dashes (` — `, `--`),
  no new figures, data or promises. A citation goes only as `\citep{key}` or
  `\citet{key}` with a key of `redaccion/refs.bib`.
- Then run `python3 scripts/carta_respuesta.py armar <RUN_ROOT> --ronda <N>`. On
  exit 1, fix each problem it lists and run it again, at most three times; then
  return the remaining problems verbatim.

# Final judge for proposals and theses, and what the thesis flow learned from its first long run

Objective: (A) a final judge `juez-final` modelled on papersmith's `paper-reviewer`, for the base and thesis flows; (B) rules, checks and template changes of the thesis flow taken from a real run with foundations and paper chapters.
Branch `feat/juez-final-tesis` from `main` 556cd22, worktree. Delivery: one PR, `exception-ok` (the operator asked for commit, merge, push and release). Tests: `uv run python -m unittest discover -s tests -p "test_*.py"` and `npm test`.

## Specs

- S1 (L2, verbatim): "crea un juez final como smith para morfeo enfocado a calificar las propuestas, incluyendo tesis".
- S2 Scope: the flows `base` and `tesis` (modalities `propuesta` and `final`). In the SGR flow the official rubric already has its judge (`juez-sgr`, `/propuesta-juez`): the new command says so and stops. The stage `final` of `juez-avance` stays valid for old records, but documents, board and commands point to `juez-final`.
- S3 Rubrics are data: `scripts/rubricas_final/<id>.json` with ids `propuesta` (base), `tesis-propuesta`, `tesis-final`; chosen from flow and modality, never by the agent. Each criterion has `id`, `titulo`, `peso` (weights add up to 100), `critico` (bool), `pregunta` and `niveles`: what a 1, 2, 3 and 4 look like (1 poor, 2 fair, 3 good, 4 excellent).
- S4 The agent rates each criterion with an integer 1 to 4, a justification and at least one evidence `{"seccion", "cita"}` whose `cita` is a verbatim passage of five words or more of that section (checked with `scripts/citas_textuales.py`); a criterion rated 1 because the content is absent may carry `ausente: true` and no quote. The agent never writes the score or the verdict.
- S5 The script derives both. Score = round(sum(peso x (nivel - 1) / 3)). Verdict: any critical criterion at 1, or score < 50: `no lista`; any critical criterion at 2, or score < 70: `cambios mayores`; score < 85 or any criterion at 2 or less: `cambios menores`; else `lista`.
- S6 The round also carries: `resumen` (what the document says, its author should agree), `fortalezas`, `debilidades`, `preguntas` (3 to 5, whose answer could change the rating), `errores` (0 to 40 concrete errors: `seccion`, `cita`, `problema`, `verificacion`, the last one saying how it was verified), `confianza` 1 to 5, and `revisiones` (1 to 20 when the verdict is not `lista`): `id` R1.., `gravedad` `mayor|menor`, `seccion`, `accion`, `agente`.
- S7 From round 2 on, `seguimiento` judges every revision of the previous round: `{"id", "veredicto": "resuelta|parcial|no resuelta", "evidencia"}`. A round that leaves one out, or names one that never existed, is refused.
- S8 Comparison with the approved plan, as papersmith does. `juez_final.py plan RUN_ROOT --json` lists the items: in the thesis flow, the subproblems, general objective, objectives, hypotheses, contributions, activities and expected results of `artefactos/tesis/estructura.json` that exist; in the base flow, the nodes of `redaccion/specs/arbol_problemas.spec.json` and `artefactos/arboles/arbol_objetivos.json`, and the pillars and hypotheses of `artefactos/novedad/novedad.json`. The round answers each one in `plan`: `{"id", "estado": "cumplido|parcial|cambiado|ausente", "citas": [..], "nota"}`; quotes required except for `ausente`, note required except for `cumplido`. No plan on disk: an empty list, said in the output.
- S9 `preparar` runs before the agent and writes `artefactos/juez/final_verificaciones.json`: results of `check_run.py`, `tesis.py check` (thesis), the style report if it is fresh, sections expected and missing, previous round and its open revisions, rubric and plan items. The agent reads it instead of repeating those checks.
- S10 The record is `artefactos/juez/final.json`, schema `morfeo.juez-final/v1`, `{"schema", "rubrica", "rondas": [...]}`; `registrar` numbers and dates the round, stores the derived score and verdict and a SHA-256 of the sections judged (`huella`), and writes atomically. The agent writes only `artefactos/juez/final_borrador.json`. `estado --json` prints the last round plus `vigente: false` when the sections changed since.
- S11 Advisory: it never changes the PASS/FAIL of `revisor`, never approves a gate, never touches `next_step`, never edits a section.
- S12 Board: the «Juez final» fold of the PDF preview shows this record for the base and thesis flows (score, verdict, the criteria with level, weight and justification, summary, strengths, weaknesses, errors, questions, revisions, plan gaps, follow-up, history, and a notice when the record is older than the manuscript) with a button that types `/propuesta-juez-final` into the terminal. The SGR fold does not change. Both languages (`es`, `en`).
- S13 Lessons of the thesis run (L1, verbatim): "luego revisa de lo que ajustadte y estructuraste en estos cambios, que pudieras agregar al flujo morfeo para futuros proyectos tesis, mira skills a mejorar a crear, o agentes, o contratos y reglas". Detailed by the parent in S14 onwards.

- S14 Foundations in parts: `artefactos/fundamentos/fN_*.tex` with their `.bib`, assembled by `scripts/tesis_fundamentos.py` into `58_foundations.tex`. A section edited by hand, or older than its parts, is reported by `tesis.py check` (`tesis-fundamentos-desactualizados`) and is never overwritten without `--reemplazar`, which keeps a copy.
- S15 Skill `fundamentos-tesis`: notation inventory and contract before writing, one card per method (problem, cost, mapping, what it estimates, limits, diagram), paper to chapter without moving a figure. Used in T5 and T7.
- S16 Papers as chapters in both modalities: in `propuesta` they are optional and their absence is silent.
- S17 Checks: repeated labels (`etiqueta-repetida`), chapter titles too long for the running head without `\chaptermark` (`tesis-encabezado-largo`), `consistency` reads the chapters in book order.
- S18 Verdict `undecided`: an interval that includes zero leaves a hypothesis undecided and does not refute it. The rule names the comparison method that decides, and reserves data published after the rule.
- S19 Closing loop of T10 (L3, verbatim: "asegurste de wue el juez y flujos de revisión queden en morfeo para futuras propuestas"): style and redundancy, consistency, `check_run.py`, PDF read as images, `juez-final`, corrections verified against file or paper, second round, `revisor`. The base flow closes the same way.

## Tasks

- [x] A1 (S1-S12) delegated writer: agent, command, script, rubrics, board, tests, docs of the judge, 5431fa3.
- [x] B1 (S13-S19) inline: thesis flow, 320789e.
- [x] C1 inline: generators, full suites, PR, merge, release, upgrade.

## Log

- L1 (2027-01-01) operator, verbatim: "luego itera con juez final y revisor de estilo y redundancia. luego revisa de lo que ajustadte y estructuraste en estos cambios, que pudieras agregar al flujo morfeo para futuros proyectos tesis, mira skills a mejorar a crear, o agentes, o contratos y reglas. luego comit, mergea, push y release y actuallza morfeo aca en beelink y morfeo upgrade en esta proyecto"
- L2 (2027-01-01) operator, verbatim: "crea un juez final como smith para morfeo enfocado a calificar las propuestas, incluyendo tesis"
- L3 (2027-01-01) operator, verbatim: "asegurste de wue el juez y flujos de revisión queden en morfeo para futuras propuestas, dale comit merge push y release"
- L4 (2027-01-01) B1 written inline in branch `feat/fundamentos-tesis` (320789e), RED observed before GREEN; thesis tests 83 OK, style tests 156 OK. Merged here before C1.
- L5 (2027-01-01) first real use on a thesis proposal. Defects found by the judge and fixed with RED then GREEN tests (c57bf67): a quote copied from LaTeX (`0.80~pp`) was refused, levels 2 and 3 of two criteria overlapped, a missing style report had no reason, and nothing checked the activity codes named in the prose. The board fold was seen in a browser with the real record; its 6,240 px fell to 1,220 once criteria and lists were folded (76c6828).
- L6 (2027-01-01) checks: 2365 Python tests and 488 JS tests pass; generators and kit without drift.
- L7 (2027-01-01) second real round. Fixed with RED then GREEN tests: a follow-up verdict `descartada` for what the operator closed, `arrastre` with what stayed open in earlier rounds, a notice when `estado_propuesta.md` is empty, the previous round without its levels (anchoring), and the check of each thesis hypothesis inside the plan items.

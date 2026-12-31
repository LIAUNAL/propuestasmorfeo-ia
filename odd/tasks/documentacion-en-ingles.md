# GitHub documentation in English

Objective: everything GitHub shows a reader of this repository is in English; the guide and the dashboard keep a language selector. Branch `docs/github-en-ingles`. Delivery: `ask-on-risk`, merged to `main`. Checks: `tests/test_docs_current.py`, `tests/test_token_budget.py`, `tests/test_flow_diagrams.py`, full `pytest`.

## Specs

- S1. "revisa tambien que todo readme y documentacion de papersmit y morfeo esten en ingles en github"
- S2. "la guia y el ui si pueden tener selector de idioma pero por defecto los readme y lo que se presentan desde github en ambos proyectos debe estar en ingles"
- Rule R1 (translation): complete and faithful. No section, row, option, number, path, command, link or badge is dropped, added or changed. Commands, file and folder names, agent, skill and flag names, JSON keys and literal program output stay as they are; literal Spanish output is quoted and, where it helps, explained in English. Plain professional English, short sentences, no em dashes as brackets.
- Rule R2 (terms): compuerta = gate; corrida = run; tablero = board; convocatoria = funding call; TDR = terms of reference (TDR); insumos = inputs (the folder stays `insumos/`); redacción = writing (the folder stays `redaccion/`); Sistema General de Regalías (SGR) = Colombia's General Royalties System (SGR); revisor = reviewer; juez de avance = progress judge; juez final = final judge; árbol de problemas / objetivos = problem / objective tree; propuesta = proposal; tesis = thesis; anteproyecto = thesis proposal; asesor (non-binding) = advisory. Panel, tab and button names: the English label of `src/morfeo/dashboard/static/i18n/en/*.js` for the same key.
- Assumption A1: `AGENTS.md`, `guia*_Agente*.md`, `prompt_plantilla.md`, `docs/sgr/patrones_redaccion_sgr.md` and `.claude/` are instructions and data the agents and scripts read, not documentation; they stay as they are.
- Assumption A2: published releases and history are not rewritten.

## Tasks

- [x] T1 (S1, R1, R2) `README.md`, `docs/github-token.md`, `docs/assets/github-token.svg`. Route: delegated (parallel units).
- [x] T2 (S1, R1, R2) `docs/marco-cli.md`, `docs/usage-modes.md`. Route: delegated (parallel units).
- [x] T3 (S1, R1, R2) `docs/operacion-pipeline.md`, `docs/pipeline-flow.{md,mmd,svg}`. Route: delegated (parallel units).
- [x] T4 (S1, S2) English flow diagrams for GitHub and for the board in English; the Spanish ones stay. Route: delegated (parallel units).
- [ ] T5 (S1) Tests, links and repository description. Route: inline.

## Log

- L1 (2026-12-31), original request, verbatim: "revisa tambien que todo readme y documentacion de papersmit y morfeo esten en ingles en github, la guia y el ui si pueden tener selector de idioma pero por defecto los readme y lo que se presentan desde github en ambos proyectos debe estar en ingles"
- 2026-12-31, evidence: the structure of each document (headings, rows, items, fences, links) matches the Spanish one. The board asked for the flow through `setAttribute`, which skips the language of the runtime, so the diagram stayed in Spanish with the board in English: RED in `tests/js/lazy.frames.test.mjs`, fixed in `applyThemeChrome`. New tests keep the documents in English and their local links valid.
- 2026-12-31, scope: also `REQUIREMENTS.md` (three Spanish remnants) and the description in `package.json`. The kit copy was rebuilt with `scripts/build-kit.py`.

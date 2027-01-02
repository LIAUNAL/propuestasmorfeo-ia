# How a thesis reads: what the thesis flow learned from the last review rounds of a real run

Objective: turn the corrections an operator had to ask for by hand into rules, a skill and checks of the thesis flow.
Branch `feat/lectura-tesis` from `main` aea2ab0, worktree. Delivery: one PR, `exception-ok` (the operator asked for commit, merge, push and release). Tests: `uv run python -m unittest discover -s tests -p "test_*.py"` and `npm test`.

## Specs

- S1 Domain concepts are shown on the data of the thesis, with the symbols of their equations, and every cost, measure and statistical test a chapter uses has its concept, benefit, advice and use (guide §4.2, skill `fundamentos-tesis`). Check: `tesis-medida-sin-fundamento`.
- S2 §4.1 shows the data: real examples with dated events, a map of the places with the reason for each choice, a table of the documents used for contrast, and the quality problems found in each dataset.
- S3 Chapters, discussion, limitations and conclusions are running prose, with no titles inside paragraphs. Check: `tesis-titulo-en-parrafo`.
- S4 Very short subsections are merged and keep their label; the headings the guide asks for stay. Checks: `tesis-apartado-corto`, `tesis-encabezados-seguidos`, `tesis-remision-propia`. New skill `lectura-tesis`.
- S5 `tesis.py comparar <RUN_ROOT> <copy>` proves that a restructuring lost no figure, citation or label, even when a sentence moves to another file.
- S6 Declaration on the use of AI (`65_ai_declaration.tex`), last text before the references; what it says about people is confirmed by them. Check, only with `--final`: `tesis-sin-declaracion-ia`.
- S7 Agreed length as data (`limites`), measured on the numbered pages of the last compilation: `tesis-extension`. Text printed off the sheet: `tesis-texto-fuera-de-pagina`, an error with `--final`.
- S8 Template: optional `\NotaPortada` on one line, optional conclusions in the proposal modality.
- S9 Reading findings are warnings. They never block a gate by themselves, except text printed off the sheet.

## Tasks

- [x] T1 Checks and `comparar` (S1, S3 to S7), inline, `scripts/tesis_lectura.py`, `tests/test_tesis_lectura.py`
- [x] T2 Guide, recipes, skills and agents (S1 to S4, S6), inline
- [x] T3 Template (S6 to S8), inline, compiled in `tests/test_tesis_script.py`
- [x] T4 Ports, kit, docs and version, inline

## Log

- L1 (2027-01-01) Request: explore and implement, in the thesis flow, improvements taken from the illustrative figures of the preliminaries and datasets, the grouping of subsections, and the discussion and limitations in running prose, with skills, agents or contracts; commit, merge, push, release and upgrade.
- L2 (2027-01-01) Calibration on a real thesis of 167 numbered pages. On the copy made before the corrections, the checks name the titles inside paragraphs, the headings in a row and the tests without foundations that the operator had pointed out. On the corrected copy they found three leftovers that three reviewers had not all seen: two lists used as prose, four run-in titles and a paired t test that decided a margin and was never defined.
- L3 (2027-01-01) The final judge found about 215 pt of text below the sheet: a `xltabular` shared the page with a float. LaTeX only wrote an overfull vbox in the log, hence `tesis-texto-fuera-de-pagina`.

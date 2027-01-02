# Two paths in the interactive guide

Objective: the reader of `docs/guia` chooses an applied-AI research project or a postgraduate thesis, and each path ends with the steps to publish the project's page. Branch `docs/guia-dos-flujos`. Delivery: `single-pr`. Checks: `tests/test_guia_page.py`, full Python suite, `npm test`, a Playwright walk of every step.

## Specs

- S1. "actualiza la guia interactiva de morfeo, permitiendo elegir flujo proyecto investigación ia aplicada (el que ya esta) o tesis posgrado"
- S2. "incluye entonces en la guia el flujo tesis posgrado, dejando los mismos pasos base de configuración instalacion etc y usando como ejemllo esta tesis"
- S3. "para el obj 4 simula como si el proyecto paper smith ya existiera"
- S4. "incluye tambien en la guia interactiva el paso para construir y compartir github pages del proyecto (en cada uko de los flujos proyecto ia aplicada o tesis posgrado"
- Assumption A1: the thesis is the one on unemployment forecasting, captured from isolated copies; the originals were never written.
- Assumption A2: the page shows no name of a juror, advisor or author outside published references, and no evaluation of a juror.
- Assumption A3: in the simulation no result of the fourth paper appears: its text says it is simulated and H4 stays `undecided`.

## Tasks

- [x] T1 (S2, S3) Captures of the thesis board in both languages, from four copies. Route: inline.
- [x] T2 (S1) Path selector, `?flow=thesis`, memory of the choice, practice terminal, gates and panels by path. Route: inline.
- [x] T3 (S2, S3) Thesis walk in both languages. Route: inline.
- [x] T4 (S4) Chapter "Publish its page" in each path and `docs/github-pages.md`. Route: inline.
- [x] T5 Tests, walk of every step, README and docs. Route: inline. Risk: none (documentation page; no code of the kit changes).

## Log

- L1 (2027-01-01), original request, verbatim: "despues de wue termine la actualización de morfeo, actualiza la guia interactiva de morfeo, permitiendo elegir flujo proyecto investigación ia aplicada (el que ya esta) o tesis posgrado. incluye entonces en la guia el flujo tesis posgrado, dejando los mismos pasos base de configuración instalacion etc y usando como ejemllo esta tesis. para el obj 4 simula como si el proyecto paper smith ya existiera. incluye tambien en la guia interactiva el paso para construir y compartir github pages del proyecto (en cada uko de los flujos proyecto ia aplicada o tesis posgrado"
- Decision: a chapter without `flow` belongs to both paths (terminal, installation, GitHub). Creating the project and opening the board differ by path, because the command, the files and the panels differ.
- Decision: the thesis is walked first as a proposal, to its audit, and then changes to `final`, which is the order the example follows.
- Evidence: the lines printed by `tesis.py vincular`, `confirmar`, `modalidad` and `importar` come from running them on a copy with a simulated paper.
- Evidence: the GitHub Pages steps follow GitHub's documentation, cited in `docs/github-pages.md`; the `{owner}/{repo}` query was run on the public page of the example.
- Finding, not changed here: in `final` mode `tesis.py check` reads the coordinates of TikZ drawings inside a chapter as numbers foreign to the paper, and the board keeps phase T9 open without a dedication and acknowledgements, although its recipe treats both as optional.

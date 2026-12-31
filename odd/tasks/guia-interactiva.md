# Guía interactiva de Morfeo

Objective: one interactive Spanish page, the Morfeo counterpart of `papersmith-ai/docs/guia`, that takes a new user from an empty terminal to a compiled proposal. Branch `docs/guia-interactiva`. Delivery: `ask-on-risk`. Checks: `tests/test_guia_page.py`, full `pytest`, a Playwright walk of every step.

## Specs

- S1. "revis la pagina interactiha que acabamos de crear para papersmith. con la misma idea base ... construye una igual para este proyecto"
- S2. "incluebdo estilos y logos de morfeo"
- S3. "usa como proyecto base el de ecosistema de agentes"
- Assumption A1: the base project is `propuesta_hermes_Agentes`, run `2026-11-hermes-agentes-ia` ("Ecosistema de agentes autónomos de IA…"), captured from an isolated copy; the original is never written.
- Assumption A2: the page is in Spanish, like its model. Publishing (push, PR, GitHub Pages) was not requested and stays the user's decision.
- Assumption A3: names, identity numbers, e-mail addresses and home paths are hidden in the captures.

## Tasks

- [x] T1 (S3) Isolated copy, capture script, shots and marks. Route: inline. Commit 8fac4a7.
- [x] T2 (S1, S2) `docs/guia/index.html` with the Morfeo palette, logos and texts. Route: inline. Commit 4a0d70b.
- [x] T3 (S1) Page test and README link. Route: inline. Risk: none (no deploy workflow, see Log).
- [x] T4 (S1, S2) Style pass, Playwright walk on desktop and phone. Route: inline.

## Log

- L1 (2026-12-30), original request, verbatim: "revis la pagina interactiha que acabamos de crear para papersmith. con la misma idea base, incluebdo estilos y logos de morfeo, construye una igual para este proyecto, usa como proyecto base el de ecosistema de agentes"
- 2026-12-30, evidence: 50 captures and 2 loops from Morfeo 0.14.1 on isolated copies; people's names blurred, amounts of money, e-mails and home paths rewritten. The novelty panel and both judge scores (70 and 72) come from the real agents, run on the copy.
- 2026-12-30, decision: no Pages workflow. Merging one would start publishing an unsubmitted proposal, which nobody asked for. If the user decides to publish, copy `papersmith-ai/.github/workflows/pages.yml` unchanged.
- 2026-12-30, checks: `tests/test_guia_page.py` 11 tests OK; the other 110 modules OK with `PYTHONPATH=src`; walk of the 109 steps at 1440, 1100 (light), 844x390, 390, 320 and 2560 px with no overflow, console error or external request; `scripts/estilo_es.py` index 97/100.
- 2026-12-30, native assessment of both commits: medium, `under_budget`, no review due.

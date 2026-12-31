# Morfeo interactive guide

Objective: one interactive page, in English by default and in Spanish on request (S8), the Morfeo counterpart of `papersmith-ai/docs/guia`, that takes a new user from an empty terminal to a compiled proposal. Branch `docs/guia-interactiva`. Delivery: `ask-on-risk`. Checks: `tests/test_guia_page.py`, full `pytest`, a Playwright walk of every step.

## Specs

- S1. "revis la pagina interactiha que acabamos de crear para papersmith. con la misma idea base ... construye una igual para este proyecto"
- S2. "incluebdo estilos y logos de morfeo"
- S3. "usa como proyecto base el de ecosistema de agentes"
- Assumption A1: the base project is `propuesta_hermes_Agentes`, run `2026-11-hermes-agentes-ia` ("Ecosistema de agentes autónomos de IA…"), captured from an isolated copy; the original is never written.
- Assumption A2 (replaced by S8): the page is in Spanish, like its model. Publishing was authorized on 2026-12-30 (L2).
- Assumption A3: names, identity numbers, e-mail addresses and home paths are hidden in the captures.
- S4. "dejala en main, mergea y borra ramas. revisa responsive para disintas resoluciones y oara moviles. usa playwrith para verificar"
- S5. "revisa bien, hicimos una ofina interactiva y la lanzamos como github pages en smith. mira en engram y en ese proyecto papersmth, los rwquisitos, herramientas, estilos etc"
- S6. "puedes incluir como uno de los pasos con pantallazos de mi github, como y en donde se pide el token access clasico, que permisos se sugiere activar y como se conecta con codigo de temeinal, todo de forma interactiva como un paso justo despues de instalar lo que se requiere para trabajar cob morfeo"
- S7. "uego actualiza readme y docuementacion del proyecto y github para incluir el link y relacin con la pagina explicativa de github pages"
- S8. "si, ponle el mismo selector a la guía de morfeo", said of the selector of the Smith guide, which was asked for as: "ajusta la guía interactiva para que se muestre en español en inglés, por defecto pon ingles y el usuario podra pasarla a español como con el selector de idioma del tablero"
- Assumption A4: the terminal messages of the `morfeo` command stay in Spanish in the English page, because the program prints them so; the captions explain them. The example proposal is in Spanish, and the first step says it.

## Tasks

- [x] T1 (S3) Isolated copy, capture script, shots and marks. Route: inline. Commit 8fac4a7.
- [x] T2 (S1, S2) `docs/guia/index.html` with the Morfeo palette, logos and texts. Route: inline. Commit 4a0d70b.
- [x] T3 (S1) Page test and README link. Route: inline. Risk: none (the deploy workflow is T5).
- [x] T4 (S1, S2) Style pass, Playwright walk on desktop and phone. Route: inline.
- [x] T5 (S4, S5) Responsive check, Pages workflow and publication. Route: inline. Risk: item 5 (deploy workflow).
- [x] T6 (S6) Chapter "Conectar GitHub" after "Instalar Morfeo": classic token, scopes and `gh auth login`. Route: inline. Risk: none.
- [x] T7 (S7) README section, links in `docs/`, package metadata and repository website. Route: inline. Risk: none.
- [x] T8 (S8) English texts, board captures in English and the board's own EN/ES selector. Route: inline. Risk: none.

## Log

- L1 (2026-12-30), original request, verbatim: "revis la pagina interactiha que acabamos de crear para papersmith. con la misma idea base, incluebdo estilos y logos de morfeo, construye una igual para este proyecto, usa como proyecto base el de ecosistema de agentes"
- 2026-12-30, evidence: 50 captures and 2 loops from Morfeo 0.14.1 on isolated copies; people's names blurred, amounts of money, e-mails and home paths rewritten. The novelty panel and both judge scores (70 and 72) come from the real agents, run on the copy.
- 2026-12-30, decision: no Pages workflow. Merging one would start publishing an unsubmitted proposal, which nobody asked for. If the user decides to publish, copy `papersmith-ai/.github/workflows/pages.yml` unchanged.
- 2026-12-30, checks: `tests/test_guia_page.py` 11 tests OK; the other 110 modules OK with `PYTHONPATH=src`; walk of the 109 steps at 1440, 1100 (light), 844x390, 390, 320 and 2560 px with no overflow, console error or external request; `scripts/estilo_es.py` index 97/100.
- 2026-12-30, native assessment of both commits: medium, `under_budget`, no review due.
- L2 (2026-12-30), user, verbatim: S4 and then S5. Asked whether to publish the example proposal as a web page as well, the user chose "Main y GitHub Pages". This replaces the earlier decision of no Pages workflow; the file is the one of papersmith-ai, unchanged.
- 2026-12-30, responsive: the 109 steps and the 11 panels at twelve sizes from 320x568 to 2560x1440, with touch emulation up to 1024 px: no horizontal overflow, console error, broken image or external request. Fixed: options such as `--sgr` broken between their hyphens on phones, the section menu cut at 320 px, and the last line of the idea typed over the capture (step `insumos-3`), hidden at every size.
- 2026-12-30, privacy: all the captures and frames of both clips were inspected; no team name, amount, e-mail or path is legible.
- L3 (2026-12-30), user, verbatim: S6. No connected browser was signed in as amalvarezme, so the user was asked and chose "Usa pantallas recreadas": the screens are drawn by `docs/guia/github-screens.mjs`, carry the word "Recreación", and no account was opened and no token created.
- 2026-12-30, evidence: the prompts come from a real `gh auth login` in an isolated configuration, which asks for `repo`, `read:org` and `workflow`; the click path and the scope meanings come from GitHub's documentation. RED: 3 failures before the chapter existed; GREEN: 16 tests.
- L4 (2026-12-30), user, verbatim except for the account name: "prueba mejir generando las capturas reales y el proceso de configuracin del token con la cuenta que tienes configurada de [account name removed]" and then "las páginas que no permita, recrealas ,asegurate de incluir donde se pide y se configura el token clásico y que permisos se sugiere incluir para trabajar xon agentes". This replaces the all-recreated screens of L3.
- 2026-12-30, evidence: five real captures (menu, Settings, token list, "Generate new token" menu, "Confirm access") with the photo, name and user of the account covered. The form, the scopes and the new token stay recreated: they sit behind "Confirm access", which only the owner can pass. No token was generated.
- L5 (2026-12-30), user, verbatim: S7. In the same message the user declined an "AI history" panel for Morfeo: "no lo crees".
- 2026-12-30, evidence: RED 6 failures before the links, GREEN 17 tests; the anchors used by the documents were opened on the live page.
- L6 (2026-12-31), user, verbatim: S8.
- 2026-12-31, decision: the English text lives in `index.html` and the Spanish in `es.js`, by the same ids; the choice is kept in `morfeo.lang`, the key of the board. `capture.mjs` takes the English boards by default and the Spanish ones with `GUIDE_LANG=es`. Captures whose text is the project's own (manuscript graph, thesis slides) are shared.
- 2026-12-31, evidence: 126 steps, gates, panels and commands walked in both languages at 1440, 2560, 820, 844x390, 390 and 320 px with no overflow, console error or external request; 22 tests; every new capture inspected, with names and amounts hidden.

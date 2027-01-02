# Pipeline operation

Material that only whoever dispatches the pipeline needs (the primary assistant,
or the runtime that plays that role). It was moved out of `AGENTS.md` because that
file is loaded on every call to a subagent, and none of them needs this content.
The global rules, the roster and the skills remain in `AGENTS.md`.

For Morfeo users, the interactive guide explains the same phases with real
screens: [from the idea](https://liaunal.github.io/propuestasmorfeo-ia/#insumos-1) and [what each gate checks](https://liaunal.github.io/propuestasmorfeo-ia/#gates).

## Pipeline flow (interactive, with gates)

The base flow has 17 units and 14 gates; the SGR flow has 25 and 22. The
authoritative table, with what each unit writes, is `.claude/commands/_propuesta-steps.md`.

```
Previous step  `/propuesta-init <idea>` → creates and activates `proposals/<run-id>/`
        (`RUN_ROOT`) with its four subfolders: insumos/ artefactos/ grafos/
        redaccion/. The user leaves their inputs in `insumos/`.
Phase 0  Insumos-Observador → ingest inputs
Phase 0.5 Only with terms of reference (TDR): Investigador → `artefactos/guia_ajustada_TDR.md`
        ──→ GATE G0.5 ──→ user (approves the section table, or continues with the base guide)
Phase 1a Bibliografo-Propuesta (MODE=scope) + Investigador → 3 subproblems
        ──→ GATE G1a ──→ user
Phase 1a SGR SGR flow only: GCausas. The operator picks the applied AI template
          mode (C1 data, C2 platform and models, C3 appropriation) or the
          exploratory mode; Investigador → artefactos/arboles/causas_directas.md
          ──→ GATE user. Those causes are the direct causes of the tree.
Phase 1b Investigador → content of the problem tree
        (`artefactos/arboles/arbol_problemas.md`, MGA rules in both flows)
        → Figure loop `arbol_problemas` (single canonical procedure, see
          "Figure loop" below):
            Diseñador-TikZ (author of `specs/arbol_problemas.spec.json`)
            → `python3 scripts/figura.py arbol_problemas` (deterministic, ~1 s:
              render → compile → overflow autofix → mechanical audit)
            → on `FIGURA PASS`, Revisor-Figuras audits ONLY the 4 visual
              criteria on the PNG preview (PASS/FAIL)
            → on FAIL (spec, audit or visual), it goes back to Tikz-Optimizer, which
              corrects the SPEC (never the .tex); shared cap of 4 attempts,
              with explicit escalation to the user when exhausted
            → on PASS, continue
        → Investigador → objective tree (`artefactos/arboles/arbol_objetivos.json`)
        ──→ GATE G1b ──→ user (approves the two trees in the trees tab)
Phase 1b SGR SGR flow only: alliance and territorial demands as data
          (`artefactos/sgr/`) ──→ GATE GTerritorio ──→ user
Phase 1c Bibliografo-Propuesta (MODE=sota) → SOTA corpus + WRITE-REFS
        ──→ GATE G1c ──→ user
Phase 1  Investigador → MGA summary (`artefactos/mga_resumido.md`) → §3
        problem description + question, derived from the MGA summary
        → Grant-Flow-Auditor (polishes §3 with estilo-natural-es)
        ──→ GATE G1 ──→ user
Phase 2  Bibliografo-Propuesta → §4 state of the art (in parallel)
        Investigador → §5 hypothesis
        → Grant-Flow-Auditor (polishes §4 and §5 with estilo-natural-es)
        → Figure loop `<name>` = `estado_arte` (or `estado_arte_a` + `estado_arte_b`)
        ──→ GATE Revisor ──→ user
Phase 3  Redactor → §2 rationale and relevance
        → Grant-Flow-Auditor (polishes §2 with estilo-natural-es)
        ──→ GATE Revisor ──→ user
Phase 4  Investigador → §6 general objective + §7 specific objectives
        → Grant-Flow-Auditor (polishes §6 and §7 with estilo-natural-es)
        ──→ GATE Revisor (subproblem↔specific objective; also validates hypothesis↔general objective) ──→ user
Phase 4 SGR SGR flow only: value chain as data ──→ GATE G4.cv ──→ user
Phase 5  Investigador → §8 conceptual framework (in parallel)
        Redactor → §9 work team (derives roles from §7, never from Methodology)
        → Grant-Flow-Auditor (polishes §8 and §9 with estilo-natural-es)
        ──→ GATE Revisor ──→ user
Phase 5 SGR SGR flow only: products, talent and indicators ──→ GATE GProductos ──→ user
Phase 5.5 Redactor → §10 methodology
        → Grant-Flow-Auditor (polishes §10 with estilo-natural-es)
        → Figure loop `<name>` = `metodologico`
        ──→ GATE Revisor ──→ user
Phase 5.5 SGR SGR flow only: TRL and cross-cutting components ──→ GATE GComponentes ──→ user
Phase 6  Redactor → §11 expected results; §12 ethical considerations
        → Grant-Flow-Auditor (polishes §11 and §12 with estilo-natural-es) (no gate of its own)
Phase 6.3 SGR flow only: annexes 20, 21, 22 and 24 ──→ GATE G6.3 ──→ user
Phase 6.4  Presupuestador → §13 budget (interactive) ──→ GATE Revisor ──→ user
Phase 6.45 Redactor → §14 activity schedule (Gantt); §15 expected products (xltabular)
          Bibliografo-Propuesta → §16 bibliography (BibTeX, with \renewcommand{\bibsection}{})
          → Grant-Flow-Auditor (polishes §14 and §15 with estilo-natural-es) (no gate of its own)
Phase 6.46 Redactor → §17 community engagement; §18 social appropriation
          → Grant-Flow-Auditor (polishes §17 and §18 with estilo-natural-es)
          ──→ GATE Revisor ──→ user
Phase 6.47 SGR flow only (`morfeo init --sgr`): Redactor → MGA annexes 19, 23
          and 25 (alignment with plans, value chain, logical framework), which
          depend on the budget; Revisor-Redundancia over the document
          ──→ GATE Revisor ──→ user. The base flow skips it. Annexes 20,
          21, 22 and 24 go in Phase 6.3, before §13.
          SGR figures: the two trees come out of the board's tree panel
          (`scripts/arbol_objetivos.py` draws the objective tree from the
          approved JSON), the methodology declares stage and specific objective
          (OE) per phase, and the Gantt groups by stage and marks the critical
          path. If the TDR fixes chapters, `scripts/ensamblar_main.py` assembles
          `main.tex` in that order from `artefactos/estructura_tdr.json`.
Phase 6.5  Redactor → front matter (Abstract, Executive summary, Keywords);
          the title and identification go exclusively in the header of `main.tex` (no body section §1)
          → Grant-Flow-Auditor (polishes the front matter with estilo-natural-es)
          ──→ GATE Revisor ──→ user
Phase 6.9 SGR SGR flow only: eligibility requirements, licenses and annexes
          ──→ GATE GRequisitos ──→ user
Phase 7  Revisor → comprehensive final audit ──→ user;
        Coordinador-Propuesta → assembles main.tex (with \setcounter{section}{1}, xltabular and clean bibliography)
```

At each **GATE**, the Claude Code primary assistant (following the
`coordinador-propuesta` reference) **stops** the flow and waits for the user's
approval before moving on. The Revisor returns PASS/FAIL + corrections. Each
gate closure also adds a cost/time point (tokens, tool uses, duration) to the
summary presented to the user, accumulated per phase from the `<usage>` block of
each delegated `Task`. See "Telemetría de uso por fase" (usage telemetry per
phase) in `.claude/commands/propuesta.md` for the full detail of the calculation
and persistence (`artefactos/pipeline/_estado.md`).

## Figure loop (deterministic)

The three diagrams (problem tree §3, state-of-the-art map §4, methodology diagram
§10) **are not drawn by hand**. A script computes the geometry: the model writes
only the **JSON spec** with the content, and `scripts/render_tikz.py` derives
`sections/diag_<name>.tex` from it, with widths that fit the longest token, evenly
spaced columns, real anchors at every endpoint, the institutional palette and the
canonical sizes.

```bash
python3 scripts/figura.py <name> --spec specs/<name>.spec.json
```

That single command does render → compilation to PNG/SVG/preview → deterministic
autofix of `Overfull \hbox` → mechanical audit, and exits with a non-zero code if
it exceeds its 180 s budget.

**The loop is deterministic and the visual verdict stays outside it.** A
mechanical failure (invalid spec, autofix that does not converge, compilation,
audit) is fixed with `tikz-optimizer`, which edits **the spec** (never the
`.tex`, which is generated output and is overwritten on the next render) and
consumes one of the 4 attempts per diagram. When the loop closes with PASS, the
judgment that a script cannot give (scale, centering, harmony, labels) is
requested **only once** over `fig_<name>-preview.png`; a FAIL there does not
reopen the loop: it triggers one bounded remediation and, if that also fails,
escalates to the user. And if that call returns no report or exceeds 240 s, it is
not re-dispatched: the deterministic PASS is recorded and it is noted that the
visual verdict **was not obtained** (it is never assumed verified).

This is deliberate: the mechanical audit covers 17 criteria in milliseconds,
including a legibility measurement (the printed size of the smallest text) and the
physical size of the figure, so that the only model call in the loop is short and
bounded. In the reference run, a `revisor-figuras` that read the 200 DPI raster
and re-derived the mechanical criteria took 4.2 min and consumed 10 tool uses.

The complete procedure and the attempt counter (4 per diagram, per run) are
defined **only once** in the section "Bucle de figuras (canónico)" (canonical
figure loop), in `.claude/commands/_propuesta-figuras.md`; Phases 1, 2 and 5.5
reference it. Do not reimplement the loop per phase.

Measured in the run `2026-09-tept-depresion-ia-portable`: the previous loop cost
**~28.8 min per figure** (three agent dispatches and three failures of
`disenador-tikz` with no report, because it exhausted its output budget
reasoning); the current one costs **less than 1 s** in the clean case and ~2.5 s
in the worst autofix case.

## Administrative annexes of a funding call

The mandatory annexes (§8.6 of the TDR and those specific to an alliance) are
written in **Markdown** in `artefactos/anexos/` (versionable, diffable and
reviewable), and the **submission PDFs** are derived from there with:

```bash
redaccion/scripts/anexos_a_pdf.sh <RUN_ROOT>/artefactos/anexos
```

The script (part of the kit, installed by `marco init`) uses pandoc + xelatex and
makes three deliberate decisions, all because the PDF is the document someone
signs:

- **Draft letterhead on every page.** An unsigned annex with data still to be
  filled in must not look like the submittable document.
- **Guillemets instead of the `⟨…⟩` of the Markdown.** U+27E8/U+27E9 does not exist
  in the installed fonts and printed as an empty box. The `.md` is **not**
  modified: the substitution happens in the temporary copy that pandoc consumes.
- **Hard line breaks.** The prose of a letter does not wrap (each paragraph is one
  long line), but the date, the addressee and the signature lines do use one break
  per line; without that extension pandoc joins them into a run-on paragraph.

§8.6 requires **a maximum of 2 MB per file**; the script warns if any file exceeds
it. Before submitting, remove from each document its internal section of data to
be completed.

## Direct dispatch of proposal agents

The **Claude Code primary assistant** can directly dispatch any proposal subagent
for one-off tasks (fixing figures, reviewing a section, updating the bibliography,
refining objectives) **without going through the full
`coordinador-propuesta` pipeline**. The full pipeline of 18 sections with gates is
still `/propuesta` or the stepped flow `/propuesta-analizar` +
`/propuesta-continuar`.

| Agent | When to dispatch it directly |
|--------|--------------------------------|
| `disenador-tikz` | Create or redesign the JSON spec of a diagram |
| `revisor-figuras` | Give a visual judgment on an already audited figure (PNG preview) |
| `tikz-optimizer` | Correct the spec of a diagram whose `figura.py` fails |
| `investigador` | Define/refine subproblems, question, objectives, hypothesis, conceptual framework |
| `redactor` | Write or revise narrative sections (§2, §9–§12, §14–§15, §17–§18 and front matter) |
| `revisor` | Validate the coherence and quality of sections already written |
| `grant-flow-auditor` | Audit the micro-style of prose already written (cadence, active voice, transitions) and apply the `estilo-natural-es` polish before the `revisor` |
| `bibliografo-propuesta` | Build or update the bibliography (§4, §16) |
| `insumos-observador` | Ingest and structure the user's inputs (PDFs, papers) |
| `presupuestador` | Build or adjust the budget (§13): line items, amounts, co-funding |
| `revisor-redundancia` | Find repeated ideas across sections (read-only) |
| `revisor-estilo-sgr` | Polish the prose of an SGR run, instead of `grant-flow-auditor` |

The judges, the translator and its reviewer, and the funding call explorer are
dispatched with their command (`/propuesta-juez`, `/propuesta-juez-final`,
`/propuesta-juez-avance`,
`/propuesta-traducir`, `/propuesta-convocatorias`), which validates what they
write.

When you dispatch a proposal agent directly, include in the prompt all the context
it needs (assigned section, key artifacts, cross dependencies), since the agent
does not have the pipeline state that `coordinador-propuesta` keeps.

## Complete writing guide

The authoritative section-by-section guide (with paragraph-by-paragraph
instructions, governing verbs, quality parameters and bibliographic volume) lives
in `guiaProyectosIA_Agente.md`. All agents consult their assigned section: the
dispatcher reads it only once per run and injects into each Task only the
corresponding fragment (`## FRAGMENTO DE GUÍA`, see
`.claude/commands/propuesta.md`); no subagent re-reads the whole file on its own,
except for the Phase 7 final audit. Assignment summary:

| Section | Responsible agent |
|---------|--------------------|
| Input ingestion | Insumos-Observador |
| §1 Title | Redactor |
| §2 Rationale and relevance | Redactor |
| §3 Problem description + research question | Investigador |
| §4 State of the art | Bibliografo-Propuesta |
| §5 Hypothesis | Investigador |
| §6 General objective | Investigador |
| §7 Specific objectives | Investigador |
| §8 Conceptual framework | Investigador |
| §9 Work team | Redactor |
| §10 Methodology | Redactor |
| Diagrams (JSON spec of the problem tree, state-of-the-art map, methodology diagram) | Diseñador-TikZ |
| Visual audit of figures (the 4 criteria a script cannot give) | Revisor-Figuras |
| Correction of a diagram's spec when `figura.py` fails | Tikz-Optimizer |
| §11 Expected results | Redactor |
| §12 Ethical considerations | Redactor |
| §13 Budget | Presupuestador |
| §14 Activity schedule | Redactor |
| §15 Expected products | Redactor |
| §16 Bibliography | Bibliografo-Propuesta |
| §17 Community engagement | Redactor |
| §18 Social appropriation | Redactor |
| Front matter (Abstract, Executive summary, Keywords) | Redactor |
| Coherence and quality review | Revisor |
| Coordination of the proposal pipeline | Coordinador-Propuesta |

> **Canonical runtime:** Claude Code (`.claude/agents/` +
> `.claude/commands/`) is the **source of truth** of this framework.
> The Claude Code primary assistant dispatches the full pipeline via
> `/propuesta`, or by units with the stepped flow
> (`/propuesta-analizar` → `/propuesta-continuar`), and can also directly
> dispatch any proposal subagent for one-off tasks (see section "Direct
> dispatch" above).
> **OpenCode**, **Pi** and **Google Antigravity** are supported secondary
> runtimes, all generated deterministically and with zero LLM from the Claude Code
> sources:
> - OpenCode: `scripts/gen-opencode.py` → `.opencode/agents/` + commands
> - Pi: `scripts/gen-pi.py` → `.pi/agents/` (subagents dispatchable with
>   `subagent_run`; verified with `subagent_list_agents`) + `.pi/prompts/`
> - Antigravity: `scripts/gen-antigravity.py` → `.agent/skills/` (agent skills and native slash commands) + `.agent/workflows/`
>
> `gen-opencode.py`, `gen-pi.py` and `gen-antigravity.py` accept `--check` (dry run,
> exit≠ 0 if the port is out of date or there is drift).
> The `.claude/` files remain the only hand-edited source; after changing agents or
> commands, run the generators and their `--check`.

## SGR flow by funding call

In the SGR flow (Colombia's General Royalties System), the rules of each funding
call are run data, not code: `artefactos/convocatoria.json` fixes the reference
floors, the number of objectives, the typology, the TRL and the rubric, and
`artefactos/estructura_tdr.json` fixes the chapters. Annex 2 changes from one
funding call to another, so `--final` requires those chapters and not the
canonical list. Annexes 20, 21, 22 and 24 go in Phase 6.3, before the budget,
because §13 costs participants and risks. `scripts/matriz_actividades.py` imports
the consortium's activity Excel file and generates one package per researcher.

In the SGR flow, the figures of the two trees come out of the board's tree panel,
never from a separately written text: the problem tree figure is the spec that the
panel approves, and the objective tree figure is generated by
`scripts/arbol_objetivos.py` from `artefactos/arboles/arbol_objetivos.json`.
`scripts/check_run.py` flags as an error a figure compiled from an earlier spec.
The methodology declares the MGA stage and the specific objectives (OE) of each
phase, and the schedule groups by stage and marks the critical path. When the TDR
fixes its chapters (Annex 2, for example), `scripts/ensamblar_main.py` assembles
the body of `main.tex` in that order from `artefactos/estructura_tdr.json`, with
the verbatim titles of the TDR.

## Thesis flow

A project with `"flujo": "tesis"` does not use the phases in this document: its
unit table and recipes are in `.claude/commands/_tesis-steps.md`, and its guide
is `guiaTesis_Agente.md`. It shares with the other flows the run root, the
execution control, the gate rules, the figure loop and the graphs.

| Piece | In the thesis flow |
|---|---|
| Language | Always English (`LANG=en`) |
| Template | `plantilla-tesis/` (`book` class, format of the UNAL thesis template with coat of arms, title pages and declaration), instead of `plantilla/` |
| Data | `artefactos/tesis/estructura.json`: subproblems, objectives, hypotheses, contributions, data, activities, linked and planned papers, products |
| Gates | GT1 to GT12; those of one mode do not exist in the other |
| Verifier | `scripts/tesis.py check <RUN_ROOT> [--final]`, which also runs inside `scripts/check_run.py` |
| Reading | `scripts/tesis_lectura.py`, inside the same `check`: warnings for very short subsections, headings with no text between them, titles inside paragraphs, references to the same section, measures and tests without foundations, and the agreed length (`limites` in `estructura.json`, e.g. `{"paginas": [150, 170], "referencias": [null, 200]}`). Text printed off the sheet is an error with `--final` |
| Restructuring | `scripts/tesis.py comparar <RUN_ROOT> <copy of redaccion/sections>` exits 1 if a figure, a citation or a label was lost |
| Declaration on AI | `65_ai_declaration.tex`, last text before the references in both modalities; people confirm what it says about them |
| Tables | `scripts/tesis.py render <RUN_ROOT>` generates the `tab_*.tex`; nobody edits them by hand |
| Board | "Thesis" tab; "Overview" with `morfeo-tesis-flow.html`; "View" in Sections with the block of `guiaTesis_Agente.md`. Style and "Humanize" with the English rules (the Resumen, the Spanish abstract, with the Spanish ones). Final judge: `/propuesta-juez-final`. No novelty, trees, funding calls or five-slide presentation |

State of the art: about 6000 words by method families, at least one table per
subproblem and 40 distinct references or more.

Subproblems and specific objectives are paired one to one: three pairs, or four
when the student approves an exploratory one on the transfer to possible users. The
fourth needs its own hypothesis, like the others. `tesis.py check` warns when the
hypotheses section names a dataset, because the data come later, in section 4.1.

### Thesis papers and papersmith

The thesis connects with [papersmith](https://liaunal.github.io/papersmith-ai/) at
three points. Morfeo reads those projects and never creates or edits them.

| Point | Mode | What happens |
|---|---|---|
| Phase T0 (or any later one) | Both | Papers already written are linked, and their related work is ready for the state of the art (T2) |
| Close of T3 | Both | Linked papers are assigned to their objectives and Morfeo proposes one for each objective that has none; the student approves the plan and creates each project with `smith init` |
| T6 and T7 final | `final` | GT8 checks that each objective has its paper, and each paper is imported as a chapter |
| After T3 | `propuesta` | Optional: a finished paper enters as a chapter (`tesis.py importar`), adapted to the notation of the foundations (skill `fundamentos-tesis`) |

```bash
# A paper already written
python3 scripts/tesis.py vincular <RUN_ROOT> <carpeta-papersmith>
python3 scripts/tesis.py confirmar <RUN_ROOT> p1
python3 scripts/tesis.py asignar <RUN_ROOT> p1 --objetivos OE1,OE2
# The papers still to be written
python3 scripts/tesis.py plan <RUN_ROOT>
python3 scripts/tesis.py plan <RUN_ROOT> --aprobar todos
# The chapter, in the final mode
python3 scripts/tesis.py importar <RUN_ROOT> p1
```

The "Paper plan" panel of the "Thesis" tab shows each paper with its state, which
comes from reading its folder: propuesto (proposed), aprobado (approved), en curso
(in progress), manuscrito listo (manuscript ready), vinculado (linked) or
importado (imported). A thesis can go on without a plan.

`vincular` accepts `--objetivos` when the thesis already has them, and takes them
from the plan if the folder is in it. It also proposes the section
correspondence, and the user confirms it. A paper covers at most two objectives.
`importar` saves a copy with its fingerprint in `artefactos/tesis/papers/`, brings
figures and references and leaves the chapter draft. If the paper changes
afterwards, `check` warns about it; a figure (number) in the chapter that is not in
its paper is an error.

## Style and redundancy score

`scripts/estilo_es.py` gives an index from 0 to 100 (higher is better) per section
and per document, in both flows, and the board shows it in the "Style and
redundancy" drawer of the PDF preview. It measures readability, not authorship:
the framework does not talk about AI detection. Its thresholds are provisional and
never fail a unit; only `verificar` blocks, when polishing moved a figure
(number), a citation, a label or a paragraph. A list of protected terms, built on
each run, avoids penalizing the MGA vocabulary and the verbatim copies the guide
requires.

In an English run, `scripts/estilo_en.py` plays the same role with the same
engine, the same thresholds and the same report schema
(`artefactos/estilo/reporte.json`, plus the `idioma` key), and accepts the Spanish
command names (`auditar`, `verificar`, `--seccion`, `--todo`). It also adds
`consistency`, which reads the whole document and points out what a single
sentence does not show: acronyms used before being defined, defined twice or never
defined; British and American spelling mixed, and a term written two ways. Its
report (`artefactos/estilo/consistencia.json` and `.md`) also gives guidance
without failing.

## Writing language

The language is set by the project (`"lang"` in `.morfeo/config.json`, `es` by
default; `morfeo init --lang` and `morfeo config lang`), and each run keeps its own
when it is created: `scripts/init-run.sh` writes `| idioma | en |` in the
`_run.md` of an English run and writes nothing in a Spanish one, so a run never
mixes two languages. The dispatcher reads it with
`python3 scripts/language.py run <RUN_ROOT>` and passes `LANG=<es|en>` on each
dispatch. With `en`:

| Piece | Behavior |
|---|---|
| Agents | Write in English; the guide is still in Spanish and they read it the same way |
| Style | `estilo-natural-en`, `depuracion-redundancias-en` and `scripts/estilo_en.py` |
| Template | `main.tex` with `babel` in English, "Table" and `cleveref` names in English; cover with `[To be defined: ...]` |
| DOCX | `prep_docx.py` takes the reference nouns from the `babel` of `main.tex` |
| `check_run.py` | Detects the language (or `--lang`); TRL, cover, table name in the PDF and tree rules in English; `--json` adds `"lang": "en"` |

The SGR flow is written only in Spanish (the DNP's MGA methodology): `morfeo
config lang en` rejects it and the tools treat it as `es`. The thesis flow is the
opposite case: English only, and `morfeo config lang es` rejects it. The gate
tokens (`PASS`, `FAIL`, `APROBADA`) and the JSON keys are not translated. The
board's language is a separate setting, specific to each person.

## Defense presentation

`/propuesta-presentacion` and the "Thesis slides" button of the PDF viewer
produce `redaccion/presentacion/presentacion.html` with
`scripts/presentacion.py`. It is outside the pipeline: it does not touch sections,
gates or `next_step`.

| Module | `base` and `sgr` flows | `tesis` flow |
|---|---|---|
| Cover | `datos_proyecto.tex` or `main.tex` | `datos_proyecto.tex` |
| Motivation | §2 | `51_` |
| Problem | problem tree, one slide per subproblem and the question of §3 | `52_`, `estructura.json` |
| State of the art | figures and subsections of §4; hypothesis of §5 | `53_`, `54_` |
| Objectives | §6 and §7 | `55_`, `estructura.json` |
| Contributions | methodology figure and `novedad.json` | `56_` |
| Data | data subsection of §10 | `57_` |
| One block per objective | subsections of §10: framework with the objective highlighted, approach and equations | `60_` (proposal) or `70_` to `79_` (final) |
| Expected results and schedule | §11 and the schedule figure | `61_` (proposal only) |
| Products | §15 | `63_` |
| Conclusions and future work | not applicable | `64_` (final) |
| References | works in `refs.bib` cited on the slides | same |
| Backup | equations of §8 and objective tree | equations of `58_` |

A module without a source is omitted. The presentation has three states:
`borrador` (draft: verbatim sentences, no agent), `redactada` (written: the
`redactor` wrote it and it passed validation) and `desactualizada` (outdated: some
section changed after it was registered). The slide footer shows the first and the
last. The equations are typeset by MathJax 3.2.2, included in the file, with the
macros of the `main.tex` preamble.

## Prompt reading budget

The body of an agent is the system prompt of every dispatch, and a skill or a
command is read in full; that is why none of them exceeds 51,200 bytes, nor its
description 250 characters, which starts with when it is used and leaves the rest
in a **Scope** paragraph of the body. What only one phase or one flow uses lives in
`referencias/` and the agent keeps the heading with a `Section reference:` line
(the SGR sections and the novelty mode of `investigador`; the letter and
presentation modes of `redactor`). `propuesta.md` keeps the common sections and a
`## Pipeline` index; the **Fase …** (phase) blocks live in four ported fragments
(`.claude/commands/_propuesta-fases-0.md`, `-1`, `-2-5` and `-6-7`) and the figure
loop in `_propuesta-figuras.md`. `/propuesta-continuar` reads only the block of its
unit in the fragment that its table names. `tests/test_prompt_budget.py` verifies
all of it.

## Improvement plan and verbatim quotes

Basis for reconstruction from a draft and for the response to external reviewers
(`odd/tasks/reconstruccion-borrador.md`). No agent writes these files by hand; they
go through two deterministic scripts.

`scripts/plan_mejora.py` saves the plan in `artefactos/mejora/plan.json`. Each
item keeps its provenance (`juez:<etapa>`, `jurado:<observación>`,
`borrador:<sección>` or `operador`), the pipeline unit that applies it, the agent
and the sections it touches. When the plan is approved (`aprobar`), the script
copies `redaccion/` with the sha256 of each file into `iteraciones/NN/`, and from
there on `cambios` lists what was modified. Closing an item (`resolver`, as
`aplicado`, `aplazado` or `descartado`) requires a written answer, which will later
be the body of the letter to the external reviewers. Nothing is deleted: a
discarded item stays with its answer and every change goes to its `historial`.
`nueva-ronda` archives the approved plan and carries over the open or deferred
items.

`scripts/citas_textuales.py verificar` checks that each quote appears in its
source. Before comparing, it normalizes the end-of-line hyphens of a PDF,
typographic quotation marks and LaTeX commands, and rejects quotes of fewer than
three words.

## Reconstruction from a draft

`/propuesta-reconstruir` rebuilds a proposal the operator has already written, in
the style of papersmith's `restructured-draft` type. The draft goes in
`insumos/draft/` (PDF, DOCX, TEX, MD or TXT) and everything generated stays in
`artefactos/reconstruccion/`; the command never writes to `redaccion/`.

`scripts/reconstruccion.py` does the deterministic part in four steps:

1. `extraer` reads the draft only once and saves the text with its sha256 and its
   headings. The PDF goes through `pdftotext` (poppler); if it is missing, the
   output is `HERRAMIENTA_AUSENTE`.
2. `tipo` scores the text with the signals of `scripts/tipos_propuesta.json`, one
   list per flow: applied AI research (`base`), royalties (`sgr`) and graduate
   thesis (`tesis`). It suggests a type only when it is ahead of the second one,
   and the confidence rises to `alta` with three signals or more and a lead of
   1.5 times.
3. `acordar --tipo` records what the operator decides. If the type does not match
   the project's flow, the script warns about it and proposes the corresponding
   `morfeo init`; the flow never changes on its own.
4. `paquete` prepares what the `investigador` reads (`MODE=reconstruccion`), and
   `registrar` accepts its reconstruction only if each tree element, each
   objective and each hypothesis quotes the draft verbatim
   (`scripts/citas_textuales.py`) or is left in `no_claro` (unclear) with its
   reason. Each section of the type is left as present, partial or absent, with
   the pipeline unit and the agent that write it. A reconstruction made on
   another version of the draft comes out as `RECONSTRUCCION_DESACTUALIZADA`.

With the reconstruction recorded, `juez-avance` judges the draft at the `borrador`
stage: `scripts/juez_avance.py` requires that each strength quote the draft
verbatim and that each weakness name a section of the type (`seccion`) and quote
it, unless that section is absent. Then `reconstruccion.py plan` seeds the
improvement plan with one item per absent or partial section, per unclear area and
per weakness from the judge, each with its provenance, its unit and its agent;
seeding twice duplicates nothing. At the GPlan gate the operator reviews the plan,
adjusts it with `plan_mejora.py` and approves it with `aprobar`.

If there are evaluations from external reviewers, they come in before the gate.
Each assessment goes in `insumos/evaluaciones/ronda-N/<jurado>/`, and the folder
name identifies the reviewer. `scripts/evaluaciones.py extraer` reads each
reviewer with the same reader as the draft; `insumos-observador`
(`MODE=evaluaciones`) splits each assessment into numbered observations
(`<jurado>-1`, `<jurado>-2`, …) of type substance, form, question or praise, and
`registrar` accepts them only if each one quotes its own reviewer verbatim and
names sections of the type. Without a reconstructed draft, the sections are those
of the project's flow. `evaluaciones.py plan` adds one item per observation with
the provenance `jurado:<id>`, so that the response letter can answer each point.
If the assessments change after recording, the observations become outdated and
must be redone.

`/propuesta-reconstruir aplicar` executes the approved plan. `plan_mejora.py lote`
groups the open items by unit, in the order of the step tables, and each batch runs
the recipe of its unit as in `/propuesta-continuar`, with the items injected into
the prompt and the draft as source, without moving `next_step`. After each batch
the style auditor and the `revisor` run. Each item is closed with `resolver`, and
an applied item names with `--ver "4.2.3: what to see there"` the sections where the
change can be seen, which the letter lists. It can also quote with `--cita` the new
text of its sections; the script looks for it verbatim in the manuscript, as evidence
that it was written, and the letter does not print it. At the end the proposal is judged again (`juez-final` in the base and thesis
flows, `juez-sgr` in the SGR flow) and `nueva-ronda` opens another round with what is
pending.

`/propuesta-reconstruir carta` assembles the response letter to the external
reviewers with `scripts/carta_respuesta.py`, only when all the points of the round
are closed in the plan. The structure is fixed: title with the proposal and the
list of reviewers; acknowledgment with the note that the changes are highlighted in
blue; general clarification of the cross-cutting changes; and, on one page per
reviewer, an acknowledgment according to their tone and each point with the
reviewer's verbatim words, the answer recorded in the plan and the list of sections
where the change can be seen, each with its title, its page and what to look for.
Title and page come from `redaccion/main.toc`, so the manuscript is compiled first. An
applied item without `--ver` falls back to its changed section files, and
`sin_ubicacion` lists the applied points that name no section. The letter never prints
loose sentences of the manuscript, which say little out of context. The `redactor` (`MODE=carta`) writes only the acknowledgment, the
clarification and the greeting to each reviewer; the script rejects dashes and
keys that are not in `refs.bib`, and escapes the text for LaTeX. `armar` also
leaves a copy of the sections with each new paragraph in blue and
`redaccion/main_cambios.tex` to compile it, without depending on `latexdiff`; new
paragraphs with tables or environments are left in `sin_resaltar` (not
highlighted) to be checked by hand.

The "Reconstruction" tab of the board reads all of this without writing anything:
the type, the judge's score at the `borrador` stage, the reconstructed tree, the
plan, the observations of the last round per reviewer and the letter
(`GET /api/reconstruccion`).

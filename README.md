# Morfeo IA: Multi-Agent Framework for Writing Research Proposals

<p align="center">
  <img src="docs/assets/morfeo-anime.jpg" alt="Morfeo in anime style with a holographic proposal and AI subagents orbiting" width="560">
  <br>
  <strong>Artificial Intelligence Laboratory · Universidad Nacional de Colombia Sede Manizales</strong>
  <br>
  <em>Agentic orchestration, rigorous methodological formulation and generation of scientific proposals in LaTeX and Word</em>
</p>

<p align="center">
  <a href="https://pypi.org/project/propuestasmorfeo-ia/"><img src="https://img.shields.io/pypi/v/propuestasmorfeo-ia.svg?color=blue" alt="PyPI version"></a>
  <a href="https://pypi.org/project/propuestasmorfeo-ia/"><img src="https://img.shields.io/pypi/pyversions/propuestasmorfeo-ia.svg" alt="Python versions"></a>
  <a href="https://liaunal.github.io/propuestasmorfeo-ia/"><img src="https://img.shields.io/badge/Interactive-guide-38bdf8.svg" alt="Interactive guide"></a>
  <a href="https://github.com/LIAUNAL/propuestasmorfeo-ia/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-green.svg" alt="License: Apache 2.0"></a>
  <a href="https://github.com/LIAUNAL/propuestasmorfeo-ia"><img src="https://img.shields.io/badge/LIA-UNAL_Manizales-black.svg" alt="LIA UNAL"></a>
</p>

---

**Morfeo IA** (`propuestasmorfeo-ia`) is an agentic, deterministic workspace designed to research, write, structure and audit complete proposals for scientific research and technological development in Artificial Intelligence. It produces formal documents in **Spanish or English**, in LaTeX and with export to Word. A proposal has 18 interlinked sections and declares a TRL of 6 or 7.

It works with three flows: **base** (applied AI research), **SGR** (projects of Colombia's General Royalties System (SGR), with the MGA methodology) and **thesis** (graduate, in English, as a thesis proposal or as a final document).

The system coordinates a team of **19 specialized agents** guided by review gates, cross-checks for coherence, deterministic generation of TikZ diagrams, an **interactive real-time control board with a PDF viewer and editorial annotation tools**, and a dual knowledge-graph layer connected through the `codebase-memory` MCP server.

---

> **First time with Morfeo?** Open the [interactive guide](https://liaunal.github.io/propuestasmorfeo-ia/): it walks through a real proposal, from installation to the PDF, with a terminal to practice in. Choose your path at the top: an applied-AI research project or a [postgraduate thesis](https://liaunal.github.io/propuestasmorfeo-ia/?flow=thesis). It opens in English and has a selector for Spanish. It works on a computer and on a phone; its source is in [`docs/guia/index.html`](docs/guia/index.html).

## Table of contents

1. [Interactive Guide](#interactive-guide)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [CLI Commands (`morfeo`)](#cli-commands-morfeo)
5. [Framework Slash Commands](#framework-slash-commands)
6. [Web Control Board and PDF Viewer (`morfeo ui`)](#web-control-board-and-pdf-viewer-morfeo-ui)
7. [Specialized Agent Ecosystem](#specialized-agent-ecosystem)
8. [Scientific Writing and Humanization Skills](#scientific-writing-and-humanization-skills)
9. [Formatting and Editorial Style Invariants](#formatting-and-editorial-style-invariants)
10. [Pipeline Flow and Review Gates](#pipeline-flow-and-review-gates)
11. [Knowledge Graph Layer (Codebase-Memory)](#knowledge-graph-layer-codebase-memory)
12. [Deterministic TikZ Diagram Loop](#deterministic-tikz-diagram-loop)
13. [Run Structure and Data Privacy](#run-structure-and-data-privacy)
14. [Export, Share and Continue on Another Computer](#export-share-and-continue-on-another-computer)
15. [Downloadable Sample Project](#downloadable-sample-project)
16. [Supported Runtimes](#supported-runtimes)
17. [Automated Tests](#automated-tests)
18. [License](#license)

---

## Interactive Guide

The page **[liaunal.github.io/propuestasmorfeo-ia](https://liaunal.github.io/propuestasmorfeo-ia/)** explains Morfeo step by step. At the top you choose what you are going to write: an **applied-AI research project** or a **postgraduate thesis**, each with its own real example. It opens in English and has a selector for Spanish. This README is the reference for commands and options; the guide shows how to use them, in order and with the screen in view. Each part can be opened directly:

| Part of the guide | What it explains | Section of this README |
|---|---|---|
| [Prepare](https://liaunal.github.io/propuestasmorfeo-ia/#que-es-1) | Terminal, [installation](https://liaunal.github.io/propuestasmorfeo-ia/#instalar-1), [GitHub access](https://liaunal.github.io/propuestasmorfeo-ia/#github-1), [new project](https://liaunal.github.io/propuestasmorfeo-ia/#proyecto-1) and [board](https://liaunal.github.io/propuestasmorfeo-ia/#tablero-1) | [Installation](#installation), [Quick Start](#quick-start) |
| [Start](https://liaunal.github.io/propuestasmorfeo-ia/#convocatoria-1) | Funding call, idea, inputs and guide adjusted to the TDR | [Framework Slash Commands](#framework-slash-commands) |
| [Frame](https://liaunal.github.io/propuestasmorfeo-ia/#subproblemas-1) | Subproblems, trees, paper corpus, state of the art and hypothesis | [Pipeline Flow](#pipeline-flow-and-review-gates) |
| [Write](https://liaunal.github.io/propuestasmorfeo-ia/#objetivos-1) | Objectives, methodology, budget and schedule | [Pipeline Flow](#pipeline-flow-and-review-gates) |
| [Close](https://liaunal.github.io/propuestasmorfeo-ia/#auditoria-1) | Audit, final judge, PDF review, delivery, archive and [public page](https://liaunal.github.io/propuestasmorfeo-ia/#publicar-1) | [Board and PDF Viewer](#web-control-board-and-pdf-viewer-morfeo-ui) |
| [Thesis: prepare and frame](https://liaunal.github.io/propuestasmorfeo-ia/?flow=thesis#tesis-que-es-1) | Thesis project, [papers already written](https://liaunal.github.io/propuestasmorfeo-ia/?flow=thesis#tesis-insumos-5), problem, state of the art, hypotheses and [paper plan](https://liaunal.github.io/propuestasmorfeo-ia/?flow=thesis#tesis-t3-3) | [Quick Start](#quick-start) |
| [Thesis: write and close](https://liaunal.github.io/propuestasmorfeo-ia/?flow=thesis#tesis-t4-1) | Motivation, data, foundations, methodology, schedule, audit, judge and [public page](https://liaunal.github.io/propuestasmorfeo-ia/?flow=thesis#tesis-publicar-1) | [Pipeline Flow](#pipeline-flow-and-review-gates) |
| [Final thesis](https://liaunal.github.io/propuestasmorfeo-ia/?flow=thesis#tesis-final-1) | From the proposal to one chapter per paper, with the last paper simulated | [Pipeline Flow](#pipeline-flow-and-review-gates) |
| [Practice](https://liaunal.github.io/propuestasmorfeo-ia/#practica) | A simulated terminal to rehearse the commands | [CLI Commands](#cli-commands-morfeo) |
| [Gates](https://liaunal.github.io/propuestasmorfeo-ia/#gates), [panels](https://liaunal.github.io/propuestasmorfeo-ia/#paneles) and [commands](https://liaunal.github.io/propuestasmorfeo-ia/#chuleta) | Quick reference | [Pipeline Flow](#pipeline-flow-and-review-gates) |

The page is published with GitHub Pages from [`docs/guia/`](docs/guia/) every time that folder changes on `main`. To publish a page of your own project, follow [Publish a page of your project](docs/github-pages.md).

Papersmith, the laboratory's project for writing scientific papers, has [its own guide](https://liaunal.github.io/papersmith-ai/).

---

## Installation

Morfeo is distributed as a Python package installable with `pip` or `pipx`. The base CLI imposes no mandatory external dependencies, to keep a light footprint (~2 MB).

```bash
# Recommended installation in an isolated environment
pipx install propuestasmorfeo-ia

# Or direct installation with pip
pip install propuestasmorfeo-ia
```

It requires Python 3.11 or later. The board (`morfeo ui`) runs on the standard library, so it needs no extra packages. Compiling the PDF requires LaTeX, and Pandoc is needed to export to Word; the full list is in [`REQUIREMENTS.md`](REQUIREMENTS.md).

To update Morfeo and an existing project:

```bash
pipx upgrade propuestasmorfeo-ia
morfeo upgrade ~/propuestas/mi-propuesta
```

You do not need a GitHub account to use Morfeo. If you are going to push changes to the framework or clone private repositories, follow [Set up GitHub access](docs/github-token.md): it shows where the token is generated and how to use it without exposing it.

---

## Quick Start

To start a new proposal project in an independent folder:

```bash
# 1. Create the proposal workspace
morfeo init ~/propuestas/salud-mental-ia --title "Sistema de Alertas Tempranas en Salud Mental"

# 2. Enter the new project
cd ~/propuestas/salud-mental-ia

# Alternative: create the project in the current (empty) folder, without giving a path
# mkdir ~/propuestas/salud-mental-ia && cd ~/propuestas/salud-mental-ia && morfeo init

# 3. Launch the visual tracking panel in the browser
morfeo ui

# 4. Inspect the project status from the terminal
morfeo status
```

If the proposal goes to the General Royalties System (SGR), add the `--sgr` flag:

```bash
morfeo init ~/propuestas/regalias-ia --title "Plataforma de IA para el agro" --sgr
```

The flag saves `"flujo": "sgr"` in `.morfeo/config.json` and `.marco/config.json`, and the pipeline adds what the MGA methodology asks for without replacing the base flow. Without it the project stays at `"flujo": "base"`. `morfeo upgrade` keeps the value, and each run records it in its `_run.md`.

In the SGR flow, after the trees (Phase 1b), the `fase1b_sgr` unit "Alliance and territory" (gate `GTerritorio`) saves the alliance entities and the territorial demands copied from the TDR in `artefactos/sgr/alianza.json` and `artefactos/sgr/territorio.json`; the operator reviews and approves them in the board tab of the same name.

The SGR budget is also data: `artefactos/sgr/presupuesto.json` (Minciencias budget items and MGA inputs by entity and source) generates §13 and the funding-sources annex with `scripts/presupuesto_sgr.py`, and `scripts/cronograma_sgr.py` generates the §14 Gantt chart from the value chain and `artefactos/sgr/hitos.json`; the operator reviews and approves them in the "Budget and schedule" tab.

After the framework and the team (Phase 5), the SGR unit `fase5_sgr` "Products, talent and indicators" (gate `GProductos`) saves in `artefactos/sgr/productos.json` the CTeI products above the call's minimum, the outreach strategy, the human talent with the call's minimums and the management indicators; `scripts/productos_sgr.py` generates §15, §36 and §37, and the operator approves them in the "Products and indicators" tab.

After the methodology (Phase 5.5), the SGR unit `fase5_5_sgr` "TRL and cross-cutting components" (gate `GComponentes`) saves in `artefactos/sgr/componentes.json` the TRL path and its verification, the transfer, the seven elements of social appropriation, sustainability, later use and differential measures; `scripts/componentes_sgr.py` generates §31 to §35 and §18, and the operator approves them in the "TRL and components" tab.

Before the final audit (Phase 7), the SGR unit `fase6_9_sgr` "Requirements and annexes" (gate `GRequisitos`) saves in `artefactos/sgr/requisitos.json` the status of each eligibility requirement of the call (copied from the TDR into the rubric), the documents of the institutional endorsement, the figures declared in the SIGP, Annex 1, Annex 3 and the MGA Web, and the licenses and permits; `scripts/requisitos_sgr.py` checks that those figures are consistent with the budget and the alliance and generates §38 (licenses and permits) and §39 (annexes), and the operator marks the requirements and approves them in the "Requirements and annexes" tab.

For a graduate thesis (master's or doctorate) use `--flujo tesis` and choose the modality:

```bash
morfeo init ~/tesis/mi-tesis --title "Mi tesis" --flujo tesis --modalidad propuesta
```

The thesis manuscript is always in English, and both modalities share chapters 1 to 4: preliminaries (motivation, problem with three subproblems, or four if you approve one on transfer, and state of the art), hypotheses and objectives, contributions, and materials and methods. The `propuesta` modality continues with the methodology of each objective, the expected results and the schedule. In both, the papers you already wrote in papersmith are linked from the start and, when the objectives are approved, Morfeo suggests which papers to write for the ones that are missing. The `final` modality asks for one papersmith project per objective (one paper can cover two), builds a chapter from each paper, closes it with a Summary and ends with the academic products and the conclusions. The structure lives in `artefactos/tesis/estructura.json`, `scripts/tesis.py` verifies it and generates its tables, and the "Thesis" tab of the board shows it read-only. Details in [`docs/operacion-pipeline.md`](docs/operacion-pipeline.md), section "Thesis flow".

Inside the project, open your assistant (`claude`, for example) and follow `/propuesta-init`, `/propuesta-insumos`, `/propuesta-analizar` and `/propuesta-continuar`. The usage modes, the inputs and how to start from a draft are in [`docs/usage-modes.md`](docs/usage-modes.md).

---

## CLI Commands (`morfeo`)

| Command | Description |
|---|---|
| `morfeo init [dir] [--title] [--tools] [--preset] [--lang es\|en] [--sgr] [--flujo base\|sgr\|tesis] [--modalidad propuesta\|final] [--force]` | `--preset` chooses the OpenCode models. `--lang` sets the writing language (default `es`). Without `dir`, it uses the current directory (which must be empty unless `--force` is given; if it is already a Morfeo project, it suggests `morfeo upgrade`). It initializes a self-contained workspace with the 171 files of the framework. |
| `morfeo config lang [es\|en] [--dir dir]` | Reads or changes the project's writing language (artifacts, phases and manuscript). New runs take it when they are created and existing ones keep their own; the SGR flow only accepts `es` and the thesis flow only `en`. See `docs/marco-cli.md` §2.7. |
| `morfeo status [dir] [--json]` | Inspects the active run, completed phases, approved gates and PDF status; prints the current unit, what it is missing and the next command. |
| `morfeo ui [dir] [--port 8080] [--no-open] [--no-refresh] [--no-terminal] [--allowed-host HOST]` | Starts the interactive web Command Center on `127.0.0.1` (port 8080 by default, or the next free one), prints the board address and the «Activa el CLI» (enable the CLI) link and opens that link in the browser (on WSL and on headless Linux, see `docs/marco-cli.md` §2.6). `--no-refresh` skips the update at startup, `--no-terminal` disables the embedded CLI and `--allowed-host` accepts another `Host` header. |
| `morfeo compile [dir] [--docx] [--run <id>]` | Compiles the LaTeX project to PDF (`build.sh`) or exports to Word (`--docx`). |
| `morfeo export [dir] [-o <archivo>] [--run <id>] [--all-runs] [--format tar.gz\|zip]` | Packages the active run, another run or all of them, with their artifacts. |
| `morfeo import <archivo> [dir] [--force]` | Imports and unpacks a shared project or run into a new or existing folder. |
| `morfeo upgrade [dir]` | Brings the framework files to the installed version. It does not touch `proposals/`, `DECISIONS.md`, `journal/` or the configuration. |
| `morfeo audit [dir] [--json]` | Checks the cryptographic integrity (SHA-256) of the files against the manifest. |

Each option is explained in [`docs/marco-cli.md`](docs/marco-cli.md). The `marco` command is an alias of `morfeo`.

---

## Framework Slash Commands

In assisted environments (Claude Code, OpenCode, Antigravity, Pi), the framework offers a suite of interactive commands to manage the proposal life cycle:

| Command | Function and When to Use It |
|---|---|
| `/propuesta-init <idea>` | Creates and activates the run's project folder (`proposals/<run-id>/`) with its four isolated subdirectories. |
| `/propuesta-insumos` | Prepares and seeds the structured drop zones under `insumos/` (`tdr/`, `draft/`, `background/`, `doc-secciones/`, `ideas/`, `evaluaciones/`). |
| `/propuesta-analizar` | Runs Phase 0 intake (TDR/draft classification, checklist and optional gate G0.5) before literature scoping starts. |
| `/propuesta-continuar` | Advances exactly one methodological unit of the pipeline according to the `next_step` pointer in `estado_propuesta.md`. |
| `/propuesta` | Runs the full writing pipeline end to end, stopping interactively at each review gate. |
| `/propuesta-exportar` | Packages and exports the active proposal with all its artifacts, inputs and PDF, ready to share with a collaborator. |
| `/propuesta-limpiar` | Closes and archives the active run in `_run.md` and `registry.md`, leaving the environment ready for a new proposal without deleting data. |
| `/propuesta-juez` | Final judge (SGR flow): estimates the peer-review score with the call's rubric, points out inconsistencies and proposes actions for each agent. It appears in the "Final judge" dropdown of "PDF preview". It is advisory and can be run at any time. |
| `/propuesta-juez-avance <arbol\|novedad\|final\|borrador>` | Progress judge, in both flows: scores the proposal from 0 to 100 up to that stage (`final` is the complete proposal; `borrador` judges a reconstructed base draft, with a verbatim quote for each strength) and records the idea summary, strengths, weaknesses and alerts in `artefactos/juez/avance_<etapa>.json`. It is launched from the "Problem and objective trees" and "Novelty and hypothesis" tabs. It is advisory. |
| `/propuesta-juez-final` | Final judge of the base and thesis flows: rates each criterion of the rubric of the document with verbatim quotes, compares it with the approved plan and answers the revisions of the previous round; `scripts/juez_final.py` derives the score and the verdict and records them in `artefactos/juez/final.json`. It appears in the "Final judge" dropdown of "PDF preview". It is advisory. |
| `/propuesta-traducir <en\|es> [plan\|status]` | Translates the manuscript to the other language (Spanish to English or English to Spanish) as a derived version in `redaccion/traducciones/<lang>/`. `scripts/traducir.py` splits it into blocks (paragraphs, tables, lists) and fragments (titles, captions, cover page), saves each translation tied to the digest of its source text and rejects it if a citation, a label, a formula, a number or the paragraph count changes. The `traductor` writes with the style and redundancy skills of the target language, the `revisor-traduccion` reviews the style audit and the command compiles the translation's `main.pdf`. It never edits the canonical manuscript. |
| `/propuesta-novedad` | The `investigador` proposes the novelty pillars and the hypotheses, each with its experiments, actions, implementations, interventions or transfers, linked to the causes and objectives of the trees. `scripts/novedad.py` validates them and records them in `artefactos/novedad/novedad.json`. It is advisory and does not rewrite sections. |
| `/propuesta-presentacion [automatica] [indicaciones]` | Defense presentation with the structure of a graduate thesis, in all three flows. The `redactor` writes the slides from the manuscript; `scripts/presentacion.py` rejects citations, equations and figures that are not in it and builds `redaccion/presentacion/presentacion.html`, a single file with figures and MathJax that opens offline. With `automatica` it assembles a draft from verbatim sentences, without an agent. It does not edit sections. |
| `/propuesta-reconstruir` | Rebuilds a proposal from a base draft in `insumos/draft/`. It estimates the type (applied AI research, royalties or graduate thesis) and agrees on it with the operator without changing the project's flow; the `investigador` reconstructs the tree, objectives, hypothesis and section map with a verbatim quote from the draft (`scripts/reconstruccion.py`); `juez-avance` scores it at the `borrador` stage, the evaluations from external reviewers (`insumos/evaluaciones/ronda-N/<jurado>/`) are split into cited observations (`scripts/evaluaciones.py`) and the improvement plan brings everything together with the missing sections, for the operator to approve (gate GPlan). With `aplicar`, it executes the plan unit by unit, with a style audit and `revisor` per batch, and judges the proposal again. With `carta`, it assembles the response letter to the reviewers (`scripts/carta_respuesta.py`): for each reviewer, each point in their verbatim words, the response and the new text in blue, plus a copy of the manuscript with the changes highlighted. |
| `/propuesta-convocatorias` | Searches funding calls from Colombia, Latin America and international sources, in Spanish and English, related to the idea and the LIA bank; it marks the role a Colombian applicant can have in each one and shows them in the "Funding calls" tab. In Colombia it always checks Minciencias, the SGR's CTeI allocation, OCAD Paz, iNNpulsa, the Vice-Rectorate for Research of UNAL, MinEducación and Agencia Atenea, and adds business challenges and the regional and local sources of the profile's campus; each call carries its level (national, regional, local or institutional), and `check` fails if a mandatory source is missing or if the recorded searches do not cover each category of the Colombian templates and the local search for each campus in the profile. With `iniciar <id>` it downloads the TDR into the active run. While it searches, the agent marks each phase in `convocatorias/progreso.json` and the tab shows a bar with the estimated percentage and time remaining. The "Affinity constellation" view draws the calls, the search profile and the lines of the LIA bank with the same 3D viewer as the SOTA constellation. A click on a node opens its card (funder, scope, amount, deadline, Colombia's role, eligibility, topics, evidence and link) and, on a call, the "Start a proposal with this one" button. |
| `/compilar-pdf` | Deterministically compiles the active proposal to PDF by running `build.sh` in `redaccion/`. |
| `/compilar-docx` | Exports the active proposal to Word DOCX format with `build.sh --docx` in `redaccion/` via Pandoc and APA CSL. |

---

## Web Control Board and PDF Viewer (`morfeo ui`)

The `morfeo ui` command starts an interactive web Command Center at `http://localhost:8080` (or the next free port), designed for visual supervision and collaborative editing:

<p align="center">
  <img src="docs/assets/morfeo-avatar.png" alt="Anime avatar of Morfeo" width="72">
  &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
  <img src="docs/assets/logo_labIA.png" alt="LIA UNAL logo" width="72">
</p>

### Tabs

| Tab | Content |
|---|---|
| Overview | Pipeline diagram, according to the project's flow |
| Funding calls | Related funding calls and their affinity map |
| Pipeline and progress | Phases, gates and the "Run" button |
| Problem and objective trees | The two trees, their approval and the Summarized Project |
| Novelty and hypothesis | Pillars, hypotheses and project matrix |
| Sections | Status of each section and what the guide asks for |
| Reconstruction | Rebuilt draft, improvement plan and letter to reviewers |
| Project graphs | Paper constellation and vault map |
| PDF preview | Viewer, annotations, style, final judge, translation and presentations |
| Artifacts | Files generated by the pipeline |
| Telemetry and costs | Tokens, calls and duration per phase |

An SGR project adds the tabs for alliance and territory, value chain, budget and schedule, products and indicators, TRL and components, requirements and annexes, and Annex 2. A thesis project adds the "Thesis" tab and hides the funding calls, trees and novelty tabs. The **CLI** button opens a project terminal inside the board, and the interface is available in Spanish and English.

### Main Features:

1. **Phase Flowchart with Dynamic Highlighting:**
   - Graphic view of the 17 units of the base pipeline (intake, guide adjusted to the TDR and 15 writing units) and of its 14 gates. SGR has 25 units and 22 gates; thesis, between 10 and 11 units.
   - Completed and approved phases light up with an active border, an emerald/cyan glow and a verification badge.
   - Pending phases stay in a subtle visual rest, avoiding cognitive overload.
   - Each phase box has a **"Run"** button. It is active only on the unit the flow is going to run (`next_step` of the execution control) or on the intake while it is still open, and it sends `/propuesta-continuar` or `/propuesta-analizar` to the assistant's terminal. On any other phase it explains which stages, gates and sections are missing to enable it. The "Intake and routing of inputs" box is active even before the run is created: it opens a field with the initial idea, preloaded from `idea.md` (or the run's `insumos/ideas/idea.md`), and launches `/propuesta-analizar <idea>`, which creates the run and does the intake. A click on any box opens that same panel: the enabled unit has a field with a guide to what can be asked in that phase (search terms, region and sources of figures, team, budget cap…) and sends it as `/propuesta-continuar <indicaciones>`; phases with their own panel offer to go to it (trees in 1b and 4, Summarized Project in 1, Sections for the writing ones, Preview in 7).

   - **"⟳ Refresh board"** button (top bar): regenerates the graphs of the active run and rereads the status (`POST /api/board/refresh`; only local generators, no model calls; one at a time, 409 if another is already in progress, 403 from another origin). The status panel above the tabs says where the project is: the current unit, up to six "Steps still missing", the pending or failed gates, what could not be regenerated and a **"Next: <command>"** button that sends the command to the built-in terminal. `morfeo ui` runs the same update at startup and the board reports it once per boot (`GET /api/board/summary`). If another version of Morfeo is installed while the server is running, the footer warns "The server runs an older version: restart `morfeo ui`".

2. **High-Performance Built-in PDF Viewer:**
   - Preview engine based on PDF.js with non-blocking asynchronous rendering.
   - Rendering queue with cancellation of stale tasks, prefetch of adjacent pages and HTTP range streaming.
   - Smooth keyboard navigation (`J`/`K`, arrows, `+`/`-`, `0`).
   - **"⟳ Rebuild"** button: runs the active run's `build.sh` (`POST /api/pdf/compile`) and reloads the preview. If compilation fails, it shows the tail of the LaTeX log. Only one compilation runs at a time.
   - **"🎞 Presentation"** button: opens `/presentacion` in another tab. It is a presentation of the active run in the style of [LIAUNAL/AgentPt](https://github.com/LIAUNAL/AgentPt), with five slides:
     1. Funding call, title and thematic line.
     2. Proposing entity and partners, with the crests from `redaccion/logos/` that the cover page uses with `\LogoAliado{…}`.
     3. Problem tree.
     4. Objective tree.
     5. Methodology: built from the phases of `10_metodologia.tex`; while that file does not exist, it is preliminary and comes from the objective tree.

     Missing data is shown as pending. Images are served by `/api/presentation/asset`, which only gives access to `redaccion/logos` and `redaccion/sections/figuras`.
   - **"🎓 Thesis slides"** button: builds `redaccion/presentacion/presentacion.html` (`POST /api/presentation/thesis/build`) and opens it at `/presentacion/tesis`. It follows the structure of a graduate defense and the style of [LIAUNAL/presentacion-piml](https://github.com/LIAUNAL/presentacion-piml), with LaTeX equations typeset by MathJax offline. Without prior writing it shows a draft with verbatim sentences from the manuscript and says so in the footer; `/propuesta-presentacion` writes the slides.
   - The **"Final judge"** dropdown, open by default above the viewer, serves all three flows. In SGR it shows the call's rubric judge (`/propuesta-juez`): score per criterion, alerts, improvement actions and history. In the base and thesis flows it shows the last round of `/propuesta-juez-final`: score, verdict, criteria, errors, revisions, gaps against the approved plan and earlier rounds, with a notice when the manuscript changed since; "Run the final judge" requests a new round. It is read when the dropdown opens and updates every 5 s only while the preview and the dropdown are open. Old links to `#judge` arrive here with the dropdown open.
   - The **"Document version"** dropdown, below "Final judge", shows the manuscript translation into the other language (`/propuesta-traducir`): pending, up-to-date or outdated blocks and fragments, whether the version is built and compiled and the index of the latest style audit. "Translate / update" sends `/propuesta-traducir <lang>` to the terminal, "Compile translation" compiles `redaccion/traducciones/<lang>/main.pdf` (`POST /api/traduccion/compilar?traduccion=<lang>`) and "Show original / Show translation" switches the viewer between `main.pdf` and `GET /api/pdf?traduccion=<lang>`. While the translation is shown, the annotation tools are hidden: changes are always made on the original.
   - **"Style and redundancy"** button (viewer bar): opens a side drawer with the readability index, the sections and all the findings from `scripts/estilo_es.py` (the first 12 in view and the rest behind "Show all N findings"), plus "Audit the document". "Locate" searches for the finding's sentence in the main viewer, jumps to its page and highlights it for a few seconds; if the text changed since the last compilation, it says so. The drawer is not modal: the viewer stays active and change control comes back into view when you close it with ✕ or Esc. On narrow screens it becomes a bottom sheet that moves aside when a finding is located. With the browser's native viewer it is not possible to search, and the drawer says so. Old links to `#estilo` open the preview with the drawer open.
   - When you return to the tab, the viewer queries `GET /api/pdf/version` and reloads only if `main.pdf` changed on disk, for example when an agent or the terminal recompiled it. The PDF is served with `Cache-Control: no-cache` and an ETag that distinguishes rewrites within the same second.

3. **Annotation and Editorial Markup Tools on the PDF:**
   - Text selection on any page of the PDF with a popup context menu:
     - **Comment:** cyan underline (`#38bdf8`) with a soft highlight for general observations.
     - **Humanize:** emerald green underline (`#10b981`) to mark fragments that need more cadence and academic naturalness.
     - **Strike:** centered red horizontal line (`#ef4444`) that visibly crosses the selected text to request its removal.
   - Normalized coordinates persisted in `anotaciones_pdf.json` tied to the active run.

4. **Change Control Side Panel:**
   - A dedicated right-hand column next to the PDF document with interactive annotation cards.
   - Two-way sync: clicking a card navigates to the page and highlights the underline; clicking an underline in the PDF focuses the matching card.
   - A **"Run"** button per annotation: applies the requested change directly to the LaTeX source files (`redaccion/sections/`), updates the annotation status and recompiles the PDF on the fly.

5. **Telemetry and Knowledge Graphs:**
   - Monitor of accumulated token use, tool-uses and duration per phase.
   - Embedded interactive viewers to explore the scientific literature graph (`papers-graph`) and the concept map of the Obsidian vault (`vault-graph`).
   - In the SOTA constellation, a click on any planet of a paper opens the summary side panel: title, authors, year, journal, quartile, DOI and BibTeX key taken from `artefactos/scoping/papers/paper-N.md`, the selected planet with its verbatim quote, the typed sections of the paper and the linked papers. The other systems are dimmed until the panel is closed with ✕ or Esc.

6. **Problem and objective trees:**
   - A tab of its own, between "Pipeline and progress" and "Novelty and hypothesis". Both trees are built in Phase 1b. It draws the problem tree from `redaccion/specs/arbol_problemas.spec.json` (crown, effects, central problem and causes grouped by subproblem).
   - It proposes the objective tree as a mirror of the previous one: each cause gives a means, each subproblem its specific objective, the central problem the general objective and each effect an end. It takes §6 and §7 when they already exist and leaves in dotted lines what the agent still has to write. If the agent writes `artefactos/arboles/arbol_objetivos.json`, that version replaces the derived one.
   - It is iterated node by node: a click selects the node, you write the comment and **"Send the adjustment to the agent"** saves the request in `artefactos/arboles/ajuste_<árbol>_NN.md` and passes it to the terminal (`disenador-tikz` for the problem tree, `investigador` for the objective tree). The tab refreshes itself and tells you when a new version arrives.
   - Approval is recorded in `artefactos/arboles/revision.json`, tied to the approved content: if the tree changes afterwards, the approval expires. The objective tree can only be iterated and approved once the problem tree is approved and it has no pending texts.
   - The third button, **"Links between causes and objectives"**, shows a two-column table (related cause and specific objectives): each direct cause with its specific objective and each indirect cause with the means that comes from it. It is read-only, built from the two trees, and marks as "Pending" what the objective tree has not written yet.

   - The **"Summarized Project"** dropdown shows `artefactos/mga_resumido.md`, which Phase 1 writes before §3: the central problem copied from the tree, the description of the existing situation, one paragraph for each direct cause, the magnitude of the problem and the indicator table with the project's baseline highlighted. §3 is derived from this document. Its working rules are in the inner dropdown. Old links to `#mga` open this tab with the dropdown open.
   - The **"Progress judge"** dropdown launches `/propuesta-juez-avance arbol` with "Evaluate up to here" and shows the score, the idea summary, strengths, weaknesses with their suggested action and alerts by level; previous rounds stay collapsed. The dropdowns remember whether they were open.

7. **Novelty and hypothesis:**
   - Tab right after the tree. "Generate / update" sends `/propuesta-novedad` and the tab waits for `artefactos/novedad/novedad.json`.
   - The "Pillars and hypotheses" dropdown chains each direct cause with its specific objective and draws the novelty pillars over the hypotheses, joined by arrows; each hypothesis carries its experiments, actions, implementations, interventions or transfers. Hovering over a box highlights its relations, and on narrow screens the arrows are replaced by lines of text.
   - The "Project matrix" dropdown summarizes the proposal with value-chain logic: one row per specific objective with its direct cause, pillars, hypotheses, experiments or actions, products, expected result with its indicator and the effects of the problem tree. It has a search box and a filter by type of action.
   - The "Progress judge" dropdown repeats the tree evaluation at the `novedad` stage.

8. **Reconstruction:**
   - Read-only tab, after "Sections", for what `/propuesta-reconstruir` builds from a draft in `insumos/draft/`. Without a reconstruction, it shows the command.
   - It shows the draft with its suggested type, its confidence and the agreed type; the progress judge's score at the `borrador` stage; the reconstructed tree with the draft quote on each element, the areas that were not clear and the status of each section; and the improvement plan with the source, priority, status and response of each item.
   - If there were external reviewers, it shows the observations of the last round per reviewer, each with the plan item that answers it, and the response letter with its PDF, if it was already compiled, and the manuscript with the changes in blue.
   - It warns when the draft changed after the reconstruction.

---

## Specialized Agent Ecosystem

The framework has **19 specialized agents**. The primary assistant dispatches 18; `coordinador-propuesta` is the pipeline reference and is not dispatched:

| Agent | Suggested model | Responsibility |
|---|---|---|
| `coordinador-propuesta` | Sonnet | Canonical reference for the pipeline, dispatch and final assembly of `main.tex`. |
| `investigador` | Opus | Subproblems and research question (§3), hypothesis (§5), objectives (§6, §7), conceptual framework (§8), objective tree and, in novelty mode, pillars and hypotheses. |
| `redactor` | Opus | Narrative prose (§2, §9 to §12, §14, §15, §17, §18 and front matter). |
| `grant-flow-auditor` | Sonnet | Micro-stylistic audit of cadence, active voice and removal of lexical friction. |
| `insumos-observador` | Sonnet | Intake and structuring of user inputs (PDFs, papers, TDRs, funding calls). |
| `bibliografo-propuesta` | Sonnet | Building the state of the art (§4) and the BibTeX bibliography (§16, ≥65 APA refs). |
| `revisor` | Sonnet | Formal validation at each review gate (PASS/FAIL). |
| `presupuestador` | Sonnet | Financial breakdown (§13): table of budget items, co-funding and exact arithmetic. |
| `disenador-tikz` | Sonnet | Authoring the JSON specification of the diagrams (never writes LaTeX directly). |
| `revisor-figuras` | Haiku | Visual judgment (scale, legibility, harmony) on the PNG render of the figures. |
| `revisor-redundancia` | Sonnet | Redundancy across sections, read-only, on the report from `scripts/estilo_es.py` (Phase 7 and, in SGR, the end of Phase 6.47). |
| `tikz-optimizer` | Haiku | Assisted correction of JSON specifications when compilation or the audit fails. |
| `juez-sgr` | Opus | Final judge of the SGR flow: estimated score with the official rubric, inconsistency alerts and improvement actions (advisory, does not change the `revisor` verdict). |
| `juez-avance` | Opus | Progress judge in both flows: scores the proposal up to the tree, the novelty or complete (`final` stage), or a reconstructed base draft (`borrador` stage), and records summary, strengths, weaknesses and alerts (advisory). |
| `juez-final` | Opus | Final judge of the base and thesis flows: per-criterion ratings with verbatim quotes, errors, revisions and rounds; the script derives score and verdict (advisory). |
| `traductor` | Opus | Outside the pipeline: translates the pending blocks and fragments of the manuscript into the other language with the target language's skills and saves them with `scripts/traducir.py store`, which judges their fidelity. |
| `revisor-traduccion` | Sonnet | Outside the pipeline: reads the translation's style audit (`auditoria.json`) and returns corrections per block; it only reads, and rejects an audit older than the last save. |
| `revisor-estilo-sgr` | Sonnet | SGR flow only: audits and polishes style, third-person voice, per-section lexicon and redundancy according to the DNP's MGA (`estilo-sgr` skill); takes the place of `grant-flow-auditor` before each `revisor`. |
| `explorador-convocatorias` | Sonnet | Outside the pipeline: searches related funding calls (LIA bank, fixed sources and web), applies the eligibility rules for Colombia and writes `convocatorias/oportunidades.json`. |

---

## Scientific Writing and Humanization Skills

The prose the framework generates goes through the skills in `.claude/skills/`: two for Spanish, two for English and one that adjusts the first ones in the SGR flow. Another skill builds the paper constellation.

### 1. `estilo-natural-es` (Humanization and Educated Academic Prose)
A catalog of **35 patterns of mechanical prose** (checked against *humanizer-mit* and grounded in the educated academic standard of Colombian Spanish):

- **Removal of Empty Formulas:** Removes cosmic openings (*"En el vasto horizonte..."*, "In the vast horizon..."), artificial closing gerunds (*"garantizando así...", "logrando un impacto..."*, "thus guaranteeing...", "achieving an impact..."), inflated significance (*"un hito fundamental", "un paso crucial"*, "a fundamental milestone", "a crucial step"), false ranges (*"desde X hasta Y pasando por Z"*, "from X to Y by way of Z") and the systematic rule of three adjectives.
- **Strict Ban on Anglo-Saxon Dashes:** The use of em dashes (` — `) or double hyphens (`--`) in narrative prose is strictly forbidden. Asides are resolved naturally with commas, semicolons or parentheses.
- **Burstiness and Cadence Variation:** Combines short, direct sentences (10–15 words) with well-built complex sentences (25–35 words), removing synthetic metric monotony.
- **70/30 Vocabulary Rule:** 70% precise and direct technical vocabulary; 30% analytical terms with formal conceptual richness.
- **Absolute Factual Fidelity:** Preserves 100% of numeric figures, monetary values, percentages, dates, budgets, LaTeX commands and APA BibTeX citation keys.

### 2. `depuracion-redundancias-es` (Argumentative Coherence Within a Section)
- Checks that each paragraph introduces a genuine argumentative advance.
- Eradicates the repetition of ideas in different verbal dress within one section.
- Ensures that the link between subproblems, objectives and methodology is clean and free of redundancy.

### 3. Style and redundancy score (`scripts/estilo_es.py`)
Gives a readability index from 0 to 100 per section and per document, visible in the **Style and redundancy** drawer of the board's PDF preview. It measures long sentences, lexical variety, repeated formulas and duplicated sentences across sections. A list of protected terms respects the MGA vocabulary and the required verbatim copies. The index does not fail a section; what blocks is `verificar`, if the polishing changed a figure, a citation or a label. The `revisor-redundancia` agent reviews, read-only, the repetition of ideas across sections. The drawer opens over the compiled `main.pdf`: "Locate" searches for the finding's sentence in the main viewer, jumps to its page and highlights it.

### 4. `estilo-natural-en` and `depuracion-redundancias-en` (English runs)
A project with `lang: en` (`morfeo init --lang en` or `morfeo config lang en`) writes its prose in English and polishes it with these two counterparts of the skills above. They keep the same red lines: figures, dates, amounts, citation keys, labels and paragraph count intact, with no em dashes or double hyphens. Their catalog covers the patterns of academic English in proposals: worn vocabulary (*delve*, *tapestry*, *pivotal*, *leverage*), significance formulas, trailing gerunds, reflexive triads, negative parallelisms, stacked hedging and the calques a Spanish-speaking author tends to carry over (*investigation group*, *realize a study*, *actual situation*). `scripts/estilo_en.py` gives the score with the same engine and the same report schema as `estilo_es.py`, and also accepts its command names (`auditar`, `verificar`).

### 5. `estilo-sgr` (SGR flow only)
- Adjusts the two skills above to an investment project of the General Royalties System: third person («El proyecto…», «Este proyecto busca…», «La presente propuesta se enmarca…», that is, "The project…", "This project seeks…", "This proposal falls within…"), no first person, and the Spanish impersonal with «se».
- Writing patterns per chapter of Annex 2 and forbidden, discouraged and favored lexicon per section in `scripts/sgr/lexico_sgr.json`, verified by `scripts/estilo_sgr.py`.
- Respects the texts that must be repeated verbatim (title, objectives, products, activities) and applies the MGA verb veto only to activity names. Evidence in `docs/sgr/patrones_redaccion_sgr.md`.

### 6. `constelacion-sota` (paper graph)
Builds the state-of-the-art constellation: one system per paper, with planets that quote its abstract verbatim. `scripts/check_atlas.py` validates it and `scripts/render_atlas.py` draws it in `grafos/papers-graph.html`. `bibliografo-propuesta` uses it in Phases 1a and 1c.

### 7. `fundamentos-tesis` (thesis flow only)
Keeps the theory of a long thesis coherent: a notation contract agreed before writing, foundations written in parts and assembled by `scripts/tesis_fundamentos.py`, one card and one diagram per method (problem, cost, mapping, limits), and the steps to turn a finished paper into a chapter without moving a figure. `tesis.py check` warns when the assembled section is older than its parts. It also asks for the domain concepts to be shown on the thesis data and for every cost, measure and statistical test a chapter uses to be explained.

### 8. `lectura-tesis` (thesis flow only)
Keeps a long thesis readable: very short subsections are merged, no paragraph opens with a title, and the discussion and the limitations are one argument. `tesis.py check` points at the places to read again, and `tesis.py comparar <RUN_ROOT> <copy>` proves that a restructuring lost no figure, citation or label.

---

## Formatting and Editorial Style Invariants

The final LaTeX document meets strict typographic and institutional specifications:

- **Typography and Size Hierarchy (-2 sizes):**
  - Base document compiled at `11pt` (`\documentclass[11pt,a4paper]{article}`), one size smaller than the 12pt standard.
  - Main project title on the cover/header: `\Large\bfseries` (two sizes down from `\LARGE`).
  - Body sections (`\section`): `\large\bfseries` (12pt, two sizes down from `\Large`), set with `\usepackage{sectsty}`.
  - Subsections (`\subsection`) and subsubsections (`\subsubsection`): `\normalsize\bfseries`.
- **Institutional Header and Footer:**
  - Set up with `fancyhdr` with the official institutional logos of the Artificial Intelligence Laboratory (LabIA), Universidad Nacional de Colombia (UNAL) and the Control and Digital Signal Processing Group (GCPDS).
- **§1 Front-Matter Rule:**
  - The title and institutional identification are compiled exclusively in the header block of `main.tex`. No numbered body section or `01_titulo_identificacion.tex` file is included; the numbered body starts at §2 Justification and relevance (`\setcounter{section}{1}`).
- **Concrete, Humanized Captions:**
  - Every table and figure caption (`\caption{...}`) must be concrete, informative and humanized by applying `estilo-natural-es`.
  - Empty mechanical descriptions are forbidden (*"las barras azules representan..."* or *"las raíces agrupan causas..."*, "the blue bars represent...", "the roots group causes..."); captions must state the actual scientific or methodological content, or the study groups.
  - Strict ban on `--` or ` — ` dashes in captions.
- **Independence from Engram:**
  - The framework, its flows, scripts and agents are **100% autonomous and portable on disk**. They do not require Engram. If Engram is available, it acts as a passive cache; if it is not installed, the framework works with identical fidelity on any operating system or CLI agent.

---

## Pipeline Flow and Review Gates

This is the path of the base flow. SGR adds eight units to it (direct causes, territory, value chain, products, components, annexes and requirements) and the thesis follows its own phases; both are described in [`docs/operacion-pipeline.md`](docs/operacion-pipeline.md).

```text
Phase 0    Input intake and TDR / draft classification
  │
  ├── [GATE G0.5] Approval of the section table adjusted to the TDR
  │
Phase 1a   Early scoping and preliminary subproblems
  └── [GATE G1a] Reviewer verdict
  │
Phase 1b   Problem tree and objective tree (MGA rules, both flows)
  ├── TikZ loop: arbol_problemas figure (deterministic render)
  └── [GATE G1b] Reviewer verdict and approval in the trees tab
  │
Phase 1c   Q1/Q2 SOTA corpus and bibliography seed
  └── [GATE G1c] Reviewer verdict
  │
Phase 1    Summarized MGA and problem description (§3) with the question
  └── [GATE G1] Reviewer verdict
  │
Phase 2    State of the art (§4, ≥39 Q1/Q2 refs) and hypothesis (§5)
  ├── TikZ loop: estado_arte figure
  └── [GATE G2] Reviewer verdict
  │
Phase 3    Justification and relevance (§2, explicit TRL 6/7)
  └── [GATE G3] Reviewer verdict
  │
Phase 4    General objective (§6) and 3 specific ones (§7), mapped 1:1 to the subproblems
  └── [GATE G4] Reviewer verdict
  │
Phase 5    Conceptual framework (§8) and work team (§9, roles derived from §7)
  └── [GATE G5] Reviewer verdict
  │
Phase 5.5  Articulated methodology (§10)
  ├── TikZ loop: metodologico figure
  └── [GATE G5.5] Reviewer verdict
  │
Phase 6    Expected results (§11) and ethical considerations (§12)
Phase 6.4  Financial budget (§13)
  └── [GATE G6.4] Reviewer verdict
  │
Phase 6.45 Schedule (§14, Gantt), expected products (§15, xltabular) and bibliography (§16)
Phase 6.46 Community engagement (§17) and social appropriation of knowledge (§18)
  └── [GATE G6.46] Reviewer verdict
  │
Phase 6.5  Front matter (Abstract, Executive summary, Keywords)
  └── [GATE G6.5] Reviewer verdict
  │
Phase 7    Final cross-audit and assembly of main.tex
  └── [GATE G7] Final approval and PDF/DOCX compilation
```

### The full flow, as a diagram

The diagram shows each stage in this order with its command, its specialized agents, its human review gates and what it leaves on disk. The interactive version, with links to the source code of each node and offline visual navigation, is at:

👉 [`docs/diagrams/morfeo-pipeline-flow.en.html`](docs/diagrams/morfeo-pipeline-flow.en.html) *(opens in any web browser; generated with [Archify](https://github.com/tt-a1i/archify) and validated with `archify check`). Its source and specification live in [`docs/diagrams/`](docs/diagrams/README.md).*

A thesis follows a different path, with phases T0 to T10 and two modalities: [`docs/diagrams/morfeo-tesis-flow.en.html`](docs/diagrams/morfeo-tesis-flow.en.html). The "Overview" tab of the board shows the diagram that matches the project's flow.

[![Morfeo IA: architecture, pipeline and review gates](docs/diagrams/morfeo-pipeline-flow.en.png)](docs/diagrams/morfeo-pipeline-flow.en.html)

- **Flow Diagram (Mermaid/SVG):** Also view the BPMN sequence in [`docs/pipeline-flow.svg`](docs/pipeline-flow.svg) or review the design notes in [`docs/pipeline-flow.md`](docs/pipeline-flow.md).

---

## Knowledge Graph Layer (Codebase-Memory)

Morfeo integrates the graph layer through the `codebase-memory` MCP server (npm package `codebase-memory-mcp`, with the version pinned in `.mcp.json`), which indexes each Markdown file as a document with one node per heading. It manages two corpora per run:

1. **`<run-id>-papers`:** Indexes the repository of scientific literature collected in `artefactos/scoping/papers/`, extracting concept clusters and topic relations into `grafos/papers-graph-report.md`.
2. **`<run-id>-vault`:** Indexes the Obsidian-compatible Markdown mirror in `artefactos/vault/`, evaluating the connectivity of ideas between sections and inputs in `grafos/vault-graph-report.md`.

The `scripts/graph_html.py` script generates an interactive HTML visual twin for each graph (`grafos/<corpus>-graph.html`), which lets you inspect the concept network both locally and from the viewer of the web control panel.

---

## Deterministic TikZ Diagram Loop

The diagrams (problem tree, state-of-the-art map and methodology diagram) are not hand-coded in LaTeX. The geometry is generated by a deterministic compiler:

```bash
python3 scripts/figura.py <name> --spec specs/<name>.spec.json
```

1. **Diseñador-TikZ** writes only the specification in JSON format (`specs/<name>.spec.json`).
2. `render_tikz.py` computes optimal widths, evenly spaced columns and anchors, and applies the institutional palette (UNAL, LabIA, GCPDS).
3. `compile_tikz.py` compiles the figure and runs the deterministic autofix on `Overfull \hbox` warnings.
4. `audit_tikz.py` mechanically validates 17 technical criteria (including legibility and physical dimensions).
5. **Revisor-Figuras** gives a visual judgment only on scale, harmony and centering from the pre-generated PNG render.
6. In case of error, **Tikz-Optimizer** adjusts the JSON specification (never the LaTeX).

---

## Run Structure and Data Privacy

Each written proposal lives in a self-contained directory under `proposals/<run-id>/` with exactly four subdirectories:

| Subfolder | Purpose | Owner |
|---|---|---|
| `insumos/` | User inputs: funding calls, TDR, papers, base proposals, idea notes. | The user |
| `artefactos/` | Intermediate products: `estado_propuesta.md`, `insumos.md`, `pipeline/`, scoping and Obsidian vault. | The pipeline |
| `grafos/` | Graph analysis reports (`codebase-memory`) and interactive HTML twins. | The dispatcher |
| `redaccion/` | Compilable LaTeX project: `main.tex`, `sections/`, `refs.bib`, `main.pdf`, `main.docx`, scripts and logos. | The agents |

> [!IMPORTANT]
> **Guaranteed Privacy and Intellectual Property Protection:**
> The whole `proposals/` folder (including active and archived runs, pointers and registries) is strictly excluded in `.gitignore`. **No data, draft, figure, LaTeX file or PDF of your proposals is ever synced to GitHub**. The repository hosts only the framework, the agents, the templates and the orchestration tools.

---

## Export, Share and Continue on Another Computer

Because the `proposals/` folder is protected by `.gitignore` and is never pushed to GitHub, to safeguard the intellectual property of the proposals, Morfeo includes native commands to package, transfer and import complete projects with all their artifacts.

### 1. On the source computer (Export)

To package the active proposal together with its inputs, generated artifacts, graphs, editorial marks, LaTeX sources and compiled PDF:

```bash
# Export the active run (generates <proyecto>-<corrida>.tar.gz)
morfeo export

# Or specify a file name or the ZIP format
morfeo export -o mi-propuesta.tar.gz
morfeo export -o mi-propuesta.zip --format zip

# All runs of the project
morfeo export --all-runs

# Or from the AI assistant
/propuesta-exportar
```

The packaging automatically excludes temporary build files (`.aux`, `.log`, `.synctex.gz`, `__pycache__`) but keeps `main.pdf`, `main.docx` and all the methodological data intact.

---

### 2. On the destination computer (Continue or Review)

The generated archive is **completely self-contained**. The person who receives it has two ways to continue:

#### Option A: Using the Morfeo CLI (Recommended)

If the recipient has Morfeo installed (`pip install propuestasmorfeo-ia`):

```bash
# 1. Import and unpack into the desired folder
morfeo import mi-propuesta.tar.gz ~/propuestas/salud-mental

# 2. Enter the project and bring it to the installed version
cd ~/propuestas/salud-mental
morfeo upgrade

# 3. Launch the interactive Command Center
morfeo ui

# 4. Inspect progress and gates
morfeo status

# 5. Or continue writing with the AI assistant (Claude Code, OpenCode, Pi or Antigravity)
/propuesta-continuar
```

#### Option B: Without Morfeo installed (Pure portability)

If the recipient does not have Morfeo installed yet, or only wants to audit the deliverables:

```bash
# Unpack with standard operating-system tools
tar -xzf mi-propuesta.tar.gz
# Or if it is a ZIP: unzip mi-propuesta.zip

cd <carpeta-descomprimida>
```

Inside they will find:
- `proposals/<run-id>/redaccion/main.pdf`: the compiled scientific document, ready to read.
- `proposals/<run-id>/redaccion/sections/`: all the sections in editable LaTeX.
- `proposals/<run-id>/grafos/*.html`: the interactive twins of the literature and vault graphs (they open in any browser).
- `proposals/<run-id>/insumos/`: all the TDRs, papers and notes contributed by the original author.
- To compile the PDF locally: `./scripts/compilar-pdf.sh` or `cd proposals/<run-id>/redaccion && ./build.sh`.

---

## Downloadable Sample Project

The repository publishes a complete, finished proposal so that it can be studied without running the pipeline from scratch. It is the run `2026-09-tept-depresion-ia-portable`: a portable artificial intelligence system to identify patterns of depression associated with post-traumatic stress in university students. Every phase of the framework left its trace on disk, and that is what is worth looking at.

The package is downloaded from the [v0.5.2 release](https://github.com/LIAUNAL/propuestasmorfeo-ia/releases/tag/v0.5.2). The asset is called `RedaccionPropuestas-2026-09-tept-depresion-ia-portable.zip` (68 MB) and the `.tar.gz` variant has the same content.

### What it contains

| Metric | Value |
|---|---|
| Document sections | 19 |
| Body words | 29,687 |
| In-text citations | 220 |
| BibTeX entries | 108 |
| Approved gates | 13 of 13 |
| Pages of the compiled PDF | 59 |
| Packaged files, without the manifest | 691 |

### How to open it

```bash
# With Morfeo installed: import and enter
morfeo import RedaccionPropuestas-2026-09-tept-depresion-ia-portable.zip ~/propuestas/ejemplo-salud-mental
cd ~/propuestas/ejemplo-salud-mental

# Run status and interactive board
morfeo status
morfeo ui
```

Without Morfeo installed, just unpack it with your system's tool (`unzip` or `tar -xzf`) and open the files directly. The PDF and the HTML twins of the graphs can be read in any browser.

### Suggested tour

1. **The finished document.** `proposals/2026-09-tept-depresion-ia-portable/redaccion/main.pdf` is the 59-page deliverable. There is also a Word version in `main.docx`.
2. **The LaTeX sources.** `redaccion/sections/` holds the 19 sections, one per file, and `redaccion/specs/` the JSON specifications of the three TikZ diagrams (problem tree, state-of-the-art map and methodology diagram).
3. **The bibliography.** `redaccion/refs.bib` gathers 108 entries in APA author-year format; `redaccion/etiquetas.json` resolves the cross-references.
4. **The run board.** `artefactos/estado_propuesta.md` records the `next_step` pointer, the approved gates and the accumulated telemetry.
5. **The phase log.** `artefactos/pipeline/` has one file per pipeline unit, from Phase 0 to the close of Phase 7, with what each agent decided and what evidence it left.
6. **The literature corpus.** `artefactos/scoping/` holds the paper records and `artefactos/vault/` their Obsidian-compatible Markdown mirror.
7. **The knowledge graphs.** `grafos/` carries the `codebase-memory` reports in Markdown and their navigable twins `papers-graph.html` and `vault-graph.html`.
8. **The entry inputs.** `insumos/` keeps the call's TDR, the official annexes and the idea notes that fed the run.
9. **The administrative paperwork.** `artefactos/kit/` gathers the form fields ready to paste and `artefactos/anexos/` the nine letters in Markdown, DOCX and PDF.

### The board on the sample

`morfeo ui` starts the Command Center on the imported run. The flowchart shows the 13 approved gates, the viewer opens the 59-page PDF with the editorial annotation tools, and the telemetry panel reports the 55.1 million tokens and the 908 tool-uses the writing consumed.

### Before reusing it

The package is a real proposal, not a synthetic corpus. It includes the identification data of the teaching and student team and the documents of the call. It is best treated as reference material of the Laboratory, citing its origin when any part is reused.

---

## Supported Runtimes

The framework supports multi-runtime execution from a single source of truth:

- **Claude Code (Canonical):** Main definition in `.claude/agents/` and `.claude/commands/`.
- **Google Antigravity:** Port generated in `.agent/workflows/` and `.agent/skills/`.
- **OpenCode:** Port generated in `.opencode/agents/` and `.opencode/commands/`.
- **Pi:** Port generated in `.pi/agents/` and `.pi/prompts/`.

To synchronize and validate the secondary ports after any change to the base files:

```bash
# Regenerate the ports after editing .claude/
python3 scripts/gen-opencode.py && python3 scripts/gen-pi.py && python3 scripts/gen-antigravity.py

# Check that there is no drift (exits with a non-zero code if there is)
python3 scripts/gen-opencode.py --check
python3 scripts/gen-pi.py --check
python3 scripts/gen-antigravity.py --check
```

---

## Automated Tests

The project has a full suite of unit and integration tests that check the integrity of the CLI, the board's web server, diagram compilation and the consistency of the manifest:

```bash
python3 -m unittest discover -s tests -p "test_*.py"
```

The board's JavaScript (PDF viewer, "Run" button, trees tab) is tested by running the real file under jsdom:

```bash
npm install
npm test
```

---

## License

Distributed under the [Apache 2.0](LICENSE) license. Developed by the **Artificial Intelligence Laboratory of Universidad Nacional de Colombia Sede Manizales**.

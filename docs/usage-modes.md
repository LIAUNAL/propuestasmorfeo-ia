# How to use the framework

Operator guide: which flow to choose, how to start a proposal and how to move
forward to the PDF. The terminal commands are in [`marco-cli.md`](marco-cli.md)
and the internal details of the pipeline in [`operacion-pipeline.md`](operacion-pipeline.md).

Walkthrough with real examples: [interactive guide](https://liaunal.github.io/propuestasmorfeo-ia/), with one path for an
applied-AI research project and [another for a postgraduate thesis](https://liaunal.github.io/propuestasmorfeo-ia/?flow=thesis). Drafts
and the royalties flow are in [Other paths](https://liaunal.github.io/propuestasmorfeo-ia/#otros-1). To share the result on the web, see
[Publish a page of your project](https://github.com/LIAUNAL/propuestasmorfeo-ia/blob/main/docs/github-pages.md).

---

## 1. Choose the flow

The flow is set when the project is created and does not change afterwards.

| Flow | What it is for | How to create it | Units | Gates |
|---|---|---|---|---|
| `base` | Applied research proposal in AI | `morfeo init <dir>` | 17 | 14 |
| `sgr` | Project for Colombia's General Royalties System (SGR), with the MGA methodology | `morfeo init <dir> --sgr` | 25 | 22 |
| `propuesta` | Graduate thesis proposal; papers already written may enter as chapters | `morfeo init <dir> --flujo tesis --modalidad propuesta` | 10 | 9 |
| `final` | Finished thesis, with one chapter per paper | `morfeo init <dir> --flujo tesis --modalidad final` | 11 | 10 |

`propuesta` and `final` are the two modes of the `tesis` flow. The base flow is
written in Spanish or in English (`--lang`), the SGR flow only in Spanish and
the thesis only in English.

A **unit** is one step of the pipeline. A **gate** is the point where the
`revisor` (reviewer) gives its verdict and you approve before moving on. Gate
G0.5 runs only if there are terms of reference (TDR).

---

## 2. From the idea to the PDF

```bash
morfeo init ~/propuestas/mi-propuesta --title "Title"
cd ~/propuestas/mi-propuesta
morfeo ui           # board, in one terminal
claude              # assistant, in another terminal
```

```text
/propuesta-init <idea>     creates and activates proposals/<run-id>/
/propuesta-insumos         prepares the zones of insumos/
                           (copy the TDR, the papers and the draft here)
/propuesta-analizar        classifies the inputs and resolves gate G0.5
/propuesta-continuar       advances one unit; repeat until it finishes
```

```bash
morfeo compile             # main.pdf
morfeo compile --docx      # main.docx
```

Each command ends by saying which one comes next. The board offers the same with
the "Next" button, and `morfeo status` shows it in the terminal. The CLI prints
its messages in Spanish.

**In a single session:** `/propuesta <idea>` goes through the same pipeline
without stopping between units. It still stops at each gate.

---

## 3. Prepare the inputs

The inputs live inside the run, in `proposals/<run-id>/insumos/`. None of them
is shared with another run or versioned in git.

| Folder | What to put there | What it is for |
|---|---|---|
| `tdr/` | Terms of reference or call rules | They set the structure, the budget caps, the duration and the criteria |
| `draft/` | Previous proposal | Seed of the problem, or basis of a rebuild (§5) |
| `background/` | Papers, data and notes | Context |
| `doc-secciones/` | List of mandatory sections | Needed if the TDR does not list them |
| `ideas/` | `idea.md` or other notes | Scientific seed, which is adapted to the TDR |
| `evaluaciones/` | Reviews from evaluators, in `ronda-N/<evaluator>/` | `/propuesta-reconstruir` reads them |

You can also leave the files loose in `insumos/`: the `insumos-observador` agent
walks the whole folder. A clear name, such as `TDR-MinCiencias-2026.pdf`, helps
to classify them; if any doubt remains, it asks you.

**Where the idea comes from.** First, from the text you write in the command; if
there is none, from `ideas/idea.md`; and if that file is still empty, the
assistant asks you for it.

**How the files are read.** `scripts/pdf_to_md.py` converts the PDFs to Markdown
and applies OCR only to the scanned pages. DOCX, PPTX and XLSX files go through
`markitdown`. The result is stored in `artefactos/insumos.md`.

---

## 4. What you will be asked

The intake asks only what it cannot resolve from your message or your files:

1. The research idea.
2. Which file is the TDR and which is the draft, if in doubt.
3. Whether there is a previous draft, when it finds none.
4. Whether to adjust the guide to the TDR (gate G0.5).
5. The duration and the budget cap, if the TDR does not give them.
6. The people on the team. They are never invented.

If the TDR does not list its sections and you do not provide that list, G0.5 is
blocked. You can add the document or continue with the base guide.

---

## 5. Start from a draft

| Situation | Path |
|---|---|
| You want a new proposal that makes use of an earlier text | Leave it in `insumos/draft/` and follow the normal pipeline: the draft guides the problem and the sections are written anew |
| You want to rebuild and improve an already written proposal | `/propuesta-reconstruir`: it rebuilds it with citations from the draft, judges it and proposes an improvement plan that you approve |
| You must respond to the evaluators | Leave their reviews in `insumos/evaluaciones/` and use `/propuesta-reconstruir aplicar`; then `/propuesta-reconstruir carta` puts together the point-by-point response |

The draft can be PDF, DOCX, TEX, MD or TXT.

---

## 6. Work with several proposals

A project can have many runs, but only one is active: the one that
`proposals/.current-run` points to.

```text
/propuesta-limpiar          closes the active run; its folder stays intact
/propuesta-init <idea>      creates the next one
```

The identifier is derived from the date and the idea (`2026-07-siun-alianzas`).
To choose it, write `run-id=<value>` before the idea, using only lowercase
letters, numbers and hyphens. When you switch proposals, it is best to open a
new assistant session.

To share a run, use `morfeo export` and `morfeo import`.

---

## 7. Support commands

They are not part of the pipeline: none of them approves gates or moves the next
step.

| Command | What it delivers |
|---|---|
| `/propuesta-convocatorias` | Funding calls related to the idea, on the board |
| `/propuesta-novedad` | Novelty pillars and hypotheses |
| `/propuesta-juez-avance <stage>` | Progress judge: score, strengths and weaknesses up to that stage |
| `/propuesta-juez-final` | Final judge of the base and thesis flows: rubric, quotes, revisions and rounds |
| `/propuesta-juez` | Final judge: estimated score with the funding call's rubric (SGR) |
| `/propuesta-traducir <en\|es>` | Version of the manuscript in the other language |
| `/propuesta-presentacion` | HTML presentation for the defense |

---

## 8. Supported assistants

| Assistant | Folder | How to open it |
|---|---|---|
| Claude Code (primary) | `.claude/` | `claude` |
| OpenCode | `.opencode/` | `opencode` |
| Pi | `.pi/` | `pi`; the first time, trust the project |
| Google Antigravity | `.agent/` | `agy` |

All four use the same commands and need an interactive session, because the
gates wait for your answer. `.opencode/`, `.pi/` and `.agent/` are generated
from `.claude/`; do not edit them by hand.

---

## 9. Bibliography

1. The agents search real catalogs (Consensus, OpenAlex, Crossref, Semantic
   Scholar, PubMed and arXiv).
2. Each work is recorded in a card in `artefactos/scoping/papers/`.
3. Its existence is verified before it enters `redaccion/refs.bib`. If it cannot
   be confirmed, it is discarded.
4. Citations use the APA author-year format.
5. `scripts/check_run.py` checks the minimums of the guide: 13 references in §2,
   39 in §4 and 65 in total.

The thesis has its own minimums, defined in `guiaTesis_Agente.md`.

---

## 10. What Morfeo does not do

| Expectation | Reality |
|---|---|
| Run everything without supervision | There are always gates that you approve |
| Write from `morfeo` in the terminal | The writing happens in the assistant; `morfeo` manages the project |
| Keep editing the PDF or DOCX you brought | The sections are written in LaTeX, in `redaccion/sections/` |
| Change the flow of an existing project | Create another project with the right flow |
| Use Codex | It is not supported |

---

## 11. Going further

- Phases in a diagram: [`pipeline-flow.md`](pipeline-flow.md)
- Framework rules and agents: [`AGENTS.md`](../AGENTS.md)
- What each section asks for: `guiaProyectosIA_Agente.md`,
  `guiaProyectosIA_Agente_Regalias.md` and `guiaTesis_Agente.md`
- Required programs: [`REQUIREMENTS.md`](../REQUIREMENTS.md)

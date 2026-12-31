# Base pipeline flow

Phases and gates of the base flow, from the inputs to the finished document. The
full procedure is in `.claude/commands/propuesta.md` and the unit table in
`.claude/commands/_propuesta-steps.md`.

The [interactive guide](https://liaunal.github.io/propuestasmorfeo-ia/#insumos-1) walks through these phases one by one with a
real proposal, and [its list of gates](https://liaunal.github.io/propuestasmorfeo-ia/#gates) summarizes what each one checks.

- **Diamonds:** decisions and gates. At every gate the flow stops until the user
  approves.
- **Blue boxes:** the two knowledge graphs and the logbook, which progress
  alongside the main flow.
- **Double border:** enters the figure loop, drawn only once, separately.

The SGR and thesis flows have more phases or their own phases; see
[`operacion-pipeline.md`](operacion-pipeline.md).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "curve": "linear"}} }%%
flowchart TD
    Start(["/propuesta-init creates and activates the run"]) --> F0

    subgraph F0["Phase 0. Inputs and classification"]
        Guard{"Is another run<br/>active?"} -->|yes, confirmed| Close["Closed as archived;<br/>its folder stays intact"]
        Guard -->|no| Insumos["insumos-observador<br/>reads and classifies insumos/"]
        Close --> Insumos
        Insumos --> Ambig{"Ambiguous<br/>file?"}
        Ambig -->|yes| Ask["The user confirms"] --> Route["TDR, draft and idea"]
        Ambig -->|no| Route
    end

    F0 --> HasTDR{"Is there a TDR?"}
    HasTDR -->|yes| F05
    HasTDR -->|no| F1a

    subgraph F05["Phase 0.5. Guide adjusted to the TDR"]
        Guia["investigador<br/>guia_ajustada_TDR.md"] --> G05{"G0.5: the user approves<br/>the section table"}
        G05 -->|changes| Guia
    end
    G05 -->|approved or skipped| F1a

    subgraph F1a["Phase 1a. Initial exploration"]
        Scope["bibliografo-propuesta<br/>5 Q1/Q2 papers from the last 2 years"] --> Early["investigador<br/>3 subproblems"]
        Early --> G1a{"G1a: the user approves<br/>papers and subproblems"}
        G1a -->|changes| Scope
    end
    G1a -->|approved| F1b

    subgraph F1b["Phase 1b. Problem and objective trees"]
        Tree["investigador<br/>causes = subproblems"] --> Fig1[["Figure loop<br/>arbol_problemas"]]
        Fig1 --> Obj["investigador<br/>objective tree"]
        Obj --> G1b{"G1b: revisor and user<br/>approve the two trees"}
        G1b -->|FAIL| Tree
    end
    G1b -->|approved| F1c

    subgraph F1c["Phase 1c. State-of-the-art corpus"]
        Corpus["bibliografo-propuesta<br/>30 to 40 grouped papers"] --> G1c{"G1c: the user<br/>approves the corpus"}
        G1c -->|changes| Corpus
        G1c -->|approved| Refs["bibliografo-propuesta<br/>writes refs.bib"]
    end
    Refs --> F1

    subgraph F1["Phase 1. Problem description (§3)"]
        Mga["investigador<br/>MGA summary and §3"] --> A1["grant-flow-auditor"]
        A1 --> G1{"G1: revisor"}
        G1 -->|FAIL| Mga
    end
    G1 -->|PASS| F2

    subgraph F2["Phase 2. State of the art and hypothesis (§4 and §5)"]
        Sota["bibliografo-propuesta §4<br/>39 or more Q1/Q2 references"] --> A2["grant-flow-auditor"]
        Hip["investigador §5<br/>hypothesis"] --> A2
        A2 --> Fig2[["Figure loop<br/>estado_arte"]]
        Fig2 --> G2{"G2: revisor"}
        G2 -->|FAIL| Sota
    end
    G2 -->|PASS| F3

    subgraph F3["Phase 3. Rationale and relevance (§2)"]
        Just["redactor §2<br/>6 or more paragraphs, 13 or more references"] --> A3["grant-flow-auditor"]
        A3 --> G3{"G3: revisor"}
        G3 -->|FAIL| Just
    end
    G3 -->|PASS| F4

    subgraph F4["Phase 4. Objectives (§6 and §7)"]
        Objs["investigador<br/>one objective per subproblem"] --> A4["grant-flow-auditor"]
        A4 --> G4{"G4: revisor"}
        G4 -->|FAIL| Objs
    end
    G4 -->|PASS| F5

    subgraph F5["Phase 5. Conceptual framework and team (§8 and §9)"]
        Marco["investigador §8<br/>redactor §9"] --> A5["grant-flow-auditor"]
        A5 --> G5{"G5: revisor"}
        G5 -->|FAIL| Marco
    end
    G5 -->|PASS, the PDF is compiled| F55

    subgraph F55["Phase 5.5. Methodology (§10)"]
        Met["redactor §10"] --> A55["grant-flow-auditor"]
        A55 --> Fig3[["Figure loop<br/>metodologico"]]
        Fig3 --> G55{"G5.5: revisor"}
        G55 -->|FAIL| Met
    end
    G55 -->|PASS, the PDF is compiled| F6

    subgraph F6["Phase 6. Results and ethics (§11 and §12), no gate"]
        Res["redactor §11 and §12"] --> A6["grant-flow-auditor"]
    end
    F6 --> F64

    subgraph F64["Phase 6.4. Budget (§13)"]
        Pres["presupuestador"] --> Loop{"The user adjusts<br/>with no round limit"}
        Loop -->|changes| Pres
        Loop -->|approves| G64{"G6.4: revisor<br/>arithmetic, cap and line items"}
        G64 -->|FAIL| Pres
    end
    G64 -->|PASS| F645

    subgraph F645["Phase 6.45. Schedule, products and bibliography (§14 to §16), no gate"]
        Cron["redactor §14 and §15<br/>bibliografo-propuesta §16"] --> A645["grant-flow-auditor"]
    end
    F645 --> F646

    subgraph F646["Phase 6.46. Communities and social appropriation (§17 and §18)"]
        Com["redactor §17 and §18"] --> A646["grant-flow-auditor"]
        A646 --> G646{"G6.46: revisor"}
        G646 -->|FAIL| Com
    end
    G646 -->|PASS| F65

    subgraph F65["Phase 6.5. Abstract, executive summary and keywords"]
        Front["redactor"] --> A65["grant-flow-auditor"]
        A65 --> G65{"G6.5: revisor"}
        G65 -->|FAIL| Front
    end
    G65 -->|PASS| F7

    subgraph F7["Phase 7. Final audit and assembly"]
        Red["revisor-redundancia"] --> G7{"G7: revisor<br/>whole document"}
        G7 -->|FAIL| Fix["The section is fixed"] --> Red
        G7 -->|PASS| Pdf["main.tex, main.pdf and main.docx"]
    end
    F7 --> End(["Finished proposal"])

    subgraph Fig["Figure loop (the three diagrams)"]
        Spec["disenador-tikz<br/>writes the JSON spec"] --> Run["figura.py<br/>draws, compiles and audits"]
        Run --> Ok{"Does the audit<br/>pass?"}
        Ok -->|"no, at most 4 attempts"| Opt["tikz-optimizer<br/>corrects the spec"] --> Run
        Ok -->|yes| Vis["revisor-figuras<br/>a single visual judgment"]
        Ok -->|attempts exhausted| Esc["The user decides"]
    end

    subgraph Know["In parallel to the flow"]
        KP["Papers graph<br/>Phases 1a, 1c and 2"]
        KV["Vault graph<br/>from Phase 1c"]
        KL["Logbook<br/>artefactos/pipeline/"]
    end

    classDef gate fill:#fff3cd,stroke:#b8860b,stroke-width:1px
    classDef know fill:#e6f0ff,stroke:#4a6fa5,stroke-width:1px
    class Guard,Ambig,HasTDR,G05,G1a,G1b,G1c,G1,G2,G3,G4,G5,G55,Loop,G64,G646,G65,G7,Ok gate
    class KP,KV,KL know
```

## Reading notes

- **Paths.** `insumos/`, `artefactos/`, `grafos/` and `redaccion/` are resolved
  inside `proposals/<run-id>/`.
- **Phase 0.5.** Runs only if there is a TDR. The user approves the section table,
  not a summary. If the TDR does not list its sections, the gate stays blocked
  until that list is provided or it is decided to continue with the base guide.
- **Prose audit.** `grant-flow-auditor` applies the
  [`estilo-natural-es`](../.claude/skills/estilo-natural-es/SKILL.md) skill (or its
  English counterpart) before the `revisor`. It is a style step: it preserves
  figures, dates and citations, and does not replace the review.
- **Graph evidence.** The `revisor` receives data from the vault graph in Phases 1
  to 5.5, in 6.4 and in 7. It offers guidance, but does not change the verdict on
  its own.
- **Phases without a gate.** Phases 6 and 6.45 are reviewed in the final audit.
- **Budget before schedule.** §13 cites phases that §14 schedules later; the
  coherence between the two is checked in Phase 7.
- **Figure loop.** `figura.py` draws, compiles, fixes overflows and audits without
  using a model. If it fails, `tikz-optimizer` corrects the spec, up to 4 times per
  diagram. The visual judgment is requested only once, at the end.

## Regenerating the figure

The source is [`pipeline-flow.mmd`](pipeline-flow.mmd). After editing it, copy its
content into the block in this document (a test compares the two) and redraw
[`pipeline-flow.svg`](pipeline-flow.svg):

```bash
npx -y @mermaid-js/mermaid-cli -i docs/pipeline-flow.mmd -o docs/pipeline-flow.svg -b white
```

The white background keeps the contrast in GitHub's dark theme.

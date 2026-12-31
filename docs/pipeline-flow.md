# Flujo del pipeline base

Fases y compuertas del flujo base, de los insumos al documento terminado. El
procedimiento completo está en `.claude/commands/propuesta.md` y la tabla de
unidades en `.claude/commands/_propuesta-steps.md`.

La [guía interactiva](https://liaunal.github.io/propuestasmorfeo-ia/#insumos-1) recorre estas fases una por una con una
propuesta real, y [su lista de compuertas](https://liaunal.github.io/propuestasmorfeo-ia/#gates) resume qué revisa cada una.

- **Rombos:** decisiones y compuertas. En todas las compuertas el flujo se
  detiene hasta que el usuario apruebe.
- **Cajas azules:** los dos grafos de conocimiento y la bitácora, que avanzan junto al
  flujo principal.
- **Doble borde:** entra al bucle de figura, dibujado una sola vez, aparte.

El SGR y la tesis tienen más fases o fases propias; ver
[`operacion-pipeline.md`](operacion-pipeline.md).

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "curve": "linear"}} }%%
flowchart TD
    Start(["/propuesta-init crea y activa la corrida"]) --> F0

    subgraph F0["Fase 0. Insumos y clasificación"]
        Guard{"¿Hay otra corrida<br/>activa?"} -->|sí, se confirma| Close["Se cierra como archivada;<br/>su carpeta queda intacta"]
        Guard -->|no| Insumos["insumos-observador<br/>lee y clasifica insumos/"]
        Close --> Insumos
        Insumos --> Ambig{"¿Archivo<br/>ambiguo?"}
        Ambig -->|sí| Ask["El usuario confirma"] --> Route["TDR, borrador e idea"]
        Ambig -->|no| Route
    end

    F0 --> HasTDR{"¿Hay TDR?"}
    HasTDR -->|sí| F05
    HasTDR -->|no| F1a

    subgraph F05["Fase 0.5. Guía ajustada al TDR"]
        Guia["investigador<br/>guia_ajustada_TDR.md"] --> G05{"G0.5: el usuario aprueba<br/>la tabla de secciones"}
        G05 -->|cambios| Guia
    end
    G05 -->|aprobada u omitida| F1a

    subgraph F1a["Fase 1a. Exploración inicial"]
        Scope["bibliografo-propuesta<br/>5 papers Q1/Q2 de los últimos 2 años"] --> Early["investigador<br/>3 subproblemas"]
        Early --> G1a{"G1a: el usuario aprueba<br/>papers y subproblemas"}
        G1a -->|cambios| Scope
    end
    G1a -->|aprobada| F1b

    subgraph F1b["Fase 1b. Árboles de problemas y objetivos"]
        Tree["investigador<br/>causas = subproblemas"] --> Fig1[["Bucle de figura<br/>arbol_problemas"]]
        Fig1 --> Obj["investigador<br/>árbol de objetivos"]
        Obj --> G1b{"G1b: revisor y usuario<br/>aprueban los dos árboles"}
        G1b -->|FAIL| Tree
    end
    G1b -->|aprobada| F1c

    subgraph F1c["Fase 1c. Corpus del estado del arte"]
        Corpus["bibliografo-propuesta<br/>30 a 40 papers agrupados"] --> G1c{"G1c: el usuario<br/>aprueba el corpus"}
        G1c -->|cambios| Corpus
        G1c -->|aprobada| Refs["bibliografo-propuesta<br/>escribe refs.bib"]
    end
    Refs --> F1

    subgraph F1["Fase 1. Descripción del problema (§3)"]
        Mga["investigador<br/>MGA resumido y §3"] --> A1["grant-flow-auditor"]
        A1 --> G1{"G1: revisor"}
        G1 -->|FAIL| Mga
    end
    G1 -->|PASS| F2

    subgraph F2["Fase 2. Estado del arte e hipótesis (§4 y §5)"]
        Sota["bibliografo-propuesta §4<br/>39 o más referencias Q1/Q2"] --> A2["grant-flow-auditor"]
        Hip["investigador §5<br/>hipótesis"] --> A2
        A2 --> Fig2[["Bucle de figura<br/>estado_arte"]]
        Fig2 --> G2{"G2: revisor"}
        G2 -->|FAIL| Sota
    end
    G2 -->|PASS| F3

    subgraph F3["Fase 3. Justificación y pertinencia (§2)"]
        Just["redactor §2<br/>6 párrafos o más, 13 o más referencias"] --> A3["grant-flow-auditor"]
        A3 --> G3{"G3: revisor"}
        G3 -->|FAIL| Just
    end
    G3 -->|PASS| F4

    subgraph F4["Fase 4. Objetivos (§6 y §7)"]
        Objs["investigador<br/>un objetivo por subproblema"] --> A4["grant-flow-auditor"]
        A4 --> G4{"G4: revisor"}
        G4 -->|FAIL| Objs
    end
    G4 -->|PASS| F5

    subgraph F5["Fase 5. Marco conceptual y equipo (§8 y §9)"]
        Marco["investigador §8<br/>redactor §9"] --> A5["grant-flow-auditor"]
        A5 --> G5{"G5: revisor"}
        G5 -->|FAIL| Marco
    end
    G5 -->|PASS, se compila el PDF| F55

    subgraph F55["Fase 5.5. Metodología (§10)"]
        Met["redactor §10"] --> A55["grant-flow-auditor"]
        A55 --> Fig3[["Bucle de figura<br/>metodologico"]]
        Fig3 --> G55{"G5.5: revisor"}
        G55 -->|FAIL| Met
    end
    G55 -->|PASS, se compila el PDF| F6

    subgraph F6["Fase 6. Resultados y ética (§11 y §12), sin compuerta"]
        Res["redactor §11 y §12"] --> A6["grant-flow-auditor"]
    end
    F6 --> F64

    subgraph F64["Fase 6.4. Presupuesto (§13)"]
        Pres["presupuestador"] --> Loop{"El usuario ajusta<br/>sin límite de rondas"}
        Loop -->|cambios| Pres
        Loop -->|aprueba| G64{"G6.4: revisor<br/>aritmética, tope y rubros"}
        G64 -->|FAIL| Pres
    end
    G64 -->|PASS| F645

    subgraph F645["Fase 6.45. Cronograma, productos y bibliografía (§14 a §16), sin compuerta"]
        Cron["redactor §14 y §15<br/>bibliografo-propuesta §16"] --> A645["grant-flow-auditor"]
    end
    F645 --> F646

    subgraph F646["Fase 6.46. Comunidades y apropiación social (§17 y §18)"]
        Com["redactor §17 y §18"] --> A646["grant-flow-auditor"]
        A646 --> G646{"G6.46: revisor"}
        G646 -->|FAIL| Com
    end
    G646 -->|PASS| F65

    subgraph F65["Fase 6.5. Resumen, resumen ejecutivo y palabras clave"]
        Front["redactor"] --> A65["grant-flow-auditor"]
        A65 --> G65{"G6.5: revisor"}
        G65 -->|FAIL| Front
    end
    G65 -->|PASS| F7

    subgraph F7["Fase 7. Auditoría final y ensamble"]
        Red["revisor-redundancia"] --> G7{"G7: revisor<br/>documento completo"}
        G7 -->|FAIL| Fix["Se corrige la sección"] --> Red
        G7 -->|PASS| Pdf["main.tex, main.pdf y main.docx"]
    end
    F7 --> End(["Propuesta terminada"])

    subgraph Fig["Bucle de figura (los tres diagramas)"]
        Spec["disenador-tikz<br/>escribe la spec JSON"] --> Run["figura.py<br/>dibuja, compila y audita"]
        Run --> Ok{"¿Pasa la<br/>auditoría?"}
        Ok -->|"no, máximo 4 intentos"| Opt["tikz-optimizer<br/>corrige la spec"] --> Run
        Ok -->|sí| Vis["revisor-figuras<br/>un solo juicio visual"]
        Ok -->|intentos agotados| Esc["Decide el usuario"]
    end

    subgraph Know["En paralelo al flujo"]
        KP["Grafo de papers<br/>Fases 1a, 1c y 2"]
        KV["Grafo del vault<br/>desde la Fase 1c"]
        KL["Bitácora<br/>artefactos/pipeline/"]
    end

    classDef gate fill:#fff3cd,stroke:#b8860b,stroke-width:1px
    classDef know fill:#e6f0ff,stroke:#4a6fa5,stroke-width:1px
    class Guard,Ambig,HasTDR,G05,G1a,G1b,G1c,G1,G2,G3,G4,G5,G55,Loop,G64,G646,G65,G7,Ok gate
    class KP,KV,KL know
```

## Notas de lectura

- **Rutas.** `insumos/`, `artefactos/`, `grafos/` y `redaccion/` se resuelven
  dentro de `proposals/<run-id>/`.
- **Fase 0.5.** Solo corre si hay TDR. El usuario aprueba la tabla de secciones,
  no un resumen. Si el TDR no enumera sus secciones, la compuerta queda bloqueada
  hasta que se aporte esa lista o se decida seguir con la guía base.
- **Auditoría de prosa.** `grant-flow-auditor` aplica la skill
  [`estilo-natural-es`](../.claude/skills/estilo-natural-es/SKILL.md) (o su par en
  inglés) antes del `revisor`. Es un paso de estilo: conserva cifras, fechas y
  citas, y no reemplaza la revisión.
- **Evidencia de grafo.** El `revisor` recibe datos del grafo del vault en las
  Fases 1 a 5.5, en la 6.4 y en la 7. Orientan, pero no cambian el veredicto por
  sí solos.
- **Fases sin compuerta.** La 6 y la 6.45 se revisan en la auditoría final.
- **Presupuesto antes que cronograma.** §13 cita fases que §14 programa después;
  la coherencia entre ambos se comprueba en la Fase 7.
- **Bucle de figura.** `figura.py` dibuja, compila, corrige desbordes y audita sin
  usar un modelo. Si falla, `tikz-optimizer` corrige la spec, hasta 4 veces por
  diagrama. El juicio visual se pide una sola vez, al final.

## Regenerar la figura

La fuente es [`pipeline-flow.mmd`](pipeline-flow.mmd). Después de editarla, copia su
contenido al bloque de este documento (una prueba compara los dos) y vuelve a
dibujar [`pipeline-flow.svg`](pipeline-flow.svg):

```bash
npx -y @mermaid-js/mermaid-cli -i docs/pipeline-flow.mmd -o docs/pipeline-flow.svg -b white
```

El fondo blanco mantiene el contraste en el tema oscuro de GitHub.

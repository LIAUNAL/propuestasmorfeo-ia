# Operación del pipeline

Material que necesita solo quien despacha el pipeline (el asistente primario
o el runtime que haga ese papel). Salió de `AGENTS.md` porque ese archivo se
carga en cada llamada a un subagente, y este contenido no le sirve a ninguno.
Las reglas globales, el roster y las skills siguen en `AGENTS.md`.

Para quien usa Morfeo, la guía interactiva explica las mismas fases con pantallas
reales: [desde la idea](https://liaunal.github.io/propuestasmorfeo-ia/#insumos-1) y [qué revisa cada compuerta](https://liaunal.github.io/propuestasmorfeo-ia/#gates).

## Flujo del pipeline (interactivo, con gates)

El flujo base tiene 17 unidades y 14 compuertas; el SGR, 25 y 22. La tabla
autoritativa, con lo que escribe cada unidad, es `.claude/commands/_propuesta-steps.md`.

```
Paso previo  `/propuesta-init <idea>` → crea y activa `proposals/<run-id>/`
        (`RUN_ROOT`) con sus cuatro subcarpetas: insumos/ artefactos/ grafos/
        redaccion/. El usuario deja sus insumos en `insumos/`.
Fase 0  Insumos-Observador → ingerir insumos
Fase 0.5 Solo con TDR: Investigador → `artefactos/guia_ajustada_TDR.md`
        ──→ GATE G0.5 ──→ user (aprueba la tabla de secciones, o sigue con la guía base)
Fase 1a Bibliografo-Propuesta (MODE=scope) + Investigador → 3 subproblemas
        ──→ GATE G1a ──→ user
Fase 1a SGR Solo flujo SGR: GCausas. El operador elige modo plantilla de IA
          aplicada (C1 datos, C2 plataforma y modelos, C3 apropiación) o
          exploratorio; Investigador → artefactos/arboles/causas_directas.md
          ──→ GATE usuario. Esas causas son las directas del árbol.
Fase 1b Investigador → contenido del árbol de problemas
        (`artefactos/arboles/arbol_problemas.md`, reglas MGA en ambos flujos)
        → Bucle de figura `arbol_problemas` (procedimiento canónico único, ver
          "Bucle de figuras" abajo):
            Diseñador-TikZ (autor de `specs/arbol_problemas.spec.json`)
            → `python3 scripts/figura.py arbol_problemas` (determinista, ~1 s:
              render → compile → autofix de overflow → auditoría mecánica)
            → con `FIGURA PASS`, Revisor-Figuras audita SOLO los 4 criterios
              visuales sobre el preview PNG (PASS/FAIL)
            → en FAIL (spec, auditoría o visual), vuelve a Tikz-Optimizer, que
              corrige la SPEC (nunca el .tex); tope compartido de 4 intentos,
              con escalamiento explícito al usuario al agotarse
            → en PASS, continúa
        → Investigador → árbol de objetivos (`artefactos/arboles/arbol_objetivos.json`)
        ──→ GATE G1b ──→ user (aprueba los dos árboles en la pestaña de árboles)
Fase 1b SGR Solo flujo SGR: alianza y demandas territoriales como datos
          (`artefactos/sgr/`) ──→ GATE GTerritorio ──→ user
Fase 1c Bibliografo-Propuesta (MODE=sota) → corpus SOTA + WRITE-REFS
        ──→ GATE G1c ──→ user
Fase 1  Investigador → MGA resumido (`artefactos/mga_resumido.md`) → §3
        descripción del problema + pregunta, derivada del MGA resumido
        → Grant-Flow-Auditor (pule §3 con estilo-natural-es)
        ──→ GATE G1 ──→ user
Fase 2  Bibliografo-Propuesta → §4 estado del arte (paralelo)
        Investigador → §5 hipótesis
        → Grant-Flow-Auditor (pule §4 y §5 con estilo-natural-es)
        → Bucle de figura `<name>` = `estado_arte` (o `estado_arte_a` + `estado_arte_b`)
        ──→ GATE Revisor ──→ user
Fase 3  Redactor → §2 justificación y pertinencia
        → Grant-Flow-Auditor (pule §2 con estilo-natural-es)
        ──→ GATE Revisor ──→ user
Fase 4  Investigador → §6 objetivo general + §7 objetivos específicos
        → Grant-Flow-Auditor (pule §6 y §7 con estilo-natural-es)
        ──→ GATE Revisor (subproblema↔objetivo específico; valida también hipótesis↔objetivo general) ──→ user
Fase 4 SGR Solo flujo SGR: cadena de valor como datos ──→ GATE G4.cv ──→ user
Fase 5  Investigador → §8 marco conceptual (paralelo)
        Redactor → §9 equipo de trabajo (deriva roles de §7, nunca de Metodología)
        → Grant-Flow-Auditor (pule §8 y §9 con estilo-natural-es)
        ──→ GATE Revisor ──→ user
Fase 5 SGR Solo flujo SGR: productos, talento e indicadores ──→ GATE GProductos ──→ user
Fase 5.5 Redactor → §10 metodología
        → Grant-Flow-Auditor (pule §10 con estilo-natural-es)
        → Bucle de figura `<name>` = `metodologico`
        ──→ GATE Revisor ──→ user
Fase 5.5 SGR Solo flujo SGR: TRL y componentes transversales ──→ GATE GComponentes ──→ user
Fase 6  Redactor → §11 resultados esperados; §12 consideraciones éticas
        → Grant-Flow-Auditor (pule §11 y §12 con estilo-natural-es) (sin gate propio)
Fase 6.3 Solo flujo SGR: anexos 20, 21, 22 y 24 ──→ GATE G6.3 ──→ user
Fase 6.4  Presupuestador → §13 presupuesto (interactivo) ──→ GATE Revisor ──→ user
Fase 6.45 Redactor → §14 cronograma de actividades (Gantt); §15 productos esperados (xltabular)
          Bibliografo-Propuesta → §16 bibliografía (BibTeX, con \renewcommand{\bibsection}{})
          → Grant-Flow-Auditor (pule §14 y §15 con estilo-natural-es) (sin gate propio)
Fase 6.46 Redactor → §17 articulación comunitaria; §18 apropiación social
          → Grant-Flow-Auditor (pule §17 y §18 con estilo-natural-es)
          ──→ GATE Revisor ──→ user
Fase 6.47 Solo flujo SGR (`morfeo init --sgr`): Redactor → anexos MGA 19, 23
          y 25 (alineación con planes, cadena de valor, marco lógico), que
          dependen del presupuesto; Revisor-Redundancia sobre el documento
          ──→ GATE Revisor ──→ user. El flujo base la salta. Los anexos 20,
          21, 22 y 24 van en la Fase 6.3, antes de §13.
          Figuras SGR: los dos árboles salen del panel del tablero
          (`scripts/arbol_objetivos.py` dibuja el de objetivos desde el JSON
          aprobado), la metodología declara etapa y OE por fase y el Gantt
          agrupa por etapa y marca la ruta crítica. Si el TDR fija capítulos,
          `scripts/ensamblar_main.py` arma `main.tex` en ese orden desde
          `artefactos/estructura_tdr.json`.
Fase 6.5  Redactor → front-matter (Resumen, Resumen ejecutivo, Palabras clave);
          el título e identificación van exclusivamente en el encabezado de `main.tex` (sin sección de cuerpo §1)
          → Grant-Flow-Auditor (pule front-matter con estilo-natural-es)
          ──→ GATE Revisor ──→ user
Fase 6.9 SGR Solo flujo SGR: requisitos habilitantes, licencias y anexos
          ──→ GATE GRequisitos ──→ user
Fase 7  Revisor → auditoría final integral ──→ user;
        Coordinador-Propuesta → ensambla main.tex (con \setcounter{section}{1}, xltabular y bibliografía limpia)
```

En cada **GATE**, el asistente primario de Claude Code (siguiendo la
referencia de `coordinador-propuesta`) **detiene** el flujo y espera
aprobación del usuario antes de avanzar. El Revisor devuelve PASS/FAIL +
correcciones. Cada cierre de gate agrega además un punto de costo/tiempo
(tokens, tool-uses, duración) al resumen presentado al usuario, acumulado
por fase a partir del bloque `<usage>` de cada `Task` delegado — ver
"Telemetría de uso por fase" en `.claude/commands/propuesta.md` para el
detalle completo del cálculo y persistencia(`artefactos/pipeline/_estado.md`).

## Bucle de figuras (determinista)

Los tres diagramas (árbol de problemas §3, mapa de estado del arte §4, diagrama
metodológico §10) **no se dibujan a mano**. La geometría la calcula un script:
el modelo escribe solo la **spec JSON** con el contenido, y
`scripts/render_tikz.py` deriva de ahí `sections/diag_<name>.tex` con anchos que
caben el token más largo, columnas equiespaciadas, anclas reales en cada
extremo, la paleta institucional y los tamaños canónicos.

```bash
python3 scripts/figura.py <name> --spec specs/<name>.spec.json
```

Ese único comando hace render → compilación a PNG/SVG/preview → autofix
determinista de `Overfull \hbox` → auditoría mecánica, y sale con código
distinto de cero si supera su presupuesto de 180 s.

**El bucle es determinista y el veredicto visual queda fuera de él.** Un fallo
mecánico (spec inválida, autofix que no converge, compilación, auditoría) se
corrige con `tikz-optimizer`, que edita **la spec** —nunca el `.tex`, que es
salida generada y se sobrescribe en el siguiente render— y consume uno de los 4
intentos por diagrama. Cuando el bucle cierra con PASS, se pide **una sola vez**
el juicio que un script no puede dar (escala, centrado, armonía, etiquetas)
sobre `fig_<name>-preview.png`; un FAIL ahí no reabre el bucle: dispara una
remediación acotada y, si esa también falla, escala al usuario. Y si esa llamada
no devuelve reporte o supera 240 s, no se re-despacha: se registra el PASS
determinista y se deja constancia de que el veredicto visual **no se obtuvo**
(nunca se asume verificado).

Esto es deliberado: la auditoría mecánica cubre 17 criterios en milisegundos,
incluida una medición de legibilidad (el tamaño impreso del texto más pequeño) y
el tamaño físico de la figura, de modo que la única llamada a modelo del bucle
sea corta y acotada. En la corrida de referencia, un `revisor-figuras` que leía
el raster de 200 DPI y re-derivaba los criterios mecánicos tardó 4,2 min y
consumió 10 tool-uses.

El procedimiento completo y el contador de intentos (4 por diagrama, por
corrida) están definidos **una sola vez** en la sección "Bucle de figuras
(canónico)", en `.claude/commands/_propuesta-figuras.md`; las Fases 1, 2 y
5.5 la referencian. No reimplementes el bucle por fase.

Medido en la corrida `2026-09-tept-depresion-ia-portable`: el bucle anterior
costaba **~28,8 min por figura** (tres despachos de agente y tres fallos de
`disenador-tikz` sin reporte por agotar su presupuesto de salida razonando); el
actual cuesta **menos de 1 s** en el caso limpio y ~2,5 s en el peor caso de
autofix.

## Anexos administrativos de una convocatoria

Los anexos obligatorios (§8.6 del TDR y los propios de una alianza) se redactan
en **Markdown** en `artefactos/anexos/` —versionables, diffeables y revisables— y
de ahí se derivan los **PDF de radicación** con:

```bash
redaccion/scripts/anexos_a_pdf.sh <RUN_ROOT>/artefactos/anexos
```

El script (parte del kit, instalado por `marco init`) usa pandoc + xelatex y toma
tres decisiones deliberadas, todas porque el PDF es el documento que alguien firma:

- **Membrete de borrador en cada página.** Un anexo sin firmar y con datos por
  completar no puede parecerse al documento radicable.
- **Guillemets en lugar de los `⟨…⟩` del Markdown.** U+27E8/U+27E9 no existe en
  las fuentes instaladas y se imprimía como un cuadro vacío. El `.md` **no** se
  modifica: la sustitución ocurre en la copia temporal que consume pandoc.
- **Saltos de línea duros.** La prosa de una carta no envuelve (cada párrafo es
  una línea larga), pero la fecha, el destinatario y las líneas de firma sí usan
  un salto por línea; sin esa extensión pandoc los une en un párrafo corrido.

El §8.6 exige **máximo 2 MB por archivo**; el script avisa si alguno lo supera.
Antes de radicar hay que quitar de cada documento su sección interna de datos por
completar.

## Dispatch directo de agentes de propuesta

El **asistente primario de Claude Code** puede despachar directamente
cualquier subagente de propuesta para tareas puntuales —arreglar figuras,
revisar una sección, actualizar bibliografía, refinar objetivos— **sin pasar
por el pipeline completo de `coordinador-propuesta`**. El pipeline completo de
18 secciones con gates sigue `/propuesta` o el
flujo stepped `/propuesta-analizar` + `/propuesta-continuar`.

| Agente | Cuándo despacharlo directamente |
|--------|--------------------------------|
| `disenador-tikz` | Crear o rediseñar la spec JSON de un diagrama |
| `revisor-figuras` | Emitir juicio visual sobre una figura ya auditada (preview PNG) |
| `tikz-optimizer` | Corregir la spec de un diagrama cuyo `figura.py` falla |
| `investigador` | Definir/refinar subproblemas, pregunta, objetivos, hipótesis, marco conceptual |
| `redactor` | Redactar o revisar secciones narrativas (§2, §9–§12, §14–§15, §17–§18 y front-matter) |
| `revisor` | Validar coherencia y calidad de secciones ya redactadas |
| `grant-flow-auditor` | Auditar micro-estilo de prosa ya redactada (cadencia, voz activa, transiciones) y aplicar el pulido `estilo-natural-es` antes del `revisor` |
| `bibliografo-propuesta` | Construir o actualizar la bibliografía (§4, §16) |
| `insumos-observador` | Ingerir y estructurar insumos del usuario (PDFs, papers) |
| `presupuestador` | Construir o ajustar el presupuesto (§13): rubros, montos, cofinanciación |
| `revisor-redundancia` | Buscar repeticiones de ideas entre secciones (solo lectura) |
| `revisor-estilo-sgr` | Pulir la prosa de una corrida SGR, en lugar de `grant-flow-auditor` |

Los jueces, el traductor y su revisor, y el explorador de convocatorias se
despachan con su comando (`/propuesta-juez`, `/propuesta-juez-avance`,
`/propuesta-traducir`, `/propuesta-convocatorias`), que valida lo que escriben.

Cuando despaches un agente de propuesta directamente, incluye en el prompt
todo el contexto necesario (sección asignada, artefactos clave, dependencias
cruzadas) ya que el agente no tiene el estado del pipeline que el
`coordinador-propuesta` mantiene.

## Guía completa de redacción

La guía autoritativa sección por sección (con instrucciones de párrafo a
párrafo, verbos rectores, parámetros de calidad y volumen bibliográfico) vive
en `guiaProyectosIA_Agente.md`. Todos los agentes consultan su sección
asignada — el dispatcher la lee una sola vez por corrida y le inyecta a cada
Task solo el fragmento correspondiente (`## FRAGMENTO DE GUÍA`, ver
`.claude/commands/propuesta.md`); ningún subagente relee el archivo completo
por su cuenta, salvo la auditoría final de Fase 7. Resumen de asignación:

| Sección | Agente responsable |
|---------|--------------------|
| Ingesta insumos | Insumos-Observador |
| §1 Título | Redactor |
| §2 Justificación y pertinencia | Redactor |
| §3 Descripción del problema + pregunta de investigación | Investigador |
| §4 Estado del arte | Bibliografo-Propuesta |
| §5 Hipótesis | Investigador |
| §6 Objetivo general | Investigador |
| §7 Objetivos específicos | Investigador |
| §8 Marco conceptual | Investigador |
| §9 Equipo de trabajo | Redactor |
| §10 Metodología | Redactor |
| Diagramas (spec JSON del árbol de problemas, mapa de estado del arte, diagrama metodológico) | Diseñador-TikZ |
| Auditoría visual de figuras (los 4 criterios que un script no puede dar) | Revisor-Figuras |
| Corrección de la spec de un diagrama cuando `figura.py` falla | Tikz-Optimizer |
| §11 Resultados esperados | Redactor |
| §12 Consideraciones éticas | Redactor |
| §13 Presupuesto | Presupuestador |
| §14 Cronograma de actividades | Redactor |
| §15 Productos esperados | Redactor |
| §16 Bibliografía | Bibliografo-Propuesta |
| §17 Articulación con comunidades | Redactor |
| §18 Apropiación social | Redactor |
| Front-matter (Resumen, Resumen ejecutivo, Palabras clave) | Redactor |
| Revisión de coherencia y calidad | Revisor |
| Coordinación del pipeline de propuesta | Coordinador-Propuesta |

> **Runtime canónico:** Claude Code (`.claude/agents/` +
> `.claude/commands/`) es la **fuente de verdad** de este marco.
> El asistente primario de Claude Code despacha el pipeline completo vía
> `/propuesta`, o por unidades con el flujo por pasos
> (`/propuesta-analizar` → `/propuesta-continuar`), y puede además despachar
> directamente cualquier subagente de propuesta para tareas puntuales (ver
> sección "Dispatch directo" arriba).
> **OpenCode**, **Pi** y **Google Antigravity** son runtimes secundarios
> soportados, todos generados de forma determinista y zero-LLM desde las
> fuentes de Claude Code:
> - OpenCode: `scripts/gen-opencode.py` → `.opencode/agents/` + commands
> - Pi: `scripts/gen-pi.py` → `.pi/agents/` (subagentes despachables con
>   `subagent_run`; verificado con `subagent_list_agents`) + `.pi/prompts/`
> - Antigravity: `scripts/gen-antigravity.py` → `.agent/skills/` (skills de agentes y slash commands nativos) + `.agent/workflows/`
>
> `gen-opencode.py`, `gen-pi.py` y `gen-antigravity.py` aceptan `--check` (dry-run,
> exit≠ 0 si el puerto quedó desfasado o si hay drift).
> Los archivos `.claude/` siguen siendo la única fuente editada a mano; tras
> cambiar agentes o comandos, correr los generadores y su `--check`.

## Flujo SGR por convocatoria

En el SGR, las reglas de cada convocatoria son datos de la corrida y no del
código: `artefactos/convocatoria.json` fija los pisos de referencias, el número
de objetivos, la tipología y el TRL y la rúbrica, y
`artefactos/estructura_tdr.json` fija los capítulos. El Anexo 2 cambia de una
convocatoria a otra, así que `--final` exige esos capítulos y no la lista
canónica. Los anexos 20, 21, 22 y 24 van en la Fase 6.3, antes del presupuesto,
porque §13 costea participantes y riesgos. `scripts/matriz_actividades.py`
importa el Excel de actividades del consorcio y genera un paquete por
investigador.

En el SGR las figuras de los dos árboles salen del panel de árboles del
tablero, nunca de un texto redactado aparte: el de problemas es la spec que el
panel aprueba y el de objetivos lo genera `scripts/arbol_objetivos.py` desde
`artefactos/arboles/arbol_objetivos.json`. `scripts/check_run.py` marca como
error una figura compilada desde una spec anterior. La metodología declara la
etapa MGA y los OE de cada fase, y el cronograma agrupa por etapa y marca la
ruta crítica. Cuando el TDR fija sus capítulos (el Anexo 2, por ejemplo),
`scripts/ensamblar_main.py` arma el cuerpo de `main.tex` en ese orden desde
`artefactos/estructura_tdr.json`, con los títulos textuales del TDR.

## Flujo tesis

Un proyecto con `"flujo": "tesis"` no usa las fases de este documento: su tabla
de unidades y sus recetas están en `.claude/commands/_tesis-steps.md`, y su guía
es `guiaTesis_Agente.md`. Comparte con los otros flujos la raíz de corrida, el
control de ejecución, las reglas de compuerta, el bucle de figuras y los grafos.

| Pieza | En el flujo tesis |
|---|---|
| Idioma | Siempre inglés (`LANG=en`) |
| Plantilla | `plantilla-tesis/` (clase `book`, formato de la plantilla de tesis UNAL con escudo, portadas y declaración), en lugar de `plantilla/` |
| Datos | `artefactos/tesis/estructura.json`: subproblemas, objetivos, hipótesis, aportes, datos, actividades, papers vinculados y planeados, productos |
| Compuertas | GT1 a GT12; las de una modalidad no existen en la otra |
| Verificador | `scripts/tesis.py check <RUN_ROOT> [--final]`, que también corre dentro de `scripts/check_run.py` |
| Tablas | `scripts/tesis.py render <RUN_ROOT>` genera las `tab_*.tex`; nadie las edita a mano |
| Tablero | Pestaña «Tesis»; «Flujo general» con `morfeo-tesis-flow.html`; «Ver» en Secciones con el bloque de `guiaTesis_Agente.md`. Estilo y «Humanizar» con las reglas del inglés (el Resumen, con las del español). Sin juez final, novedad, árboles, convocatorias ni presentación de cinco diapositivas |

Estado del arte: cerca de 6000 palabras por familias de métodos, al menos una
tabla por subproblema y 40 referencias distintas o más.

### Papers de la tesis y papersmith

La tesis se conecta con [papersmith](https://liaunal.github.io/papersmith-ai/) en
tres momentos. Morfeo lee esos proyectos y nunca los crea ni los edita.

| Momento | Modalidad | Qué ocurre |
|---|---|---|
| Fase T0 (o cualquiera posterior) | Las dos | Los papers ya escritos se vinculan, y su related work queda listo para el estado del arte (T2) |
| Cierre de T3 | Las dos | Los papers vinculados se asignan a sus objetivos y Morfeo propone uno por cada objetivo que no tenga; el estudiante aprueba el plan y crea cada proyecto con `smith init` |
| T6 y T7 final | `final` | GT8 comprueba que cada objetivo tenga su paper, y cada paper se importa como capítulo |

```bash
# Un paper ya escrito
python3 scripts/tesis.py vincular <RUN_ROOT> <carpeta-papersmith>
python3 scripts/tesis.py confirmar <RUN_ROOT> p1
python3 scripts/tesis.py asignar <RUN_ROOT> p1 --objetivos OE1,OE2
# Los papers por escribir
python3 scripts/tesis.py plan <RUN_ROOT>
python3 scripts/tesis.py plan <RUN_ROOT> --aprobar todos
# El capítulo, en la modalidad final
python3 scripts/tesis.py importar <RUN_ROOT> p1
```

El panel «Plan de papers» de la pestaña «Tesis» muestra cada paper con su estado,
que sale de leer su carpeta: propuesto, aprobado, en curso, manuscrito listo,
vinculado o importado. Una tesis puede seguir sin plan.

`vincular` acepta `--objetivos` cuando la tesis ya los tiene, y los toma del plan
si la carpeta está en él. También propone la correspondencia de secciones y el usuario la confirma. Un
paper cubre como máximo dos objetivos. `importar` guarda una copia con su huella
en `artefactos/tesis/papers/`, trae figuras y referencias y deja el borrador del
capítulo. Si el paper cambia después, `check` lo avisa; una cifra del capítulo
que no está en su paper es un error.

## Puntaje de estilo y redundancia

`scripts/estilo_es.py` da un índice de 0 a 100 (mayor es mejor) por sección y
por documento, en ambos flujos, y el tablero lo muestra en el cajón «Estilo y
redundancia» de la previsualización PDF. Mide legibilidad, no autoría: el marco no habla de detección de
IA. Sus umbrales son provisionales y nunca reprueban una unidad; solo
`verificar` bloquea, cuando el pulido movió una cifra, una cita, una etiqueta o
un párrafo. Una lista de términos protegidos, armada en cada corrida, evita
penalizar el vocabulario MGA y las copias literales que la guía exige.

En una corrida en inglés, `scripts/estilo_en.py` cumple el mismo papel con el
mismo motor, los mismos umbrales y el mismo esquema de reporte
(`artefactos/estilo/reporte.json`, más la clave `idioma`), y acepta los nombres
de comando del español (`auditar`, `verificar`, `--seccion`, `--todo`).
Suma además `consistency`, que lee el documento completo y señala lo que una
oración suelta no deja ver: siglas usadas antes de definirse, definidas dos
veces o nunca; ortografía británica y estadounidense mezcladas, y un término
escrito de dos formas. Su reporte (`artefactos/estilo/consistencia.json` y
`.md`) también orienta sin reprobar.

## Idioma de redacción

El idioma lo fija el proyecto (`"lang"` en `.morfeo/config.json`, `es` por
defecto; `morfeo init --lang` y `morfeo config lang`) y cada corrida guarda el
suyo al crearse: `scripts/init-run.sh` escribe `| idioma | en |` en el `_run.md`
de una corrida en inglés y no escribe nada en una en español, así que una
corrida nunca mezcla dos idiomas. El dispatcher lo lee con
`python3 scripts/language.py run <RUN_ROOT>` y pasa `LANG=<es|en>` en cada
despacho. Con `en`:

| Pieza | Comportamiento |
|---|---|
| Agentes | Redactan en inglés; la guía sigue en español y la leen igual |
| Estilo | `estilo-natural-en`, `depuracion-redundancias-en` y `scripts/estilo_en.py` |
| Plantilla | `main.tex` con `babel` en inglés, «Table» y nombres de `cleveref` en inglés; portada con `[To be defined: ...]` |
| DOCX | `prep_docx.py` toma los sustantivos de referencia del `babel` de `main.tex` |
| `check_run.py` | Detecta el idioma (o `--lang`); reglas de TRL, portada, nombre de tablas en el PDF y árboles en inglés; `--json` agrega `"lang": "en"` |

El flujo SGR se redacta solo en español (metodología MGA del DNP): `morfeo
config lang en` lo rechaza y las herramientas lo tratan como `es`. El flujo tesis
es el caso contrario: solo inglés, y `morfeo config lang es` lo rechaza. Los tokens
de compuerta (`PASS`, `FAIL`, `APROBADA`) y las claves de los JSON no se
traducen. El idioma del tablero es otro ajuste, propio de cada persona.

## Presentación de sustentación

`/propuesta-presentacion` y el botón «Presentación tesis» del visor PDF producen
`redaccion/presentacion/presentacion.html` con `scripts/presentacion.py`. Está
fuera del pipeline: no toca secciones, compuertas ni `next_step`.

| Módulo | Flujos `base` y `sgr` | Flujo `tesis` |
|---|---|---|
| Portada | `datos_proyecto.tex` o `main.tex` | `datos_proyecto.tex` |
| Motivación | §2 | `51_` |
| Problema | árbol de problemas, una diapositiva por subproblema y la pregunta de §3 | `52_`, `estructura.json` |
| Estado del arte | figuras y subsecciones de §4; hipótesis de §5 | `53_`, `54_` |
| Objetivos | §6 y §7 | `55_`, `estructura.json` |
| Aportes | figura metodológica y `novedad.json` | `56_` |
| Datos | subsección de datos de §10 | `57_` |
| Un bloque por objetivo | subsecciones de §10: marco con el objetivo resaltado, enfoque y ecuaciones | `60_` (propuesta) o `70_` a `79_` (final) |
| Resultados esperados y cronograma | §11 y la figura del cronograma | `61_` (solo propuesta) |
| Productos | §15 | `63_` |
| Conclusiones y trabajo futuro | no aplica | `64_` (final) |
| Referencias | obras de `refs.bib` citadas en las diapositivas | igual |
| Respaldo | ecuaciones de §8 y árbol de objetivos | ecuaciones de `58_` |

Un módulo sin fuente se omite. La presentación tiene tres estados: `borrador`
(oraciones literales, sin agente), `redactada` (la escribió el `redactor` y pasó la
validación) y `desactualizada` (alguna sección cambió después de registrarla). El
pie de la diapositiva muestra el primero y el último. Las ecuaciones las compone
MathJax 3.2.2, incluido en el archivo, con las macros del preámbulo de `main.tex`.

## Presupuesto de lectura de los prompts

El cuerpo de un agente es el system prompt de cada
despacho, y una skill o un comando se leen enteros; por eso ninguno pasa de
51 200 bytes ni su descripción de 250 caracteres, que empieza por cuándo se usa
y deja el resto en un párrafo **Scope** del cuerpo. Lo que solo usa una fase o
un flujo vive en `referencias/` y el agente conserva el encabezado con una línea
`Section reference:` (las secciones SGR y el modo novedad de `investigador`; los modos carta y presentación de `redactor`).
`propuesta.md` conserva las secciones comunes y un índice `## Pipeline`; los
bloques **Fase …** viven en cuatro fragmentos portados
(`.claude/commands/_propuesta-fases-0.md`, `-1`, `-2-5` y `-6-7`) y el bucle de
figuras en `_propuesta-figuras.md`. `/propuesta-continuar` lee solo el bloque
de su unidad en el fragmento que nombra su tabla. `tests/test_prompt_budget.py`
lo verifica todo.

## Plan de mejora y citas textuales

Base de la reconstrucción desde un borrador y de la respuesta a jurados
(`odd/tasks/reconstruccion-borrador.md`). Ningún agente escribe estos archivos
a mano; pasan por dos scripts deterministas.

`scripts/plan_mejora.py` guarda el plan en `artefactos/mejora/plan.json`. Cada
ítem conserva su procedencia (`juez:<etapa>`, `jurado:<observación>`,
`borrador:<sección>` u `operador`), la unidad del pipeline que lo aplica, el
agente y las secciones que toca. Al aprobar el plan (`aprobar`), el script copia
`redaccion/` con el sha256 de cada archivo en `iteraciones/NN/`, y desde ahí
`cambios` lista lo que se modificó. Cerrar un ítem (`resolver`, como `aplicado`,
`aplazado` o `descartado`) exige una respuesta escrita, que luego será el cuerpo
de la carta a los jurados. Nada se borra: un ítem descartado queda con su
respuesta y todo cambio va a su `historial`. `nueva-ronda` archiva el plan
aprobado y traslada los ítems abiertos o aplazados.

`scripts/citas_textuales.py verificar` comprueba que cada cita aparezca en su
fuente. Antes de comparar, normaliza los guiones de fin de línea de un PDF, las
comillas tipográficas y los comandos de LaTeX, y rechaza las citas de menos de
tres palabras.

## Reconstrucción desde un borrador

`/propuesta-reconstruir` rearma una propuesta que el operador ya escribió, al
estilo del tipo `restructured-draft` de papersmith. El borrador va en
`insumos/draft/` (PDF, DOCX, TEX, MD o TXT) y todo lo generado queda en
`artefactos/reconstruccion/`; el comando nunca escribe `redaccion/`.

`scripts/reconstruccion.py` hace la parte determinista en cuatro pasos:

1. `extraer` lee el borrador una sola vez y guarda el texto con su sha256 y sus
   encabezados. El PDF pasa por `pdftotext` (poppler); si falta, la salida es
   `HERRAMIENTA_AUSENTE`.
2. `tipo` puntúa el texto con las señales de `scripts/tipos_propuesta.json`,
   una lista por flujo: investigación aplicada en IA (`base`), regalías (`sgr`)
   y tesis de posgrado (`tesis`). Sugiere un tipo solo cuando va por delante
   del segundo, y la confianza sube a `alta` con tres señales o más y una
   ventaja de 1,5 veces.
3. `acordar --tipo` registra lo que decide el operador. Si el tipo no coincide
   con el flujo del proyecto, el script lo advierte y propone el `morfeo init`
   que corresponde; el flujo nunca cambia solo.
4. `paquete` prepara lo que lee el `investigador` (`MODE=reconstruccion`), y
   `registrar` acepta su reconstrucción solo si cada elemento del árbol, cada
   objetivo y cada hipótesis cita el borrador textualmente
   (`scripts/citas_textuales.py`) o queda en `no_claro` con su razón. Cada
   sección del tipo queda como presente, parcial o ausente, con la unidad del
   pipeline y el agente que la escriben. Una reconstrucción hecha sobre otra
   versión del borrador sale como `RECONSTRUCCION_DESACTUALIZADA`.

Con la reconstrucción registrada, `juez-avance` juzga el borrador en la etapa
`borrador`: `scripts/juez_avance.py` exige que cada fortaleza cite el borrador
textualmente y que cada debilidad nombre una sección del tipo (`seccion`) y la
cite, salvo que esa sección esté ausente. Luego `reconstruccion.py plan` siembra
el plan de mejora con un ítem por sección ausente o parcial, por área no clara
y por debilidad del juez, cada uno con su procedencia, su unidad y su agente;
sembrar dos veces no duplica nada. En la compuerta GPlan el operador revisa el
plan, lo ajusta con `plan_mejora.py` y lo aprueba con `aprobar`.

Si hay evaluaciones de jurados externos, entran antes de la compuerta. Cada
concepto va en `insumos/evaluaciones/ronda-N/<jurado>/`, y el nombre de la
carpeta identifica al jurado. `scripts/evaluaciones.py extraer` lee cada
jurado con el mismo lector del borrador; `insumos-observador`
(`MODE=evaluaciones`) parte cada concepto en observaciones numeradas
(`<jurado>-1`, `<jurado>-2`, …) de tipo fondo, forma, pregunta o elogio, y
`registrar` solo las acepta si cada una cita textualmente a su propio jurado y
nombra secciones del tipo. Sin un borrador reconstruido, las secciones son las
del flujo del proyecto. `evaluaciones.py plan` suma un ítem por observación con
la procedencia `jurado:<id>`, de modo que la carta de respuesta pueda contestar
cada punto. Si los conceptos cambian después de registrar, las observaciones
quedan desactualizadas y hay que rehacerlas.

`/propuesta-reconstruir aplicar` ejecuta el plan aprobado. `plan_mejora.py lote`
agrupa los ítems abiertos por unidad, en el orden de las tablas de pasos, y
cada lote corre la receta de su unidad como en `/propuesta-continuar`, con los
ítems inyectados en el prompt y el borrador como fuente, sin mover `next_step`.
Después de cada lote pasan el auditor de estilo y el `revisor`. Cada ítem se
cierra con `resolver`, y un ítem aplicado puede citar con `--cita` el texto
nuevo de sus secciones; el script lo busca textual en el manuscrito, así que
la carta solo cita lo que de verdad quedó escrito. Al final la propuesta se
vuelve a juzgar (`juez-avance final`, o `juez-sgr` en el SGR) y
`nueva-ronda` abre otra vuelta con lo pendiente.

`/propuesta-reconstruir carta` arma la carta de respuesta a los jurados con
`scripts/carta_respuesta.py`, solo cuando todos los puntos de la ronda están
cerrados en el plan. La estructura es fija: título con la propuesta y la lista
de evaluadores; agradecimiento con la nota de que los cambios están resaltados
en azul; aclaración general de los cambios transversales; y, en una página por
jurado, un agradecimiento según su tono y cada punto con las palabras textuales
del jurado, la respuesta registrada en el plan y el texto incorporado en azul.
El `redactor` (`MODE=carta`) escribe solo el agradecimiento, la aclaración y el
saludo a cada jurado; el script rechaza las rayas y las claves que no estén en
`refs.bib`, y escapa el texto para LaTeX. `armar` deja además una copia de las
secciones con cada párrafo nuevo en azul y `redaccion/main_cambios.tex` para
compilarla, sin depender de `latexdiff`; los párrafos nuevos con tablas o
entornos quedan en `sin_resaltar` para revisarlos a mano.

La pestaña «Reconstrucción» del tablero lee todo esto sin escribir nada: el tipo,
el puntaje del juez en la etapa `borrador`, el árbol reconstruido, el plan, las
observaciones de la última ronda por jurado y la carta (`GET /api/reconstruccion`).

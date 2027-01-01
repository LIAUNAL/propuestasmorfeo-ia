# Pipeline de /propuesta: Fases 6 a 7 (cierre y revisión final)

Fragmento de la sección `## Pipeline` de `.opencode/commands/propuesta.md`, con
la misma autoridad. Las secciones que estos bloques citan por su nombre
(`## Raíz de corrida`, `## Reglas de gate`, `## Telemetría de uso por fase` y
las demás) están en `propuesta.md`; `## Bucle de figuras (canónico)` está en
`.opencode/commands/_propuesta-figuras.md`.

```
Fase 6  Task → redactor → §11 resultados esperados (sin gate propio; §11 y
        §12 se auditan juntas en la Fase 7 junto con el resto del
        documento, igual que antes). Antes de despachar esta
        Task, el dispatcher arma el bloque `## FRAGMENTO DE GUÍA` con
        Directrices Generales + §11 (Resultados esperados) + Convenciones
        técnicas de LaTeX y lo inyecta inline al inicio del prompt.
        Task → redactor → §12 consideraciones éticas (ídem, sin gate
        propio). Antes de despachar esta Task, el dispatcher arma el bloque
        `## FRAGMENTO DE GUÍA` con Directrices Generales + §12
        (Consideraciones éticas) + Convenciones técnicas de LaTeX y lo
        inyecta inline al inicio del prompt.
Fase 6.3 [SOLO FLUJO SGR] Participantes, población, alternativas y riesgos.
        Con el flujo `base` esta unidad no corre. Con `"flujo": "sgr"` va antes
        del presupuesto porque §13 costea las estrategias de participantes y
        la mitigación de riesgos. Task → redactor → `20_participantes.tex`,
        `21_poblacion.tex`, `22_alternativas.tex` y `24_riesgos.tex` (bloques
        `### SGR A20`, `A21`, `A22` y `A24`), desde los árboles aprobados, §10 y
        §11. El fragmento de guía se arma como en la Fase 6.47. Task →
        grant-flow-auditor pule la prosa.
        ──→ GATE G6.3 Task → revisor (cada anexo contra su bloque SGR; al
        menos un riesgo por nivel en A24) ──→ usuario. NO avances sin
        aprobación. En la Fase 6.4, cada estrategia de A20 y cada riesgo de
        A24 con costo aparece en §13.
Fase 6.4 [COMPUERTA INTERACTIVA G-Presupuesto] Presupuesto (interactivo).
        Precondición: §10, §11 y §12 ya aprobadas/producidas (el presupuesto
        justifica cada ítem contra la metodología, §10). El Cronograma (§14)
        todavía NO existe en este punto del pipeline —se redacta después,
        en la Fase 6.45— así que la verificación cruzada
        Presupuesto↔Cronograma queda diferida a la auditoría final de la
        Fase 7 (referencia hacia adelante válida, ver "Reglas de
        dependencia"). DEBE cerrar ANTES de la Fase 6.45 y de la Fase 6.5
        (el front-matter sintetiza §1–§16 ya aprobadas).
        ──→ RESOLUCIÓN DE MODO: si `artefactos/insumos.md` (o
        `guia_ajustada_TDR.md`) trae un bloque `## Marco presupuestal (TDR)`
        con tope no vacío → MODE=tdr; si trae el sentinel `sin datos
        presupuestales en TDR` o no hay bloque → MODE=base.
        (a) Task → presupuestador (MODE=tdr | MODE=base) → primer borrador de
        `redaccion/sections/13_presupuesto.tex` + su mirror de vault, con el
        self-audit aritmético ya aplicado; cada monto/cantidad no derivable de
        un insumo va marcado `[supuesto]`.
        SOLO flujo SGR: el presupuesto es un dato y el presupuestador nunca escribe `13_presupuesto.tex` a
        mano. En lugar de (a), Task → presupuestador con
        `artefactos/sgr/cadena_valor.json` y `artefactos/sgr/alianza.json`
        inline → escribe `artefactos/sgr/presupuesto.json` (esquema
        `morfeo.presupuesto-sgr/v1`: cada ítem con su rubro de Minciencias,
        su insumo MGA, la entidad, la fuente sgr, especie o efectivo, las
        cotizaciones y los códigos de las actividades que lo usan). Tras cada
        ronda el DISPATCHER corre
        `python3 scripts/presupuesto_sgr.py check <RUN_ROOT>` y devuelve los
        errores al presupuestador hasta que salga limpio; luego corre
        `python3 scripts/presupuesto_sgr.py sync-cadena <RUN_ROOT>`, que
        reparte el valor de cada ítem por partes iguales entre sus
        actividades y escribe en `cadena_valor.json` el `costo` de cada
        actividad por su código (la suma de los costos coincide con el total
        de §13); después
        `python3 scripts/cadena_valor_sgr.py check <RUN_ROOT>` (desde esta
        fase una actividad sin costo es un aviso), si `23_cadena_valor.tex`
        ya existe `python3 scripts/cadena_valor_sgr.py render <RUN_ROOT>`
        (la sincronización deja el anexo desactualizado), si
        `componentes.json` existe `python3 scripts/componentes_sgr.py render <RUN_ROOT>`
        (por la misma razón: 18 y 31–35 dependen de la cadena), si
        `productos.json` existe `python3 scripts/productos_sgr.py render <RUN_ROOT>`
        (§15 y §37 leen la cadena) y
        `python3 scripts/presupuesto_sgr.py render <RUN_ROOT>`, que genera
        `13_presupuesto.tex` (rubro por fuente y entidad, vista de insumos
        MGA y proyección anual) y se niega mientras haya hallazgos de error.
        El GATE Task → revisor recibe la salida de `check` en lugar de
        recomputar la aritmética. El bucle interactivo de abajo se hace en la
        pestaña «Presupuesto y cronograma» del tablero (topes,
        cofinanciación, transferencia, movilidad, Seguimiento, cotizaciones y
        la calculadora de horas de contrapartida): cada ajuste del usuario
        vuelve al presupuestador sobre `presupuesto.json`, se repiten
        `check`, `sync-cadena` y `render`, y el usuario aprueba G6.4 en esa
        pestaña. El prompt lleva además `artefactos/sgr/componentes.json`
        (aprobado en GComponentes) inline: cada ítem que financia la
        transferencia, la apropiación social o el seguimiento declara su
        `componente` (`transferencia`, `asc` o `seguimiento`), y los de
        transferencia y apropiación social usan las actividades que ese
        bloque de `componentes.json` lista. Tras `presupuesto_sgr.py check`,
        el DISPATCHER corre también
        `python3 scripts/componentes_sgr.py check <RUN_ROOT>` (el componente
        de transferencia frente al 1 % del total SGR y sus actividades frente
        a los ítems marcados) y devuelve sus hallazgos al presupuestador.
        El prompt lleva también `artefactos/sgr/productos.json` (aprobado en
        GProductos) inline: los ítems de `talento_humano` de cada entidad
        coinciden con el bloque `talento` de ese archivo (categoría,
        cantidad, duración y valor mensual). Tras `presupuesto_sgr.py check`,
        el DISPATCHER corre además
        `python3 scripts/productos_sgr.py check <RUN_ROOT>` (talento frente a
        los ítems del presupuesto y divulgación costeada) y devuelve sus
        hallazgos al presupuestador.
        ──→ BUCLE INTERACTIVO (sin tope de rondas; termina SOLO con
        aprobación explícita del usuario):
          1. El DISPATCHER presenta al usuario: (i) la tabla renderizada
             (ítem/cantidad/valor unitario/valor total/justificación,
             subtotales por rubro y total general); (ii) la lista de ítems
             marcados `[supuesto]`; (iii) en MODE=tdr, tope, cofinanciación
             aplicable, duración y el margen restante frente al tope.
          2. El usuario responde por línea (agregar/quitar/editar ítems,
             cantidades, valores unitarios, rubros, justificaciones) o aprueba.
          3. Si hay feedback → Task → presupuestador con las correcciones
             EXACTAS del usuario → regenera la tabla + re-corre el self-audit →
             el DISPATCHER resume los DELTAS respecto de la ronda anterior (qué
             filas/valores cambiaron y el nuevo total) y vuelve al paso 1.
             NUNCA auto-apruebes ni asumas conformidad por silencio.
          4. Si el usuario aprueba explícitamente → sale del bucle.
        ──→ [NUEVO] DISPATCHER: guardia — re-indexa el vault solo si
        `artefactos/vault/secciones/13_presupuesto.md` cambió en esta fase (o en la
        ronda interactiva más reciente); si no cambió, reutiliza el reporte de grafo existente sin
        re-indexar. Si hubo cambios: aplica el procedimiento de "Refresh
        del índice del vault" (arriba) y lee
        `grafos/vault-graph-report.md`; arma e inyecta inline
        el bloque `EVIDENCIA DE GRAFO` en el prompt de la Task → revisor de
        este gate; si hay hallazgo, agrégalo a `## Hallazgos de coherencia
        (grafo)` en `artefactos/estado_propuesta.md`. Antes de despachar la
        Task de este gate, el dispatcher arma además el bloque `##
        FRAGMENTO DE GUÍA` con Directrices Generales + §10 (Metodología) +
        §13 (Presupuesto) — §10 es necesaria acá porque el checklist de
        `revisor.md` exige que cada justificación de línea de presupuesto
        nombre un elemento real de §10 — y lo inyecta inline al inicio del
        prompt.
        ──→ GATE Task → revisor (con bloque EVIDENCIA DE GRAFO inline; aplica
        el criterio de Presupuesto del checklist de `revisor.md`: recomputo
        aritmético independiente, tope/cofinanciación, justificación→§10
        (Metodología; el cruce contra §14 Cronograma se valida recién en la
        Fase 7), membresía de rubro) ──→ usuario. NO avances sin aprobación.
        ──→ Al aprobar: el DISPATCHER voltea `gate_status` a `pass` en
        `artefactos/vault/secciones/13_presupuesto.md` y registra la fila de la fase en
        `artefactos/estado_propuesta.md` (tabla "Presupuesto (Fase 6.4)": modo
        [tdr|base], tope [valor+moneda o "n/a (base)"], total general, margen
        frente al tope, cofinanciación/split aplicable + cumplimiento, número
        de rondas interactivas, supuestos `[supuesto]` confirmados por el
        usuario, estado del gate G-Presupuesto [APROBADA (quién/fecha) |
        pending]).
        ──→ [NUEVO] DISPATCHER: pipeline-graph: escribe
        `artefactos/pipeline/65-fase6_4.md` (evento de esta compuerta, misma
        plantilla mínima descrita arriba en "Registro de pipeline") y actualiza
        `artefactos/pipeline/_estado.md`, incluye además los campos de uso
        acumulados de la fase (ver "Telemetría de uso por fase").
Fase 6.45 Task → redactor → §14 cronograma de actividades (Gantt) (sin gate
        propio; §14, §15 y §16 se auditan juntas en la Fase 7, mismo patrón
        que la Fase 6). Antes de despachar esta Task, el dispatcher arma el
        bloque `## FRAGMENTO DE GUÍA` con Directrices Generales + §14
        (Cronograma de actividades) + Convenciones técnicas de LaTeX y lo
        inyecta inline al inicio del prompt.
        SOLO flujo SGR: §14 nunca lo escribe el redactor. En lugar de esa
        Task, Task → investigador (rama "Hitos y etapas SGR") → escribe
        `artefactos/sgr/hitos.json` (esquema `morfeo.hitos-sgr/v1`: hitos
        verificables cada 3 meses como máximo, cada uno con su mes, las
        actividades que lo producen y su medio de verificación), con los
        hitos de la ruta del TRL de `artefactos/sgr/componentes.json` (mismo
        mes y mismas actividades), y completa la
        `etapa` (preinversion, inversion u operacion) de las actividades de
        `cadena_valor.json`. El DISPATCHER corre
        `python3 scripts/cronograma_sgr.py check <RUN_ROOT>` y devuelve los
        errores al investigador hasta que salga limpio, y luego
        `python3 scripts/cronograma_sgr.py render <RUN_ROOT>`, que genera
        `14_cronograma_actividades.tex` desde la cadena de valor (objetivo,
        producto y actividad con su código y su nombre, etapa, ruta crítica
        e hitos, en la misma convención `ganttchart` del flujo base) y se
        niega mientras haya hallazgos de error; `check_run.py` sigue
        advirtiendo `sgr-cronograma-sin-etapas` /
        `sgr-cronograma-sin-ruta-critica` (guía SGR §14). Si cambian los
        meses o los hitos, se vuelve a correr `render`. El DISPATCHER compila
        el Gantt a PNG y SVG con
        `python3 redaccion/scripts/compile_tikz.py cronograma:gantt`, como
        en el flujo base. La proyección anual de §13 sale de
        `python3 scripts/cronograma_sgr.py proyeccion <RUN_ROOT>`.
        Task → redactor → §15 productos esperados (ídem, sin gate propio).
        Antes de despachar esta Task, el dispatcher arma el bloque
        `## FRAGMENTO DE GUÍA` con Directrices Generales + §15 (Productos
        esperados) + Convenciones técnicas de LaTeX y lo inyecta inline al
        inicio del prompt.
        SOLO flujo SGR: §15 nunca lo escribe el redactor. En lugar de esa
        Task, el DISPATCHER corre
        `python3 scripts/productos_sgr.py render <RUN_ROOT>`, que vuelve a
        generar `15_productos_esperados.tex` (Anexo 2 cap. 21: productos por
        objetivo con su código DNP, indicador, unidad y meta desde
        `cadena_valor.json`, los productos CTeI y la estrategia de
        divulgación de `artefactos/sgr/productos.json` aprobado en
        GProductos) junto con §36 y §37. Un ajuste a los productos vuelve al
        investigador sobre `productos.json` (rama "Productos, talento e
        indicadores SGR"), se repite `productos_sgr.py check` y se vuelve a
        correr `render`.
        Task → bibliografo-propuesta → §16 bibliografía (BibTeX,
        consolidación final MODE=deliverable §4+§16, cubre todas las
        referencias citadas a lo largo del documento; ídem, sin gate
        propio). Antes de despachar esta Task, el dispatcher arma el bloque
        `## FRAGMENTO DE GUÍA` con Directrices Generales + §16
        (Bibliografía) y lo inyecta inline al inicio del prompt.
        ──→ [NUEVO] DISPATCHER: papers-graph refresh: guardia — ejecuta este
        bloque solo si `redaccion/refs.bib` cambió en esta fase (la
        consolidación MODE=deliverable lo acaba de extender). Mecánica:
        `index_repository(repo_path="<RUN_ROOT>/artefactos/scoping/papers",
        name="<run-id>-papers", mode="full")` (incremental, mismo `name`) y
        reescribe `grafos/papers-graph-report.md`.
Fase 6.46 Task → redactor → §17 Estrategia de articulación con comunidades y
        actores territoriales (redaccion/sections/17_articulacion_comunidades.tex)
        y §18 Estrategia de acceso, mediación, divulgación y apropiación social
        del conocimiento (redaccion/sections/18_apropiacion_social.tex). Son las
        dos secciones NUEVAS que el apartado o) y p) del TDR §8.3 exigen y que
        la guía base no contempla: sirven directamente al criterio de 20 pts de
        integración del equipo con comunidades y al de enfoque territorial, y §18
        ancla los 3 productos de tipo C de §15 con responsable y momento de
        entrega en §14. Por eso esta unidad va DESPUÉS de la Fase 6.45 —§14 y
        §15 tienen que existir— y ANTES de la Fase 6.5, porque el front-matter
        sintetiza el documento completo, §17 y §18 incluidos. Mismo mirror de
        vault que el resto de secciones del redactor.
        Antes de despachar cada Task, el dispatcher arma el bloque
        `## FRAGMENTO DE GUÍA` con Directrices Generales + §17 (o §18) +
        Convenciones técnicas de LaTeX y lo inyecta inline al inicio del prompt.
        SOLO flujo SGR: el redactor escribe solo §17.
        `18_apropiacion_social.tex` (Anexo 2 cap. 19) no lo escribe ningún
        agente: el DISPATCHER corre
        `python3 scripts/componentes_sgr.py render <RUN_ROOT>`, que lo genera
        desde el bloque `asc` de `artefactos/sgr/componentes.json` aprobado
        en GComponentes (actores, ruta con los siete elementos y productos)
        junto con §31 a §35. §17 copia de ese bloque los actores y los
        momentos de participación que nombra. Un ajuste a la apropiación
        social vuelve al redactor sobre `componentes.json` (rama "TRL y
        componentes SGR"), se repite `componentes_sgr.py check` y se vuelve a
        correr `render`.
        ──→ [NUEVO] DISPATCHER: vault-graph refresh: guardia — ejecuta este
        bloque solo si en esta fase se crearon o editaron secciones del vault.
        Mecánica: `index_repository(repo_path="<RUN_ROOT>/artefactos/vault",
        name="<run-id>-vault", mode="fast")` (incremental, mismo `name`) y
        reescribe `grafos/vault-graph.{md,json,html}`.
        ──→ GATE Task → revisor (valida §17 y §18 contra la guía; verifica que
        §18 ancle los 3 productos de tipo C de §15 y que §17 declare actores,
        mecanismos, responsables y momentos) ──→ usuario. NO avances sin aprobación.
Fase 6.47 [SOLO FLUJO SGR] Anexos MGA de cierre. Con el flujo `base` esta
        unidad no corre: al aprobar G6.46 se pasa directo a la Fase 6.5. Con
        `"flujo": "sgr"`: Task → redactor → los anexos de
        `guiaProyectosIA_Agente_Regalias.md` que dependen del presupuesto
        (bloques `### SGR A19` y `### SGR A25`; A20, A21, A22 y A24 ya se
        escribieron en la Fase 6.3), cada uno en su archivo de
        `redaccion/sections/`: `19_alineacion_planes.tex` y
        `25_marco_logico.tex`. El anexo A23 (`23_cadena_valor.tex`) no lo
        escribe el redactor: el DISPATCHER corre
        `python3 scripts/cadena_valor_sgr.py render <RUN_ROOT>`, que lo genera
        desde `cadena_valor.json` y se niega mientras haya hallazgos de error
        (`check_run.py` marca error un A23 escrito a mano o anterior al
        JSON). Si el presupuesto cambia en esta fase, el presupuestador
        ajusta `presupuesto.json` y se repiten `presupuesto_sgr.py check`,
        `sync-cadena` y `render` y `cadena_valor_sgr.py render`.
        Los apartados de la alianza y el territorio salen de sus datos: el
        DISPATCHER corre `python3 scripts/alianza_territorio_sgr.py render
        <RUN_ROOT>`, que escribe `26_identificacion.tex`,
        `27_demandas_territoriales.tex` y `28_matriz_responsabilidades.tex`
        (ninguno lo escribe el redactor; si cambian los datos, se vuelve a
        correr `render`). El resumen de fuentes de financiación (Anexo 2
        cap. 29, `30_fuentes_financiacion.tex`: las tres líneas SGR,
        contrapartida en especie y contrapartida en efectivo, en letras y en
        números) tampoco lo escribe el redactor: el DISPATCHER corre
        `python3 scripts/presupuesto_sgr.py render <RUN_ROOT>`, que lo genera
        junto con §13 desde `presupuesto.json`. Task → redactor escribe
        `29_idoneidad_trayectoria.tex` desde `artefactos/sgr/alianza.json`:
        un apartado por entidad, en tercera persona, con sus grupos y su
        trayectoria tal como constan en el archivo; no pega texto
        institucional en primera persona.
        `main.tex` ya los incluye si existen. El redactor parte de los árboles aprobados, §10,
        §11 (indicador de resultado), §13, §14, §15 y los anexos de la Fase
        6.3. Si un riesgo de A24 o
        una estrategia de participantes de A20 no tiene costo en §13,
        Task → presupuestador ajusta `presupuesto.json` (vuelve a pasar
        `presupuesto_sgr.py check`, `sync-cadena` y `render`) antes del gate. Antes de despachar cada Task, el
        dispatcher arma el bloque `## FRAGMENTO DE GUÍA` con Directrices
        Generales + Directrices Generales SGR + el bloque `### SGR A<n>` +
        Convenciones técnicas de LaTeX. Mismo mirror de vault que el resto
        de secciones del redactor.
        ──→ GATE G6.47 Task → revisor (valida cada anexo contra su bloque
        SGR; la suma de costos de A23 coincide con §13; la fila del propósito de A25 usa el objetivo
        general y el indicador de resultado de §11) ──→ usuario. NO avances
        sin aprobación.
Fase 6.5 Task → redactor → secciones preliminares (front-matter), como
        síntesis del documento completo (§2–§18 ya aprobadas): Resumen
        (redaccion/sections/00_resumen.tex, máx. 400 palabras), Resumen
        ejecutivo (redaccion/sections/00_resumen_ejecutivo.tex, exactamente 5
        párrafos), Palabras clave (redaccion/sections/00_palabras_clave.tex,
        5 palabras). El título (12 a 15 palabras) e identificación institucional
        van exclusivamente en el bloque de encabezado/portada de `main.tex`
        (regla de unicidad: ninguna otra sección lo repite). En `main.tex` NO se
        incluye una sección numerada de cuerpo ni párrafos narrativos para §1 Título e
        identificación: el documento avanza del encabezado al front-matter, y
        tras este se aplica `\setcounter{section}{1}` para que el cuerpo inicie
        directamente en `\input{sections/02_justificacion}` (§2). Mismo mirror de
        vault que el resto de secciones del redactor. Antes de despachar esta Task,
        el dispatcher arma el bloque `## FRAGMENTO DE GUÍA` con Directrices Generales
        + §Resumen + §Resumen ejecutivo + §Palabras clave + Convenciones técnicas de
        LaTeX y lo inyecta inline al inicio del prompt.
        Antes de despachar la Task de este gate, el dispatcher arma el
        bloque `## FRAGMENTO DE GUÍA` con Directrices Generales + §Resumen +
        §Resumen ejecutivo + §Palabras clave y lo inyecta inline al inicio
        del prompt.
        ──→ GATE Task → revisor (valida las 3 preliminares contra la guía) ──→ usuario. NO avances sin aprobación.
        ──→ [NUEVO] DISPATCHER: pipeline-graph: escribe
        `artefactos/pipeline/70-fase6.md` (cubre Fase 6 + Fase 6.45 + Fase 6.46
        + Fase 6.5, evento de esta compuerta) y actualiza
        `artefactos/pipeline/_estado.md`,
        incluye además los campos de uso acumulados de la fase (ver
        "Telemetría de uso por fase").
Fase 6.9 SGR [COMPUERTA GRequisitos] Requisitos habilitantes, licencias y
        anexos como datos. SOLO flujo SGR, después de G6.5 = APROBADA; con el
        flujo `base` esta unidad no corre y al aprobar G6.5 se pasa directo a
        la Fase 7. Los datos viven en `artefactos/sgr/requisitos.json`
        (esquema `morfeo.requisitos-sgr/v1`, documentado al inicio de
        `scripts/requisitos_sgr.py`): `items` (un estado por cada requisito
        habilitante de la rúbrica de la convocatoria, `pendiente`,
        `en_tramite`, `listo` o `no_aplica`, con la entidad responsable, el
        archivo adjunto bajo `insumos/requisitos/`, la fecha, la nota y la
        `justificacion` de un `no_aplica`), `cifras` (los totales que declaran
        el SIGP, el Anexo 1 por entidad, el Anexo 3 y la MGA Web),
        `licencias` (su `introduccion` y una fila por licencia, estudio o
        permiso) y `aval_institucional` (los documentos del aval interno de la
        institución proponente, cuando la rúbrica trae su procedimiento). Un
        `no_aplica` solo cabe en un requisito con condición y siempre lleva
        `justificacion`. De estos datos salen `38_licencias_permisos.tex`
        (Anexo 2 cap. 28: introducción y tabla «Licencia o permiso | Norma |
        ¿Aplica? | Justificación | Responsable | Momento del trámite») y
        `39_anexos.tex` (cap. 31, título «ANEXOS REQUISITOS SECTORIALES QUE
        LE SEAN APLICABLES.», la lista sin prosa de los documentos de los
        requisitos que aplican); ninguno lo escribe un agente a mano.
        (0) DISPATCHER: `python3 scripts/requisitos_sgr.py init <RUN_ROOT>`,
        que siembra el archivo desde los `requisitos` de la rúbrica. Es
        idempotente y nunca sobrescribe un estado, un archivo, una cifra o un
        bloque ya escrito: en una segunda corrida solo agrega los requisitos
        que falten.
        (a) Task → investigador (rama "Requisitos y anexos SGR", ver
        `investigador.md`) con `RUN_ROOT`, el archivo, `alianza.json`,
        `territorio.json`, `componentes.json` si existe, §10, §12 y el
        extracto de los TdR sobre requisitos habilitantes, licencias y
        permisos inline, y el bloque `## FRAGMENTO DE GUÍA` con Directrices
        Generales SGR + el bloque `### SGR A28`. Escribe `licencias.items`:
        una fila por cada licencia, estudio o permiso de la lista de la
        plantilla del cap. 28 (licencias ambientales, acceso a recursos
        genéticos, recolección de especímenes, colecciones biológicas,
        consentimiento informado, consulta previa), con `licencia`, `norma`,
        `aplica`, `justificacion`, la entidad `responsable` y el `momento`
        del trámite (`previo` o `ejecucion`). No copia la tabla normativa del
        marco conceptual: aquí van solo las licencias y los permisos, con su
        justificación. No inventa una norma ni un trámite que ningún insumo
        respalde.
        (b) Tras (a), Task → redactor (rama "Requisitos y anexos SGR", ver
        `redactor.md`) con el archivo, `alianza.json` y el bloque
        `## FRAGMENTO DE GUÍA` con Directrices Generales SGR + el bloque
        `### SGR A28` inline. Escribe `licencias.introduccion`: un párrafo en
        tercera persona sobre la alianza y el proyecto que nombra las
        licencias que aplican y el compromiso de tramitarlas. Luego Task →
        revisor-estilo-sgr sobre esa `introduccion` (voz, léxico y
        redundancia de la skill `estilo-sgr`).
        (c) Usuario: en la pestaña «Requisitos y anexos» del tablero marca
        cada requisito (estado, entidad responsable, archivo adjunto, fecha y
        nota, o la `justificacion` de un `no_aplica`) y declara las cifras de
        cada anexo (SIGP, Anexo 1, Anexo 3 y MGA Web). Ni el DISPATCHER ni un
        agente marcan un requisito como `listo` ni inventan una cifra.
        ──→ DISPATCHER: `python3 scripts/requisitos_sgr.py check <RUN_ROOT>`.
        Mientras reporte errores, devolvé la salida exacta a quien los
        resuelve (investigador para `licencias.items`, redactor para
        `licencias.introduccion`, el usuario en la pestaña para los estados,
        los archivos y las cifras) y repetí (a), (b) o (c); los avisos se
        presentan en la compuerta. Un requisito aplicable todavía pendiente
        no bloquea esta unidad, pero sí el cierre de la Fase 7
        (`check --final`). Con `check` limpio, el DISPATCHER corre
        `python3 scripts/requisitos_sgr.py render <RUN_ROOT>`, que genera
        `38_licencias_permisos.tex` y `39_anexos.tex`; si cambian los datos,
        se vuelve a correr `render`.
        ──→ GATE Task → revisor (valida que cada licencia que aplica tenga
        norma, responsable y momento del trámite y cada una que no aplica su
        justificación, que la tabla no repita la normativa del marco
        conceptual, que §39 liste solo los documentos de los requisitos que
        aplican y que las secciones renderizadas no contradigan §10 ni §12;
        recibe la salida limpia de `check`) ──→ usuario: la aprobación se da
        en la pestaña «Requisitos y anexos» del tablero, que la ata al hash
        del archivo. Un ajuste pedido ahí vuelve a (a) o (b) con el
        comentario exacto. Al aprobar, escribe `GRequisitos = APROBADA` en
        `artefactos/estado_propuesta.md` (fila `| GRequisitos | APROBADA |`)
        y el evento `artefactos/pipeline/75-fase6_9_sgr.md`. NO avances sin
        aprobación.
Fase 7  ──→ [NUEVO] DISPATCHER: aplica el procedimiento de "Refresh del índice
        del vault" sobre el vault completo (todas las secciones ya escritas),
        con `mode="full"` en vez de `"fast"` — es la última auditoría, conviene
        la capa semántica completa; lee
        `grafos/vault-graph-report.md`; arma e inyecta
        inline el bloque `EVIDENCIA DE GRAFO` en el prompt de la Task →
        revisor de la auditoría final; si hay hallazgo, agrégalo a `##
        Hallazgos de coherencia (grafo)` en `artefactos/estado_propuesta.md`.
        Task → revisor → auditoría final (con bloque EVIDENCIA DE GRAFO inline;
        incluye AHORA la verificación cruzada Presupuesto (§13) ↔ Cronograma
        de actividades (§14) diferida desde la Fase 6.4, ya que ambas
        secciones existen recién en este punto; en el flujo SGR, si existe
        `artefactos/juez/evaluacion.json` de una ronda anterior del juez, el
        prompt le indica al revisor que lea sus alertas `error` abiertas) ──→
        usuario. NO avances sin aprobación.
        En el flujo SGR ese cruce §13↔§14 es determinista: antes de la Task
        el DISPATCHER corre `python3 scripts/presupuesto_sgr.py check
        <RUN_ROOT>` (los costos de la cadena de valor son las partes del
        presupuesto) y `python3 scripts/cronograma_sgr.py check <RUN_ROOT>`
        (los meses del Gantt son los de la cadena, porque §14 sale de ella) e
        inyecta sus hallazgos en el prompt del revisor, que no recomputa ese
        cruce a mano.
        SOLO flujo SGR: requisitos habilitantes al cierre. Antes de la misma
        Task el DISPATCHER corre también
        `python3 scripts/requisitos_sgr.py check <RUN_ROOT> --final`: con
        `--final`, cada requisito habilitante aplicable que no esté `listo`
        en `artefactos/sgr/requisitos.json` es un error, además de los
        hallazgos de la Fase 6.9 SGR (cifras declaradas que no coinciden con
        el presupuesto o la alianza, licencias incompletas). Inyecta sus
        hallazgos en el prompt del revisor, que no los recalcula. La Fase 7
        no se cierra mientras haya errores: cada uno se resuelve en la
        pestaña «Requisitos y anexos» del tablero (adjuntar el documento y
        marcarlo `listo`, o justificar el `no_aplica` de un requisito con
        condición), se vuelve a correr
        `python3 scripts/requisitos_sgr.py render <RUN_ROOT>` y luego
        `check --final`. En el flujo SGR,
        `python3 scripts/check_run.py <RUN_ROOT> --final` exige además
        `38_licencias_permisos.tex` y `39_anexos.tex`.
        ──→ [NUEVO] DISPATCHER: pipeline-graph: escribe
        `artefactos/pipeline/80-fase7.md` (evento de la auditoría final) y
        actualiza `artefactos/pipeline/_estado.md`, incluye además los campos
        de uso acumulados de la fase (ver "Telemetría de uso por fase").
        ──→ [NUEVO] DISPATCHER: resumen de costo/tiempo de la corrida
        completa — lee directamente las filas ya acumuladas de
        `artefactos/pipeline/_estado.md` (sin recomputar nada) y presenta una
        tabla `Fase | Tokens | Tool-uses | Duración`, una fila por cada fase
        de `_estado.md` (ninguna fase omitida), más una fila `TOTAL` que
        suma solo las filas numéricas (las filas con el sentinel
        `no medible directamente` quedan excluidas de la suma).
        Tú (el asistente primario) cerrás `redaccion/main.tex` una vez aprobado.
        No se escribe a mano: sale de `plantilla/main.tex`, que ya fija el
        preámbulo, la portada sin §1, `\setcounter{section}{1}`, los logos y
        el orden canónico de las 18 secciones (front-matter `00_frontmatter`,
        §2 a §15 con los diagramas tras §3, §4 y §10, luego
        `17_articulacion_comunidades`, `18_apropiacion_social` y la
        bibliografía `16_bibliografia` al final). `13_presupuesto` va antes de
        `14_cronograma_actividades`, como manda la guía. Lo que queda por
        hacer: completar `redaccion/datos_proyecto.tex` (título, investigador
        principal, afiliación), confirmar que cada diagrama tenga su
        `sections/diag_<nombre>_caption.tex`, copiar
        `plantilla/logos-opcionales/logo_utp.png` a `redaccion/logos/` solo si
        la propuesta declara esa alianza, y correr
        `python3 scripts/check_run.py <RUN_ROOT> --final` hasta que salga sin
        errores. Cuando el TDR fija capítulos (existe
        `artefactos/estructura_tdr.json`, o `insumos.md` registra «TDR
        especifica secciones: Sí»), el cuerpo de `main.tex` no sigue el
        orden base: corre `python3 scripts/ensamblar_main.py <RUN_ROOT>`.
        Si la estructura todavía no existe (corridas cuya G0.5 es anterior
        a este paso), agrega `--from-guide` para derivarla de la tabla de
        capítulos de `guia_ajustada_TDR.md`, completa cada `titulo` con el
        título textual del TDR tomado de `insumos.md` y vuelve a correr el
        script. `check_run.py` reporta `tdr-main-desactualizado`,
        `tdr-titulo-capitulo` y `tdr-capitulo-secciones`. Si la corrida trae un `main.tex` anterior a la plantilla,
        reemplazalo por la plantilla y trasladá su portada a
        `datos_proyecto.tex` y sus captions a los archivos `_caption.tex`.
        Tras ensamblar y compilar `redaccion/main.pdf` (`redaccion/build.sh`),
        genera también la versión Word con `./build.sh --docx` desde
        `redaccion/`: produce `redaccion/main.docx` con los 3 diagramas
        rasterizados como imágenes y §13 Presupuesto como tabla editable (el
        sombreado de §13 no se conserva; el Gantt de §14 Cronograma de
        actividades queda como imagen). Es un paso mecánico
        post-compilación que corres tú (asistente primario), no un agente.
        `build.sh` ahora falla con `exit 1` si LaTeX reportó errores reales
        (`^!` en `main.log`) durante el ensamblado del PDF; si eso ocurre,
        tratá la falla como un STOP explícito: mostrale al usuario el mensaje
        de error tal cual lo emite `build.sh` y NO continúes a
        `./build.sh --docx` ni des por cerrada la Fase 7/compuerta hasta que
        el usuario corrija el error o apruebe explícitamente seguir igual.
        [NUEVO] Como último paso de la Fase 7, ya con `main.pdf` ensamblado,
        corres una pasada de QA visual asesora: `pixelshot redaccion/main.pdf
        -o redaccion/pixelshot-out/` y revisas los tiles renderizados en busca
        de posición de los logos (UNAL arriba a la derecha, GCPDS abajo a la
        izquierda, LabIA abajo a la derecha, UTP solo si aplica), desbordes de
        tablas/Gantt, figuras TikZ rotas o ilegibles, y coherencia general de
        maquetación. Es un paso mecánico que corres tú (asistente primario),
        no un agente ni un Task nuevo — sin ronda interactiva adicional. Si
        detectas un hallazgo, agrega una fila a `## Hallazgos de QA visual
        (pixelshot)` en `artefactos/estado_propuesta.md` (crea la sección la
        primera vez que se usa), con página, tipo
        (logo/desborde/TikZ-roto/otro) y detalle. Este hallazgo es puramente
        asesor: NUNCA altera el VEREDICTO PASS/FAIL de la auditoría de
        `revisor` (ya emitido antes de este paso) ni bloquea el
        ensamblado/build/cierre de la Fase 7. Si `pixelshot` no está
        disponible o falla (dependencia faltante, error de Playwright/CDP,
        timeout), registra una fila "QA visual no disponible en esta corrida:
        `<razón>`" en la misma sección y continúa — la Fase 7 se da por
        completa igual.
        [NUEVO] SOLO flujo SGR (`"flujo": "sgr"`), después de la pasada de
        pixelshot: juez final asesor. Task → juez-sgr con `RUN_ROOT`
        absoluto (receta y salida en `/propuesta-juez`, sección 3): corre
        `python3 scripts/juez_sgr.py preparar <RUN_ROOT>`, escribe
        `artefactos/juez/datos_sgr.json` y
        `artefactos/juez/evaluacion_ronda_<N>.json` y corre
        `python3 scripts/juez_sgr.py calificar <RUN_ROOT>` hasta que sale con
        0. Al cerrar la compuerta G7 le mostrás al usuario, desde
        `artefactos/juez/evaluacion.json`, el total frente al umbral, la
        elegibilidad y las tres acciones de mayor prioridad, y le decís cómo
        iterar (desplegable «Juez final» de la previsualización PDF del tablero
        o `/propuesta-juez AC<n>`).
        Igual que pixelshot, este paso NUNCA altera el VEREDICTO PASS/FAIL del
        `revisor` ni bloquea el cierre de la Fase 7. Si el juez falla (rúbrica
        no detectada, `calificar` sin salir con 0 tras los reintentos del
        agente), registra una fila "Juez SGR no disponible en esta corrida:
        `<razón>`" en `## Hallazgos del juez SGR` de
        `artefactos/estado_propuesta.md` (crea la sección la primera vez) y
        continúa. Con el flujo `base` este paso no corre.
        SOLO flujo `base`, en el mismo punto: juez final asesor con la receta de
        `/propuesta-juez-final` (secciones 2 y 3): `python3 scripts/juez_final.py
        preparar <RUN_ROOT>`, Task → juez-final y
        `python3 scripts/juez_final.py estado <RUN_ROOT> --json`. En G7 mostrás
        el puntaje, el veredicto y las revisiones `mayor`, y le decís al usuario
        cómo iterar. Si pide aplicarlas, comprobás cada hallazgo contra el archivo
        o la fuente antes de despachar la corrección, pasás las secciones editadas
        por `grant-flow-auditor` y `revisor`, y corrés una segunda ronda, que juzga
        si quedaron resueltas. Tampoco altera el VEREDICTO ni bloquea el cierre; si
        falla, registrás "Juez final no disponible en esta corrida: `<razón>`" en
        `## Hallazgos del juez final` de `artefactos/estado_propuesta.md` y
        continuás.
```

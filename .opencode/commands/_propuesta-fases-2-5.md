# Pipeline de /propuesta: Fases 2 a 5.5 (estado del arte a metodología)

Fragmento de la sección `## Pipeline` de `.opencode/commands/propuesta.md`, con
la misma autoridad. Las secciones que estos bloques citan por su nombre
(`## Raíz de corrida`, `## Reglas de gate`, `## Telemetría de uso por fase` y
las demás) están en `propuesta.md`; `## Bucle de figuras (canónico)` está en
`.opencode/commands/_propuesta-figuras.md`.

```
Fase 2  Task → bibliografo-propuesta → §4 estado del arte.
        Además del texto de §4 (3-5 subsecciones), esta Task produce, como
        bloque comentado al final de `04_estado_arte.tex`, el contenido del
        diagrama de estado del arte (clusters, papers, relaciones, frase
        roja por cluster) — ver `bibliografo-propuesta.md` constraint 11.
        Antes de despachar esta Task, el dispatcher arma el
        bloque `## FRAGMENTO DE GUÍA` con Directrices Generales + §4 (Estado
        del arte) + Convenciones técnicas de LaTeX y lo inyecta inline al
        inicio del prompt.
        Task → investigador → §5 hipótesis, despachada DESPUÉS de que §4
        complete (§5 consume la síntesis de cierre de §4; corrección
        puramente documental de esta nota — el dispatcher ya secuencia
        §4→§5 hoy, sin cambio de comportamiento). Antes de despachar esta
        Task, el dispatcher arma el bloque `## FRAGMENTO DE GUÍA` con
        Directrices Generales + §5 (Hipótesis) + Convenciones técnicas de
        LaTeX y lo inyecta inline al inicio del prompt.
        ──→ luego bucle de figura `<name>` = `estado_arte` (o `estado_arte_a`
        y `estado_arte_b` si el mapa no cabe en A4 a tamaño natural: ver "Tamaño
        de página de las figuras"), solo después de
        que la Task de §4 complete (necesita el bloque comentado con el
        contenido del diagrama), procedimiento canónico completo en
        "Bucle de figuras (canónico)". Contenido autorizado: el bloque
        comentado al final de 04_estado_arte.tex (clusters, papers,
        relaciones, frase roja por cluster).
        `artefactos/vault/secciones/04_estado_arte.md` o `artefactos/vault/secciones/05_hipotesis.md`
        cambiaron en esta fase; si no cambiaron, reutiliza el reporte de grafo existente sin
        re-indexar. Si hubo cambios: aplica el procedimiento de "Refresh
        del índice del vault" (arriba) y lee
        `grafos/vault-graph-report.md`; arma e inyecta inline el bloque `EVIDENCIA DE
        GRAFO` en el prompt de la Task → revisor de este gate; si hay
        hallazgo, agrégalo a `## Hallazgos de coherencia (grafo)` en
        `artefactos/estado_propuesta.md`. Antes de despachar la Task de este
        gate, el dispatcher arma además el bloque `## FRAGMENTO DE GUÍA` con
        Directrices Generales + §4 (Estado del arte) + §5 (Hipótesis) y lo
        inyecta inline al inicio del prompt.
        ──→ GATE Task → revisor (con bloque EVIDENCIA DE GRAFO inline) ──→ usuario. NO avances sin aprobación.
        ──→ [NUEVO] DISPATCHER: pipeline-graph: escribe
        `artefactos/pipeline/30-fase2.md` (evento de esta compuerta) y
        actualiza `artefactos/pipeline/_estado.md`, incluye además los campos
        de uso acumulados de la fase (ver "Telemetría de uso por fase").
Fase 3  Task → redactor → §2 justificación y pertinencia. Antes de despachar
        esta Task, el dispatcher arma el bloque `## FRAGMENTO DE GUÍA` con
        Directrices Generales + §2 (Justificación y pertinencia) +
        Convenciones técnicas de LaTeX y lo inyecta inline al inicio del
        prompt.
        ──→ [NUEVO] DISPATCHER: guardia — re-indexa el vault solo si
        `artefactos/vault/secciones/02_justificacion.md` cambió en esta fase; si no
        cambió, reutiliza el reporte de grafo existente sin
        re-indexar. Si hubo cambios: aplica el procedimiento de "Refresh
        del índice del vault" (arriba) y lee
        `grafos/vault-graph-report.md`; arma e inyecta
        inline el bloque `EVIDENCIA DE GRAFO` en el prompt de la Task →
        revisor de este gate; si hay hallazgo, agrégalo a `## Hallazgos de
        coherencia (grafo)` en `artefactos/estado_propuesta.md`. Antes de
        despachar la Task de este gate, el dispatcher arma además el bloque
        `## FRAGMENTO DE GUÍA` con Directrices Generales + §2 (Justificación
        y pertinencia) y lo inyecta inline al inicio del prompt.
        ──→ GATE Task → revisor (con bloque EVIDENCIA DE GRAFO inline) ──→ usuario. NO avances sin aprobación.
        ──→ [NUEVO] DISPATCHER: pipeline-graph: escribe
        `artefactos/pipeline/40-fase3.md` (evento de esta compuerta) y
        actualiza `artefactos/pipeline/_estado.md`, incluye además los campos
        de uso acumulados de la fase (ver "Telemetría de uso por fase").
Fase 4  Task → investigador → §6 objetivo general + §7 objetivos
        específicos a partir del árbol de objetivos aprobado en G1b
        (`artefactos/arboles/arbol_objetivos.json`, que inyecta inline; el
        investigador no lo reescribe salvo que el operador lo haya pedido en
        la pestaña de árboles). Flujo base: §6/§7 con los verbos rectores de
        la guía y la misma variable del árbol. Flujo SGR: §6/§7 copian
        literalmente el árbol. Antes de despachar esta Task, el dispatcher
        arma el bloque `## FRAGMENTO DE GUÍA` con Directrices Generales + §3
        (Descripción del problema, por la regla de los árboles) + §6
        (Objetivo general) + §7 (Objetivos específicos) + Convenciones
        técnicas de LaTeX y lo inyecta inline al inicio del prompt. Antes
        del gate, `scripts/check_run.py` no debe reportar hallazgos
        `arbol-*`, `objetivo-general-*` ni `sgr-objetivo*` de error.
        ──→ [NUEVO] DISPATCHER: guardia — re-indexa el vault solo si
        `artefactos/vault/secciones/06_objetivo_general.md` o
        `artefactos/vault/secciones/07_objetivos_especificos.md` cambiaron en esta
        fase; si no cambiaron, reutiliza el reporte de grafo existente sin
        re-indexar. Si hubo cambios: aplica el procedimiento de "Refresh
        del índice del vault" (arriba) y lee
        `grafos/vault-graph-report.md`; arma e inyecta inline el bloque `EVIDENCIA DE
        GRAFO` en el prompt de la Task → revisor de este gate; si hay
        hallazgo, agrégalo a `## Hallazgos de coherencia (grafo)` en
        `artefactos/estado_propuesta.md`. Antes de despachar la Task de este
        gate, el dispatcher arma además el bloque `## FRAGMENTO DE GUÍA` con
        Directrices Generales + §3 (Descripción del problema) + §5
        (Hipótesis) + §6 (Objetivo general) + §7 (Objetivos específicos) —
        §3 es necesaria acá porque el gate audita el mapeo subproblema↔
        objetivo específico 1:1 contra el texto normativo de §3, no solo
        contra la memoria de la fase anterior — y lo inyecta inline al
        inicio del prompt.
        ──→ GATE Task → revisor (valida mapeo subproblema↔objetivo específico
        1:1; valida también hipótesis (§5, ya aprobada en la Fase 2)
        ↔objetivo general, con bloque EVIDENCIA DE GRAFO inline) ──→ usuario.
        NO avances sin aprobación.
        ──→ [NUEVO] DISPATCHER: pipeline-graph: escribe
        `artefactos/pipeline/50-fase4.md` (evento de esta compuerta) y
        actualiza `artefactos/pipeline/_estado.md`, incluye además los campos
        de uso acumulados de la fase (ver "Telemetría de uso por fase").
Fase 4 SGR [COMPUERTA G4.cv] Cadena de valor como datos. SOLO flujo SGR,
        después de G4 = APROBADA; con el flujo `base` esta unidad no corre y
        al aprobar G4 se pasa directo a la Fase 5. La cadena de valor vive en
        `artefactos/sgr/cadena_valor.json` (esquema
        `morfeo.cadena-valor-sgr/v1`): cada objetivo específico del árbol con
        sus productos y las actividades que los producen, cada actividad con
        un código `<oe>.<producto>.<actividad>` que después usan §10, §13, §14
        y el anexo A23.
        ──→ DISPATCHER: `python3 scripts/cadena_valor_sgr.py init <RUN_ROOT>`
        (con `--duracion-meses <N>` si el TDR o `insumos.md` fijan la
        duración). Siembra un objetivo por grupo del árbol de objetivos con su
        texto literal, un producto por objetivo y una actividad técnica
        candidata por medio, más las actividades de administración y de
        supervisión bajo el último producto. Si el archivo ya existe, no lo
        pises: `--force` solo con pedido explícito del usuario.
        (a) Task → investigador (rama "Cadena de valor SGR", ver
        `investigador.md`) con `RUN_ROOT`, el árbol de objetivos y
        `cadena_valor.json` inline, y el bloque `## FRAGMENTO DE GUÍA` con
        Directrices Generales SGR + `### SGR §7` + `### SGR A23`. Completa
        los productos (código del catálogo de productos DNP, Resolución 3906:
        `39` y cinco dígitos; nombre del catálogo; medido a través de;
        indicador; unidad; meta) y las actividades técnicas (nombre sin los
        verbos que la MGA prohíbe para actividades, ruta crítica, mes de
        inicio y de fin). Edita solo `cadena_valor.json`; no toca el texto de
        los objetivos ni los costos, que llegan en la Fase 6.4.
        ──→ DISPATCHER: `python3 scripts/cadena_valor_sgr.py check <RUN_ROOT>`.
        Mientras reporte errores, devolvé la salida exacta al investigador y
        repetí (a); los avisos se presentan en la compuerta.
        ──→ GATE Task → revisor (valida que cada producto responda a su
        objetivo específico, que las actividades alcancen para producirlo y
        que la ruta crítica sea coherente; recibe la salida limpia de
        `check`) ──→ usuario: la aprobación se da en la pestaña «Cadena de
        valor» del tablero, que la ata al hash del archivo
        (`artefactos/sgr/revision.json`). Un ajuste pedido ahí vuelve a (a)
        con el comentario exacto. Al aprobar, escribe `G4.cv = APROBADA` en
        `artefactos/estado_propuesta.md` (fila `| G4.cv | APROBADA |`) y el
        evento `artefactos/pipeline/52-fase4_sgr.md`. NO avances sin
        aprobación.
        Tras aprobar G4.cv: Task → investigador (rama "Alianza y territorio
        SGR") completa en `artefactos/sgr/territorio.json` las `actividades` y
        `productos` de cada demanda, y en `artefactos/sgr/alianza.json` las
        `actividades` de cada entidad, con los códigos de
        `cadena_valor.json`; el DISPATCHER corre
        `python3 scripts/alianza_territorio_sgr.py check <RUN_ROOT>` hasta que
        no queden errores. Un código que no existe en la cadena es error.
Fase 5  Task → investigador → §8 marco conceptual (en paralelo; 3-5
        subsecciones, título claro por concepto — ver `investigador.md`
        constraint 10). Antes de
        despachar esta Task, el dispatcher arma el bloque `## FRAGMENTO DE
        GUÍA` con Directrices Generales + §8 (Marco conceptual) +
        Convenciones técnicas de LaTeX y lo inyecta inline al inicio del
        prompt.
        Task → redactor → §9 equipo de trabajo (deriva roles de §7 objetivos
        específicos; nunca de la metodología). Antes de despachar esta Task,
        el dispatcher arma el bloque `## FRAGMENTO DE GUÍA` con Directrices
        Generales + §9 (Equipo de trabajo) + Convenciones técnicas de LaTeX
        y lo inyecta inline al inicio del prompt.
        Estas dos Tasks (§8 y §9) se despachan como llamadas independientes
        en el MISMO turno/bloque de herramientas del dispatcher — no en
        turnos secuenciales — ya que §9 deriva solo de §7 (ya aprobada en la
        Fase 4) y §8 no depende de §9.
        ──→ [NUEVO] DISPATCHER: guardia — re-indexa el vault solo si
        `artefactos/vault/secciones/08_marco_conceptual.md` o
        `artefactos/vault/secciones/09_equipo_trabajo.md` cambiaron en esta fase; si no
        cambiaron, reutiliza el reporte de grafo existente sin
        re-indexar. Si hubo cambios: aplica el procedimiento de "Refresh
        del índice del vault" (arriba) y lee
        `grafos/vault-graph-report.md`; arma e inyecta
        inline el bloque `EVIDENCIA DE GRAFO` en el prompt de la Task →
        revisor de este gate; si hay hallazgo, agrégalo a `## Hallazgos de
        coherencia (grafo)` en `artefactos/estado_propuesta.md`. Antes de
        despachar la Task de este gate, el dispatcher arma además el bloque
        `## FRAGMENTO DE GUÍA` con Directrices Generales + §3 (Descripción
        del problema) + §7 (Objetivos específicos) + §8 (Marco conceptual) +
        §9 (Equipo de trabajo) — §3 y §7 son necesarias acá porque el gate
        audita §8↔§3 (marco conceptual↔limitaciones del problema) y
        §9↔§7 (equipo de trabajo deriva de los objetivos específicos), no
        solo las dos secciones producidas en esta misma fase — y lo inyecta
        inline al inicio del prompt.
        ──→ GATE Task → revisor (con bloque EVIDENCIA DE GRAFO inline) ──→ usuario. NO avances sin aprobación.
        ──→ [NUEVO] DISPATCHER PDF-en-compuerta: ensambla/compila
        `redaccion/main.tex` → `redaccion/main.pdf` (ver "Reglas de gate
        (obligatorias)") antes de presentar el veredicto al usuario.
        ──→ [NUEVO] DISPATCHER: pipeline-graph: escribe
        `artefactos/pipeline/60-fase5.md` (evento de esta compuerta) y
        actualiza `artefactos/pipeline/_estado.md`, incluye además los campos
        de uso acumulados de la fase (ver "Telemetría de uso por fase").
Fase 5 SGR [COMPUERTA GProductos] Productos, talento e indicadores como
        datos. SOLO flujo SGR, después de G5 = APROBADA; con el flujo `base`
        esta unidad no corre y al aprobar G5 se pasa directo a la Fase 5.5.
        Los datos viven en `artefactos/sgr/productos.json` (esquema
        `morfeo.productos-sgr/v1`, documentado al inicio de
        `scripts/productos_sgr.py`): `talento` (categoría, cantidad, entidad
        que vincula, perfil, formación, actividades, duración, valor mensual
        y producto final), `productos_ctei` (tipo, subtipo, `categoria`,
        cantidad, `adicional` y `producto_cadena`), `divulgacion` (con su
        `introduccion`) e `indicadores_gestion`, ligados a los códigos de
        actividad y de producto de `cadena_valor.json` y a los ids de entidad
        de `alianza.json`. Los indicadores de producto no se copian aquí: se
        leen de `cadena_valor.json` (código DNP, indicador, unidad y meta).
        De estos datos salen `36_talento_humano.tex` (Anexo 2 caps. 12.4 y
        20), `37_indicadores.tex` (caps. 24 y 25) y, desde la cadena de
        valor, `15_productos_esperados.tex` (cap. 21); ninguno lo escribe un
        agente a mano.
        (a) Task → investigador (rama "Productos, talento e indicadores
        SGR", ver `investigador.md`) con `RUN_ROOT`, `cadena_valor.json`,
        `alianza.json`, §9, el extracto de los TdR sobre productos, talento
        y divulgación (numeral de mínimos y criterio de puntaje de productos
        adicionales) inline, y el bloque `## FRAGMENTO DE GUÍA` con
        Directrices Generales SGR + los bloques `### SGR` de §15 y §37.
        Escribe `productos_ctei` (el mínimo de la convocatoria cumplido; cada
        producto por encima de ese mínimo marcado `adicional` con su
        `categoria` TOP, A o B y ligado a un producto de la cadena por
        `producto_cadena`), `divulgacion` (la `introduccion`, públicos,
        medios, productos, entidad responsable, cronograma por mes y si está
        costeada en el presupuesto) e `indicadores_gestion` (como mínimo la
        supervisión y los informes técnico-financieros, cada uno con meta,
        unidad, fórmula, tipo de fuente y periodicidad). No inventa un
        producto, una categoría ni una cifra que ningún insumo respalde.
        (b) Task → redactor (rama "Productos, talento e indicadores SGR", ver
        `redactor.md`) con el archivo, §9, `alianza.json`, la cadena de valor
        y los mínimos de talento de la rúbrica de la convocatoria
        (`minimos_talento`) inline, y el bloque `## FRAGMENTO DE GUÍA` con
        Directrices Generales SGR + el bloque `### SGR` de §36. Escribe el
        bloque `talento`: un perfil por categoría, en tercera persona, con la
        entidad que lo vincula, la formación y la experiencia, las
        actividades de la cadena, la duración, el valor mensual y el producto
        final, de modo que se cumplan los mínimos de talento de la
        convocatoria. §9 no se reescribe: el talento en formación se liga a
        él.
        (a) y (b) se despachan en el MISMO turno: editan bloques distintos
        del archivo. Luego Task → revisor-estilo-sgr sobre la `introduccion`
        de `divulgacion` (voz, léxico y redundancia de la skill
        `estilo-sgr`).
        ──→ DISPATCHER: `python3 scripts/productos_sgr.py check <RUN_ROOT>`.
        Mientras reporte errores, devolvé la salida exacta al agente dueño
        del bloque (investigador para `productos_ctei`, `divulgacion` e
        `indicadores_gestion`; redactor para `talento`) y repetí (a) o (b);
        los avisos se presentan en la compuerta. Con `check` limpio, el
        DISPATCHER corre `python3 scripts/productos_sgr.py render <RUN_ROOT>`,
        que genera §15, §36 y §37 y se niega mientras haya hallazgos de
        error; si cambian los datos o la cadena de valor, se vuelve a correr
        `render`.
        ──→ GATE Task → revisor (valida que los productos CTeI cumplan el
        mínimo de la convocatoria y que los adicionales se apoyen en
        productos reales de la cadena, que la divulgación tenga públicos,
        medios, productos, responsable y cronograma, que el talento cumpla
        los mínimos y se ligue a actividades de la cadena y que las secciones
        renderizadas no contradigan §9 ni §10; recibe la salida limpia de
        `check`) ──→ usuario: la aprobación se da en la pestaña «Productos e
        indicadores» del tablero, que la ata al hash del archivo. Un ajuste
        pedido ahí vuelve a (a) o (b) con el comentario exacto. Al aprobar,
        escribe `GProductos = APROBADA` en `artefactos/estado_propuesta.md`
        (fila `| GProductos | APROBADA |`) y el evento
        `artefactos/pipeline/60-fase5_sgr.md`. NO avances sin aprobación.
Fase 5.5 [NUEVO] Task → redactor → §10 metodología (compuerta propia,
        separada de la Fase 5). Antes de despachar esta Task, el dispatcher
        arma el bloque `## FRAGMENTO DE GUÍA` con Directrices Generales +
        §10 (Metodología) + Convenciones técnicas de LaTeX y lo inyecta
        inline al inicio del prompt. Luego bucle de figura `<name>` =
        `metodologico`, procedimiento canónico completo en "Bucle de
        figuras (canónico)". En el flujo SGR cada fase de la spec
        `metodologico` declara `etapa` (`preinversion`, `inversion` u
        `operacion`) y `oe` (los ids OE del árbol de objetivos que atiende),
        para leerse como cadena de valor por etapa (guía SGR §10); el
        render imprime la etapa en la caja y `check_run.py` advierte
        `sgr-metodologia-sin-etapa` / `sgr-metodologia-sin-oe`. En el flujo
        SGR, además, el prompt del redactor lleva `cadena_valor.json` inline:
        §10 nombra cada actividad con su código de la cadena de valor (por
        ejemplo «Actividad 1.1.2») y no inventa actividades fuera de ella; si
        falta una, se agrega primero en la cadena (Fase 4 SGR). El diagrama NUNCA incluye personal
        responsable dentro de sus bloques (ver `disenador-tikz.md`).
        `artefactos/vault/secciones/10_metodologia.md` cambió en esta fase; si no
        cambió, reutiliza el reporte de grafo existente sin
        re-indexar. Si hubo cambios: aplica el procedimiento de "Refresh
        del índice del vault" (arriba) y lee
        `grafos/vault-graph-report.md`; arma e inyecta
        inline el bloque `EVIDENCIA DE GRAFO` en el prompt de la Task →
        revisor de este gate (nota: distinto del bucle de figuras arriba,
        que usa `revisor-figuras`, no `revisor`, y no recibe evidencia de
        grafo); si hay hallazgo, agrégalo a `## Hallazgos de coherencia
        (grafo)` en `artefactos/estado_propuesta.md`. Antes de despachar la
        Task de este gate, el dispatcher arma además el bloque `##
        FRAGMENTO DE GUÍA` con Directrices Generales + §7 (Objetivos
        específicos) + §8 (Marco conceptual) + §9 (Equipo de trabajo) + §10
        (Metodología) — §7/§8/§9 son necesarias acá porque el gate audita
        §10↔§7 (metodología deriva de los objetivos específicos) y
        §10↔§8/§9 (sustento conceptual y responsables coherentes) — y lo
        inyecta inline al inicio del prompt.
        ──→ GATE Task → revisor (con bloque EVIDENCIA DE GRAFO inline) ──→ usuario. NO avances sin aprobación.
        ──→ [NUEVO] DISPATCHER PDF-en-compuerta: ensambla/compila
        `redaccion/main.tex` → `redaccion/main.pdf` antes de presentar el
        veredicto al usuario.
        ──→ [NUEVO] DISPATCHER: pipeline-graph: escribe
        `artefactos/pipeline/65-fase5_5.md` (evento de esta compuerta) y
        actualiza `artefactos/pipeline/_estado.md`, incluye además los campos
        de uso acumulados de la fase (ver "Telemetría de uso por fase").
Fase 5.5 SGR [COMPUERTA GComponentes] TRL y componentes transversales como
        datos. SOLO flujo SGR, después de G5.5 = APROBADA; con el flujo `base`
        esta unidad no corre y al aprobar G5.5 se pasa directo a la Fase 6.
        Los componentes viven en `artefactos/sgr/componentes.json` (esquema
        `morfeo.componentes-sgr/v1`, documentado al inicio de
        `scripts/componentes_sgr.py`): `trl` (tipología, nivel de entrada y
        de salida, evidencia del nivel de entrada, ruta de maduración por
        hitos y plan de verificación), `transferencia`, `asc` (apropiación
        social del conocimiento), `sostenibilidad`, `uso_posterior` y
        `diferencial`, cada bloque con su `introduccion` y ligado a los
        códigos de actividad de `cadena_valor.json` y a los ids de entidad de
        `alianza.json`. De estos datos salen `31_trl.tex`,
        `32_sostenibilidad.tex`, `33_uso_posterior.tex`,
        `34_transferencia.tex` y `35_medidas_diferenciales.tex` y, en la Fase
        6.46, `18_apropiacion_social.tex`; ninguno lo escribe un agente a
        mano.
        (a) Task → investigador (rama "TRL y componentes SGR", ver
        `investigador.md`) con `RUN_ROOT`, `cadena_valor.json`,
        `alianza.json`, §10 y el extracto de los TdR sobre TRL, transferencia
        y uso posterior inline, y el bloque `## FRAGMENTO DE GUÍA` con
        Directrices Generales SGR + los bloques `### SGR` de §31, §33 y §34.
        Escribe `trl` (tipología A o B según los TdR, nivel de entrada y de
        salida, `evidencia_entrada` con lo que ya demuestra el nivel de
        entrada, la `ruta` de hitos de maduración, cada uno con su mes, el
        nivel que alcanza y las actividades de la cadena que lo producen, y
        la `verificacion` del nivel de salida: escenario, responsables,
        criterios de aceptación, evidencias y actor usuario), `transferencia`
        (resultados con sus usuarios, ruta por etapas con barreras y
        acciones, actividades y continuidad) y `uso_posterior` (bienes con
        valor SGR, operador, financiación y mantenimiento, y adopción por los
        usuarios adoptantes). No declara un TRL sin la evidencia que los TdR
        piden para la tipología.
        (b) Task → redactor (rama "TRL y componentes SGR", ver `redactor.md`)
        con el archivo, §10, §17 si existe y el bloque `## FRAGMENTO DE GUÍA`
        con Directrices Generales SGR + los bloques `### SGR` de §18, §32 y
        §35. Escribe la `introduccion` de cada bloque, en tercera persona, y
        los bloques `asc` (actores, la ruta con los siete elementos
        —identificación del problema, vinculación de actores, diseño,
        planeación, ejecución, seguimiento y resultados y sostenibilidad—,
        cada uno con sus actividades, y los productos con medio de
        verificación y mes), `sostenibilidad` (ODS con los productos que la
        respaldan, actores con su compromiso y efectos ambientales con su
        manejo) y `diferencial` (barreras, medidas, actividades, indicador,
        meta y evidencia, o la justificación de su ausencia). La apropiación
        social no se reduce a divulgación.
        (a) y (b) se despachan en el MISMO turno: editan bloques distintos
        del archivo. Luego Task → revisor-estilo-sgr sobre las
        `introduccion` (voz, léxico y redundancia de la skill `estilo-sgr`).
        ──→ DISPATCHER: `python3 scripts/componentes_sgr.py check <RUN_ROOT>`.
        Mientras reporte errores, devolvé la salida exacta al agente dueño
        del bloque (investigador para `trl`, `transferencia` y
        `uso_posterior`; redactor para `asc`, `sostenibilidad`, `diferencial`
        y las introducciones) y repetí (a) o (b); los avisos se presentan en
        la compuerta. Con `check` limpio, el DISPATCHER corre
        `python3 scripts/componentes_sgr.py render <RUN_ROOT>`, que genera
        §31 a §35 y se niega mientras haya hallazgos de error; si cambian los
        datos, se vuelve a correr `render`.
        ──→ GATE Task → revisor (valida que la ruta del TRL parta de un nivel
        de entrada con evidencia y llegue al de salida con un plan de
        verificación completo, que transferencia, apropiación social, uso
        posterior y medidas diferenciales se apoyen en actividades reales de
        la cadena de valor y que las secciones renderizadas no contradigan
        §10; recibe la salida limpia de `check`) ──→ usuario: la aprobación
        se da en la pestaña «TRL y componentes» del tablero, que la ata al
        hash del archivo. Un ajuste pedido ahí vuelve a (a) o (b) con el
        comentario exacto. Al aprobar, escribe `GComponentes = APROBADA` en
        `artefactos/estado_propuesta.md` (fila `| GComponentes | APROBADA |`)
        y el evento `artefactos/pipeline/65-fase5_5_sgr.md`. NO avances sin
        aprobación.
```

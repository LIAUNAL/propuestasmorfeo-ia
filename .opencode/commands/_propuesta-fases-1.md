# Pipeline de /propuesta: Fases 1a a 1 (scoping, árboles y corpus)

Fragmento de la sección `## Pipeline` de `.opencode/commands/propuesta.md`, con
la misma autoridad. Las secciones que estos bloques citan por su nombre
(`## Raíz de corrida`, `## Reglas de gate`, `## Telemetría de uso por fase` y
las demás) están en `propuesta.md`; `## Bucle de figuras (canónico)` está en
`.opencode/commands/_propuesta-figuras.md`.

```
Fase 1a [COMPUERTA COMBINADA G1a] Scoping temprano: se ejecuta siempre,
        haya o no TDR — la "guía aplicable" resuelta en la Fase 0/Fase 0.5
        (base o ajustada) solo determina el parámetro (b) de la búsqueda del
        bibliógrafo en el paso (a) siguiente, no si esta fase corre.
        ──→ PRE-CARGA DE FRAGMENTOS DE GUÍA (una sola lectura completa por
        corrida, antes del paso (a) siguiente): el DISPATCHER (no un
        subagente) lee la guía aplicable UNA vez con un único `Read`
        completo (`guide = artefactos/guia_ajustada_TDR.md` si G0.5 =
        APROBADA, si no `guiaProyectosIA_Agente.md`) y retiene el contenido
        verbatim en su propia memoria de sesión — SIN `grep`/`rg`, SIN
        llamadas `Read` adicionales con `offset`/`limit`, SIN aritmética de
        líneas. El cableado Task por Task de este contenido (qué fragmento
        se inyecta en cada despacho) es un cambio posterior (PR3 de esta
        cadena); acá solo se define QUÉ queda disponible en memoria y CÓMO
        identificarlo cuando haga falta — el bloque FALLBACK que sigue ya
        forma parte del contrato que ese cableado posterior debe respetar,
        aunque en este PR todavía no haya ninguna Task que lo dispare.

        A partir de esa única lectura, identificá por tu propio criterio de
        lectura (no por regex ciego, así evitás falsos positivos de `### `
        dentro de un bloque de código delimitado por tres backticks, p. ej.
        un ejemplo dentro de "Convenciones técnicas de LaTeX") los bloques
        siguientes, cada uno delimitado desde su encabezado/marcador hasta
        el inicio del siguiente:
          - **Directrices Generales**: el bloque bajo
            `**Directrices Generales:**` hasta el `---` que lo cierra.
          - **Secciones numeradas** (`### N. <título>`): una por cada
            sección de la guía. En `guia_ajustada_TDR.md` el título y/o la
            numeración pueden diferir de la guía base (`investigador.md`,
            "Generación de la guía ajustada", puede renombrar/fusionar/
            reordenar secciones) — identificá cada bloque por su contenido y
            posición real en ESTA guía, nunca asumas que coincide con la
            guía base.
          - **Preliminares** (`### Resumen`, `### Resumen ejecutivo`,
            `### Palabras clave`) y **Convenciones técnicas de LaTeX**.
          - Fingerprint de esta guía: si `$guide` es la guía BASE (siempre
            el caso en corridas NO-TDR, y también en corridas TDR con G0.5 =
            OMITIDA-POR-USUARIO), REUTILIZA el `guide_fingerprint` YA
            calculado en la Fase 0 antes de despachar `insumos-observador`
            (ver "Formato exacto — inyección de guide_fingerprint..."
            arriba) en vez de recalcularlo. Si `$guide` es la guía AJUSTADA,
            es un archivo distinto: calculá `shasum -a 256 "$guide" | cut
            -c1-12` sobre este archivo, solo para uso interno de esta
            precarga (p. ej. etiquetar advertencias de fallback) — nunca
            reemplaza ni se reinyecta como el `guide_fingerprint` de
            `insumos-observador`, que siempre referencia la guía BASE, sin
            excepción.
        ──→ FLUJO SGR (solo si el proyecto se creó con `morfeo init --sgr`):
        leé el flujo en `.morfeo/config.json` (si falta, en
        `.marco/config.json`; sin archivo o sin clave, el flujo es `base`).
        Con `"flujo": "sgr"`, en esta misma precarga leé además, con un
        único `Read` completo, `guiaProyectosIA_Agente_Regalias.md` (el
        complemento SGR) y retené sus bloques: **Directrices Generales SGR**,
        **Estilo de redacción SGR** y cada `### SGR §N` / `### SGR A19`…`### SGR A25`. Precedencia: TDR
        > complemento SGR > guía base. Con el flujo `base` no lo leas.
        ──→ FALLBACK DE IDENTIFICACIÓN INSEGURA: si para una sección
        puntual que una Task necesita no podés identificar con confianza el
        bloque correspondiente (marcador/encabezado ausente, renombrado de
        forma irreconocible, formato de numeración distinto al esperado, o
        cualquier otra ambigüedad — p. ej. una guía ajustada al TDR sin el
        constraint de forma `### N. <título>`), NO adivines ni inventes
        contenido: para ESA Task puntual, inyectá la guía completa (`$guide`)
        en vez del fragmento, con un comentario
        `<!-- ADVERTENCIA: sección §N no identificada con confianza en
        <guide>; se inyecta la guía completa como fallback seguro -->`
        dentro del bloque inyectado, y agregá una advertencia visible (no
        bloqueante) en la sesión con el dispatcher señalando qué sección
        faltó y en qué Task se aplicó el fallback. Esto nunca detiene la
        corrida.
        ──→ FORMATO EXACTO DE INYECCIÓN (`## FRAGMENTO DE GUÍA`): a partir de
        acá, cuando una fase indica "inyecta el fragmento de §N" en el
        prompt de una `task`, el bloque tiene esta forma exacta (mismo
        estilo que `ASESOR-GRAFO`/`guide_fingerprint` arriba):

        ```
        ## FRAGMENTO DE GUÍA (§N — <título de la sección>[, §M — <título>...])

        <Directrices Generales, verbatim, siempre presente>

        ---

        <contenido verbatim de §N>
        [<contenido verbatim de §M> si la Task necesita más de una sección —
         p. ej. un gate de revisor que audita dos secciones a la vez]

        [<Convenciones técnicas de LaTeX, verbatim — SOLO si la Task
         REDACTA un archivo .tex>]

        [<SOLO flujo SGR: Directrices Generales SGR, Estilo de redacción
         SGR y el bloque `### SGR §N` de cada sección listada que lo tenga,
         verbatim>]
        ```

        Con `artefactos/estructura_tdr.json`, cada bloque `### SGR §N`
        acompaña al capítulo que contiene el archivo de §N (por ejemplo,
        `### SGR §6` y `### SGR §7` van con el capítulo que lista
        `06_objetivo_general` y `07_objetivos_especificos`), nunca al
        capítulo que lleva el número N.

        Reglas: Directrices Generales va SIEMPRE, sin excepción. Las
        secciones listadas en el título del bloque son las que esa Task
        posee/audita (ver el mapeo fase→sección de cada bloque de Fase
        abajo) — incluye, cuando corresponda, secciones de fases anteriores
        que el gate necesita para validar una dependencia cruzada (p. ej.
        el gate de Fase 4 necesita §3 además de §5-§7 para el mapeo
        subproblema↔objetivo), no solo las producidas en la fase actual. El
        bloque de Convenciones técnicas de LaTeX se agrega SOLO para Tasks
        que REDACTAN un `.tex` real: `investigador`/`redactor` (siempre) y
        `bibliografo-propuesta` SOLO para su Task de §4 (autora
        `04_estado_arte.tex`, ver Fase 2 abajo) — nunca para su Task de §16
        (autora únicamente `refs.bib`; el wrapper `16_bibliografia.tex` lo
        arma el dispatcher en Fase 7, no bibliografo-propuesta) ni para
        MODE=explore/MODE=scope (no autoran archivo). Los gates de
        `revisor` auditan contenido/coherencia, no sintaxis LaTeX
        (`revisor.md` no referencia esas convenciones en su checklist), así
        que nunca lo reciben, ni siquiera cuando el gate lee un `.tex`
        existente (p. ej. Fase 6.4 lee `13_presupuesto.tex` para el
        recomputo aritmético, pero no necesita las convenciones de forma).
        Orden cuando coexisten con `EVIDENCIA DE GRAFO` en el mismo prompt
        de gate: `EVIDENCIA DE GRAFO` primero, `## FRAGMENTO DE GUÍA`
        después (mismo orden en que ambos bloques se describen en cada
        bloque de Fase de este documento). Si
        el FALLBACK DE IDENTIFICACIÓN INSEGURA se activó para alguna de las
        secciones pedidas, el bloque completo se reemplaza por la guía
        íntegra (`$guide`) con el comentario de advertencia ya descrito, en
        vez de intentar mezclar fragmento parcial con guía completa.
        (a) Task → bibliografo-propuesta MODE=scope → exactamente 5 papers
        Q1/Q2 publicados en los últimos 2 años, abstract-only, que calcen
        con (i) el prompt original del usuario a `/propuesta` y (ii) la guía
        aplicable (`artefactos/guia_ajustada_TDR.md` si G0.5 = APROBADA, si no
        `guiaProyectosIA_Agente.md`). Ver `bibliografo-propuesta.md`,
        "MODE=scope", para el contrato completo (herramientas, esquema de
        salida `artefactos/scoping/papers/paper-{1..5}.md`, prohibición de
        leer cualquier borrador existente).
        (b) El DISPATCHER (no el subagente) indexa el corpus con
        `codebase-memory`, de forma aislada. Mecánica exacta:
          1. `index_repository(repo_path="<RUN_ROOT>/artefactos/scoping/papers",
             name="<run-id>-papers", mode="full")` — `repo_path` absoluto al
             directorio del corpus, NUNCA la raíz del repo (ver "Reglas
             duras" en "Cómo usar `codebase-memory`"); `mode="full"` porque
             la agrupación temática de la Fase 1c necesita la capa semántica.
          2. `get_architecture(project="<run-id>-papers",
             aspects=["clusters","hotspots","boundaries","file_tree"])`.
          3. Escribe `grafos/papers-graph-report.md` con las tres secciones
             del formato de "Reporte de grafo" (Nodos centrales, Comunidades
             temáticas, Preguntas sugeridas).
        Si una iteración previa de G1a dejó un índice con papers distintos,
        `delete_project("<run-id>-papers")` antes de reindexar, para que el
        índice no mezcle papers descartados con los nuevos.
        (c) Task → investigador (rama de entrada temprana — ver
        `investigador.md`, "Entrada temprana (Fase 1a)") → 3 subproblemas
        tempranos, cada uno con (1) el gap, (2) de qué abstract(s)
        (`paper-N`) proviene, (3) un cruce de una línea contra el TDR/guía.
        Antes de despachar esta Task, el dispatcher arma el bloque `##
        FRAGMENTO DE GUÍA` (formato exacto en "FORMATO EXACTO DE INYECCIÓN"
        arriba) con Directrices Generales + §3 (Descripción del problema) +
        §4 (Estado del arte) y lo inyecta inline al inicio del prompt de
        esta Task.
        (d) Task → bibliografo-propuesta MODE=atlas (carga la skill
        `constelacion-sota`) → constelación SOTA de
        los 5 papers: `artefactos/scoping/atlas.json` (un sistema por paper,
        con tema, problema, novedad, resultados y conclusiones citados del
        abstract), verificada con `scripts/check_atlas.py` y dibujada por
        `scripts/render_atlas.py` en `grafos/papers-graph.html`, con el
        estudio en `grafos/papers-constellation-report.md`. Esta página
        reemplaza el HTML que dibujaba `graph_html.py` para el corpus de
        papers; el reporte de `codebase-memory` del paso (b) se conserva.
        Igual en el flujo base y en el SGR.
        ──→ COMPUERTA COMBINADA G1a: presenta juntos, en una sola solicitud
        de aprobación:
          1. Los 5 papers + parámetros de búsqueda (query, filtro de
             cuartil, rango de años, hits por herramienta).
          2. El grafo: la ruta del reporte
             `grafos/papers-graph-report.md`, la constelación navegable
             `grafos/papers-graph.html` (autocontenida, abre sin red; también
             en la pestaña de grafos del tablero) y el estudio de
             constelaciones `grafos/papers-constellation-report.md`: por
             familia, sus papers con su problema, novedad y resultados.
             Si el grafo salió degenerado (sin nodos centrales ni
             comunidades), dilo explícitamente: no presentes un grafo vacío
             como si fuera un resultado.
          3. Los 3 subproblemas tempranos, cada uno con su gap y su
             `paper-N` de origen.
        Reglas de iteración por componente (NO es un rechazo en bloque):
          - Cambio solo a los PAPERS → re-despacha MODE=scope con el ajuste
            solicitado → regenera los 5 abstracts → RECONSTRUYE el grafo
            (repite el paso (b)) → re-ejecuta la entrada temprana del
            investigador (repite el paso (c)) → vuelve a presentar G1a.
          - Cambio solo al GRAFO (reetiquetar/reagrupar) → re-deriva
            únicamente `get_architecture` + el reporte, sin reindexar ni
            cambiar el corpus (el índice no cambia); los papers y los
            subproblemas quedan intactos; vuelve a presentar G1a. El
            auto-cascade a los subproblemas es explícitamente NO, salvo que
            el usuario lo pida (default adoptado).
          - Cambio solo a los SUBPROBLEMAS → re-despacha la entrada temprana
            del investigador con el feedback exacto del usuario; mismos 5
            papers y mismo grafo; vuelve a presentar G1a.
        Regla de faltante G1a: si el bibliógrafo reporta menos de 5 papers
        Q1/Q2 ≤2 años, el dispatcher NO debe sustituir ni relajar filtros en
        silencio — preséntale al usuario, en vivo, estas opciones:
          (a) ampliar la ventana de años,
          (b) relajar el cuartil (aceptar solo Q2 o un venue top nombrado),
          (c) ampliar/reformular los términos de búsqueda,
          (d) continuar con menos de 5,
          (e) aceptar un paper específico que el usuario nombre.
        Aplica la opción elegida y vuelve a presentar dentro de G1a.
        ──→ Al aprobar G1a: escribe los 3 subproblemas aprobados + G1a =
        APROBADA en `artefactos/estado_propuesta.md` ("Compuertas tempranas
        (G0.5, G1a)" → sub-tabla "G1a — Scoping temprano": 5 papers,
        parámetros de búsqueda, ruta del grafo + extracto del reporte, los 3
        subproblemas tempranos con su gap/`paper-N`, y Estado G1a).
        ──→ [NUEVO] DISPATCHER: pipeline-graph (primera inicialización):
        escribe `artefactos/pipeline/00-fase0.md` + `10-fase1a.md` (evento de
        esta compuerta) y `artefactos/pipeline/_estado.md`. Fase 0 no tiene
        compuerta propia, así que su fila/evento se escribe recién acá, en
        la primera transición de compuerta de la corrida (G1a): cada archivo
        de evento lleva los campos de uso acumulados de SU PROPIA fase
        (`00-fase0.md` con el acumulador de la Fase 0 — el único despacho
        delegado de esa fase es `Task → insumos-observador`, más
        re-despachos si el GATE DE AMBIGÜEDAD repite el paso — y
        `10-fase1a.md` con el acumulador, independiente, de la Fase 1a),
        nunca un valor combinado; ídem las dos filas correspondientes en
        `_estado.md` (ver "Telemetría de uso por fase").
Fase 1a SGR [COMPUERTA GCausas] Causas directas en lenguaje MGA. SOLO flujo
        SGR, después de G1a = APROBADA; el flujo base pasa directo a la
        Fase 1b. En la MGA los subproblemas SP1 a SP3 son las causas
        directas del problema central: factores que explican por qué la
        población o el territorio sufren el problema, no limitaciones
        técnicas de IA. Esta compuerta convierte los 3 subproblemas de G1a
        en esas causas antes de construir el árbol.
        ──→ COMPUERTA GCausas, parte 1 (elección del modo): presenta los 3
        subproblemas aprobados en G1a y pregunta, como solicitud bloqueante
        de una sola elección, con estas dos opciones y en este orden:
          1. Plantilla de IA aplicada (recomendada para proyectos SGR de IA
             aplicada): las 3 causas directas son las causas tipo
             C1 levantamiento y gestión de datos, C2 plataforma y modelos de
             IA, C3 apropiación social e institucional. Cada subproblema de
             G1a se acomoda bajo la causa tipo que le corresponde.
          2. Exploratorio: el investigador propone 3 causas raíz propias,
             derivadas de la idea del proyecto y de los 3 subproblemas que
             salieron del estado del arte.
        No elijas por el usuario ni continúes sin su respuesta.
        (a) Task → investigador (rama "Causas directas SGR", ver
        `investigador.md`) con el modo elegido, la idea, los 3 subproblemas
        de G1a con su `paper-N`, el problema central tentativo y el bloque
        `## FRAGMENTO DE GUÍA` con Directrices Generales + §3 + Directrices
        Generales SGR + `### SGR §3`. Escribe
        `artefactos/arboles/causas_directas.md` con una tabla de 3 filas:
        causa directa redactada en lenguaje MGA, causa tipo (C1, C2, C3 o
        «exploratoria»), subproblema(s) de G1a que absorbe, indicador de
        magnitud propuesto (indicador, valor y fuente, o «por levantar» con
        la fuente prevista) y `paper-N` de soporte.
        ──→ COMPUERTA GCausas, parte 2: presenta la tabla completa, sin
        resumir, y pide aprobación. Un cambio pedido vuelve a despachar (a)
        con el comentario exacto del usuario; un cambio de modo vuelve a la
        parte 1. Al aprobar, escribe `GCausas = APROBADA` en
        `artefactos/estado_propuesta.md` ("Compuertas tempranas" → fila
        `| GCausas | APROBADA |` y la tabla aprobada) y el evento
        `artefactos/pipeline/10-fase1a_sgr.md`. La Fase 1b usa estas 3
        causas, no los subproblemas crudos de G1a, como causas directas
        (`groups[].title`) del árbol de problemas.
Fase 1b [G1b] Árbol de problemas y árbol de objetivos (en AMBOS flujos,
        base y SGR, con las reglas MGA de la guía, §3, «Árbol de problemas y
        árbol de objetivos según la MGA»). Corre después de G1a y antes del
        corpus SOTA, para que la Fase 1 (MGA resumido y §3) parta de los
        árboles aprobados.
        (a) Task → investigador → contenido del árbol de problemas en
        `artefactos/arboles/arbol_problemas.md` (ver `investigador.md`,
        constraint 14): las causas directas son los 3 subproblemas de G1a
        (en el flujo SGR, las 3 causas aprobadas en GCausas, desde
        `artefactos/arboles/causas_directas.md`; una corrida SGR que pasó
        G1a antes de existir GCausas no tiene ese archivo, el tablero
        muestra la compuerta como omitida y se usan los subproblemas de G1a)
        (inyecta inline el bloque "SUBPROBLEMAS TEMPRANOS APROBADOS (G1a)";
        si la Fase 1a no corrió, el investigador los propone aquí), de 1 a 3
        causas indirectas bajo cada una, el tronco con su magnitud
        (indicador, valor y fuente) como línea base, las ramas de efectos
        directos y la copa de efecto final. Antes de despachar esta Task, el
        dispatcher arma el bloque `## FRAGMENTO DE GUÍA` con Directrices
        Generales + §3 (Descripción del problema, por la regla de los
        árboles) y lo inyecta inline al inicio del prompt.
        (b) Bucle de figura `<name>` = `arbol_problemas`, procedimiento
        canónico completo en "Bucle de figuras (canónico)". Contenido
        autorizado: `artefactos/arboles/arbol_problemas.md`. Ningún nodo es
        la ausencia de la solución, el problema central abre con un
        calificativo negativo y la copa nunca es la solución ni se conecta
        con las raíces.
        (c) Task → investigador → árbol de objetivos
        (`artefactos/arboles/arbol_objetivos.json`, espejo MGA nodo por nodo
        de `redaccion/specs/arbol_problemas.spec.json`, ver `investigador.md`
        constraint 14).
        Antes del gate, `scripts/check_run.py` no debe reportar hallazgos
        `arbol-*` de error sobre los dos árboles.
        ──→ GATE Task → revisor ──→ usuario: el operador revisa y aprueba los
        dos árboles en la pestaña de árboles del tablero. NO avances sin
        aprobación. Al aprobar, escribe G1b = APROBADA en
        `artefactos/estado_propuesta.md` ("Compuertas tempranas" → sub-tabla
        "G1b — Árboles de problemas y de objetivos": rutas de los dos
        árboles, problema central, indicador de magnitud del tronco y Estado
        G1b); la Fase 1 y la Fase 4 leen esa sub-tabla.
        (d) SOLO flujo SGR, después de la aprobación en el panel: las dos
        figuras de árbol salen de los archivos que el panel muestra y
        aprueba, nunca de un texto redactado aparte.
          - Árbol de objetivos: `python3 scripts/arbol_objetivos.py
            <RUN_ROOT>` convierte `artefactos/arboles/arbol_objetivos.json`
            en `redaccion/specs/arbol_objetivos.spec.json`; luego
            `python3 redaccion/scripts/figura.py arbol_objetivos --spec
            redaccion/specs/arbol_objetivos.spec.json --project redaccion`.
            Su caption concreto va en
            `redaccion/sections/diag_arbol_objetivos_caption.tex`.
          - Si un árbol cambia en el panel después de compilado,
            `scripts/check_run.py` reporta `figura-desincronizada` (error)
            y `arbol-sin-aprobar-panel` (advertencia): vuelve a aprobarlo y
            a compilar su figura con `figura.py`.
        ──→ [NUEVO] DISPATCHER: pipeline-graph: escribe
        `artefactos/pipeline/11-fase1b.md` (evento de esta compuerta) y
        actualiza `artefactos/pipeline/_estado.md`, incluye además los campos
        de uso acumulados de la fase (ver "Telemetría de uso por fase").
        Compatibilidad con corridas anteriores a este orden: si
        `artefactos/estado_propuesta.md` ya trae la sub-tabla
        "G1b — Corpus y subsecciones SOTA" en APROBADA, el corpus ya se hizo;
        trátala como G1c = APROBADA, no repitas la Fase 1c y corre la Fase 1b
        (árboles) antes de la Fase 1.
Fase 1b SGR [COMPUERTA GTerritorio] Alianza y territorio como datos. SOLO
        flujo SGR, después de G1b = APROBADA; con el flujo `base` esta unidad
        no corre y al aprobar G1b se pasa directo a la Fase 1c. La alianza
        vive en `artefactos/sgr/alianza.json` (esquema
        `morfeo.alianza-sgr/v1`: entidades con tipo, proponente, rol,
        posición, departamento, responsabilidades, aportes en especie y en
        efectivo, grupos de investigación y trayectoria, más el modelo de
        gobernanza) y el territorio en `artefactos/sgr/territorio.json`
        (esquema `morfeo.territorio-sgr/v1`: región SGR, departamentos y
        municipios de ejecución, demandas territoriales y configuración
        regional). De estos datos salen después §26 a §29 y la vista previa
        de los criterios contados de la rúbrica (alcance regional,
        composición de la alianza, arraigo, aliado internacional,
        cofinanciación).
        (a) Task → insumos-observador (rama "Alianza y territorio SGR", ver
        `insumos-observador.md`) con `RUN_ROOT`, los TdR de `insumos/tdr/`,
        `artefactos/insumos.md` y los insumos de la alianza (cartas,
        certificados, borrador). Copia cada demanda territorial textual del
        TdR (código, texto, departamento y fuente con archivo y página o
        numeral) en `territorio.json` y los datos de cada entidad en
        `alianza.json`. Lo que no consta en un insumo queda en `null`: nunca
        inventa un NIT, un monto ni un grupo de investigación.
        (b) Task → investigador (rama "Alianza y territorio SGR", ver
        `investigador.md`) con los dos archivos, el árbol de problemas y
        `artefactos/arboles/arbol_objetivos.json` inline. Liga cada demanda a
        los ids de nodo de las causas que atiende (`causas`) y a los objetivos
        específicos (`objetivos`, `OE1`…), y escribe su `articulacion`: cómo
        el proyecto contribuye a esa demanda. Deja `actividades` y
        `productos` vacíos: la cadena de valor todavía no existe (se completan
        tras la Fase 4 SGR). No toca el `texto` de las demandas.
        ──→ DISPATCHER: `python3 scripts/alianza_territorio_sgr.py check
        <RUN_ROOT>`. Mientras reporte errores, devolvé la salida exacta al
        agente dueño del dato (insumos-observador para entidades, aportes y
        textos de demanda; investigador para causas, objetivos y
        articulación) y repetí (a) o (b); los avisos se presentan en la
        compuerta.
        ──→ GATE Task → revisor (valida que cada demanda conserve el texto
        del TdR y se ligue a causas y objetivos que de verdad la atienden,
        que la composición mínima de la alianza esté y que cada aporte tenga
        soporte en un insumo; recibe la salida limpia de `check`) ──→
        usuario: la aprobación se da en la pestaña «Alianza y territorio» del
        tablero, que la ata al hash de los dos archivos. Un ajuste pedido ahí
        vuelve a (a) o (b) con el comentario exacto. Al aprobar, escribe
        `GTerritorio = APROBADA` en `artefactos/estado_propuesta.md` (fila
        `| GTerritorio | APROBADA |`) y el evento
        `artefactos/pipeline/11-fase1b_sgr.md`. NO avances sin aprobación.
Fase 1c [COMPUERTA COMBINADA G1c] Expansión de corpus SOTA: se ejecuta
        siempre que la Fase 1a cerró con G1a = APROBADA (ver
        `artefactos/estado_propuesta.md`, sub-tabla "G1a — Scoping temprano");
        si G1a no corrió o no cerró en APROBADA, omite esta fase por
        completo y continúa directo a la Fase 1.
        (a) Task → bibliografo-propuesta MODE=sota, sub-paso **corpus** →
        expande el corpus semilla de 5 papers de G1a a 30-40 papers
        abstract-only (`paper-6.md`..`paper-N.md`, dedup por DOI/título
        contra el corpus semilla, `paper-1..5.md` byte-inalterados). Ver
        `bibliografo-propuesta.md`, "MODE=sota" → sub-paso "corpus", para el
        contrato completo (herramientas, esquema de salida, Regla de
        faltante).
        (b) El DISPATCHER (no el subagente) actualiza el índice sobre el
        corpus ampliado, de forma incremental (NUNCA `delete_project` en esta
        fase, a diferencia de la re-iteración del paso (b) de la Fase 1a).
        Mecánica exacta:
          1. `cp grafos/papers-graph-report.md grafos/papers-graph-report-g1a-snapshot.md`
             (snapshot del reporte de G1a sobre el corpus semilla, antes de
             tocar nada; esta copia queda fija para siempre, NUNCA se
             regenera, sirve de referencia/diff frente al corpus ampliado).
          2. `index_repository(repo_path="<RUN_ROOT>/artefactos/scoping/papers",
             name="<run-id>-papers", mode="full")` — mismo `name` que en la
             Fase 1a, así que reindexa incrementalmente: `paper-1..5.md` no
             cambiaron y solo entra el trabajo nuevo de `paper-6..N.md`.
          3. `get_architecture(project="<run-id>-papers",
             aspects=["clusters","hotspots","boundaries","file_tree"])` y
             reescribe `grafos/papers-graph-report.md` sobre el corpus
             ampliado.
        El reporte vigente sigue en `grafos/papers-graph-report.md` (ahora
        refleja el corpus ampliado); `graph-report-g1a-snapshot.md` queda fijo
        como la foto de G1a.
        (c) Task → bibliografo-propuesta MODE=sota, sub-paso **grouping**
        (solo después de que el paso (b) complete) → propone 3-5
        subsecciones SOTA como tabla de mapeo paper → subsección →
        SP1/SP2/SP3.
        (d) Task → bibliografo-propuesta MODE=atlas sobre el corpus
        ampliado (mismo procedimiento que en la Fase 1a): un sistema por
        paper y las familias de la tabla de mapeo del paso (c), para que la
        constelación y las subsecciones de §4 nombren los mismos grupos.
        Reescribe `atlas.json`, `grafos/papers-graph.html` y
        `grafos/papers-constellation-report.md`.
        ──→ COMPUERTA COMBINADA G1c: presenta juntos, en una sola solicitud
        de aprobación:
          1. El corpus ampliado: conteo final de papers y parámetros de
             búsqueda (query, filtro de cuartil, rango de años, hits por
             herramienta) del sub-paso corpus.
          2. El grafo actualizado: la constelación
             `grafos/papers-graph.html`, el estudio de constelaciones
             `grafos/papers-constellation-report.md`, y el reporte
             `grafos/papers-graph-report.md` con sus 3 secciones (Nodos
             centrales, Comunidades temáticas, Preguntas sugeridas) sobre el
             corpus ampliado. Recuerda que el reporte y su HTML ya traen el
             snapshot inmutable de G1a como referencia de diff.
          3. La tabla de mapeo de 3-5 subsecciones SOTA (paper → subsección
             → SP1/SP2/SP3).
        Reglas de iteración por componente (NO es un rechazo en bloque):
          - Cambio solo al CORPUS → re-despacha el sub-paso corpus con el
            ajuste solicitado (repite el paso (a)) → re-ejecuta la
            actualización incremental del índice (repite el paso (b)) →
            re-deriva la tabla de subsecciones (repite el paso (c) — el
            sub-paso grouping SIEMPRE se re-ejecuta cuando cambia el
            corpus, no es opcional ni un caso de scope creep) → vuelve a
            presentar G1c.
          - Cambio solo a la AGRUPACIÓN (subsecciones) → re-ejecuta
            únicamente el sub-paso grouping (paso (c)) con el feedback
            exacto del usuario; el corpus y el índice quedan intactos;
            vuelve a presentar G1c.
        Regla de faltante G1c: si el bibliógrafo reporta menos de 30 papers
        Q1/Q2 dentro de la ventana de recencia aplicable, el dispatcher NO
        debe sustituir ni relajar filtros en silencio — preséntale al
        usuario, en vivo, el mismo menú de la Regla de faltante G1a, ahora
        al piso de 30:
          (a) ampliar la ventana de años,
          (b) relajar el cuartil (aceptar solo Q2 o un venue top nombrado),
          (c) ampliar/reformular los términos de búsqueda,
          (d) continuar con menos de 30,
          (e) aceptar un paper específico que el usuario nombre.
        Aplica la opción elegida y vuelve a presentar dentro de G1c.
        ──→ Al aprobar G1c: Task → bibliografo-propuesta MODE=sota, sub-paso
        **WRITE-REFS** → escribe `redaccion/refs.bib` en una sola pasada
        cubriendo el corpus completo (prohibido antes de esta aprobación).
        Luego escribe el corpus aprobado + la tabla de subsecciones + G1c =
        APROBADA en `artefactos/estado_propuesta.md` ("Compuertas tempranas
        (G0.5, G1a)" → sub-tabla "G1c — Corpus y subsecciones SOTA": conteo
        de papers, parámetros de búsqueda, ruta del grafo actualizado +
        extracto del reporte, tabla de mapeo de subsecciones, y Estado
        G1c).
        ──→ [NUEVO] DISPATCHER: papers-graph refresh (post-WRITE-REFS):
        guardia — ejecuta este bloque solo si `redaccion/refs.bib` cambió en
        este sub-paso (WRITE-REFS lo acaba de escribir). Mecánica:
        `index_repository(repo_path="<RUN_ROOT>/artefactos/scoping/papers",
        name="<run-id>-papers", mode="full")` (incremental, mismo `name`) y
        reescribe `grafos/papers-graph-report.md`.
        ──→ [NUEVO] DISPATCHER: pipeline-graph: escribe
        `artefactos/pipeline/12-fase1c.md` (evento de esta compuerta) y
        actualiza `artefactos/pipeline/_estado.md`, incluye además los campos
        de uso acumulados de la fase (ver "Telemetría de uso por fase").
        ──→ [NUEVO] Índice de ideas del vault — baseline (primera vez):
        inmediatamente después de lo anterior, en esta misma transición de
        aprobación final de G1c (NO en cada iteración del bucle de G1c), el
        DISPATCHER construye el índice baseline del vault. Este índice es
        DISTINTO del del paso (b) de esta misma Fase 1c (que actualiza el
        índice del corpus de papers de scoping, `<run-id>-papers`): este cubre
        el mirror Obsidian (`artefactos/vault/secciones/` + `artefactos/vault/insumos/`), no el
        corpus de papers, y es un proyecto aparte. Ver "Grafo de coherencia
        del vault" arriba para el detalle completo del mecanismo asesor.
        Mecánica exacta:
          1. `index_repository(repo_path="<RUN_ROOT>/artefactos/vault",
             name="<run-id>-vault", mode="full")` — `repo_path` absoluto al
             vault, NUNCA la raíz del repo; `mode="full"` solo en este
             baseline (los refresh por gate usan `mode="fast"`). Baseline: en
             este punto `artefactos/vault/insumos/` ya tiene notas de insumos de la Fase
             0; `artefactos/vault/secciones/` aún no tiene notas de sección, porque las
             Fases 1-7 no han corrido todavía.
          2. `get_architecture(project="<run-id>-vault",
             aspects=["clusters","hotspots","boundaries"])` + el chequeo
             determinista de `[[wikilinks]]` con `Grep` (pasos 2-3 de "Refresh
             del índice del vault").
          3. Escribe `grafos/vault-graph-report.md` — artefacto de
             corrida, gitignoreado, nunca se commitea.
Fase 1  (en AMBAS rutas) Task → bibliografo-propuesta MODE=explore → mapa de
        literatura de amplitud (≥5 obras, devuelto inline al dispatcher, sin
        archivo de salida), despachado ANTES del investigador. Antes de
        despachar esta Task, el dispatcher arma el bloque `## FRAGMENTO DE
        GUÍA` (formato exacto en "FORMATO EXACTO DE INYECCIÓN" arriba) con
        Directrices Generales + §4 (Estado del arte) y lo inyecta inline al
        inicio del prompt de esta Task.
        Task → investigador → §3 descripción del problema (subproblemas +
        pregunta de investigación). Inyecta inline en el prompt de esta Task el mapa de MODE=explore y,
        si existe, el bloque "PRIORIDAD TDR" de la Fase 0. El dispatcher
        arma además, antes de despachar esta Task, el bloque `## FRAGMENTO
        DE GUÍA` con Directrices Generales + §3 (Descripción del problema) +
        Convenciones técnicas de LaTeX, y lo inyecta inline al inicio del
        mismo prompt. En el flujo SGR el fragmento suma las Directrices
        Generales SGR y el bloque `### SGR §3` completo, cuya «Estructura de
        §3» (Problema central, Descripción de la situación existente,
        Magnitud del problema) reemplaza los seis párrafos de la guía base.
        Si la Fase 1a corrió y su gate cerró con G1a = APROBADA (ver
        `artefactos/estado_propuesta.md`, sub-tabla "G1a — Scoping temprano"),
        inyecta ADEMÁS, inline, el bloque "SUBPROBLEMAS TEMPRANOS APROBADOS
        (G1a)" con los 3 subproblemas tempranos y su justificación
        gap↔`paper-N`. Si la Fase 1a no corrió (o no cerró en APROBADA),
        omite por completo este bloque adicional: el despacho de esta Task
        es entonces idéntico al de hoy.
        Si además la Fase 1c corrió y su gate cerró con G1c = APROBADA (ver
        `artefactos/estado_propuesta.md`, sub-tabla "G1c — Corpus y
        subsecciones SOTA"), inyecta ADEMÁS, inline, el bloque "CORPUS Y
        SUBSECCIONES APROBADAS (G1c)" con el conteo del corpus ampliado y la
        tabla de mapeo de subsecciones; si la Fase 1c no corrió (o no cerró
        en APROBADA), omite este bloque adicional y el despacho sigue el
        comportamiento previo al cambio.
        Este mismo investigador escribe PRIMERO el MGA resumido,
        `artefactos/mga_resumido.md` (estructura exacta en `investigador.md`,
        constraint 15), a partir de los dos árboles aprobados en G1b
        (el de problemas, `artefactos/arboles/arbol_problemas.md` y
        `redaccion/specs/arbol_problemas.spec.json`, y el de objetivos,
        `artefactos/arboles/arbol_objetivos.json`, que inyecta inline): el
        problema central copiado textual del tronco, la descripción de la
        situación existente,
        un párrafo por cada causa directa y la magnitud del problema con su
        tabla de indicadores, resaltando el indicador de línea base que el
        proyecto busca mover. Las cifras de la magnitud salen de fuentes
        verificables (web y documentos de `insumos/`), nunca inventadas.
        DESPUÉS deriva §3 del MGA resumido: misma variable, mismas causas y
        misma magnitud; §3 ya no lleva el bloque comentado del árbol, que
        vive en `artefactos/arboles/`. El tablero muestra el MGA resumido en
        su pestaña «MGA resumido».
        `artefactos/vault/secciones/03_descripcion_problema.md` cambió en esta fase
        (recién escrita/actualizada por `investigador`); si no cambió,
        reutiliza el reporte de grafo existente sin
        re-indexar. Si hubo cambios: aplica el procedimiento de "Refresh
        del índice del vault" (arriba) y lee
        `grafos/vault-graph-report.md`; arma e inyecta inline
        el bloque `EVIDENCIA DE GRAFO` (formato en "Grafo de coherencia del
        vault" arriba) en el prompt de la Task → revisor de este gate; si
        hay hallazgo de coherencia, agrégalo a `## Hallazgos de coherencia
        (grafo)` en `artefactos/estado_propuesta.md`. Antes de despachar la
        Task de este gate, el dispatcher arma además el bloque `##
        FRAGMENTO DE GUÍA` con Directrices Generales + §3 (Descripción del
        problema) y lo inyecta inline al inicio del prompt.
        ──→ GATE Task → revisor (con bloque EVIDENCIA DE GRAFO inline) ──→ usuario. NO avances sin aprobación.
        ──→ [NUEVO] DISPATCHER: pipeline-graph: escribe
        `artefactos/pipeline/20-fase1.md` (evento de esta compuerta) y
        actualiza `artefactos/pipeline/_estado.md`, incluye además los campos
        de uso acumulados de la fase (ver "Telemetría de uso por fase").
```

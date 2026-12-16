# Pipeline de /propuesta: Fases 0 y 0.5 (intake y TDR)

Fragmento de la sección `## Pipeline` de `.opencode/commands/propuesta.md`, con
la misma autoridad. Las secciones que estos bloques citan por su nombre
(`## Raíz de corrida`, `## Reglas de gate`, `## Telemetría de uso por fase` y
las demás) están en `propuesta.md`; `## Bucle de figuras (canónico)` está en
`.opencode/commands/_propuesta-figuras.md`.

```
Fase 0  ──→ RESOLUCIÓN DE RUN-ID (identidad de la corrida): si
        `proposals/.current-run` ya existe, el run-id YA está resuelto (lo
        fijó `/propuesta-init`): léelo de ahí, confirma que
        `proposals/<run-id>/_run.md` tiene `estado: activa`, y salta directo
        al bloque siguiente sin re-derivar nada. Si no existe, resuelve el
        run-id de esta corrida y crea su carpeta con
        `scripts/init-run.sh <run-id> "<idea breve>"` (nunca a mano). Esquema
        `<YYYY-MM>-<slug>` (p. ej. `2026-07-siun-alianzas`). `<YYYY-MM>` sale
        de la fecha del sistema. `<slug>` = 2-4 palabras clave en
        kebab-case, en minúsculas, sin tildes/ñ (ASCII-folded), derivadas de
        la idea en `$ARGUMENTS` descartando stopwords. Override: si
        `$ARGUMENTS` empieza con `run-id=<valor>` o `--run-id <valor>`,
        valida `<valor>` contra `[a-z0-9-]+` y úsalo tal cual (el resto de
        `$ARGUMENTS` es la idea); si no hay override, usa el slug
        auto-derivado. Escribe el run-id resuelto en
        `artefactos/estado_propuesta.md` ("## Identidad de la corrida
        (run-id)": `run_id`, `slug_source` [auto|user], `idea`, `creada`
        [YYYY-MM-DD], `estado` [activa]) y agrega una fila a
        `proposals/registry.md`, el registro LOCAL de corridas (no se
        versiona). `scripts/init-run.sh` ya lo crea con su encabezado y agrega
        la fila al hacer `/propuesta-init`, así que acá normalmente solo
        verificás que la fila exista.
        ──→ GUARDIA DE CORRIDA ACTIVA: lee el `_run.md` de la corrida
        apuntada por `proposals/.current-run`. Si su `estado` es `activa` y
        NO es la corrida que estás arrancando, DETENTE y exige confirmación
        explícita — sin importar si todas sus compuertas están cerradas o no:
        "Existe la corrida activa `<run-id>` (última compuerta `<Gx>`).
        ¿Cerrarla como `archivada` y seguir con `<run-id-nuevo>`? (sí/no)".
        Solo "sí" continúa; "no" ofrece reanudar/revisar esa corrida en vez
        de iniciar una nueva.
        ──→ CIERRE DE LA CORRIDA PREVIA (tras "sí" arriba): con una
        subcarpeta por corrida, cerrar una corrida NO copia ni borra nada —
        su `main.pdf`/`main.docx` y todos sus artefactos ya están a salvo en
        `proposals/<run-id-previo>/`, que **es** el archivo. Son cuatro pasos:
          1. En `proposals/<run-id-previo>/_run.md`: `estado: archivada` y
             `cerrada: <YYYY-MM-DD>`.
          2. En `proposals/registry.md`: misma fila a `archivada`, con
             `cerrada` y `archivo` (ruta local `proposals/<run-id-previo>/`,
             nunca una URL de GitHub).
          3. Descarta sus índices de `codebase-memory` para no dejar índices
             huérfanos: `delete_project("<run-id-previo>-papers")` y
             `delete_project("<run-id-previo>-vault")`.
          4. NO hay commit en este paso: `proposals/` entero está
             gitignored, registro incluido, así que cerrar una corrida no
             produce ningún cambio versionado. Nunca uses `git add -f` para
             meter contenido de una corrida en git; si algo bajo `proposals/`
             apareciera trackeado, es un bug a corregir en `.gitignore`.
        Nunca vacíes ni "reinicies" la carpeta de la corrida previa: la
        corrida nueva nace en su propia carpeta vía `/propuesta-init`.
        ──→ SIN CORRIDA PREVIA: si no existe una corrida anterior, omite
        GUARDIA DE CORRIDA ACTIVA y CIERRE DE LA CORRIDA PREVIA por
        completo; continúa directo con el resto de la Fase 0.
        ──→ FINGERPRINT DE GUÍA BASE (liviano, antes de despachar
        insumos-observador): calcula
        `guide_fingerprint = shasum -a 256 guiaProyectosIA_Agente.md | cut -c1-12`
        (12 hex, SIEMPRE sobre la guía BASE — no la ajustada al TDR, que
        todavía no existe en este punto de la corrida) y consérvalo en la
        sesión activa del dispatcher para el resto de la corrida. Es solo un
        hash de archivo, no requiere trocear nada, por eso se calcula acá,
        antes de que exista la guía aplicable ajustada de la Fase 0.5 (ver
        "Formato exacto — inyección de guide_fingerprint hacia
        insumos-observador" arriba para el formato exacto que se inyecta).
        Task → insumos-observador → ingerir insumos (PDFs, papers, links, prompt)
        y clasificarlos (TDR / draft-base / background, ver
        `insumos-observador.md`); si hay TDR, extraer sus secciones + tabla
        de criterios ponderados. El dispatcher inyecta inline en este prompt
        el bloque `guide_fingerprint: <valor>` calculado arriba.
        ──→ GATE DE AMBIGÜEDAD: si insumos-observador marca uno o más
        archivos como AMBIGUA (para TDR y/o draft-base), DETENTE y pregunta
        al usuario para confirmar/corregir. Si TDR y draft-base están
        ambiguos a la vez, combina ambas dudas en UNA sola pregunta.
        ──→ RAMA TDR: si hay un TDR confirmado (auto o por el usuario),
        calcula la tabla de prioridad por sección (regla ALTA = tercil
        superior por puntaje de criterios ponderados del TDR, empates en el
        límite del tercil se incluyen como ALTA; crosswalk:
        calidad/innovación→§6/§7 (objetivos), §4/§5/§8 (estado del
        arte/hipótesis/marco conceptual), §10 (metodología); formación→§15;
        impacto territorial/ODS→§2; articulación→§2/§15) y escríbela en
        `artefactos/estado_propuesta.md` ("Prioridad por sección"). Si no hay
        TDR, omite este paso por completo.
        ──→ RAMA DRAFT: si hay draft-base confirmado → ruta DRAFT-EXISTS.
        Si no, pregunta explícitamente "¿existe un borrador previo?" antes
        de concluir NO-DRAFT; el usuario puede nombrar un archivo para pasar
        a DRAFT-EXISTS.
        ──→ Escribe la decisión de ruta (DRAFT-EXISTS | NO-DRAFT, archivo
        TDR, archivo draft-base y quién confirmó cada uno) en
        `artefactos/estado_propuesta.md` ("Clasificación y ruta (Fase 0)").
        ──→ CORROBORACIÓN DE SECCIONES (solo si hay TDR): lee de insumos.md
        "Secciones obligatorias declaradas por el TDR" y registra en
        estado_propuesta.md ("Clasificación y ruta") los 3 campos nuevos (TDR
        especifica secciones, Fuente, Evidencia).
Fase 0.5 [COMPUERTA G0.5] Solo aplica si el campo "Archivo TDR" de la tabla
        "Clasificación y ruta (Fase 0)" quedó con un valor no vacío
        (confirmado auto o resuelto vía el gate de ambigüedad — ambos
        cuentan). Si no hay TDR, omite esta fase por completo: la guía
        aplicable sigue siendo `guiaProyectosIA_Agente.md` sin cambios y el
        dispatcher continúa directo a la Fase 1a.
        ──→ [BLOQUEO DURO — corroboración de secciones] Verifica "TDR
        especifica sus propias secciones":
          - Sí (TDR mismo o `doc-secciones` que aporta la lista) → continúa
            al opt-in; el investigador usará esa lista como estructura
            obligatoria.
          - No y SIN `doc-secciones` con la lista → DETENTE: no opt-in, no
            despacho al investigador; G0.5 NO puede pasar. Muestra el
            mensaje de bloqueo (abajo), registra G0.5 = BLOQUEADA. Exits:
            (a) el usuario aporta el documento → re-corrobora y continúa;
            (b) el usuario opta EXPLÍCITAMENTE por no ajustar → base guide,
            G0.5 = OMITIDA-POR-USUARIO.
          - Si el gate de ambigüedad de la Fase 0 sigue pendiente, combina
            ambas peticiones en UN solo mensaje (misma lógica de combinación
            existente).

        > **Fase 0.5 en pausa — falta el documento de secciones obligatorias.**
        > El TDR clasificado (`<archivo TDR>`) **no enumera explícitamente** la
        > estructura/secciones que la propuesta debe contener; solo trae una tabla de
        > criterios de evaluación ponderados. Para ajustar la guía a la estructura
        > realmente exigida (y no solo a los pesos de los criterios) necesito el
        > documento que liste las secciones obligatorias de la propuesta.
        > Por favor aporta ese documento (un archivo de "secciones"/"estructura" de la
        > propuesta, PDF o .docx) en `insumos/` y confírmame el nombre. Hasta
        > entonces la compuerta **G0.5 queda BLOQUEADA**: no puedo generar
        > `guia_ajustada_TDR.md` por la vía ajustada al TDR.
        > Alternativa explícita: si no existe tal documento y prefieres seguir con la
        > guía base (`guiaProyectosIA_Agente.md`) sin ajuste al TDR, dímelo y lo
        > registro como G0.5 = OMITIDA-POR-USUARIO (no genero una guía "a medias" desde
        > solo los criterios).

        ──→ OPT-IN G0.5 (concepto nuevo y separado del campo
        "Confirmaciones de usuario" de la Fase 0, que solo cubre el gate de
        ambigüedad): pregunta una sola vez, explícitamente, "Se detectó un
        TDR (<archivo>). ¿Genero una guía ajustada al TDR antes de la
        búsqueda de literatura? (sí/no)".
          - "no" → guía aplicable = `guiaProyectosIA_Agente.md` (sin
            cambios); registra G0.5 = OMITIDA-POR-USUARIO en
            `artefactos/estado_propuesta.md` ("Compuertas tempranas (G0.5,
            G1a)").
          - "sí" → Task → investigador → genera
            `artefactos/guia_ajustada_TDR.md` a partir de
            `guiaProyectosIA_Agente.md` (entrada de solo lectura — el
            archivo base NUNCA se modifica), ajustando
            secciones/alcance/requisitos según la tabla de criterios
            ponderados ya extraída en `artefactos/insumos.md` ("Extracción
            del TDR"). El archivo generado DEBE incluir la "Tabla de
            secciones definitivas" con el formato exacto que exige
            `investigador.md` ("Generación de la guía ajustada") — es un
            requisito de forma del entregable, no opcional.
            Si `artefactos/insumos.md` registra «TDR especifica secciones:
            Sí», la misma Task escribe además
            `artefactos/estructura_tdr.json` (formato en
            `scripts/ensamblar_main.py`): un capítulo por capítulo del TDR,
            en su orden, con `titulo` copiado textualmente del TDR y
            `archivos` en el orden en que se imprimen. Cada capítulo
            numerado tiene su propio archivo y abre un único `\section`;
            dos capítulos no comparten archivo (por ejemplo, Resumen y
            Palabras clave van en archivos distintos si el TDR los numera).
        ──→ GATE G0.5: presenta `artefactos/guia_ajustada_TDR.md` al usuario
        para aprobación explícita. La presentación de este gate NO es un
        resumen en prosa: el dispatcher copia la "Tabla de secciones
        definitivas" completa (todas las filas, sin resumir ni truncar) tal
        cual quedó en `artefactos/guia_ajustada_TDR.md` y la renderiza como
        tabla Markdown directamente en el mensaje de chat al usuario — la
        misma tabla debe ya existir en el `.md` (no se genera una versión
        distinta para consola). La aprobación/petición de cambios del
        usuario se resuelve sobre esa tabla específica (fila por fila si
        aplica), no sobre el documento en general.
          - Aprobada → guía aplicable = `artefactos/guia_ajustada_TDR.md`;
            registra G0.5 = APROBADA (quién/fecha) en
            `artefactos/estado_propuesta.md`.
          - Cambios solicitados → vuelve a despachar la misma Task al
            `investigador` con las correcciones exactas del usuario (p. ej.
            "renombrar §X", "fusionar §Y con §Z", "mover el bloque de
            divulgación a §15"), regenera la tabla completa (no un parche
            fila a fila hecho por el dispatcher) y repite el gate completo
            (tabla renderizada de nuevo en consola). NO avances sin
            aprobación explícita.
        En ambos desenlaces finales (OMITIDA-POR-USUARIO o APROBADA), el
        dispatcher continúa con la Fase 1a, que consume la "guía aplicable"
        resuelta aquí (ver bloque "Fase 1a" a continuación).
```

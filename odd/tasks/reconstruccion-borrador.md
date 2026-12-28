# Reconstrucción desde borrador, plan de mejora y carta de respuesta a jurados

Objetivo: reconstruir una propuesta desde un documento base al estilo del tipo
`restructured-draft` de papersmith, estimar su tipo y su puntaje, proponer y
aplicar un plan de mejora, y cerrar con una carta de respuesta a jurados.
Entrega: cadena de PRs a `main` (stacked-to-main), uno por tarea; rama del
primero `feat/reconstruccion-nucleo`. Runner: `python3 -m unittest discover -s tests -t .`.

## Specs

- S1. «iterar tipo reconstructred draft»: el borrador se reconstruye en árbol de
  problemas y objetivos, hipótesis y mapa borrador → secciones; cada elemento
  lleva una cita textual del borrador o queda marcado como no claro, nunca
  inventado. Modelo: tipo `restructured-draft` y `draft_judgment.py` de
  papersmith.
- S2. «estimar tipo de propuesta segun morfeo (investigacion ia aplicada,
  regalias o tesis posgrado)»: los tipos son los flujos `base`, `sgr` y `tesis`;
  el operador acuerda el tipo y Morfeo nunca cambia el flujo del proyecto por su
  cuenta.
- S3. «lanzae juez de estimacion y revisioon, estimar puntaje»: un juez puntúa
  el borrador (etapa nueva de `juez-avance`; `juez-sgr` en el flujo SGR) con
  fortalezas, debilidades y acciones.
- S4. «proponer plab de mejora considerando flujo morfeo, recomendaciones del
  juez, y analizando revsiones de jruados externos si existen»: un plan único
  junta las acciones del juez, las observaciones de jurados externos y las
  secciones faltantes; cada ítem guarda su procedencia y se asigna a una unidad
  del pipeline y a un agente.
- S5. «proponer e implementar plan de mejorar de la propuedta, lanzar revsiones
  y depuracion»: el plan aprobado se ejecuta con las unidades del pipeline, el
  auditor, la depuración de redundancias y el `revisor`; luego se vuelve a
  juzgar.
- S6. «construir csrta de respuesta a jurados siguiendo estructura carta a
  evaluadores de […] y usando reglas de estilo y escritura morfeo»: la carta
  sigue la estructura de la carta a los jurados de la tesis de referencia (título y
  comité, agradecimiento con los cambios resaltados en azul, aclaración general
  de los cambios transversales, por jurado «Dear …» con «Point N.» y
  «Response.» que dice qué cambió, dónde y cita el texto nuevo, y referencias al
  final). Solo se toma la estructura: ningún texto ni nombre de esa carta entra
  al repo, que es público.
- S7. «explira como podemos implementar un panel y flujo similar para aplicar
  correcciones y generar carta de respuestas ante evaluaciones de jurados»: el
  tablero muestra el tipo, el puntaje, el árbol reconstruido, el plan, las
  observaciones por jurado y la carta.
- S8 (supuesto aceptado con «dale»). Núcleo común: plan con procedencia
  (`juez:<etapa>`, `jurado:<observación>`, `borrador:<sección>`, `operador`),
  estados por ítem (`abierto`, `aplicado`, `aplazado`, `descartado`; todo
  estado cerrado exige una respuesta, que es el cuerpo de la carta), aprobar el
  plan guarda una copia de `redaccion/` con el sha256 de cada archivo, y un
  validador determinista de citas textuales que comparten S1, S4 y S6.

## Tasks

| ID | Specs | Ruta | Estado | Commit |
|----|-------|------|--------|--------|
| T1 | S8 | inline (una unidad; sin razón de writer) | hecho: RED 20 fallas y 3 errores, GREEN; PR #28 | c7cef55 |
| T2 | S1, S2 | inline | hecho: RED 19 fallas y 1 error, GREEN | 21df5c2, PR #29 |
| T3 | S3, S4 (juez y compuerta GPlan) | inline | hecho: RED 7 fallas y 1 error, GREEN | 206f632, PR #30 |
| T4 | S4 (jurados externos) | inline | hecho: RED 13 fallas, GREEN | 9c94583, PR #31 |
| T5a | S5 (aplicar, revisar, volver a juzgar) | inline | hecho: RED 3 fallas, GREEN | 14329cf, PR #32 |
| T5b | S6 (carta de respuesta y cambios en azul) | inline | hecho: RED 8 fallas, GREEN | 23589e5, PR #33 |
| T6 | S7 | inline (mapa del tablero por un explorador: más de 5 consultas) | hecho: RED (módulo y panel ausentes), GREEN | 122c459, PR #34 |

## Log

- L1 (2026-12-16), pedido original: «mira el tipo de paper reconstructed draft. a
  ese me refiero. luego, busca en mi correo la csrta de respuestas a jurado de
  la tesis de doctorado de […] y explora como incluir una estructura similar
  para responder a jurados evaluadores si existen comentarios. el objetivo es
  iterar tipo reconstructred draft, estimar tipo de propuesta segun morfeo
  (investigacion ia aplicada, regalias o tesis posgrado), lanzae juez de
  estimacion y revisioon, estimar puntaje y proponer plab de mejora considerando
  flujo morfeo, recomendaciones del juez, y analizando revsiones de jruados
  externos si existen. luego proponer e implementar plan de mejorar de la
  propuedta, lanzar revsiones y depuracion y luego construir csrta de respuesta
  a jurados siguiendo estructura carta a evaluadores de […] y usando reglas de
  estilo y escritura morfeo». Antes, en el mismo hilo: «explora el panel de
  revision a jurados que tenemos en papersmith. explira como podemos
  implementar un panel y flujo similar para aplicar correcciones y generar carta
  de respuestas ante evaluaciones de jurados. luego explora en paper smith el
  flujo y tipo regenerate from daft, para reconstruir propuestas sobre documento
  base identificando el tipo de propuesta, lanzando jueces revisores y
  proponiendo plan y flujo de mejorar segun el tipo de propuesta identiricado
  por morfeo».
- L2 (2026-12-16): «dale, arranca con el documento y el primer PR».
- L3, evidencia de la exploración:
  - Papersmith 0.91.1 no tiene carta de respuesta, latexdiff ni aplicación por
    comentario; el ciclo llega a aprobar un plan (`revision_cycle.py:11`). El
    tipo `restructured-draft` (`paper_types.json`, línea `restructure`) exige
    cita o `unclear` en cada elemento (`draft_judgment.py:172-227`).
  - El correo no se pudo consultar (sin conector de Gmail en la sesión). La
    carta estaba en disco, en el proyecto de papersmith correspondiente
    (`restructure/source/response_letter_examiners.pdf`, 45 páginas).
  - Morfeo no tiene noción de evaluación de jurados ni versionado del
    manuscrito; el juez SGR ya aplica acciones por id (`core/judge.py:97`) y
    `traducir.py` es el modelo de salida derivada con compuerta de fidelidad.
- L4 (2026-12-16), T1: `scripts/citas_textuales.py` (normaliza PDF y LaTeX,
  `verificar` con CITA_AUSENTE y CITA_CORTA) y `scripts/plan_mejora.py`
  (`agregar`, `importar`, `editar`, `resolver`, `aprobar`, `nueva-ronda`,
  `estado`, `cambios`; las unidades válidas salen de las tablas de pasos).
  Pruebas: `tests/test_citas_textuales.py` (7) y `tests/test_plan_mejora.py`
  (14), RED antes de los scripts. Suite completa: 2147 pruebas OK (1 omitida);
  kit y ports `--check` limpios. Risk: none (scripts nuevos; no cambia código
  compartido). Siguiente: T2, reconstrucción del borrador y tipo de propuesta.
- L5 (2026-12-16), T2: `scripts/reconstruccion.py` (`extraer`, `tipo`,
  `acordar`, `paquete`, `verificar`, `registrar`, `estado`) con el catálogo
  `scripts/tipos_propuesta.json` (base 18 secciones, sgr 39, tesis 11 más las de
  su modalidad, cada una con su unidad y su agente). El tipo se puntúa por
  señales léxicas sin tildes y solo se sugiere con ventaja estricta; acordar un
  tipo distinto del flujo advierte y propone `morfeo init`, sin cambiar el
  flujo. La reconstrucción la escribe `investigador` con `MODE=reconstruccion`
  (`referencias/investigador-reconstruccion.md`) y el script exige cita textual
  o entrada en `no_claro`. Comando `/propuesta-reconstruir` con ports, kit,
  fila en `AGENTS.md` (se acortaron otras filas para el presupuesto de 24 000
  caracteres) y sección en `docs/operacion-pipeline.md`. Pruebas:
  `tests/test_reconstruccion.py` (18), RED sobre el commit base. Risk: none
  (script y comando nuevos; `investigador.md` solo suma un puntero). Siguiente:
  T3, juez sobre el borrador y compuerta GPlan.
- L6 (2026-12-16): «dale, mergea el PR y sigue con la T3». PR #29 mergeado.
- L7 (2026-12-16), T3: etapa `borrador` en `juez-avance`. Las etapas son un
  contrato compartido (script, tablero, comando y agente, con su prueba), así
  que se agregó en los cuatro; el tablero todavía no la muestra (T6). En esa
  etapa `scripts/juez_avance.py` exige que cada fortaleza cite el borrador y
  que cada debilidad lleve `seccion` del tipo acordado y la cite, salvo que la
  reconstrucción la marque ausente; necesita la reconstrucción vigente. Decisión:
  el borrador lo juzga `juez-avance` en los tres tipos, porque `juez-sgr` lee
  `redaccion/` y el borrador todavía no está ahí; en el tipo `sgr` el agente
  lee la rúbrica si ya existe. `reconstruccion.py plan` siembra el plan con
  `plan_mejora.import_items` (un ítem por sección ausente o parcial, área no
  clara y debilidad del juez; el catálogo suma `areas` → sección). La compuerta
  GPlan vive en `/propuesta-reconstruir` (pasos 5 y 6). Pruebas: 9 nuevas en
  `tests/test_reconstruccion.py` y el contrato de etapas actualizado en
  `test_juez_avance` y `test_dashboard_judge_avance`. Chequeo diferencial del
  script contra el commit base: igual en `arbol` y `novedad`; solo cambia el
  mensaje de etapa desconocida, que ahora nombra `borrador`. Risk: none (suma
  una etapa; las existentes no cambian, comprobado por el diferencial).
  Siguiente: T4, evaluaciones de jurados externos.
- L8 (2026-12-16): «dale, mergea el PR y sigue con la T4». PR #30 mergeado.
- L9 (2026-12-16), T4: `scripts/evaluaciones.py` (`extraer`, `paquete`,
  `verificar`, `registrar`, `plan`, `estado`). Los conceptos van en
  `insumos/evaluaciones/ronda-N/<jurado>/`; el nombre de la carpeta es el id del
  jurado. Cada observación (`<jurado>-N`, tipo fondo, forma, pregunta o elogio)
  cita textualmente a su propio jurado, nombra secciones del tipo (el acordado
  o, sin reconstrucción, el del flujo) y lleva acción salvo el elogio; `plan`
  suma un ítem `jurado:<id>` por observación. Decisiones: sin agente ni
  comando nuevos (`AGENTS.md` está a 2 caracteres del tope): lo hace
  `insumos-observador` con `MODE=evaluaciones`
  (`referencias/insumos-observador-evaluaciones.md`), que además salta
  `evaluaciones/` en la ingesta de la Fase 0, y es el paso 6 de
  `/propuesta-reconstruir`. `/propuesta-insumos` y `drop_zones` suman la zona
  `evaluaciones/`. `reconstruccion.py` expone `read_document` y `current_type`
  para reusarlos; el diferencial de `extraer` contra el commit base salió igual
  tras conservar el mensaje de formato no soportado. Pruebas:
  `tests/test_evaluaciones.py` (13). Risk: none (script nuevo; la
  refactorización de `reconstruccion.py` queda cubierta por sus pruebas y el
  diferencial). Siguiente: T5, aplicar el plan con revisiones y depuración, y
  la carta de respuesta.
- L10 (2026-12-16): «dale, mergea el PR y sigue con la T5». PR #31 mergeado.
  T5 se parte en T5a (S5) y T5b (S6): son dos entregas de unas 400 líneas cada
  una, y la carta depende de las citas que T5a registra.
- L11 (2026-12-16), T5a: `plan_mejora.py lote` (ítems abiertos del plan
  aprobado por unidad, en el orden de las tablas de pasos; sin unidad al final)
  y `resolver --cita` (texto nuevo verificado textual contra las secciones del
  ítem; solo con `aplicado`, si no `CITA_SIN_CAMBIO`). `/propuesta-reconstruir
  aplicar` (paso 8) corre la receta de cada unidad como `/propuesta-continuar`,
  con los ítems inyectados bajo `## ÍTEMS DEL PLAN DE MEJORA`, sin mover
  `next_step`; luego auditor de estilo y `revisor` por lote, `resolver` por
  ítem, compilación, `check_run.py` y nuevo juicio (`juez-avance final`;
  `juez-sgr` en el SGR). `latexdiff` no está instalado: los cambios en azul de
  T5b no pueden depender de él. Diferencial de `plan_mejora.py` contra el
  commit base (agregar, aprobar, resolver y estado): igual. Pruebas: 3 nuevas
  en `tests/test_plan_mejora.py`. Risk: none (suma un subcomando y una opción;
  el diferencial confirma lo existente). Siguiente: T5b, la carta.
- L12 (2026-12-16), T5b: `scripts/carta_respuesta.py` (`paquete`, `armar`).
  La carta sigue la estructura de S6 con rótulos genéricos propios (es y en,
  según `language.run_lang`); ningún texto de la carta de referencia entra al repo.
  Los puntos salen de las observaciones (cita textual del jurado) y del plan
  (respuesta y `citas` en azul); el `redactor` (`MODE=carta`,
  `referencias/redactor-carta.md`) escribe solo agradecimiento, aclaración
  general y saludo por jurado. `armar` exige todos los puntos cerrados
  (`PUNTOS_ABIERTOS`), rechaza rayas y claves fuera de `refs.bib`, escapa
  LaTeX y conserva `\citep`/`\citet`. Sin `latexdiff`, el manuscrito marcado
  se arma por párrafos contra la copia de la aprobación: cada párrafo nuevo va
  en `{\color{blue}…}`, los que tienen entornos o tablas quedan en
  `sin_resaltar`, y `redaccion/main_cambios.tex` lo compila. Comprobado a mano:
  la carta y `main_cambios.tex` compilan con pdflatex sin errores. Paso 9 de
  `/propuesta-reconstruir` (`carta`). Desviación: las referencias al final
  solo aparecen si una respuesta cita una clave de `refs.bib`. Pruebas:
  `tests/test_carta_respuesta.py` (8). Risk: none (script nuevo; el manuscrito
  marcado es una copia y nunca toca `redaccion/sections/`, lo que comprueba una
  prueba). Siguiente: T6, el panel del tablero.
- L13 (2026-12-17), T6: pestaña «Reconstrucción» del tablero, de solo lectura,
  después de «Secciones». `src/morfeo/core/reconstruccion.py` lee el borrador,
  el tipo, el árbol, el plan, las observaciones de la última ronda (cada una
  con el ítem del plan que la responde, por la fuente `jurado:<id>`) y la carta
  (tex, pdf si existe, `main_cambios.tex` y los textos), y responde en
  `GET /api/reconstruccion`; un archivo dañado va a `errores` sin tumbar el
  resto. El puntaje sale del juez de avance ya existente con la etapa
  `borrador`, que `judge-avance.js` ahora rotula («el borrador reconstruido»).
  Catálogos es/en. Las listas fijas de pestañas del flujo base en
  `annex2-panel` y `requirements-panel` suman la pestaña nueva (cambio pedido).
  Diferencial contra `main` de `/api/judge-avance` (arbol, borrador, etapa
  inválida, `lang=en`) y `/api/novedad`: idéntico. Pruebas:
  `tests/test_dashboard_reconstruccion.py` (9) y
  `tests/js/reconstruccion-panel.test.mjs` (6); node 472 OK. Risk: none (ruta y
  pestaña nuevas de solo lectura; el juez solo suma una etapa al rótulo).
  Cierra la funcionalidad.

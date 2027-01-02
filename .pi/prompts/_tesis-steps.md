# Tabla de fases y recetas del flujo `tesis`

**No es un comando.** Fragmento de referencia para `/propuesta-analizar`,
`/propuesta-continuar` y `/propuesta` cuando el proyecto declara
`"flujo": "tesis"` en `.morfeo/config.json` (o `.marco/config.json`). En ese flujo
esta tabla **reemplaza** a la de `_propuesta-steps.md` y las recetas de abajo
reemplazan a los bloques **Fase …** de `propuesta.md`. Siguen rigiendo, de esos
dos archivos, la raíz de corrida, el control de ejecución, el latido
`_en_curso.json`, las reglas de gate, la telemetría, el bucle de figuras y el uso
de `codebase-memory`. El inventario del tablero es
`src/morfeo/core/tesis_units.py`; una prueba compara los dos.

La guía es `guiaTesis_Agente.md`, no `guiaProyectosIA_Agente.md`. El manuscrito va
siempre en inglés: cada `subagent_run` lleva `LANG=en`, `FLUJO=tesis` y
`MODALIDAD=<propuesta|final>`.

## Tabla de fases

La modalidad está en `artefactos/tesis/estructura.json` (`modalidad`). Las fases
marcadas con una modalidad solo corren en ella.

| `next_step` | Unidad | Gate | On PASS → next |
|-------------|--------|------|----------------|
| `fase_t1` | Corpus de encuadre, tres subproblemas, árbol de problemas y pregunta (§1.2) | GT1 | `fase_t2` |
| `fase_t2` | Corpus ampliado y estado del arte por familias de métodos, con una tabla por subproblema (§1.3) | GT2 | `fase_t3` |
| `fase_t3` | Hipótesis, objetivos y aportes con su tabla de trazabilidad (§2 y §3), y plan de papers | GT3 | `fase_t4` |
| `fase_t4` | Motivación (§1.1) | GT4 | `fase_t5` |
| `fase_t5` | Datos, fundamentos y cómputo (§4) | GT5 | `fase_t6_propuesta` (modalidad propuesta) o `fase_t6_final` (modalidad final) |
| `fase_t6_propuesta` | Solo propuesta: metodología por objetivo (§5P) | GT6 | `fase_t7_propuesta` |
| `fase_t7_propuesta` | Solo propuesta: resultados esperados y cronograma (§6P y §7P) | GT7 | `fase_t9` |
| `fase_t6_final` | Solo final: cada objetivo queda con su proyecto papersmith vinculado y confirmado | GT8 | `fase_t7_final` |
| `fase_t7_final` | Solo final: un capítulo por paper, cerrado con Summary (§5F) | GT9 | `fase_t8_final` |
| `fase_t8_final` | Solo final: productos académicos, conclusiones y trabajo futuro (§6F y §7F) | GT10 | `fase_t9` |
| `fase_t9` | Portada, resumen, palabras clave y símbolos (§0) | GT11 | `fase_t10` |
| `fase_t10` | Auditoría final y compilación | GT12 | `done` |

**Cambio de modalidad.** Cuando la propuesta se aprueba y llega el momento de
escribir la tesis: `python3 scripts/tesis.py modalidad <RUN_ROOT> final` y
`next_step: fase_t6_final`. Los capítulos 1 a 4 se conservan; conviene pasar de
nuevo por GT2 si el estado del arte envejeció.

## Reglas comunes a todas las fases

1. **Fragmento de guía.** Inyectá en cada `subagent_run`, bajo `## FRAGMENTO DE GUÍA`, las
   Directrices generales de la tesis y los bloques `### Tesis §N` de las secciones
   que el agente escribe o audita. Los autores reciben además
   `### Convenciones técnicas de LaTeX` de `guiaProyectosIA_Agente.md`.
2. **Datos antes que prosa.** Lo que debe coincidir entre capítulos se escribe
   primero en `estructura.json`; después `python3 scripts/tesis.py render
   <RUN_ROOT>` y solo entonces la sección. Las `tab_*.tex` nunca se editan.
3. **Orden de auditoría.** Autor, `grant-flow-auditor` (con `estilo-natural-en` y
   `depuracion-redundancias-en`), verificación determinista, `revisor`. Si el
   auditor edita después de un PASS, la revisión se repite.
4. **Verificación determinista.** Antes de cada `revisor`:
   `python3 scripts/tesis.py check <RUN_ROOT>`. Con hallazgos `error` de la unidad
   no se despacha el revisor: se corrige primero. Los avisos van en su prompt.
5. **Lo que no se sabe, se pregunta.** Datos, licencias, permisos, productos y
   veredictos los da el estudiante.
6. **Papersmith se conecta en tres momentos.** Los papers ya escritos se vinculan
   en la Fase 0 o en cualquier fase posterior; los que faltan se proponen al cerrar
   T3; T6 final comprueba que ningún objetivo quede sin paper. Las dos modalidades
   comparten los dos primeros. Morfeo lee esos proyectos y nunca los crea ni los
   edita: `smith init` lo corre el estudiante.

## Recetas

### Fase 0 (intake, dentro de `/propuesta-analizar`)

`insumos-observador` lee `insumos/` (proyecto aprobado, papers propios, reglamento
del programa en `tdr/`). Confirmá con el usuario el tema, el programa y la
modalidad. Si no es la que sembró el proyecto, cambiala con `tesis.py modalidad`.

**Papers propios.** Preguntale si ya tiene papers para la tesis, en papersmith o
en una carpeta LaTeX, y en qué estado está cada uno:

- Escrito, con introducción y conclusiones: `python3 scripts/tesis.py vincular
  <RUN_ROOT> <carpeta>`, sin `--objetivos` porque todavía no existen. Mostrale la
  correspondencia de secciones y, con su visto bueno, `tesis.py confirmar
  <RUN_ROOT> pN`. Eso deja su related work en `artefactos/tesis/papers/` para T2.
- En curso: anotá la carpeta en `insumos.md`; en T3 entra al plan de papers.
- Solo el PDF: queda en `insumos/` como un insumo más.

No hay Fase 0.5: un reglamento no ajusta la guía, se pasa como insumo a cada
`subagent_run`. Al cerrar: `next_step: fase_t1`.

### Fase T1 [GT1] Problema y pregunta

1. `bibliografo-propuesta` MODE=scope: cinco papers de encuadre en
   `artefactos/scoping/papers/`.
2. `investigador`: propone tres subproblemas con sus familias de métodos y la
   pregunta. Un cuarto, sobre la transferencia a posibles usuarios, entra solo si el
   estudiante lo aprueba. Escribe `subproblemas[]` (`titulo`, `familias`) y `pregunta`.
3. Presentá los subproblemas al usuario y esperá su aprobación antes de
   redactar.
4. `investigador`: `52_problem_statement.tex`.
5. `disenador-tikz` y el bucle de figuras con `arbol_problemas`.
6. `grant-flow-auditor`, `tesis.py check`, `revisor` (GT1).

### Fase T2 [GT2] Estado del arte

1. `bibliografo-propuesta`: amplía el corpus hasta cubrir cada familia declarada
   con cinco a diez trabajos y escribe `refs.bib`. Índice `<run-id>-papers` y
   constelación (skill `constelacion-sota`), como en la Fase 1c.
2. Con papers ya vinculados, en cualquier modalidad: pasale los
   `artefactos/tesis/papers/pN_related_work.tex` y su `pN.bib`. Son un punto de
   partida que se amplía, y sus referencias entran a `refs.bib` una sola vez.
3. `bibliografo-propuesta`: `53_state_of_the_art.tex`, un bloque por subproblema,
   con su tabla descrita en el texto. Si el contexto no alcanza, un despacho por
   bloque y uno final para la apertura y los frentes abiertos.
4. `grant-flow-auditor`, `tesis.py check` (extensión, 40 referencias, tablas,
   familias), `revisor` (GT2).

### Fase T3 [GT3] Hipótesis, objetivos y aportes

1. `investigador`: `objetivo_general`, `objetivos[]`, `hipotesis[]` (con
   `comprobacion`) y `aportes[]` en la estructura, con una hipótesis para cada
   objetivo, también para el cuarto. El usuario los aprueba.
2. `tesis.py render`.
3. `investigador`: `54_hypotheses.tex`, `55_objectives.tex` (texto literal de la
   estructura) y `56_contributions.tex`.
4. **Plan de papers**, con los objetivos ya aprobados:
   - Papers vinculados sin objetivo: el usuario dice cuál desarrolla cada uno y
     `python3 scripts/tesis.py asignar <RUN_ROOT> pN --objetivos OE1[,OE2]`.
   - Papers en curso anotados en `insumos.md`: entran a `plan_papers[]` con su
     `carpeta`.
   - Objetivos que siguen sin paper: `investigador` propone uno para cada uno en
     `plan_papers[]`, con los campos de `### Tesis §3P`. Un paper cubre como máximo
     dos objetivos.
   - Mostrale el plan al usuario (`tesis.py plan <RUN_ROOT>`). Él aprueba, cambia o
     descarta cada paper; con su visto bueno, `tesis.py plan <RUN_ROOT> --aprobar
     pp1,pp2` (o `todos`). La carpeta sugerida queda junto al proyecto de la tesis;
     `--carpeta pp1=<ruta>` la cambia.
   - Entregale el comando `smith init` que imprime `tesis.py plan`. No lo corras
     por tu cuenta. El tablero muestra el avance de cada paper.

   Una tesis puede seguir sin plan si el usuario lo decide.
5. `grant-flow-auditor` sobre §2.1 y §3, `tesis.py check`, `revisor` (GT3).

### Fase T4 [GT4] Motivación

1. Reuní las cifras de cada escala (mundo, región, país y lugar) en su fuente
   primaria, con la fecha del dato. Una cifra de un borrador o de una corrida
   anterior se vuelve a consultar. El usuario confirma el nombre y los antecedentes
   del grupo o laboratorio.
2. Los gráficos salen de un script en `artefactos/motivacion/` y se guardan en
   `redaccion/figuras/`. Un esquema sigue el bucle de figuras. Mirá cada figura
   compilada antes de la compuerta.
3. `redactor`: `51_motivation.tex`.
4. `grant-flow-auditor`, `tesis.py check`, `python3 scripts/estilo_en.py consistency
   <RUN_ROOT>` y `revisor` (GT4), que recibe también §1.2 para detectar repetición.
   Esta sección se lee primero: una sigla de §1.1 a §3 que `consistency` marque como
   usada antes de definirse se corrige aquí.

### Fase T5 [GT5] Materiales y métodos

1. Pedile al usuario la ficha de cada conjunto de datos: origen, tamaño, licencia
   y estado ético. Escribila en `datasets[]` y corré `tesis.py render`.
2. Con papers vinculados o en curso, `investigador` levanta el inventario de notación
   de cada uno y el contrato común (skill `fundamentos-tesis`, paso 1). El usuario ve
   la tabla de símbolos antes de seguir.
3. `redactor`: `57_data.tex` y `59_computing.tex`. `investigador`:
   `58_foundations.tex`. Van en paralelo, en archivos distintos. §4.1 trae ejemplos de los
   datos, el mapa de los lugares y la tabla de documentos de contraste cuando existan;
   §4.2, los conceptos del dominio vistos en esos datos y los costos, medidas y pruebas
   que usan los capítulos. Los fundamentos
   largos se reparten en partes, un `subagent_run` por parte, y `python3
   scripts/tesis_fundamentos.py <RUN_ROOT>` los arma.
4. Compilá y mirá cada diagrama como imagen; `revisor-figuras` da el juicio visual.
5. Solo en la modalidad propuesta, si el usuario quiere mostrar papers terminados:
   `tesis.py vincular`, `confirmar` e `importar`, y la integración de la Fase T7 final.
   Van después de los fundamentos, porque usan su notación.
6. `grant-flow-auditor`, `tesis.py check`, `revisor` (GT5).

### Fase T6 propuesta [GT6] Metodología

1. `investigador`: `duracion_meses` (la confirma el usuario) y `actividades[]`
   (`objetivo`, `texto`, `inicio`, `fin`).
2. `redactor`: `60_methodology.tex`, una sección por objetivo.
3. `disenador-tikz` y el bucle de figuras con `metodologico`.
4. `grant-flow-auditor`, `tesis.py check`, `revisor` (GT6).

### Fase T7 propuesta [GT7] Resultados esperados y cronograma

1. `redactor`: `resultados[]` (`resultado`, `entregable`, `verificacion`) en la
   estructura; `tesis.py render`.
2. `redactor`: `61_expected_results.tex` y `62_schedule.tex`. Los artículos
   previstos de §6P son los de `plan_papers[]` y los papers ya vinculados.
3. `grant-flow-auditor`, `tesis.py check`, `revisor` y aprobación del usuario.

### Fase T6 final [GT8] Conexión con papersmith

Esta fase es del usuario; ningún agente elige un paper por su cuenta.

1. Corré `python3 scripts/tesis.py plan <RUN_ROOT>` y mostrale, por objetivo, los
   papers vinculados y el estado de los planeados. Si todo quedó vinculado y
   confirmado en fases anteriores, seguí en el paso 4. Un paper puede cubrir dos
   objetivos, no más.
2. Por cada paper en estado `manuscrito`, o por cada carpeta que indique el usuario:
   `python3 scripts/tesis.py vincular <RUN_ROOT> <carpeta> [--objetivos OE1[,OE2]]`.
   Los objetivos salen del plan si la carpeta está en él; `--plan pp1` liga un
   paper escrito en otra carpeta. El comando solo lee el proyecto y muestra la correspondencia que detectó entre
   sus secciones y los papeles `introduction`, `related_work` y `conclusions`.
3. Mostrale esa correspondencia y los avisos. Con su visto bueno:
   `python3 scripts/tesis.py confirmar <RUN_ROOT> pN`, con
   `--seccion rol=TÍTULO` si corrigió alguna.
4. Pedile la `referencia` del paper y el `permiso` de la editorial para reusarlo, y
   escribilos en `papers[]`.

GT8 es PASS cuando cada objetivo tiene su paper y todas las correspondencias están
confirmadas. Si un objetivo no tiene paper, la fase queda en FAIL: se planea y se
escribe en papersmith (paso 4 de la Fase T3) o se vuelve a la modalidad propuesta.

### Fase T7 final [GT9] Capítulos

1. `python3 scripts/tesis.py importar <RUN_ROOT>`. Leé sus notas: referencias
   faltantes, figuras que no aparecen y secciones que quedaron fuera.
2. `redactor`, un `subagent_run` por capítulo y con las skills `fundamentos-tesis` (paso 3) y
   `lectura-tesis`:
   apertura, empalme con el anterior, notación del contrato, remisiones a §4, prosa de
   tesis y Summary. Recibe el capítulo, `pN.tex`, el contrato de notación y los bloques
   `### Tesis §5F` y `§4`. No cambia cifras.
3. `grant-flow-auditor` por capítulo, `tesis.py check` (cifras ajenas, Summary,
   estado del arte repetido), `revisor` (GT9).

Si el paper cambia después, `tesis.py check` avisa. `importar pN --reemplazar`
regenera el capítulo y guarda el editado como `pN_previo_M.tex`.

### Fase T8 final [GT10] Productos, conclusiones y trabajo futuro

1. Pedile al usuario la lista de productos y su estado: `productos[]`.
2. `investigador`: propone el `veredicto` de cada hipótesis (`supported`,
   `partially supported`, `not supported` o `undecided`) con su `evidencia` (la
   etiqueta LaTeX de la tabla o figura). El usuario lo aprueba.
3. `tesis.py render`. `redactor`: `63_academic_products.tex` y
   `64_conclusions.tex`, con la skill `lectura-tesis`.
4. `grant-flow-auditor`, `tesis.py check`, `revisor` y aprobación del usuario.

### Fase T9 [GT11] Preliminares

1. Pedile al usuario los datos de las portadas UNAL y completá
   `redaccion/datos_proyecto.tex`: títulos en inglés y en español, título
   académico, director, codirector, línea, grupo, facultad, departamento, sede y
   fechas. En la final, pedile también la dedicatoria y los agradecimientos si
   los quiere.
2. `redactor`: `50_abstract.tex`, `48_resumen.tex` (en español, con
   `estilo-natural-es`), `65_symbols.tex` y, si el usuario los dio,
   `46_dedication.tex` y `47_acknowledgements.tex`.
   También `65_ai_declaration.tex` (§8). Mostrale al usuario las frases que hablan de él y
   de sus directores: solo ellos las confirman.
3. `grant-flow-auditor` (el Resumen, con `estilo-natural-es`), `revisor`.

### Fase T10 [GT12] Auditoría final

1. `python3 scripts/estilo_en.py audit <RUN_ROOT> --all` y `revisor-redundancia`
   sobre el reporte.
2. `python3 scripts/estilo_en.py consistency <RUN_ROOT>`: siglas fuera de
   lugar, ortografía mezclada y términos escritos de dos formas, leídos en el
   orden del libro y con la lista de `65_symbols.tex`. Si deja hallazgos en
   `artefactos/estilo/consistencia.md`, `grant-flow-auditor` los corrige
   capítulo por capítulo, sin tocar los capítulos de papers salvo para unificar
   un término, y `estilo_en.py verify` confirma que no se movió ningún dato.
3. Lectura, con la skill `lectura-tesis`: `tesis.py check` avisa de apartados muy cortos,
   encabezados seguidos, títulos dentro de párrafos, remisiones al propio apartado y
   medidas sin explicar. `redactor` une y conecta; `tesis.py comparar <RUN_ROOT> <copia>`
   confirma que no se perdió ninguna cifra, cita ni etiqueta.
4. `python3 scripts/check_run.py <RUN_ROOT> --final` sin errores.
5. `./build.sh` en `redaccion/` y revisión del PDF: referencias sin resolver,
   tablas desbordadas, figuras ilegibles, páginas en blanco, encabezados que se
   enciman y capítulos que dejan dos o tres líneas solas en su última página. Se mira
   el PDF como imágenes, no solo el registro de LaTeX.
6. Juez final, `/propuesta-juez-final`, sobre el texto ya pulido. El dispatcher
   comprueba cada hallazgo contra el archivo o el paper antes de corregirlo; lo que
   no se confirma se deja escrito con su motivo. Las correcciones pasan por los
   pasos 1 a 5 y una segunda ronda juzga si quedaron resueltas. Con dos rondas basta;
   una tercera solo si sigue abierta una revisión `mayor`.
7. `revisor` con la guía completa y aprobación del usuario: `next_step: done`.

## Comandos asesores en este flujo

- `/propuesta-reconstruir` rearma la tesis desde un borrador. Usa la etapa
  `borrador` de `juez-avance` para medir la mejora.
- `/propuesta-juez-final` es el juez final de la tesis, en las dos modalidades.
- `/propuesta-presentacion` construye la sustentación en HTML desde el manuscrito.

`/propuesta-juez`, `/propuesta-novedad`, `/propuesta-convocatorias` y las demás
etapas de `/propuesta-juez-avance` evalúan propuestas de financiación. En una
corrida de tesis decilo y no los despaches.

---
description: "Reconstruye la propuesta desde un borrador de insumos/draft: acuerda el tipo (IA aplicada, regalías o tesis), la reconstruye con citas, la juzga y propone el plan de mejora (GPlan); con `aplicar` lo ejecuta y con `carta` responde a los jurados."
argument-hint: "[aplicar | carta] [indicaciones opcionales]"
---

**Scope.** Primer tramo de la reconstrucción desde un borrador base, al estilo
del tipo `restructured-draft` de papersmith. Lee el borrador, estima el tipo de
propuesta según los flujos de Morfeo y lo acuerda con el operador; luego el
`investigador` reconstruye el árbol de problemas, los objetivos, las hipótesis y
el mapa del borrador a las secciones del tipo, y `scripts/reconstruccion.py` solo
acepta lo que cita el borrador textualmente o queda nombrado como no claro.
Después `juez-avance` puntúa el borrador (etapa `borrador`), las evaluaciones
de jurados externos se parten en observaciones citadas si existen, y el plan
de mejora junta todo con las secciones que faltan; el operador lo aprueba en la
compuerta GPlan. Nunca escribe `redaccion/` ni cambia el flujo del proyecto.

# /propuesta-reconstruir: reconstruir la propuesta desde un borrador

Entrada (indicaciones opcionales del operador, por ejemplo «el borrador es la
versión que evaluaron los jurados»):

$ARGUMENTS

Si la primera palabra de la entrada es `aplicar`, saltá directo al paso 8: el
plan ya está aprobado y toca ejecutarlo. Si es `carta`, saltá al paso 9. El
resto de la entrada son indicaciones para ese paso.

## 1. Resolver la corrida y el borrador

1. Leé `proposals/.current-run`. Si no existe o está vacío, decí que no hay
   corrida activa y sugerí `/propuesta-init <idea>`. Detenete.
2. `RUN_ROOT` es `proposals/<run-id>/`. El borrador base va en
   `<RUN_ROOT>/insumos/draft/` (PDF, DOCX, TEX, MD o TXT); si la carpeta no
   existe, sugerí `/propuesta-insumos` y detenete.
3. Corré `python3 scripts/reconstruccion.py extraer <RUN_ROOT>`.
   - `BORRADOR_AUSENTE`: pedí al operador que deje el borrador en
     `insumos/draft/` y detenete.
   - `BORRADOR_AMBIGUO`: preguntá cuál de los archivos listados es el borrador
     base y repetí con `--archivo <ruta>`.
   - `HERRAMIENTA_AUSENTE`, `EXTRACCION_FALLIDA` o `EXTRACCION_VACIA`: mostrá el
     mensaje tal cual y detenete.

## 2. Estimar y acordar el tipo de propuesta

1. Corré `python3 scripts/reconstruccion.py tipo <RUN_ROOT>`. Mostrá el tipo
   sugerido, la confianza, el puntaje de cada tipo y las señales que más
   pesaron (están en `artefactos/reconstruccion/tipo.json`).
2. Preguntá al operador qué tipo acuerda: investigación aplicada en IA
   (`base`), regalías (`sgr`) o tesis de posgrado (`tesis`). La sugerencia va
   primero, pero el operador decide; no acuerdes por él.
3. Corré `python3 scripts/reconstruccion.py acordar <RUN_ROOT> --tipo <tipo>`.
   Si la salida trae `advertencia`, el tipo acordado no es el flujo del
   proyecto: mostrala tal cual, con el comando `morfeo init` que propone, y
   detenete. Morfeo no cambia el flujo de un proyecto.

## 3. Reconstruir

1. Corré `python3 scripts/reconstruccion.py paquete <RUN_ROOT>`.
2. Despachá con `subagent_run` al agente `investigador` con `MODE=reconstruccion`,
   `RUN_ROOT` absoluto, `LANG=<es|en>` (`python3 scripts/language.py run
   <RUN_ROOT>`) y las indicaciones de la entrada (sección «Modo
   reconstrucción» del agente). El agente lee el paquete, escribe
   `artefactos/reconstruccion/reconstruccion_borrador.json` y corre
   `python3 scripts/reconstruccion.py registrar <RUN_ROOT>` hasta que sale con
   0. Si devuelve problemas después de sus reintentos, mostralos tal cual y
   detenete.

## 4. Mostrar el resultado

Leé `artefactos/reconstruccion/reconstruccion.json` (no la respuesta del
agente) y mostrá:

- el problema central, las causas y los efectos, cada uno con su cita;
- el objetivo general, los objetivos específicos y las hipótesis, con la causa
  que atiende cada uno;
- las secciones del tipo agrupadas en presentes, parciales y ausentes, con la
  nota de cada parcial;
- las áreas no claras, con su razón.

## 5. Juzgar el borrador

Despachá con `subagent_run` al agente `juez-avance` con `RUN_ROOT` absoluto, la etapa
`borrador` y `LANG`. El agente lee el borrador, el tipo y la reconstrucción,
escribe `artefactos/juez/avance_borrador_borrador.json` y corre
`python3 scripts/juez_avance.py registrar <RUN_ROOT> --etapa borrador` hasta que
sale con 0: cada fortaleza cita el borrador y cada debilidad nombra la sección
del tipo que toca. Leé `artefactos/juez/avance_borrador.json` y mostrá el
puntaje, el veredicto, las fortalezas, las debilidades con su acción y las
alertas.

## 6. Evaluaciones de jurados externos (si existen)

Si `<RUN_ROOT>/insumos/evaluaciones/` no tiene conceptos, decilo en una línea y
seguí al paso 7. Los conceptos van en `insumos/evaluaciones/ronda-N/<jurado>/`,
una carpeta por jurado (`/propuesta-insumos` crea la zona).

1. Corré `python3 scripts/evaluaciones.py extraer <RUN_ROOT>` (la ronda más
   reciente). `JURADO_SIN_CARPETA` o `JURADO_INVALIDO`: mostrá el mensaje,
   pedí al operador que ordene las carpetas y detenete.
2. Corré `python3 scripts/evaluaciones.py paquete <RUN_ROOT>` y despachá con
   `subagent_run` al agente `insumos-observador` con `MODE=evaluaciones`, `RUN_ROOT`
   absoluto, `LANG` y la ronda (sección «Modo evaluaciones» del agente). El
   agente escribe las observaciones de cada jurado, cada una con cita textual
   de su concepto, y corre `python3 scripts/evaluaciones.py registrar
   <RUN_ROOT>` hasta que sale con 0.
3. Mostrá, por jurado, el tono, la síntesis y las observaciones por tipo
   (fondo, forma, pregunta, elogio).

## 7. Plan de mejora y compuerta GPlan

1. Corré `python3 scripts/reconstruccion.py plan <RUN_ROOT>` y, si hubo
   evaluaciones, `python3 scripts/evaluaciones.py plan <RUN_ROOT>`; este suma un
   ítem por observación con la procedencia `jurado:<id>`. El primero suma al plan
   (`artefactos/mejora/plan.json`) un ítem por sección ausente o parcial, por
   área no clara y por debilidad del juez, cada uno con su procedencia
   (`borrador:<sección o área>` o `juez:borrador`), la unidad del pipeline, el
   agente y la sección. Correrlo otra vez no duplica ítems.
2. Mostrá el plan con `python3 scripts/plan_mejora.py estado <RUN_ROOT>`,
   agrupado por unidad del pipeline y con la prioridad de cada ítem.
3. **GPlan.** Preguntá al operador si aprueba el plan, quiere cambiar ítems o
   prefiere detenerse; no apruebes por él. Los cambios se hacen con
   `plan_mejora.py editar <RUN_ROOT> <id> …`, un ítem nuevo con
   `plan_mejora.py agregar` (`--fuente operador`) y uno que no aplica con
   `plan_mejora.py resolver <RUN_ROOT> <id> --estado descartado --respuesta
   "<por qué>"`. Volvé a mostrar el plan después de cada cambio.
4. Con la aprobación, corré `python3 scripts/plan_mejora.py aprobar <RUN_ROOT>`:
   guarda la copia del manuscrito con la que se medirán los cambios. Cerrá
   diciendo que el plan se ejecuta con `/propuesta-reconstruir aplicar`.

## 8. Aplicar el plan aprobado (`/propuesta-reconstruir aplicar`)

1. Corré `python3 scripts/plan_mejora.py lote <RUN_ROOT>`. `PLAN_NO_APROBADO`:
   el plan pasa antes por la compuerta GPlan (paso 7); detenete. La salida
   agrupa los ítems abiertos por unidad del pipeline, en el orden en que el
   pipeline escribe las secciones; los ítems sin unidad van al final.
2. Para cada lote con unidad, en ese orden, corré la receta de la unidad como
   lo hace `/propuesta-continuar` (su bloque **Fase …** en el fragmento que
   indica la tabla de `propuesta-continuar.md`, o en `_tesis-steps.md` en el
   flujo tesis), con estas diferencias:
   - en el prompt de cada Task que redacta, bajo `## ÍTEMS DEL PLAN DE MEJORA`,
     van los ítems del lote tal cual (id, procedencia y texto) y, para los de
     procedencia `jurado:<id>`, la `cita` del jurado que sale de
     `artefactos/evaluaciones/ronda-N/observaciones.json`;
   - el borrador base (`artefactos/reconstruccion/borrador.txt`) y su
     reconstrucción (`reconstruccion.json`) son fuentes de la unidad: lo que el
     borrador ya dice bien se conserva, y nada se inventa;
   - el agente toca solo las secciones del lote;
   - la unidad no cambia `next_step` ni el `## Control de ejecución`, y su
     compuerta no se ofrece al operador: la revisión es la del punto 3.
3. Revisiones y depuración del lote, en este orden y sobre las secciones que
   cambiaron: `grant-flow-auditor` con las skills de estilo y de depuración de
   redundancias del idioma (`revisor-estilo-sgr` en el flujo SGR) y después
   `revisor`, con los ítems del lote como criterio adicional. Con FAIL, una
   corrección del agente de la unidad y una segunda revisión; si sigue en FAIL,
   los ítems quedan abiertos y lo reportás.
4. Cerrá cada ítem del lote con `python3 scripts/plan_mejora.py resolver
   <RUN_ROOT> <id> --estado aplicado --respuesta "<respuesta>" --ver "<número>:
   <qué se ve ahí>" --cita "<texto nuevo>"`. La respuesta, en el idioma de la corrida y con la skill de estilo,
   dice qué cambió y en qué sección; es el cuerpo de la carta a los jurados.
   `--ver`, repetible, da el número impreso de cada sección, subsección o
   capítulo donde se ve el cambio y, en pocas palabras, qué encuentra ahí el
   jurado (`4.2.3: la tabla de mecanismos`): la sección principal primero y
   todas las que tocó el cambio. `--cita` copia uno o dos pasajes nuevos de la
   sección tal como quedaron; el script los verifica contra el manuscrito como
   prueba de que se escribieron y la carta no los imprime. Un ítem que el agente juzgó
   improcedente va como `descartado` con su razón; uno que necesita datos del
   equipo, como `aplazado`.
5. Los ítems sin unidad (generales o de `usuario`) se muestran al operador: él
   decide si los aplica una unidad concreta (`plan_mejora.py editar <id>
   --unidad …`, y se repite el punto 2), si los responde como `aplazado` o
   `descartado`, o si aporta el dato que falta.
6. Con los lotes cerrados, compilá (`/compilar-pdf`), corré `python3
   scripts/check_run.py <RUN_ROOT>` y mostrá `python3 scripts/plan_mejora.py
   cambios <RUN_ROOT>`.
7. Volvé a juzgar la propuesta: en los flujos `base` y `tesis`, `juez-avance`
   con la etapa `final` (`/propuesta-juez-avance final`); en el SGR, `juez-sgr`
   (`/propuesta-juez`). Mostrá el puntaje nuevo junto al del borrador
   (`artefactos/juez/avance_borrador.json`) y los ítems que quedaron abiertos o
   aplazados. Para otra vuelta, `plan_mejora.py nueva-ronda` traslada esos
   ítems y el ciclo sigue desde el paso 7.

## 9. Carta de respuesta a los jurados (`/propuesta-reconstruir carta`)

Solo cuando hubo evaluaciones de jurados externos (paso 6).

1. Compilá el manuscrito (`/compilar-pdf`): la carta toma de
   `redaccion/main.toc` el título y la página de cada sección. Después corré
   `python3 scripts/carta_respuesta.py paquete <RUN_ROOT>`.
   `PUNTOS_ABIERTOS`: la carta responde cada punto, así que esos ítems se
   aplican (paso 8) o se responden como `aplazado` o `descartado` antes;
   mostrá la lista y detenete. `PUNTO_SIN_ITEM`: falta `evaluaciones.py plan`.
2. Despachá con `subagent_run` al agente `redactor` con `MODE=carta`, `RUN_ROOT`
   absoluto, `LANG` y la ronda (sección «Modo carta» del agente). Escribe solo
   el agradecimiento, la aclaración general de los cambios transversales y el
   agradecimiento a cada jurado según su tono, y corre `python3
   scripts/carta_respuesta.py armar <RUN_ROOT>` hasta que sale con 0.
3. `armar` deja la carta en `redaccion/respuesta/ronda-N/carta.tex`, con esta
   estructura: título con la propuesta y la lista de evaluadores;
   agradecimiento con la nota de que los cambios están resaltados en azul;
   aclaración general; y, en una página por jurado, su agradecimiento y cada
   punto con las palabras textuales del jurado, la respuesta del plan y, en
   «Dónde ver los cambios», las secciones a las que debe ir, con título, página
   y qué ve en cada una. La carta **nunca** reproduce frases sueltas del
   manuscrito: fuera de contexto no dicen el cambio. `sin_ubicacion` lista los
   puntos aplicados sin sección; revisá que solo sean agradecimientos y, si no,
   volvé a cerrar el ítem con `--ver`. `SECCION_DESCONOCIDA`: el número no está
   en el manuscrito compilado; corregilo con `resolver`. También deja la copia de las secciones con cada
   párrafo nuevo en azul y `redaccion/main_cambios.tex`, que la compila.
4. Compilá las dos: `latexmk -pdf carta.tex` dentro de
   `redaccion/respuesta/ronda-N/` (con `bibtex` si la carta cita) y `latexmk
   -pdf main_cambios.tex` dentro de `redaccion/`. Si la salida de `armar` trae
   archivos en `sin_resaltar`, decilo: tienen párrafos nuevos con tablas,
   entornos o etiquetas que no se pintan de azul y el operador los revisa a
   mano.

## Qué nunca hace este comando

- Hasta la compuerta GPlan no escribe `redaccion/`: la reconstrucción vive en
  `artefactos/reconstruccion/`. Solo `aplicar` escribe, y solo las secciones de
  cada lote del plan aprobado.
- No cambia el flujo del proyecto, no toca `next_step` ni el `## Control de
  ejecución` de `artefactos/estado_propuesta.md` y no aprueba compuertas.
- No acuerda el tipo ni aprueba el plan por el operador.
- El agente nunca escribe `reconstruccion.json` a mano: solo el script lo
  registra, después de verificar cada cita contra el borrador.

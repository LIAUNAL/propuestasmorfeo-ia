---
description: "Reconstruye la propuesta desde un borrador de insumos/draft: acuerda el tipo (IA aplicada, regalías o tesis), arma árbol, objetivos e hipótesis con cita del borrador, lo juzga y propone el plan de mejora (compuerta GPlan)."
argument-hint: "[indicaciones opcionales]"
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
   guarda la copia del manuscrito con la que se medirán los cambios. Aplicar el
   plan, con revisiones y depuración, y la carta de respuesta llegan en otra
   tarea.

## Qué nunca hace este comando

- No escribe ni reescribe `redaccion/`: la reconstrucción vive en
  `artefactos/reconstruccion/`.
- No cambia el flujo del proyecto, no toca `next_step` ni el `## Control de
  ejecución` de `artefactos/estado_propuesta.md` y no aprueba compuertas.
- No acuerda el tipo ni aprueba el plan por el operador.
- El agente nunca escribe `reconstruccion.json` a mano: solo el script lo
  registra, después de verificar cada cita contra el borrador.

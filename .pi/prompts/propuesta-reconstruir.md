---
description: "Reconstruye la propuesta desde un borrador base de insumos/draft: estima el tipo (IA aplicada, regalías o tesis), lo acuerda con el operador y arma árbol, objetivos, hipótesis y mapa de secciones, todo con cita del borrador."
argument-hint: "[indicaciones opcionales]"
---

**Scope.** Primer tramo de la reconstrucción desde un borrador base, al estilo
del tipo `restructured-draft` de papersmith. Lee el borrador, estima el tipo de
propuesta según los flujos de Morfeo y lo acuerda con el operador; luego el
`investigador` reconstruye el árbol de problemas, los objetivos, las hipótesis y
el mapa del borrador a las secciones del tipo, y `scripts/reconstruccion.py` solo
acepta lo que cita el borrador textualmente o queda nombrado como no claro.
Nunca escribe `redaccion/` ni cambia el flujo del proyecto.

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

Cerrá con lo que falta para que el borrador cumpla la estructura del tipo: las
secciones ausentes o parciales y las áreas no claras son el punto de partida
del plan de mejora (`scripts/plan_mejora.py`).

## Qué nunca hace este comando

- No escribe ni reescribe `redaccion/`: la reconstrucción vive en
  `artefactos/reconstruccion/`.
- No cambia el flujo del proyecto, no toca `next_step` ni el `## Control de
  ejecución` de `artefactos/estado_propuesta.md` y no aprueba compuertas.
- No acuerda el tipo por el operador.
- El agente nunca escribe `reconstruccion.json` a mano: solo el script lo
  registra, después de verificar cada cita contra el borrador.

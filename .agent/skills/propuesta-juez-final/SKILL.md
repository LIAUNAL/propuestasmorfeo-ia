---
name: propuesta-juez-final
description: "\"Juez final de la propuesta o tesis activa (flujos base y tesis): califica por criterios con citas textuales, deriva puntaje y veredicto y deja las revisiones. Es asesor y no cambia el veredicto del revisor.\""
---

**Scope.** Juez final de la corrida activa en los flujos `base` y `tesis` (propuesta o final). Es asesor y no cambia el veredicto del revisor.

# /propuesta-juez-final: juez final del documento

Califica el documento completo con la rúbrica de su tipo
(`scripts/rubricas_final/`), elegida por el flujo y la modalidad. Cada corrida
es una ronda nueva de `artefactos/juez/final.json`.

## 1. Resolver la corrida y el flujo

1. Leé `proposals/.current-run`. Si no existe o está vacío, decí que no hay
   corrida activa y sugerí `/propuesta-init <idea>`. Detenete.
2. `RUN_ROOT` es `proposals/<run-id>/`. El flujo es `"flujo"` de
   `.morfeo/config.json` o `.marco/config.json` (sin clave, `base`).
3. En el flujo SGR informá que el juez final es `/propuesta-juez`, con la
   rúbrica de la convocatoria, y detenete sin despachar nada.

## 2. Preparar y despachar

1. Corré `python3 scripts/juez_final.py preparar <RUN_ROOT>`. Con un código
   distinto de cero, mostrá el error y detenete. Si avisa que no hay decisiones
   del operador, anotá las que consten en la conversación en
   `artefactos/estado_propuesta.md` y volvé a prepararlo.
2. Despachá con `Task` al agente `juez-final`, con `RUN_ROOT` absoluto y
   `LANG=<es|en>` (`python3 scripts/language.py run <RUN_ROOT>`) en el prompt.

## 3. Mostrar la ronda

Leé `python3 scripts/juez_final.py estado <RUN_ROOT> --json` (no la respuesta
del agente) y mostrá puntaje, veredicto, ronda y fecha, los criterios con su
nivel, los errores, las preguntas, las revisiones, lo que difiere del plan y,
desde la ronda 2, el seguimiento. El tablero (`morfeo ui`) muestra lo mismo en
el pliegue «Juez final» de «Previsualización PDF».

## Cómo iterar

Antes de despachar una corrección, comprobá el hallazgo contra el archivo o la
fuente: el juez también se equivoca. Lo que no se confirma queda escrito con su
motivo; si lo cierra una decisión del operador, anotala en
`artefactos/estado_propuesta.md` y el juez la dará por `descartada`. Cada revisión va al agente que nombra (`usuario` significa que falta un
dato del equipo). Después `grant-flow-auditor` audita las secciones editadas y se
pide una ronda nueva, que juzga cada revisión de la anterior.

## Qué nunca hace este comando

- No cambia el VEREDICTO PASS/FAIL del `revisor` ni aprueba compuertas.
- No modifica `next_step` ni el `## Control de ejecución`.
- No edita secciones: solo el juez escribe su borrador y el script registra la
  ronda.

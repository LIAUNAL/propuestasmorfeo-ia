---
description: "Presentación HTML de sustentación de la corrida activa, tipo tesis de posgrado: el redactor escribe las diapositivas desde el manuscrito y scripts/presentacion.py las valida y construye. Es asesor y no edita secciones."
argument-hint: "[automatica] [indicaciones opcionales]"
---

**Scope.** Presentación de sustentación de la propuesta o tesis activa, con la estructura de una defensa de posgrado: motivación, problema, estado del arte, objetivos, aportes, datos, un bloque por objetivo, resultados, productos, conclusiones y referencias. El redactor escribe las diapositivas desde el manuscrito; scripts/presentacion.py las valida y construye un HTML que abre sin conexión. No edita secciones.

# /propuesta-presentacion: presentación tipo tesis de posgrado

Construye `redaccion/presentacion/presentacion.html` para la corrida activa. El
archivo lleva dentro las figuras, los logos y MathJax, así que se copia y se
proyecta sin servidor. Funciona en los flujos `base`, `sgr` y `tesis` (con sus dos
modalidades) y en el idioma de la corrida.

Entrada:

$ARGUMENTS

Con `automatica`, salta al paso 3: el script arma un borrador con oraciones
literales del manuscrito, sin despachar agentes. Cualquier otro texto son
indicaciones para el redactor, por ejemplo «20 minutos» o «más detalle en el
objetivo 2».

## 1. Resolver la corrida

1. Lee `proposals/.current-run`. Si no existe o está vacío, informa que no hay
   corrida activa, sugiere `/propuesta-init <idea>` y termina.
2. `RUN_ROOT` es `proposals/<run-id>/`.
3. Corre `python3 scripts/presentacion.py borrador <RUN_ROOT>`. Si avisa que el
   borrador ya existe, hay una redacción sin terminar: sigue con ese archivo. Usa
   `--forzar` solo si el operador pide empezar de cero, porque lo sobrescribe. Si
   sale con 1, muestra los motivos y termina.

## 2. Redactar

Despacha con `subagent_run` al agente `redactor` con `MODE=presentacion`, `RUN_ROOT`
absoluto, `LANG=<es|en>` (`python3 scripts/language.py run <RUN_ROOT>`) y las
indicaciones de la entrada (sección «Modo presentación» del agente). El agente
edita `artefactos/presentacion/borrador.json` y corre
`python3 scripts/presentacion.py registrar <RUN_ROOT>` hasta que sale con 0. El
script rechaza citas que no están en `refs.bib`, ecuaciones que no son literales
del manuscrito, cifras ajenas a él y módulos u objetivos sin diapositiva. Si el
agente devuelve errores después de sus reintentos, muéstralos tal cual y termina.

## 3. Construir y mostrar

1. Corre `python3 scripts/presentacion.py construir <RUN_ROOT>`.
2. Informa el número de diapositivas, el estado (`redactada`, `desactualizada` o
   `borrador`) y la ruta del HTML.
3. Recuerda cómo verla: el botón «Presentación tesis» del visor PDF del tablero
   (`morfeo ui`), o el archivo en cualquier navegador. Se avanza con las flechas;
   `F` activa la pantalla completa de la diapositiva.

## Qué nunca hace este comando

- No edita `redaccion/sections/` ni `refs.bib`: si una diapositiva muestra un
  vacío, el cambio se hace en la sección.
- No inventa resultados: un módulo sin fuente en el manuscrito se omite.
- No cambia el VEREDICTO del `revisor`, no aprueba compuertas y no modifica
  `next_step`.
- El agente nunca escribe `presentacion.json` ni el HTML a mano: solo el script.

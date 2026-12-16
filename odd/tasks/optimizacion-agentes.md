# Optimización de agentes y skills (método de papersmith 0.88)

Objetivo: menos contexto por sesión y por despacho sin perder reglas. Rama
`feat/optimizacion-agentes`; entrega en un PR (ask-on-risk); runner
`uv run python -m unittest discover -s tests -t .`.

## Specs

- S1. Descripciones de skills, comandos y agentes «trigger-first» de 250 caracteres como
  máximo; el texto largo pasa a un párrafo **Scope** del cuerpo. Fuente:
  papersmith stage A (`4c630c38`).
- S2. Ningún archivo de prompt que un agente lea completo (agentes, skills,
  comandos) supera 51 200 bytes; los que se pasan se parten en referencias por
  fase con un traslado literal (el texto se mueve sin reescribirse y en su lugar
  queda una línea `Section reference:`). Una prueba fija el presupuesto. Fuente:
  papersmith stage C (`tests/test_skill_read_budget.py`).
- S3. Chequeo determinista antes de cada `revisor`: `check_run.py` corre antes
  de despachar la compuerta y el revisor recibe su salida. Fuente: papersmith
  stage B (`write --precheck`).
- S4. Sin fusiones de agentes (papersmith stage D, L3: el costo de renombrar
  supera la ganancia).
- Supuesto: los ports (`.pi/`, `.opencode/`, `.agent/`) y el kit llevan las
  referencias nuevas; se regeneran con `--check`.

## Tasks

| ID | Specs | Ruta | Estado | Commit |
|----|-------|------|--------|--------|
| T1 | S1 | inline | hecho: 17 descripciones a ≤250, texto viejo en **Scope** | d406313 |
| T2 | S2 | inline (sin razón de writer: una unidad, archivos compartidos con T4) | hecho: RED 3 fallas, GREEN | |
| T3 | S3 | inline | hecho: RED 1 error, GREEN | |
| T4 | S1-S4 | inline: ports, kit, docs, suite | hecho: 2123 pruebas OK, ports y kit `--check` | |

## Log

- L1 (2026-12-15, usuario): «dale, haz la optimización de agentes y skills».
  Contexto, propuesta aceptada en el turno anterior: «recortar las descripciones
  de las skills; partir `investigador` (844 líneas) y `bibliografo-propuesta`
  (584) en referencias por fase; correr `check_run.py` antes de cada `revisor`»,
  sin fusionar agentes.
- L2: medición inicial. `propuesta.md` pesa 160 265 bytes,
  `investigador.md` 52 249 y `bibliografo-propuesta.md` 35 130. Las
  descripciones más largas son las de `estilo-natural-en` (570 caracteres),
  `estilo-natural-es` (523), `estilo-sgr` (415) y `traductor` (405).
- L3: mapa del explorador.
  - `propuesta.md` (160 KB) solo se carga entero con `/propuesta`;
    `/propuesta-continuar` ya lo lee por rangos (`propuesta-continuar.md:17-26`,
    regla fijada por `tests/test_token_budget.py:38-40`). Partirlo rompería ~10
    pruebas que fijan el orden de los bloques `Fase` y las sustituciones de los
    tres generadores. Decisión: queda exento del presupuesto, con el motivo en
    la prueba; es candidato a una rama propia.
  - Un agente no se lee con `Read`: su cuerpo es el system prompt de cada
    despacho. El ahorro real de partir `investigador.md` es que las siete
    secciones «SGR flow only» (~15 KB) y el «Modo novedad» (~2,8 KB) dejan de
    viajar en cada despacho del flujo base.
  - Las referencias van a `referencias/` en la raíz del marco, no bajo
    `.claude/`: el lint de deriva de los generadores rechaza `.claude/` en los
    ports y `gen-antigravity` reescribe `.claude/agents/` a una ruta que no
    genera. Como `guiaProyectosIA_Agente_Regalias.md`, se listan en el kit.
  - `bibliografo-propuesta.md` (35 KB) ya cabe en el presupuesto: no se parte.
  - S3 ya se cumple: «Reglas de gate» (`propuesta.md:2351-2359`) manda correr
    `check_run.py` antes de cada `revisor` y `revisor.md:126-131` espera su
    salida; `/propuesta-continuar` siempre lee esa sección. Solo falta la línea
    explícita en la receta del paso a paso.
- L4: T2. Las siete secciones SGR y el modo novedad de `investigador.md` pasan
  textuales a `referencias/investigador-sgr.md` y
  `referencias/investigador-novedad.md`; el agente baja de 52 249 a 37 098
  bytes y conserva cada encabezado con «SGR flow only.» y su puntero. Chequeo
  de contención: 0 líneas movidas faltan en las referencias. Las pruebas de
  contenido SGR leen ahora la referencia; el kit lista los dos archivos.
  `tests/test_prompt_budget.py` fija presupuesto, descripciones, punteros y la
  salida de los procedimientos.
- L5: T3. `propuesta-continuar.md` gana «Antes del `revisor`»: `check_run.py`
  (o `tesis.py check`) antes de cada compuerta, con la regla de «Reglas de
  gate».
- L6: T4. La suite marcó `AGENTS.md` sobre su tope de 24 000 caracteres
  (`tests/test_token_budget.py`); el párrafo del presupuesto pasó a
  `docs/operacion-pipeline.md` y `AGENTS.md` solo suma `referencias/` a la
  regla 7. Suite completa: 2123 pruebas OK (14 omitidas); ports y kit
  `--check` limpios. Risk: item 3 descartado, porque el cambio no quita ni
  renombra flags ni formatos; las descripciones son texto de listado.
- L7 (2026-12-16): «dale, parte propuesta.md en otra rama». Rama
  `refactor/partir-propuesta`. `propuesta.md` (160 265 B) queda en 42 393 B
  con las secciones comunes y un índice `## Pipeline`; los bloques **Fase …**
  pasan sin cambios a `_propuesta-fases-0.md` (12 675 B), `-1` (38 179 B),
  `-2-5` (26 682 B) y `-6-7` (36 447 B), y el bucle de figuras a
  `_propuesta-figuras.md` (6 868 B), todos en `.claude/commands/` para que los
  tres generadores los porten con sus sustituciones (`Task`, rutas). Chequeo
  de contenido: 0 líneas del original perdidas o fuera de orden.
  `/propuesta-continuar` nombra el fragmento de cada unidad;
  `tests/pipeline_text.py` rearma el texto para las pruebas que fijan el orden
  de los bloques. `test_prompt_budget.py` ya no exime a `propuesta.md` (RED
  sobre la base: 3 fallas). Suite completa: 2126 pruebas OK (1 omitida); ports
  y kit `--check` limpios.

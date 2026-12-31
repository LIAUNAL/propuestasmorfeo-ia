# Diagramas de flujo de Morfeo IA

La pestaña «Flujo general» del tablero muestra uno de estos dos diagramas según el flujo del proyecto. Ambos son HTML autónomos y navegables; al pulsar una caja se lee su propósito en dos líneas.

Los diagramas muestran el flujo completo; la [guía interactiva](https://liaunal.github.io/propuestasmorfeo-ia/) lo recorre paso a paso, y [Abrir el tablero](https://liaunal.github.io/propuestasmorfeo-ia/#tablero-1) indica dónde aparece esta pestaña.

| Archivo | Flujo | Contenido |
|---|---|---|
| [`morfeo-pipeline-flow.html`](./morfeo-pipeline-flow.html) | `base` y `sgr` | Fases 0 a 7, compuertas G0.5 a G7, compuertas propias del SGR, comandos asesores, tablero y grafos |
| [`morfeo-tesis-flow.html`](./morfeo-tesis-flow.html) | `tesis` | Fases T0 a T10, compuertas GT1 a GT12 y las modalidades propuesta y final |

| Fuente | Función |
|---|---|
| [`flow-kit.mjs`](./flow-kit.mjs) | Piezas comunes: nodos, enlaces, citas al código y render |
| [`morfeo-flow.build.mjs`](./morfeo-flow.build.mjs) y `candidate.json` | Diagrama general y su especificación |
| [`tesis-flow.build.mjs`](./tesis-flow.build.mjs) y `tesis-candidate.json` | Diagrama de la tesis y su especificación |
| [`morfeo-pipeline-flow.png`](./morfeo-pipeline-flow.png) | Captura del diagrama general para el README |

## Regeneración

Requisitos: Node.js y la skill Archify 3.3 o posterior (`~/.claude/skills/archify`); los HTML publicados salen de la 3.5.0.

```bash
node docs/diagrams/morfeo-flow.build.mjs
node docs/diagrams/tesis-flow.build.mjs
```

Cada comando escribe la especificación, dibuja el HTML y lo copia a `src/morfeo/dashboard/static/`, desde donde lo sirve el tablero. Las líneas de código citadas se buscan en el commit `REVISION` de `flow-kit.mjs`; conviene moverlo a un commit ya publicado cuando cambien las fuentes.

Para auditar un diagrama con las compuertas de Archify, incluida la del navegador:

```bash
node ~/.claude/skills/archify/bin/archify.mjs finalize architecture \
  docs/diagrams/tesis-candidate.json /tmp/tesis.html --repo-root . --quality showcase --json
```

Si Archify no encuentra el navegador, `ARCHIFY_CHROME` indica la ruta de Chrome. `tests/test_flow_diagrams.py` comprueba que cada compuerta del tablero esté en su diagrama y que la copia del tablero sea la publicada.

# Morfeo IA flow diagrams

The "Overview" tab of the board shows one of these two diagrams, depending on the project flow. Both are self-contained, navigable HTML pages; click a box to read its purpose in two lines. Each one exists in Spanish and in English, and the board serves the English one when its language is English.

The diagrams show the complete flow; the [interactive guide](https://liaunal.github.io/propuestasmorfeo-ia/) walks through it step by step, and [Open the board](https://liaunal.github.io/propuestasmorfeo-ia/#tablero-1) shows where this tab appears.

| English | Spanish | Flow | Contents |
|---|---|---|---|
| [`morfeo-pipeline-flow.en.html`](./morfeo-pipeline-flow.en.html) | [`morfeo-pipeline-flow.html`](./morfeo-pipeline-flow.html) | `base` and `sgr` | Phases 0 to 7, gates G0.5 to G7, the gates specific to SGR, advisory commands, board and graphs |
| [`morfeo-tesis-flow.en.html`](./morfeo-tesis-flow.en.html) | [`morfeo-tesis-flow.html`](./morfeo-tesis-flow.html) | `tesis` | Phases T0 to T10, gates GT1 to GT12 and the proposal and final modalities |

| Source | Purpose |
|---|---|
| [`flow-kit.mjs`](./flow-kit.mjs) | Shared pieces: nodes, edges, code citations, translation and render |
| [`morfeo-flow.build.mjs`](./morfeo-flow.build.mjs), `candidate.json` and `candidate.en.json` | General diagram and its specifications |
| [`tesis-flow.build.mjs`](./tesis-flow.build.mjs), `tesis-candidate.json` and `tesis-candidate.en.json` | Thesis diagram and its specifications |
| [`locales/en.json`](./locales/en.json) | English text for every visible Spanish text |
| [`morfeo-pipeline-flow.en.png`](./morfeo-pipeline-flow.en.png) and [`morfeo-pipeline-flow.png`](./morfeo-pipeline-flow.png) | Captures of the general diagram, in English and Spanish |

## Rebuilding

Requirements: Node.js and the Archify skill 3.3 or later (`~/.claude/skills/archify`); the published HTML files come from 3.5.0.

```bash
node docs/diagrams/morfeo-flow.build.mjs
node docs/diagrams/tesis-flow.build.mjs
```

Each command builds both languages: it writes the two specifications, draws the two HTML pages and copies them to `src/morfeo/dashboard/static/`, from where the board serves them. The graph is defined only once, in Spanish, in the build script. When you add or change a text, add its entry to `locales/en.json` (the Spanish text is the key; commands, ids, file and agent names map to themselves). The build fails and lists the texts that have no translation. The cited lines of code are looked up in the `REVISION` commit of `flow-kit.mjs`; move it to an already published commit when the sources change.

The PNG captures are not built by these commands. Each one is a 1440x2440 viewport screenshot of the general diagram in the light theme.

To audit a diagram with the Archify gates, including the browser one:

```bash
node ~/.claude/skills/archify/bin/archify.mjs finalize architecture \
  docs/diagrams/tesis-candidate.en.json /tmp/tesis.html --repo-root . --quality showcase --json
```

If Archify cannot find the browser, set `ARCHIFY_CHROME` to the path of Chrome. `tests/test_flow_diagrams.py` checks that every gate of the board is in its diagram in both languages, that the board copies are the published ones and that the English pages carry no Spanish characters.

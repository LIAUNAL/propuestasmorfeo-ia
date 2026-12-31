# `morfeo` command-line reference

`morfeo` creates, updates, checks, compiles, displays and shares proposal
projects. `marco` is an alias: it runs the same program with the same commands
and options. The writing does not happen here but in the assistant's
`/propuesta-*` commands (see [`usage-modes.md`](usage-modes.md)).

The interactive guide shows these commands in use: [install Morfeo](https://liaunal.github.io/propuestasmorfeo-ia/#instalar-1),
[create the project](https://liaunal.github.io/propuestasmorfeo-ia/#proyecto-1) and [practice in a simulated terminal](https://liaunal.github.io/propuestasmorfeo-ia/#practica).

---

## 1. Installation

Morfeo needs Python 3.11 or later and has no mandatory dependencies.

```bash
pipx install propuestasmorfeo-ia      # recommended: isolated environment
pip install propuestasmorfeo-ia       # alternative

morfeo --version
```

To update it, run `pipx upgrade propuestasmorfeo-ia` (or `pip install -U
propuestasmorfeo-ia`) and then `morfeo upgrade` inside each project. If the
terminal cannot find `morfeo`, run `pipx ensurepath` and open the terminal again.

LaTeX, Pandoc and the MCP servers are installed separately; the list is in
[`REQUIREMENTS.md`](../REQUIREMENTS.md).

If you develop the framework, install the cloned repository in editable mode:

```bash
pipx install -e .
```

---

## 2. Commands

| Command | What it does |
|---|---|
| `init` | Create a project |
| `upgrade` | Bring a project to the installed version |
| `status` | Show the active run, what is missing and the next command |
| `audit` | Check that the framework files have not changed |
| `compile` | Compile the run to PDF or Word |
| `ui` | Open the board |
| `config` | Read or change the writing language |
| `export` | Package a run or the project |
| `import` | Open a package on another computer |

All of them except `import` use the current directory if you give no other.

**Exit codes:**

| Code | Meaning |
|--------|-------------|
| 0 | Finished successfully |
| 1 | `audit` found differences, or the execution was interrupted |
| 2 | Invalid argument, or the directory is not a Morfeo project |
| 4 | The package kit was not found |

`compile` returns the exit code of `build.sh`.

### 2.1 `morfeo init` — Create a project

```
morfeo init [dir] [--title TITLE] [--flujo base|sgr|tesis] [--sgr]
            [--modalidad propuesta|final] [--lang es|en] [--tools TOOLS]
            [--preset claude|gpt|opencode-go] [--force]
```

| Option | Default | Effect |
|--------|-------------------|--------|
| `--title` | none | Initial title; it appears in the project's `README.md`. |
| `--flujo` | `base` | The flow: `base` (applied research), `sgr` (Colombia's General Royalties System, SGR) or `tesis` (graduate thesis, in English). |
| `--sgr` | off | Same as `--flujo sgr`. With any other `--flujo` value, it ends with an error. |
| `--modalidad` | `propuesta` | Only with `--flujo tesis`: `propuesta` (thesis proposal: methodology, expected results and schedule) or `final` (one chapter for each papersmith paper). |
| `--lang` | `es` (`en` for a thesis) | Writing language. The SGR flow accepts only `es` and the thesis flow only `en`. |
| `--tools` | `claude,opencode,pi,antigravity` | Runtimes to prepare (see §5). |
| `--preset` | `claude` | Models of the OpenCode agents: `claude`, `gpt` or `opencode-go` (see §9). |
| `--force` | off | Allows initializing in a directory that has files or in an existing project. |

**What it does:**

1. Requires an empty or new directory. If it is already a Morfeo project, it
   suggests `morfeo upgrade`.
2. Copies the framework files listed in the kit manifest.
3. Writes `.morfeo/` and `.marco/` with the version, the manifest of SHA-256
   checksums and the configuration. `.marco/` is kept for compatibility.
4. Generates the folders of the chosen runtimes.
5. Seeds `idea.md`, `DECISIONS.md` and `journal/README.md` if they are missing,
   and creates an empty `proposals/`.

It creates no run: `/propuesta-init` does that.

```bash
morfeo init ~/propuestas/salud --title "AI for global health"
morfeo init ~/propuestas/regalias --title "AI for agriculture" --sgr
morfeo init ~/tesis/mi-tesis --title "My thesis" --flujo tesis --modalidad propuesta
morfeo init ~/propuestas/en --lang en --tools claude
mkdir nueva && cd nueva && morfeo init
```

**`flujo` key:** its value is `base` (the usual pipeline), `sgr` (General
Royalties System, MGA methodology) or `tesis` (graduate thesis). A project
created before this key existed is treated as `base`. `scripts/init-run.sh`
copies the value to the `flujo` row of each new run's `_run.md`, and
`morfeo status` and the board show it.

**`modalidad` key:** it exists only in thesis projects, with `propuesta` or
`final`. It is the value each run starts with; after that, the one in
`artefactos/tesis/estructura.json` rules, and `python3 scripts/tesis.py
modalidad <RUN_ROOT> final` changes it.

**`lang` key:** this is the project's writing language, `es` (default) or `en`,
and it decides in which language the artifacts, the phases and the manuscript
are written. `morfeo init --lang en` sets it when the project is created and
`morfeo config lang` changes it later (§2.7). The SGR flow accepts only `es`,
because the MGA methodology of Colombia's National Planning Department (DNP) and
its templates are in Spanish: `morfeo init --sgr --lang en` ends with an error.
The thesis flow accepts only `en`, so a thesis project is in English without
asking and `--lang es` ends with an error. Each run keeps the language it was
created with: `scripts/init-run.sh` writes the row `| idioma | en |` in the
`_run.md` of a run in English and no row in a run in Spanish, so a later change
to the project does not mix two languages in the same run.
`python3 scripts/language.py run <RUN_ROOT>` prints the language of a run.

### 2.2 `morfeo upgrade` — Update a project

```
morfeo upgrade [dir]
```

| Option | Effect |
|--------|--------|
| `--force` | Obsolete. It is accepted so that old scripts do not break, and it only shows a warning. |

It replaces the framework files with those of the installed version, regenerates
the runtimes of the `tools` key and writes the new manifest. A framework file
that you edited by hand is overwritten; `morfeo audit` flags it beforehand.

It never touches `proposals/`, `DECISIONS.md`, `journal/` or the configuration
(`.morfeo/config.json` and `.marco/config.json`), nor `idea.md` or the project's
`README.md`, because they are not part of the kit.

To add or remove a runtime, edit the `tools` list in `.morfeo/config.json` and
run `morfeo upgrade`. The folder of a runtime that you remove is not deleted.

### 2.3 `morfeo status` — Show the status

```
morfeo status [dir] [--json]
```

| Option | Effect |
|--------|--------|
| `--json` | Prints the same report as JSON. |

The CLI prints its messages in Spanish. This command shows the version, the
flow, the language and the active run. For the run it gives the counts, the
current unit (the first one without an approved verification), what it is
missing (`Pendiente:`) and the next command (`Siguiente:`). The board shows the
same report in its status panel.

### 2.4 `morfeo audit` — Check integrity

```
morfeo audit [dir] [--json]
```

| Option | Effect |
|--------|--------|
| `--json` | Prints the report as JSON, with the status of each file. |

It compares each framework file with the SHA-256 checksum recorded when it was
installed and lists the modified and missing ones. It does not check the content
of the runs.

### 2.5 `morfeo compile` — Compile the proposal

```
morfeo compile [dir] [--docx] [--run RUN]
```

| Option | Effect |
|--------|--------|
| `--docx` | Exports to Word instead of PDF. |
| `--run RUN` | Compiles that run instead of the active one. |

It runs the `build.sh` of `proposals/<run-id>/redaccion/` and leaves `main.pdf`
or `main.docx` there. `/compilar-pdf` and `/compilar-docx` do the same from the
assistant. The other options of `build.sh` are in §11.

### 2.6 `morfeo ui` — Open the board

```
morfeo ui [<dir>] [--port PORT] [--no-open] [--no-refresh] [--no-terminal]
          [--allowed-host HOST[:PORT]]...
```

| Option | Effect |
|--------|--------|
| `--port PORT` | HTTP port (by default 8080 or the next free one). |
| `--no-open` | Does not open the browser; the two links below are printed anyway. |
| `--no-refresh` | Does not run the board refresh (graphs and status) at startup. |
| `--no-terminal` | Turns off the embedded CLI: it prints no activation link and opens the board without it. |
| `--allowed-host HOST[:PORT]` | Also accepts that `Host` header (repeatable), for example when you forward the port through a tunnel. Without a port, the board's port is used. It does not change the listening address. |

On startup, `morfeo ui` first opens the port and then prints:

```
==> Morfeo Command Center UI activo.
    Abre el tablero: http://127.0.0.1:8080/
    Activa el CLI: http://127.0.0.1:8080/api/terminal/login?token=…
    Presiona Ctrl+C para detener el servidor.
```

These lines say that the UI is running, give the link that opens the board
(`Abre el tablero`) and the link that activates the CLI (`Activa el CLI`), and
tell you to press Ctrl+C to stop the server. It then opens the activation link
(not the bare address) in the browser, so the tab receives the CLI cookie and
the embedded terminal works immediately. If the browser does not open, copy that
link.

**How the browser is opened.** On WSL it uses `wslview` and, if that is missing,
`explorer.exe`, which open the Windows browser. On Linux without `DISPLAY` or
`WAYLAND_DISPLAY` (for example inside `tmux` or Zellij started outside the
desktop) it looks for the user's own displays by their socket
(`$XDG_RUNTIME_DIR/wayland-N` or `/tmp/.X11-unix/X<N>`) and passes that display
to `xdg-open`; a `.lock` file, a regular file or another user's socket do not
count. If it finds none, it never starts a text browser: it only prints the
link. macOS, Windows and Linux with a desktop use the default browser.

The board (`morfeo ui`) listens only on `127.0.0.1` and includes an embedded CLI
(a real terminal of the workspace). Because that terminal gives a shell, the
server protects all its routes:

- **Allowed host.** It answers only to `127.0.0.1:PORT`, `localhost:PORT` and
  `[::1]:PORT`; any other `Host` gets `421` (this prevents *DNS rebinding*).
- **Same origin.** A `POST` or `DELETE` on any route whose `Origin` (or, if it
  is missing, its `Referer`) belongs to another site, or is `null`, gets `403`.
  A browser always sends `Origin` in those requests; a local client with neither
  header (`curl`, the tests) is served as before, except on the CLI routes,
  which require `Origin`.
- **CLI cookie.** The `/api/terminal/*` routes and the `/ws/terminal` WebSocket
  connection require a session cookie (`HttpOnly`, `SameSite=Strict`,
  `Path=/`); the WebSocket connection also requires an `Origin` of the board.
  Without the cookie they answer `401`.

**Where the activation link comes from.** Each start of the server generates an
activation secret that lives only in memory. The link
`http://127.0.0.1:PORT/api/terminal/login?token=…` exchanges it once for the
cookie and redirects to `/`; the secret is never stored in the browser and does
not appear in the access log (it is printed as `token=***`).

**How to activate.** When you open the board without the cookie (an old tab, a
bookmark or a restarted server), a red banner appears:
**"The board's CLI is not activated"**. The **"Activate CLI"** button asks the
server (`POST /api/terminal/activate`, at most once every 10 s) to open the
activation link in the system browser; the secret travels only to that browser,
never to the page. The tab checks every 0.7 s, for up to 45 s, whether it is
authorized; then it removes the banner and opens the CLI session. Activation
happens only with that click, never when the page loads.

- If the board was opened as `localhost` and the server listens on `127.0.0.1`,
  the cookie stays on `127.0.0.1`: the banner says so and links to the correct
  address.
- If the 45 s pass without activation, the banner asks you to open the link that
  `morfeo ui` printed or to try again.

**Missing tools.** If Herdr or a terminal emulator is missing, the embedded CLI
still works: only the external terminal button is disabled (its tooltip says
what is missing) and a notice that you can close appears. Agents whose CLI is
not installed appear disabled with "(not installed)", and the quick commands in
the footer are those of the workspace's `.claude/commands/*.md` (up to 24).

### 2.7 `morfeo config` — Writing language

```
morfeo config lang [es|en] [--dir <dir>]
```

Without a value, it prints the project's writing language (`es` or `en`). With a
value, it writes it to `.morfeo/config.json`, and also to `.marco/config.json`
if it exists, without touching the other keys. The change applies to the runs
created afterwards: existing runs keep the language recorded in their `_run.md`.

| Option | Effect |
|--------|--------|
| `--dir DIR` | Project directory (by default, the current one). |

| Case | Result |
|------|-----------|
| `morfeo config lang` | Prints `es` or `en` |
| `morfeo config lang en` | Switches the project to English (code 0) |
| `morfeo config lang en` in an SGR project | Error (code 2): the SGR flow is written only in Spanish |
| `morfeo config lang es` in a thesis project | Error (code 2): the thesis flow is written only in English |
| `morfeo config lang fr` | Error (code 2): the valid languages are `es` and `en` |
| Outside a Morfeo project | Error (code 2) |

In English, the agents write with the `estilo-natural-en` and
`depuracion-redundancias-en` skills, `scripts/estilo_en.py` gives the style
score, the LaTeX template loads `babel` in English and `scripts/check_run.py`
applies its rules in that language. The board's language is a separate setting,
personal to whoever is looking at it.

### 2.8 `morfeo export` — Package to share

```
morfeo export [dir] [-o OUTPUT] [--run RUN] [--all-runs] [--format tar.gz|zip]
```

| Option | Effect |
|--------|--------|
| `-o`, `--output` | Path of the output file. |
| `--run RUN` | Exports that run instead of the active one. |
| `--all-runs` | Exports all the runs in `proposals/`. |
| `--format` | `tar.gz` (default) or `zip`. |

The package contains the complete run (inputs, artifacts, graphs, LaTeX sources
and PDF) and all the framework files, without the compilation temporaries. If
you edited `.mcp.json`, it is left out, because it may contain keys, and the
command says so. The package contains the original inputs, so check who you send
it to.

### 2.9 `morfeo import` — Open a package

```
morfeo import <file> [dir] [--force]
```

| Option | Effect |
|--------|--------|
| `--force` | Allows writing into a directory that already exists. |

It accepts `.tar.gz` and `.zip`. Without `dir`, it uses the name of the exported
project. It rejects a file with paths that leave the destination directory. If
the package comes from an earlier version, run `morfeo upgrade` after importing.

---

## 3. What a project contains

```
<dir>/
├── .morfeo/                         # Version, SHA-256 manifest and configuration
├── .marco/                          # Copy of the above, for compatibility
├── .claude/                         # Agents, commands and skills (source of truth)
├── .opencode/  .pi/  .agent/        # Generated runtimes, according to --tools
├── .mcp.json                        # MCP servers
├── AGENTS.md                        # Framework playbook
├── guiaProyectosIA_Agente.md        # Guide of the base flow
├── guiaProyectosIA_Agente_Regalias.md  # Supplement for the SGR flow
├── guiaTesis_Agente.md              # Guide of the thesis flow
├── plantilla/  plantilla-tesis/     # LaTeX skeletons
├── referencias/  scripts/  docs/    # Framework material and tools
├── proposals/                       # The runs
│   ├── .current-run                 #   Pointer to the active run
│   ├── registry.md                  #   Local registry
│   └── <run-id>/                    #   insumos/ artefactos/ grafos/ redaccion/
├── idea.md                          # Note with the idea
├── DECISIONS.md                     # Project decisions
├── journal/                         # Work log
├── README.md                        # Project README
└── REQUIREMENTS.md  requirements.txt
```

The registry and the pointer appear with the first run. Each run has four
folders, and every path the agents use is resolved inside it:

| Folder | Content |
|---|---|
| `insumos/` | What you provide: terms of reference (TDR), drafts, papers, ideas and evaluations |
| `artefactos/` | What the pipeline generates that is not LaTeX |
| `grafos/` | Reports and pages of the knowledge graphs |
| `redaccion/` | The LaTeX project, `main.pdf` and `main.docx` |

`proposals/` is in `.gitignore`: no proposal is versioned.

---

## 4. Kit manifest

`scripts/kit-manifest.json` is the authoritative list of what gets installed. A
file that is not in `kit_paths` reaches no project.

| Field | Description |
|-------|-------------|
| `version` | Framework version, the same as the package version |
| `kit_paths` | Files that are installed |
| `preserve_paths` | Paths that `upgrade` never touches |
| `drop_zones` | Zones of `insumos/`: `tdr`, `draft`, `background`, `doc-secciones`, `ideas`, `evaluaciones` |
| `vault_subdirs` | Folders of `artefactos/vault/`: `insumos`, `secciones` |

`init` and `upgrade` save the checksum of each file in `.morfeo/manifest.json`,
and `audit` compares it.

The package carries its own copy of the kit in `src/morfeo/_kit/`. Whoever
modifies the framework regenerates it with `python3 scripts/build-kit.py`; with
`--check`, the script only warns if it is out of date.

---

## 5. Runtimes (`--tools`)

| Value | Effect |
|-------|--------|
| `claude` | Uses `.claude/`, which is always copied because it is the source of truth |
| `opencode` | Generates `.opencode/` with `scripts/gen-opencode.py` |
| `pi` | Generates `.pi/` with `scripts/gen-pi.py` |
| `antigravity` | Generates `.agent/` with `scripts/gen-antigravity.py` |

```bash
morfeo init ~/propuestas/demo --tools claude            # Claude Code only
morfeo init ~/propuestas/demo --tools claude,opencode   # Claude Code and OpenCode
```

---

## 6. Environment variables

| Variable | Use |
|---|---|
| `MORFEO_KIT_ROOT` | Kit folder when the package does not bring its own. `MARCO_KIT_ROOT` is accepted as the previous name |

Morfeo looks for the kit first inside the package, then in that variable and
last in the cloned repository. A normal installation does not need it.

---

## 7. Full walkthrough

```bash
# 1. Create the project and open the board
morfeo init ~/propuestas/mi-propuesta --title "Project title"
cd ~/propuestas/mi-propuesta
morfeo ui

# 2. In another terminal, open the assistant in the same folder
claude          # also: opencode, pi or agy
```

Inside the assistant:

```text
/propuesta-init <idea>     creates and activates proposals/<run-id>/
/propuesta-insumos         prepares the zones of insumos/
/propuesta-analizar        classifies the inputs and adjusts the guide to the TDR
/propuesta-continuar       advances one unit; repeat until it finishes
```

And at the end, from the terminal:

```bash
morfeo compile             # PDF
morfeo compile --docx      # Word
morfeo export -o mi-propuesta.zip --format zip
```

The folder is portable: you can copy it to another computer and continue from
the same point, without reinstalling the kit or fixing paths.

---

## 8. Runtime generators

`init` and `upgrade` run them on their own. You only need to run them by hand
after editing `.claude/`:

```bash
python3 scripts/gen-opencode.py       # writes .opencode/
python3 scripts/gen-pi.py             # writes .pi/
python3 scripts/gen-antigravity.py    # writes .agent/
```

With `--check` they write nothing and warn if the copy is out of date; with
`--root <dir>` they work on another project.

| Code | Meaning |
|--------|-------------|
| 0 | Nothing to report |
| 1 | Incorrect usage |
| 2 | The source or the rules file is missing |
| 3 | The copy is out of date (`--check`) |

---

## 9. Configuration and models

`.morfeo/config.json` stores what was chosen when the project was created:

```json
{
  "version": "x.y.z",
  "lang": "es",
  "preset": "claude",
  "tools": ["antigravity", "claude", "opencode", "pi"],
  "title": "Project title",
  "flujo": "base"
}
```

A thesis project adds `"modalidad"`. `version` is the version it was created
with; the current version is in `.morfeo/version`.

**Models.** Each agent declares its own in the `model:` line of
`.claude/agents/<agent>.md`, and the table is in the README. Claude Code uses
those models and Pi uses those of `scripts/agent-models.json`. In OpenCode,
`--preset` chooses them, according to the level the agent has in Claude:

| Preset | `opus` agents | `sonnet` and `haiku` agents |
|---|---|---|
| `claude` (default) and `gpt` | `openai/gpt-5.6-sol` | `openai/gpt-5.6-terra` |
| `opencode-go` | `opencode-go/glm-5.2` | `opencode-go/glm-5.2` |

`opencode models` shows which ones your account offers. To change the preset in
a project that already exists, edit `preset` in `.morfeo/config.json` and run
`morfeo upgrade`. If you edit `model:` by hand, run the generator of your
runtime; `morfeo upgrade` restores the original value.

---

## 10. Common problems

The CLI prints its messages in Spanish. The first column quotes them as printed.

| Message or symptom | Solution |
|---------|----------|
| `morfeo: command not found` | Install the package with pipx, run `pipx ensurepath` and open another terminal |
| `Directorio de destino no está vacío` (the destination directory is not empty) | Use a new folder, or `--force` if you want to keep what is there |
| `ya es un proyecto Morfeo` (it is already a Morfeo project) | Use `morfeo upgrade` |
| `El directorio no es un proyecto Morfeo válido` (the directory is not a valid Morfeo project) | Go into the project folder or give its path |
| `No hay una corrida activa para compilar` (there is no active run to compile) | Create one with `/propuesta-init` or pass `--run <id>` |
| `Se detectó drift respecto al manifiesto instalado` (drift from the installed manifest was detected) | Someone edited framework files; `morfeo upgrade` restores them |
| "The board's CLI is not activated" | Press "Activate CLI" or open the link that `morfeo ui` printed (§2.6) |
| `DRIFT: ... unmapped pattern` in a generator | Add the missing rule to `scripts/gen-<runtime>.rules.json` |

---

## 11. Compilation tools

`redaccion/build.sh`, inside each run:

```bash
cd proposals/<run-id>/redaccion
./build.sh              # PDF with latexmk
./build.sh --clean      # deletes the auxiliary files and recompiles
./build.sh --clean-only # only deletes the auxiliary files
./build.sh --manual     # pdflatex, bibtex and pdflatex twice
./build.sh --watch      # recompiles on every change
./build.sh --docx       # Word with Pandoc; accepts --csl <file>
```

| Script | Function |
|---|---|
| `redaccion/scripts/figura.py` | Draws, compiles and audits a diagram from its JSON spec |
| `redaccion/scripts/prep_docx.py` | Prepares the LaTeX for Pandoc; `build.sh --docx` calls it |
| `redaccion/scripts/anexos_a_pdf.sh` | Converts the administrative annexes to PDF |
| `scripts/convert_to_word.py` | Converts the proposal to DOCX outside a run |

`scripts/marco_cli.py` is the command line that preceded `morfeo`. It is kept
for the framework tests; new projects are created with `morfeo init`.

---

## 12. Framework tests

```bash
python3 -m unittest discover -s tests -p "test_*.py"   # Python
npm install && npm test                                # board
```

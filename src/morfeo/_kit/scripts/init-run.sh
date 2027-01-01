#!/usr/bin/env bash
# init-run.sh — Scaffold one /propuesta run folder under proposals/<run-id>/.
#
# Everything a run touches lives inside that one folder, split into exactly four
# subfolders so nothing ends up loose at the run root:
#
#   insumos/      user inputs: terms of reference (TDR), papers, base proposals,
#                 reference documents. The only folder the user fills by hand.
#   artefactos/   every artifact the pipeline generates that is not a LaTeX
#                 source: run state, structured inputs, the TDR-adjusted guide,
#                 the phase/gate log, the scoping corpus, and the Obsidian vault
#                 mirror.
#   grafos/       codebase-memory graph reports produced during the writing flow.
#   redaccion/    the LaTeX project: main.tex, sections/, refs.bib, figures and
#                 the built main.pdf / main.docx, plus the build tooling.
#
# Only _run.md sits at the run root, because it describes the folder itself.
#
# redaccion/ is a copy of the repo's plantilla/ skeleton, so its internal
# relative layout (sections/, logos/, templates/, scripts/) is fixed and
# build.sh and scripts/compile_tikz.py work there without modification: both
# resolve the LaTeX project as the parent of their own directory.
#
# Deterministic and idempotent: re-running it on an existing run folder creates
# only what is missing and never truncates an existing file. It writes nothing
# outside proposals/<run-id>/, proposals/.current-run and proposals/registry.md.
#
# Nothing under proposals/ is versioned — not even the registry. The repo holds
# only the framework, so this script bootstraps the whole runs root from scratch
# (directory + registry header) when it is absent. Deleting proposals/ is always
# safe: the next run recreates what it needs.
#
# Usage (from anywhere; the repo root is resolved from this file's location):
#
#   scripts/init-run.sh <run-id> ["idea breve"]   # create/refresh + activate
#   scripts/init-run.sh --print-run-id            # print the active run-id
#   scripts/init-run.sh --no-activate <run-id>    # create without activating
#
# <run-id> must match [a-z0-9-]+ and by convention is <YYYY-MM>-<slug>
# (e.g. 2026-09-siun-alianzas). The active run-id is stored in
# proposals/.current-run, which is what the /propuesta dispatcher reads to
# resolve RUN_ROOT.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUNS_DIR="$REPO_ROOT/proposals"
POINTER="$RUNS_DIR/.current-run"
REGISTRY="$RUNS_DIR/registry.md"
SKELETON="$REPO_ROOT/plantilla"

die() { printf 'error: %s\n' "$1" >&2; exit 1; }

activate=1
run_id=""
idea=""

while [ $# -gt 0 ]; do
  case "$1" in
    --print-run-id)
      [ -f "$POINTER" ] || die "no active run: $POINTER does not exist (run scripts/init-run.sh <run-id>)"
      tr -d '[:space:]' < "$POINTER"
      printf '\n'
      exit 0
      ;;
    --no-activate) activate=0; shift ;;
    -h|--help) sed -n '2,37p' "${BASH_SOURCE[0]}"; exit 0 ;;
    --*) die "unknown option: $1" ;;
    *)
      if [ -z "$run_id" ]; then run_id="$1"; else idea="$1"; fi
      shift
      ;;
  esac
done

[ -n "$run_id" ] || die "missing <run-id> (usage: scripts/init-run.sh <run-id> [\"idea breve\"])"
printf '%s' "$run_id" | grep -Eq '^[a-z0-9-]+$' \
  || die "invalid run-id '$run_id': allowed characters are [a-z0-9-]"

RUN_ROOT="$RUNS_DIR/$run_id"
existed=0
[ -d "$RUN_ROOT" ] && existed=1

# --- the four subfolders --------------------------------------------------
for d in \
  "$RUN_ROOT" \
  "$RUN_ROOT/insumos" \
  "$RUN_ROOT/artefactos" \
  "$RUN_ROOT/artefactos/insumos-cache" \
  "$RUN_ROOT/artefactos/pipeline" \
  "$RUN_ROOT/artefactos/scoping" \
  "$RUN_ROOT/artefactos/scoping/papers" \
  "$RUN_ROOT/artefactos/vault" \
  "$RUN_ROOT/artefactos/vault/secciones" \
  "$RUN_ROOT/artefactos/vault/insumos" \
  "$RUN_ROOT/grafos" \
  "$RUN_ROOT/redaccion" \
  "$RUN_ROOT/redaccion/sections" \
; do
  mkdir -p "$d"
done

# --- project flow ----------------------------------------------------------
# `morfeo init [--sgr]` records the flow ("base" or "sgr") in .morfeo/config.json
# (legacy: .marco/config.json). A missing file, key or python3 means "base", so
# this lookup never fails the script.
read_flujo() {
  local cfg value
  for cfg in "$REPO_ROOT/.morfeo/config.json" "$REPO_ROOT/.marco/config.json"; do
    [ -f "$cfg" ] || continue
    value="$(python3 -c 'import json,sys
try:
    v = json.load(open(sys.argv[1], encoding="utf-8")).get("flujo")
except Exception:
    v = None
print(v if v in ("base", "sgr", "tesis") else "")' "$cfg" 2>/dev/null || true)"
    if [ -n "$value" ]; then
      printf '%s' "$value"
      return 0
    fi
  done
  printf 'base'
}
flujo="$(read_flujo)"

# --- LaTeX skeleton, copied (never symlinked: the run must stay
#     self-contained and readable after the framework moves on) -------------
# main.tex and datos_proyecto.tex are seeded once and never overwritten: the
# run fills them in. logos-opcionales/ (e.g. the UTP logo) stays in the
# framework; a proposal that needs one copies it into redaccion/logos/.
# The thesis flow keeps the same tooling and takes its own LaTeX files (a book,
# already in English) from plantilla-tesis/.
seeded=()
items=(build.sh scripts logos templates main.tex datos_proyecto.tex)
[ "$flujo" = "tesis" ] && items+=(modalidad.tex estilo_diagramas.tex)
for item in "${items[@]}"; do
  src="$SKELETON/$item"
  if [ "$flujo" = "tesis" ] && [ -e "$REPO_ROOT/plantilla-tesis/$item" ]; then
    src="$REPO_ROOT/plantilla-tesis/$item"
  fi
  dest="$RUN_ROOT/redaccion/$item"
  [ -e "$src" ] || die "framework skeleton missing: $src"
  if [ ! -e "$dest" ]; then
    cp -R "$src" "$dest"
    case "$item" in main.tex|datos_proyecto.tex) seeded+=("$dest") ;; esac
  fi
done
# The thesis adds the crest of the UNAL thesis template to the shared logos.
if [ "$flujo" = "tesis" ] && [ ! -e "$RUN_ROOT/redaccion/logos/escudo_unal.jpg" ]; then
  cp "$REPO_ROOT/plantilla-tesis/escudo_unal.jpg" "$RUN_ROOT/redaccion/logos/escudo_unal.jpg"
fi

# --- empty artifacts the dispatcher fills in -------------------------------
for f in \
  "$RUN_ROOT/artefactos/estado_propuesta.md" \
  "$RUN_ROOT/artefactos/insumos.md" \
  "$RUN_ROOT/redaccion/refs.bib" \
; do
  [ -e "$f" ] || : > "$f"
done

for f in \
  "$RUN_ROOT/insumos/.gitkeep" \
  "$RUN_ROOT/grafos/.gitkeep" \
  "$RUN_ROOT/artefactos/vault/secciones/.gitkeep" \
  "$RUN_ROOT/artefactos/vault/insumos/.gitkeep" \
; do
  [ -e "$f" ] || : > "$f"
done

# --- codebase-memory ignore file for the vault index ----------------------
# Only the vault needs one: the papers corpus root (artefactos/scoping/papers)
# holds nothing but papers, and the graph reports live in grafos/, outside both
# corpora. Note that `!path` negations here would NOT re-include a .gitignore'd
# path, which is why each corpus is always indexed as its own repo_path root.
if [ ! -e "$RUN_ROOT/artefactos/vault/.cbmignore" ]; then
  cat > "$RUN_ROOT/artefactos/vault/.cbmignore" <<'EOF'
# codebase-memory ignore file for the vault index (<run-id>-vault).
# Indexed as its own root:
#   index_repository(repo_path="<RUN_ROOT>/artefactos/vault")
.obsidian/
.obsidian/**
EOF
fi

# --- writing language --------------------------------------------------------
# `morfeo init --lang` / `morfeo config lang` record "lang" ("es" or "en") in
# the same config; scripts/language.py resolves it (always "es" in the SGR
# flow). A new English run gets the row `| idioma | en |` in its _run.md; a
# Spanish run gets no row, so it stays byte-identical to the runs created
# before the setting existed. The row is written once, with the manifest: an
# existing run keeps its language when the project setting changes later.
read_lang() {
  python3 "$REPO_ROOT/scripts/language.py" project "$REPO_ROOT" 2>/dev/null || printf 'es'
}
lang="$(read_lang)"
[ "$flujo" = "sgr" ] && lang="es"
[ "$flujo" = "tesis" ] && lang="en"
idioma_row=""
if [ "$lang" = "en" ] && [ ! -e "$RUN_ROOT/_run.md" ]; then
  idioma_row=$'\n| idioma | en |'
fi
# The LaTeX skeleton is Spanish; a new English run gets its freshly seeded
# main.tex and datos_proyecto.tex rewritten once (babel english, «Table»,
# English cref names and cover placeholders). Files the run already had are
# never touched, so a Spanish run stays Spanish after a project change.
# An existing run keeps the language its _run.md recorded.
run_lang="$lang"
if [ -e "$RUN_ROOT/_run.md" ]; then
  run_lang="$(python3 "$REPO_ROOT/scripts/language.py" run "$RUN_ROOT" 2>/dev/null || printf 'es')"
fi
if [ "$flujo" != "tesis" ] && [ "$run_lang" = "en" ] && [ "${#seeded[@]}" -gt 0 ]; then
  python3 "$REPO_ROOT/scripts/language.py" localize --lang en "${seeded[@]}" \
    || die "could not write the English LaTeX skeleton"
fi

# --- run manifest ----------------------------------------------------------
today="$(date +%Y-%m-%d)"
if [ ! -e "$RUN_ROOT/_run.md" ]; then
  cat > "$RUN_ROOT/_run.md" <<EOF
# Corrida \`$run_id\`

| Campo | Valor |
|---|---|
| run-id | \`$run_id\` |
| creada | $today |
| cerrada | — |
| estado | activa |
| idea | ${idea:-—} |
| flujo | $flujo |${idioma_row}
| RUN_ROOT | \`proposals/$run_id/\` |

Este es el único archivo en la raíz de la corrida; todo lo demás vive en una de
las cuatro subcarpetas:

| Subcarpeta | Qué contiene | Quién la llena |
|---|---|---|
| \`insumos/\` | TDR, papers, propuestas base, documentos de referencia | el usuario |
| \`artefactos/\` | \`estado_propuesta.md\`, \`insumos.md\`, \`guia_ajustada_TDR.md\`, \`insumos-cache/\`, \`pipeline/\`, \`scoping/\`, \`vault/\` | el pipeline |
| \`grafos/\` | reportes de \`codebase-memory\` (\`papers-graph-report.md\`, \`vault-graph-report.md\`) | el dispatcher |
| \`redaccion/\` | \`main.tex\`, \`sections/\`, \`refs.bib\`, \`main.pdf\`, \`main.docx\`, \`build.sh\`, \`scripts/\`, \`logos/\`, \`templates/\` | el pipeline |

Nada de esto se versiona (\`.gitignore\`: \`proposals/\`), ni el registro local
\`proposals/registry.md\`. El repo solo aloja el esqueleto del framework.

Índices de \`codebase-memory\` de esta corrida: \`$run_id-papers\`
(\`artefactos/scoping/papers\`) y \`$run_id-vault\` (\`artefactos/vault\`).
EOF
fi

# --- thesis data ---------------------------------------------------------------
# artefactos/tesis/estructura.json holds the modality, the traceability matrix
# and the linked papers; `init` never touches an existing file.
if [ "$flujo" = "tesis" ]; then
  python3 "$REPO_ROOT/scripts/tesis.py" init "$RUN_ROOT" >/dev/null || die "could not seed the thesis data"
fi

# --- registry (bootstrapped if absent; never versioned) --------------------
# Guarding the append on `[ -f $REGISTRY ]` alone would silently skip recording
# the run whenever the registry is missing, so the header is written first.
if [ ! -f "$REGISTRY" ]; then
  cat > "$REGISTRY" <<'EOF'
# Registro local de corridas de `/propuesta`

Tabla append-only que mantiene el dispatcher (`propuesta.md`, Fase 0). Cada
corrida agrega una fila al crearse; el dispatcher actualiza `cerrada`/`estado`
al archivarla. **Este archivo no se versiona**: vive solo en el disco de quien
corre el pipeline, igual que el contenido de las corridas. `scripts/init-run.sh`
lo recrea con este encabezado si falta, así que borrar `proposals/` es seguro.
El registro de cada corrida en particular vive además en su propio
`proposals/<run-id>/_run.md`.

| run-id | creada | cerrada | estado | idea (breve) | archivo | commit |
|---|---|---|---|---|---|---|
EOF
fi
if ! grep -q "\`$run_id\`" "$REGISTRY"; then
  printf '| `%s` | %s | — | activa | %s | `proposals/%s/` (local) | — |\n' \
    "$run_id" "$today" "${idea:-—}" "$run_id" >> "$REGISTRY"
fi

# --- activate --------------------------------------------------------------
if [ "$activate" -eq 1 ]; then
  printf '%s\n' "$run_id" > "$POINTER"
fi

if [ "$existed" -eq 1 ]; then
  printf 'refreshed existing run folder: proposals/%s/\n' "$run_id"
else
  printf 'created run folder: proposals/%s/\n' "$run_id"
fi
[ "$activate" -eq 1 ] && printf 'active run (proposals/.current-run): %s\n' "$run_id"
printf 'RUN_ROOT: proposals/%s/  (insumos/ artefactos/ grafos/ redaccion/)\n' "$run_id"
printf 'flujo: %s\n' "$flujo"
if [ -f "$RUN_ROOT/_run.md" ] && grep -q '^| idioma | en |' "$RUN_ROOT/_run.md"; then
  printf 'idioma: en\n'
fi
exit 0

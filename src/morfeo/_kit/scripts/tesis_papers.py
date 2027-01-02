#!/usr/bin/env python3
"""Papersmith papers as thesis chapters (used by scripts/tesis.py, flow `tesis`).

A papersmith project is read, never written. The run keeps its own snapshot in
`artefactos/tesis/papers/` (`pN.tex` with every \\input expanded, `pN.bib`) and
a fingerprint, so the thesis knows when the paper changed afterwards.

A finished paper can be linked in any phase and in both modalities: `confirm`
leaves its related work ready for the state of the art. The papers still to be
written live in `plan_papers[]`, whose state is read from the papersmith folder
(`plan_state`); Morfeo prints the `smith init` command and never runs it.

How a paper becomes a chapter (final modality):
  - its introduction opens the chapter;
  - its related work stays out (chapter 1.3 is the state of the art) and is
    saved as `pN_related_work.tex` for that section;
  - its other sections follow in order, appendices included;
  - its conclusions close the chapter as the section `Summary`;
  - acknowledgements, funding and similar statements go to `pN_omitidas.tex`.

Labels get the prefix `pN:`, \\cite becomes \\citep, figures are copied to
`redaccion/figuras/pN/` and the references are merged into refs.bib.
"""

from __future__ import annotations

import hashlib
import json
import re
import shlex
import shutil
import unicodedata
from datetime import date
from pathlib import Path
from typing import Any

import check_run

ROLES = ("introduction", "related_work", "conclusions")
MAX_OBJECTIVES = 2
# The paper lines `smith init --kind` accepts (papersmith 0.93).
SMITH_KINDS = ("experimental", "review", "observational-measurement", "hardware", "lab-simulation", "data-resource",
               "experiment-intervention", "qualitative-participatory", "restructure")
CHAPTERS_PER_OBJECTIVE = 3
PAPERS_DIR = Path("artefactos") / "tesis" / "papers"
FIGURES_DIR = Path("figuras")
PREAMBLE = "preambulo_papers.tex"

ROLE_RE = {
    "introduction": re.compile(r"^introduction", re.I),
    "related_work": re.compile(r"^(related works?|state of the art|literature review|background and related work)", re.I),
    "conclusions": re.compile(r"\b(conclusions?|concluding remarks)\b", re.I),
}
BACK_MATTER_RE = re.compile(
    r"\bdeclarations?\b|^(back matter|acknowledg|author contributions?|credit\b|funding|"
    r"(?:conflicts?|competing) (?:of )?interests?|"
    r"(?:data|code)(?: and (?:data|code))? availability|data statement|ethic|institutional review|informed consent|"
    r"supplementary (?:materials?|information)$|abbreviations|nomenclature|highlights)", re.I)

# Packages the thesis skeleton loads, plus layout, font and bibliography ones a
# chapter must not bring with it.
SKIPPED_PACKAGES = frozenset("""
inputenc fontenc babel lmodern microtype geometry setspace fancyhdr graphicx amsmath amssymb amsfonts amsthm bm enumitem
xcolor booktabs multirow tabularx xltabular array adjustbox subcaption tikz natbib cite xurl url hyperref cleveref sectsty
titlesec titling lineno authblk times mathptmx newtxtext newtxmath biblatex lipsum indentfirst parskip caption subfig
subfigure doi orcidlink flushend balance stfloats cuted epsfig
""".split())

REF_RE = re.compile(r"\\(label|ref|eqref|cref|Cref|autoref|pageref|nameref)(\*?)\{([^}]*)\}")
GRAPHICS_RE = re.compile(r"(\\includegraphics\*?(?:\s*\[[^\]]*\])?\s*)\{([^}]+)\}")
NUMBER_RE = re.compile(r"\d+(?:\.\d+)?")
SMALL_INTEGER = 12


class PaperError(Exception):
    """A linked project the thesis cannot use as it is."""


# --- LaTeX reading --------------------------------------------------------------
def braced(text: str, start: int) -> str:
    """Content of the balanced {...} group that opens at `start`."""
    depth = 0
    for index in range(start, len(text)):
        char = text[index]
        if index and text[index - 1] == "\\" and char in "{}":
            continue
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:index]
    return text[start + 1:]


def tex(value: str) -> str:
    """Escape the special characters of plain text, leaving math and commands alone."""
    parts = re.split(r"(\$[^$]*\$)", value)
    return "".join(p if p.startswith("$") and p.endswith("$") and len(p) > 1
                   else re.sub(r"(?<!\\)([&%#_])", r"\\\1", p) for p in parts)


def strip_comments(text: str) -> str:
    """Drop whole-line comments (papersmith markers included); keep a bare % that ends a line."""
    lines = []
    for line in text.splitlines():
        if line.lstrip().startswith("%"):
            continue
        lines.append(re.sub(r"(?<!\\)%.*", "%", line))
    return "\n".join(lines) + "\n"


def expand_inputs(path: Path, root: Path, seen: frozenset[Path] = frozenset()) -> str:
    """The source with every \\input and \\include of a file inside `root` in place."""
    path = path.resolve()
    if path in seen:
        raise PaperError(f"{path.name} se incluye a sí mismo.")
    if not path.is_relative_to(root.resolve()):
        raise PaperError(f"El paper incluye un archivo fuera de su proyecto: {path}")
    text = strip_comments(path.read_text(encoding="utf-8", errors="replace"))

    def replace(match: re.Match) -> str:
        name = match.group(1).strip()
        for candidate in (root / name, root / f"{name}.tex"):
            if candidate.is_file():
                return expand_inputs(candidate, root, seen | {path})
        raise PaperError(f"{path.name} incluye {name}, que no existe.")

    return re.sub(r"\\(?:input|include)\{([^}]+)\}", replace, text)


def paper_dir(project: Path) -> Path:
    """The folder with main.tex: `<project>/paper` in papersmith, or the project itself."""
    for folder in (project / "paper", project):
        if (folder / "main.tex").is_file():
            return folder.resolve()
    raise PaperError(f"{project} no tiene paper/main.tex; ¿es un proyecto papersmith?")


def read_source(folder: Path) -> str:
    source = expand_inputs(folder / "main.tex", folder)
    if r"\begin{document}" not in source:
        raise PaperError(f"{folder / 'main.tex'} no tiene \\begin{{document}}; el paper todavía no está escrito.")
    return source


def read_bib(folder: Path, source: str) -> str:
    match = re.search(r"\\bibliography\{([^}]+)\}", source)
    names = [n.strip() for n in match.group(1).split(",")] if match else []
    files = [folder / (n if n.endswith(".bib") else f"{n}.bib") for n in names] or sorted(folder.glob("*.bib"))
    return "\n".join(f.read_text(encoding="utf-8", errors="replace") for f in files if f.is_file())


def fingerprint(source: str, bib: str) -> str:
    return hashlib.sha256((source + "\0" + bib).encode("utf-8")).hexdigest()


def _plain(title: str) -> str:
    title = re.sub(r"\\(?:textbf|textit|emph|Large|large|LARGE|Huge|bfseries|normalfont)\b\s*", "", title)
    return re.sub(r"\s+", " ", re.sub(r"\\\\(?:\[[^\]]*\])?", " ", title).replace("{", "").replace("}", "")).strip()


def paper_title(source: str) -> str:
    """The first title with text: some classes leave \\title{} empty and use their own \\Title{...}."""
    for match in re.finditer(r"\\[tT]itle\s*(?:\[[^\]]*\]\s*)?\{", source):
        if title := _plain(braced(source, match.end() - 1)):
            return title
    return ""


def sections(source: str) -> list[tuple[str, str]]:
    """(title, body) of each \\section of the document, the abstract and the bibliography left out."""
    body = source.split(r"\begin{document}", 1)[1].split(r"\end{document}", 1)[0]
    # Cut the bibliography commands only, so an appendix after them is kept.
    body = re.sub(r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}", "", body, flags=re.S)
    body = re.sub(r"\\(?:bibliographystyle|bibliography)\{[^}]*\}|\\printbibliography(?:\[[^\]]*\])?", "", body)
    body = re.sub(r"\\appendix\b", "", body)
    marks = list(re.finditer(r"\\section(\*?)\s*(?:\[[^\]]*\]\s*)?\{", body))
    result = []
    for index, mark in enumerate(marks):
        title = braced(body, mark.end() - 1)
        end = marks[index + 1].start() if index + 1 < len(marks) else len(body)
        result.append((re.sub(r"\s+", " ", title).strip(), body[mark.end() + len(title) + 1:end].strip()))
    return result


def propose_map(titles: list[str]) -> dict[str, str]:
    found = {}
    for role in ROLES:
        matches = [t for t in titles if ROLE_RE[role].search(t) and not BACK_MATTER_RE.search(t)]
        if matches:
            found[role] = matches[-1] if role == "conclusions" else matches[0]
    return found


# --- Bibliography -----------------------------------------------------------------
def parse_bib(text: str) -> dict[str, str]:
    entries: dict[str, str] = {}
    for match in re.finditer(r"@(\w+)\s*\{\s*([^,\s{}]+)\s*,", text):
        if match.group(1).lower() in ("comment", "string", "preamble"):
            continue
        start = text.index("{", match.start())
        entries.setdefault(match.group(2), f"@{match.group(1)}{{{braced(text, start)}}}")
    return entries


def _field(entry: str, name: str) -> str:
    match = re.search(rf"\b{name}\s*=\s*([{{\"])", entry, re.I)
    if not match:
        return ""
    if match.group(1) == "{":
        return braced(entry, match.end() - 1)
    return entry[match.end():].split('"', 1)[0]


def _doi(entry: str) -> str:
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", _field(entry, "doi").strip().lower())


def _title_key(entry: str) -> str:
    return re.sub(r"[^a-z0-9]", "", _field(entry, "title").lower())


def _first_author(entry: str) -> str:
    """Surname of the first author, or the whole name of an institution; "" when absent."""
    first = re.split(r"\s+and\s+", _field(entry, "author").strip(), maxsplit=1)[0].strip()
    if not first.startswith("{"):
        first = first.split(",", 1)[0] if "," in first else first.split(" ")[-1]
    # An accent written in LaTeX or in Unicode names the same person.
    first = unicodedata.normalize("NFKD", re.sub(r"\\[^A-Za-z]", "", first))
    return re.sub(r"[^a-z0-9]", "", first.lower())


def _same_title(entry: str, known: dict[str, str]) -> str | None:
    """Key of the known work with this title. Two pages called "Pricing" are two works: the
    first author has to agree when both entries name one."""
    title, author = _title_key(entry), _first_author(entry)
    if not title:
        return None
    return next((k for k, e in known.items()
                 if _title_key(e) == title and (not author or _first_author(e) in ("", author))), None)


def merge_bib(target: Path, incoming: str, pid: str, used: set[str]) -> tuple[dict[str, str], int]:
    """Add the cited entries to refs.bib; returns {paper key: thesis key} and how many were new.

    The same work keeps the key the thesis already has (same DOI, or same title and first author); a
    key that names another work in the thesis gets the suffix of the paper.
    """
    current = target.read_text(encoding="utf-8", errors="replace") if target.is_file() else ""
    known = parse_bib(current)
    by_doi = {_doi(e): k for k, e in known.items() if _doi(e)}
    mapping: dict[str, str] = {}
    added: list[str] = []
    for key, entry in parse_bib(incoming).items():
        if key not in used:
            continue
        same = by_doi.get(_doi(entry)) if _doi(entry) else None
        same = same or _same_title(entry, known)
        if same:
            mapping[key] = same
            continue
        new = key if key not in known else f"{key}_{pid}"
        mapping[key] = new
        entry = re.sub(r"(@\w+\{\s*)[^,\s{}]+", lambda m: m.group(1) + new, entry, count=1)
        known[new] = entry
        if _doi(entry):
            by_doi[_doi(entry)] = new
        added.append(entry)
    if added:
        target.write_text(current.rstrip() + ("\n\n" if current.strip() else "") + "\n\n".join(added) + "\n",
                          encoding="utf-8")
    return mapping, len(added)


# --- Preamble ----------------------------------------------------------------------
def _definitions(preamble: str) -> list[tuple[str, str, str]]:
    """(kind, name, code) of the macros, colours, columns and theorems the paper defines."""
    found = []
    pattern = re.compile(r"\\(newcommand|renewcommand|providecommand|DeclareMathOperator|def|newcolumntype|newtheorem|"
                         r"definecolor)(\*?)\s*")
    for match in pattern.finditer(preamble):
        kind, star, pos = match.group(1), match.group(2), match.end()
        if kind == "def":
            head = re.match(r"(\\[A-Za-z]+)([^{]*)", preamble[pos:])
            if not head:
                continue
            body = braced(preamble, pos + head.end())
            found.append(("macro", head.group(1), f"\\def{head.group(0)}{{{body}}}"))
            continue
        head = re.match(r"\{([^}]*)\}|(\\[A-Za-z]+)", preamble[pos:])
        if not head:
            continue
        name, end = (head.group(1) or head.group(2)).strip(), pos + head.end()
        code = f"{{{name}}}"
        groups = {"definecolor": 2}.get(kind, 1)
        while groups:
            option = re.match(r"\s*\[[^\]]*\]", preamble[end:])
            if option:
                code += option.group(0).strip()
                end += option.end()
                continue
            opening = re.match(r"\s*\{", preamble[end:])
            if not opening:
                break
            content = braced(preamble, end + opening.end() - 1)
            code += f"{{{content}}}"
            end += opening.end() + len(content) + 1
            groups -= 1
        if kind == "newtheorem":
            tail = re.match(r"\s*\[[^\]]*\]", preamble[end:])
            found.append(("theorem", name, f"\\newtheorem{star}{code}{tail.group(0).strip() if tail else ''}"))
        elif kind == "newcolumntype":
            found.append(("column", name, f"\\newcolumntype{code}"))
        elif kind == "definecolor":
            found.append(("color", name, f"\\definecolor{code}"))
        elif kind == "DeclareMathOperator":  # preamble only, so it becomes a local macro
            operator = code[code.index("}") + 1:]
            found.append(("macro", name, f"\\newcommand{{{name}}}{{\\operatorname{star}{operator}}}"))
        else:
            found.append(("macro", name, f"\\{kind}{star}{code}"))
    return found


def _uses(name: str, text: str) -> bool:
    return re.search(re.escape(name) + (r"(?![A-Za-z])" if name.startswith("\\") else ""), text) is not None


def local_definitions(source: str, body: str) -> list[str]:
    """Macros and colours the chapter uses, defined inside it so two papers never collide."""
    found = [d for d in _definitions(source.split(r"\begin{document}", 1)[0]) if d[0] in ("macro", "color")]
    needed: list[tuple[str, str, str]] = []
    text = body
    changed = True
    while changed:
        changed = False
        for item in found:
            if item not in needed and _uses(item[1], text):
                needed.append(item)
                text += item[2]
                changed = True
    return [item[2] for item in found if item in needed]


def shared_preamble(run_root: Path, records: list[dict[str, Any]]) -> list[str]:
    """Write preambulo_papers.tex with what cannot be local to a chapter; returns conflicts."""
    lines: dict[tuple[str, str], str] = {}
    conflicts = []
    for record in records:
        snapshot = run_root / PAPERS_DIR / f"{record['id']}.tex"
        if not record.get("importado") or not snapshot.is_file():
            continue
        source = snapshot.read_text(encoding="utf-8")
        preamble, body = source.split(r"\begin{document}", 1)
        for options, names in re.findall(r"\\usepackage\s*(\[[^\]]*\])?\s*\{([^}]+)\}", preamble):
            for name in (n.strip() for n in names.split(",")):
                if name and name not in SKIPPED_PACKAGES:
                    lines.setdefault(("package", name), f"\\usepackage{options}{{{name}}}")
        for library in re.findall(r"\\usetikzlibrary\{([^}]+)\}", preamble):
            lines.setdefault(("library", library), f"\\usetikzlibrary{{{library}}}")
        for kind, name, code in _definitions(preamble):
            if kind not in ("column", "theorem") or name not in body:
                continue
            if lines.setdefault((kind, name), code) != code:
                conflicts.append(f"{record['id']} define {name} distinto a otro paper; quedó la primera definición.")
    target = run_root / "redaccion" / PREAMBLE
    if lines:
        order = {"package": 0, "library": 1, "column": 2, "theorem": 3}
        body = [code for _, code in sorted(lines.items(), key=lambda item: order[item[0][0]])]
        target.write_text("% GENERATED by scripts/tesis.py importar from the linked papers. Do not edit.\n"
                          + "\n".join(body) + "\n", encoding="utf-8")
    elif target.is_file():
        target.unlink()
    return conflicts


# --- Linking ------------------------------------------------------------------------------
def chapter_label(record: dict[str, Any]) -> str:
    return f"ch:{record.get('id')}"


def _record(data: dict[str, Any], pid: str) -> dict[str, Any]:
    for record in data["papers"]:
        if record.get("id") == pid:
            return record
    raise PaperError(f"No hay un paper vinculado con id {pid}.")


def _apply_map(record: dict[str, Any], titles: list[str], overrides: dict[str, str]) -> None:
    for role, title in overrides.items():
        if title not in titles:
            raise PaperError(f"El paper no tiene una sección «{title}». Secciones: {'; '.join(titles)}.")
        record["secciones"][role] = title


def figures_pending(project: Path) -> list[str]:
    """Figures whose papersmith provenance the operator has not approved."""
    pending = []
    for path in sorted(project.glob("Figures/*.provenance.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        approved = data.get("approved") if isinstance(data, dict) else None
        if approved is False or (isinstance(approved, str) and re.match(r"\s*(pending|no\b|false|rejected|$)", approved, re.I)):
            pending.append(path.name.removesuffix(".provenance.json"))
    return pending


def _objectives(data: dict[str, Any], objectives: list[str]) -> list[str]:
    known = [o.get("id") for o in data["objetivos"]]
    objectives = sorted(set(objectives), key=lambda o: known.index(o) if o in known else len(known))
    if not objectives or len(objectives) > MAX_OBJECTIVES:
        raise PaperError(f"Un paper cubre uno o {MAX_OBJECTIVES} objetivos; llegaron {len(objectives)}.")
    unknown = [o for o in objectives if o not in known]
    if unknown:
        raise PaperError(f"Objetivos desconocidos: {', '.join(unknown)}. La tesis declara: {', '.join(known)}.")
    return objectives


def _free_chapter(data: dict[str, Any], objective: str) -> str:
    """The first free chapter file of the objective a paper opens with."""
    taken = {record.get("capitulo") for record in data["papers"]}
    base = 70 + CHAPTERS_PER_OBJECTIVE * [o.get("id") for o in data["objetivos"]].index(objective)
    free = [s for s in (f"{n}_chapter" for n in range(base, base + CHAPTERS_PER_OBJECTIVE)) if s not in taken]
    if not free:
        raise PaperError(f"{objective} ya abre {CHAPTERS_PER_OBJECTIVE} capítulos, el máximo.")
    return free[0]


def assign(data: dict[str, Any], pid: str, objectives: list[str]) -> dict[str, Any]:
    """Tie a linked paper to its objectives, once the thesis has them."""
    record = _record(data, pid)
    if record.get("importado"):
        raise PaperError(f"{pid} ya tiene capítulo ({record['capitulo']}.tex); desvinculalo para cambiar sus objetivos.")
    objectives = _objectives(data, objectives)
    record["capitulo"] = ""  # its own chapter is free again
    record["capitulo"] = _free_chapter(data, objectives[0])
    record["objetivos"] = objectives
    return record


def link(run_root: Path, data: dict[str, Any], project: Path, objectives: list[str],
         overrides: dict[str, str], plan_id: str | None = None) -> tuple[dict[str, Any], list[str]]:
    """Link a finished paper; without objectives it waits for `assign`."""
    folder = paper_dir(project)
    planned = plan_item(data, plan_id) if plan_id else next(
        (item for item in data["plan_papers"] if str(folder) in _plan_folders(item)), None)
    if planned and not objectives:
        objectives = planned.get("objetivos") or []
    if objectives:
        objectives = _objectives(data, objectives)
    known = next((record for record in data["papers"] if record.get("proyecto") == str(folder)), None)
    if known and not known.get("objetivos"):
        raise PaperError(f"{folder} ya está vinculado sin objetivos: tesis.py asignar RUN_ROOT {known['id']} "
                         f"--objetivos {','.join(objectives) or 'OE1[,OE2]'}.")
    if known:
        raise PaperError(f"{folder} ya está vinculado; desvinculalo para cambiar sus objetivos.")
    source = read_source(folder)
    titles = [t for t, _ in sections(source)]
    used = {record.get("id") for record in data["papers"]}
    record = {
        "id": next(f"p{n}" for n in range(1, 100) if f"p{n}" not in used),
        "titulo": paper_title(source),
        "proyecto": str(folder),
        "objetivos": objectives,
        "capitulo": _free_chapter(data, objectives[0]) if objectives else "",
        "secciones": propose_map(titles),
        "mapa_confirmado": False,
        "referencia": "",
        "permiso": "",
        "importado": None,
    }
    _apply_map(record, titles, overrides)
    data["papers"].append(record)
    if planned:
        planned.update(carpeta=str(project.expanduser().resolve()), aprobado=True)
    notes = [f"Secciones del paper: {'; '.join(titles)}"]
    if not objectives:
        notes.append(f"Sin objetivos todavía: tesis.py asignar RUN_ROOT {record['id']} --objetivos OE1[,OE2] cuando "
                     "la tesis los tenga.")
    if not record["titulo"]:
        notes.append("El paper no tiene \\title: escribí `titulo` (en inglés) en estructura.json antes de importar.")
    if "conclusions" not in record["secciones"]:
        notes.append("El paper no tiene conclusiones: el capítulo debe cerrar con Summary. Terminá el paper o indicá "
                     "la sección con --seccion conclusions=TÍTULO.")
    pending = figures_pending(folder)
    if pending:
        notes.append(f"{len(pending)} figuras sin aprobar en papersmith: {', '.join(pending[:5])}"
                     + ("…" if len(pending) > 5 else ""))
    return record, notes


def _snapshot(run_root: Path, record: dict[str, Any]) -> tuple[Path, str, str]:
    folder = Path(record["proyecto"])
    if not (folder / "main.tex").is_file():
        raise PaperError(f"El proyecto de {record['id']} ya no está en {folder}.")
    source = read_source(folder)
    bib = read_bib(folder, source)
    target = run_root / PAPERS_DIR
    target.mkdir(parents=True, exist_ok=True)
    (target / f"{record['id']}.tex").write_text(source, encoding="utf-8")
    (target / f"{record['id']}.bib").write_text(bib, encoding="utf-8")
    return folder, source, bib


def confirm(run_root: Path, data: dict[str, Any], pid: str, overrides: dict[str, str]) -> dict[str, Any]:
    record = _record(data, pid)
    _, source, _ = _snapshot(run_root, record)
    _apply_map(record, [t for t, _ in sections(source)], overrides)
    missing = [role for role in ("introduction", "conclusions") if role not in record["secciones"]]
    if missing:
        raise PaperError(f"Falta la sección del paper para: {', '.join(missing)} (--seccion rol=TÍTULO).")
    if not record.get("titulo"):
        raise PaperError(f"Falta el título del capítulo: `titulo` de {pid} en estructura.json.")
    related = record["secciones"].get("related_work")
    _store_sections(run_root / PAPERS_DIR, pid, "related_work",
                    {title: body for title, body in sections(source) if title == related})
    record["mapa_confirmado"] = True
    return record


def _store_sections(store: Path, pid: str, suffix: str, chosen: dict[str, str]) -> None:
    """Write the sections that stay out of the chapter as `pN_<suffix>.tex`, or remove a stale file."""
    path = store / f"{pid}_{suffix}.tex"
    if chosen:
        path.write_text("\n\n".join(f"\\section{{{t}}}\n{body}" for t, body in chosen.items()) + "\n", encoding="utf-8")
    elif path.is_file():
        path.unlink()


def unlink(data: dict[str, Any], pid: str) -> None:
    data["papers"].remove(_record(data, pid))


def describe(record: dict[str, Any], notes: list[str]) -> str:
    lines = [f"{record['id']}: {record['titulo'] or '(sin título)'}",
             f"  objetivos: {', '.join(record['objetivos'])} · capítulo: {record['capitulo']}.tex" if record["objetivos"]
             else "  objetivos: (sin asignar)"]
    lines += [f"  {role}: {record['secciones'].get(role, '(sin sección)')}" for role in ROLES]
    return "\n".join(lines + [f"  {note}" for note in notes])


# --- Papers to write -----------------------------------------------------------------------------
def plan_item(data: dict[str, Any], pid: str) -> dict[str, Any]:
    for item in data["plan_papers"]:
        if item.get("id") == pid:
            return item
    raise PaperError(f"El plan no tiene un paper con id {pid}.")


def _plan_text(item: dict[str, Any], key: str) -> str:
    value = item.get(key)
    return value.strip() if isinstance(value, str) else ""


def _plan_folders(item: dict[str, Any]) -> set[str]:
    """The folders where the manuscript of a planned paper can be, as `link` records them."""
    text = _plan_text(item, "carpeta")
    if not text:
        return set()
    folder = Path(text).expanduser().resolve()
    return {str(folder / "paper"), str(folder)}


def plan_problems(data: dict[str, Any], item: dict[str, Any]) -> list[tuple[str, str]]:
    """What keeps a planned paper from being approved: (code, message)."""
    pid, out = item.get("id"), []
    for field, label in (("titulo", "título"), ("idea", "idea")):
        if not _plan_text(item, field):
            out.append(("tesis-campo-vacio", f"El paper planeado {pid} no tiene {label}."))
    if item.get("tipo") not in SMITH_KINDS:
        out.append(("tesis-plan-tipo", f"El tipo de {pid} debe ser uno de papersmith: {', '.join(SMITH_KINDS)}."))
    objectives = [o for o in item.get("objetivos") or [] if isinstance(o, str)]
    unknown = [o for o in objectives if o not in [x.get("id") for x in data["objetivos"]]]
    if not objectives:
        out.append(("tesis-sin-objetivo", f"El paper planeado {pid} no se liga a ningún objetivo específico."))
    if unknown:
        out.append(("tesis-objetivo-inexistente",
                    f"El paper planeado {pid} apunta a un objetivo que no existe: {', '.join(unknown)}."))
    if len(objectives) > MAX_OBJECTIVES:
        out.append(("tesis-paper-objetivos", f"El paper planeado {pid} cubre más de {MAX_OBJECTIVES} objetivos."))
    absent = [h for h in item.get("hipotesis") or [] if h not in [x.get("id") for x in data["hipotesis"]]]
    if absent:
        out.append(("tesis-plan-hipotesis",
                    f"El paper planeado {pid} cita hipótesis que no existen: {', '.join(map(str, absent))}."))
    return out


def _is_started(folder: Path) -> bool:
    return any((folder / name).is_file() for name in ("papersmith.yaml", "paper/main.tex", "main.tex"))


def _has_manuscript(folder: Path) -> bool:
    """Whether the paper can already be linked: it has its introduction and its conclusions."""
    try:
        found = propose_map([title for title, _ in sections(read_source(paper_dir(folder)))])
    except (OSError, PaperError):
        return False
    return "introduction" in found and "conclusions" in found


def default_folder(run_root: Path, data: dict[str, Any], item: dict[str, Any]) -> Path:
    """A free folder next to the thesis project, named after the paper."""
    run_root = run_root.resolve()
    project = next((p for p in run_root.parents if (p / ".morfeo").is_dir() or (p / ".marco").is_dir()),
                   run_root.parent.parent)
    plain = unicodedata.normalize("NFKD", _plan_text(item, "titulo")).encode("ascii", "ignore").decode().lower()
    slug = "-".join(re.findall(r"[a-z0-9]+", plain)[:6]) or "paper"
    taken = {folder for other in data["plan_papers"] if other is not item for folder in _plan_folders(other)}
    number, name = 1, slug
    while (folder := project.parent / name).exists() or str(folder) in taken:
        number += 1
        name = f"{slug}-{number}"
    return folder


def set_folder(data: dict[str, Any], pid: str, folder: Path) -> None:
    item = plan_item(data, pid)
    if linked := _plan_record(data, item):
        raise PaperError(f"{pid} ya está vinculado como {linked['id']}; desvinculalo para cambiar su carpeta.")
    folder = folder.expanduser().resolve()
    if any(str(folder) in _plan_folders(other) for other in data["plan_papers"] if other is not item):
        raise PaperError(f"{folder} ya es la carpeta de otro paper del plan.")
    item["carpeta"] = str(folder)


def approve(run_root: Path, data: dict[str, Any], pids: list[str]) -> list[str]:
    """Record the user's approval; every paper gets its folder."""
    items = data["plan_papers"] if pids == ["todos"] else [plan_item(data, pid) for pid in pids]
    if not items:
        raise PaperError("El plan de papers está vacío.")
    problems = [message for item in items for _, message in plan_problems(data, item)]
    if problems:
        raise PaperError(" ".join(problems))
    for item in items:
        if not _plan_text(item, "carpeta"):
            item["carpeta"] = str(default_folder(run_root, data, item))
        item["aprobado"] = True
    return [item["id"] for item in items]


def _plan_record(data: dict[str, Any], item: dict[str, Any]) -> dict[str, Any] | None:
    folders = _plan_folders(item)
    return next((r for r in data["papers"] if r.get("proyecto") in folders), None)


def smith_command(item: dict[str, Any]) -> str:
    """The command that creates the papersmith project; the user runs it."""
    return shlex.join(["smith", "init", _plan_text(item, "carpeta"), "--kind", str(item.get("tipo")),
                       "--title", _plan_text(item, "titulo"), "--topic", _plan_text(item, "idea")])


def plan_state(data: dict[str, Any], item: dict[str, Any]) -> dict[str, Any]:
    """A planned paper with its state: propuesto, aprobado, en curso, manuscrito, vinculado or importado."""
    folder = Path(_plan_text(item, "carpeta")).expanduser() if _plan_text(item, "carpeta") else None
    record = _plan_record(data, item)
    if record:
        state = "importado" if record.get("importado") else "vinculado"
    elif folder and _has_manuscript(folder):
        state = "manuscrito"
    elif folder and _is_started(folder):
        state = "en curso"
    else:
        state = "aprobado" if item.get("aprobado") is True else "propuesto"
    return {
        "id": item.get("id"), "titulo": _plan_text(item, "titulo"), "idea": _plan_text(item, "idea"),
        "objetivos": item.get("objetivos") or [], "hipotesis": item.get("hipotesis") or [],
        "datos": _plan_text(item, "datos"), "tipo": item.get("tipo"), "carpeta": _plan_text(item, "carpeta"),
        "aprobado": item.get("aprobado") is True, "estado": state, "paper": record.get("id") if record else None,
        "comando": smith_command(item) if state == "aprobado" and folder else "",
    }


def describe_plan(data: dict[str, Any]) -> str:
    if not data["plan_papers"]:
        return "El plan de papers está vacío."
    lines = []
    for item in (plan_state(data, i) for i in data["plan_papers"]):
        lines += [f"{item['id']} [{item['estado']}] {item['titulo'] or '(sin título)'}",
                  f"  objetivos: {', '.join(item['objetivos']) or '(ninguno)'} · tipo: {item['tipo']}",
                  f"  idea: {item['idea'] or '(sin idea)'}"]
        if item["carpeta"]:
            lines.append(f"  carpeta: {item['carpeta']}")
        if item["comando"]:
            lines.append(f"  crear en papersmith: {item['comando']}")
        elif item["estado"] == "manuscrito":
            lines.append(f"  listo para: tesis.py vincular RUN_ROOT {shlex.quote(item['carpeta'])}")
    return "\n".join(lines)


# --- Importing --------------------------------------------------------------------------------
def _find_figure(folder: Path, source: str, name: str) -> Path | None:
    roots = [folder]
    graphics = re.search(r"\\graphicspath\{", source)
    if graphics:
        roots += [folder / p for p in re.findall(r"\{([^{}]+)\}", braced(source, graphics.end() - 1))]
    for root in roots:
        for suffix in ("", ".pdf", ".png", ".jpg", ".jpeg"):
            candidate = (root / f"{name}{suffix}").resolve()
            if candidate.is_file() and candidate.is_relative_to(folder):
                return candidate
    return None


def _objective_phrase(data: dict[str, Any], objectives: list[str]) -> str:
    numbers = [str([o.get("id") for o in data["objetivos"]].index(o) + 1) for o in objectives]
    texts = [tex((o.get("texto") or "").strip()).rstrip(".") for o in data["objetivos"] if o.get("id") in objectives]
    noun = "Specific Objective" if len(numbers) == 1 else "Specific Objectives"
    quoted = "; ".join(rf"\emph{{{t}}}" for t in texts if t)
    return f"This chapter addresses {noun} {' and '.join(numbers)} (\\Cref{{ch:objectives}})" \
        + (f": {quoted}." if quoted else ".")


def build_chapter(data: dict[str, Any], record: dict[str, Any], source: str, keys: dict[str, str],
                  figures: dict[str, str]) -> tuple[str, dict[str, str], list[str]]:
    """The chapter, the sections left out and the labels that lost their target."""
    pid, roles = record["id"], {title: role for role, title in record["secciones"].items()}
    intro, body, summary, left_out = "", [], "", {}
    for title, content in sections(source):
        role = roles.get(title)
        if role == "introduction":
            intro = content
        elif role == "conclusions":
            summary = content
        elif role == "related_work" or BACK_MATTER_RE.search(title):
            left_out[title] = content
        else:
            body.append(f"\\section{{{title}}}\n{content}")
    if not summary:
        raise PaperError(f"{pid}: la sección de conclusiones «{record['secciones'].get('conclusions')}» está vacía.")
    text = "\n\n".join([f"\\section{{Introduction}}\n{intro}", *body, f"\\section{{Summary}}\n{summary}"])
    text = re.sub(r"\\nocite\{[^}]*\}", "", text)
    text = re.sub(r"\\(begin|end)\{(figure|table)\*\}", r"\\\1{\2}", text)

    defined = {m.group(3) for m in REF_RE.finditer(text) if m.group(1) == "label"}
    lost: list[str] = []

    def relabel(match: re.Match) -> str:
        command, star, names = match.groups()
        if command == "label":
            return f"\\label{{{pid}:{names}}}"
        targets = []
        for name in (n.strip() for n in names.split(",")):
            if name not in defined:
                lost.append(name)
                targets.append("sec:state-of-the-art")
            else:
                targets.append(f"{pid}:{name}")
        return f"\\{command}{star}{{{','.join(dict.fromkeys(targets))}}}"

    text = REF_RE.sub(relabel, text)
    text = re.sub(r"\\(?:cite|citenum)(?=\s*[\[{])", r"\\citep", text)

    def rekey(match: re.Match) -> str:
        mapped = dict.fromkeys(keys.get(k.strip(), k.strip()) for k in match.group(2).split(",") if k.strip())
        return match.group(0)[:match.start(2) - match.start(0)] + ",".join(mapped) + "}"

    text = check_run.CITE_RE.sub(rekey, text)
    text = GRAPHICS_RE.sub(lambda m: f"{m.group(1)}{{{figures.get(m.group(2).strip(), m.group(2))}}}", text)

    reference = (record.get("referencia") or "").strip()
    lead = _objective_phrase(data, record["objetivos"])
    if reference:
        lead += f" It is based on the paper: {tex(reference).rstrip('.')}."
    definitions = local_definitions(source, text)
    parts = [f"% Chapter imported by scripts/tesis.py from the papersmith project linked as {pid}.",
             "% The agents integrate it into the thesis; no number may differ from the paper.",
             f"\\chapter{{{tex(record['titulo'])}}}\\label{{{chapter_label(record)}}}", lead]
    if definitions:
        parts.append("\\begingroup % macros of this paper, local to the chapter\n" + "\n".join(definitions))
    parts.append(text)
    if definitions:
        parts.append("\\endgroup")
    return "\n\n".join(parts) + "\n", left_out, sorted(set(lost))


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def import_papers(run_root: Path, data: dict[str, Any], pid: str | None, replace: bool) -> list[str]:
    records = [_record(data, pid)] if pid else list(data["papers"])
    if not records:
        raise PaperError("No hay papers vinculados (tesis.py vincular).")
    unconfirmed = [r["id"] for r in records if not r.get("mapa_confirmado")]
    if unconfirmed:
        raise PaperError(f"Confirmá primero la correspondencia de secciones de: {', '.join(unconfirmed)} "
                         "(tesis.py confirmar).")
    unassigned = [r["id"] for r in records if not r.get("objetivos")]
    if unassigned:
        raise PaperError(f"Faltan los objetivos de: {', '.join(unassigned)} (tesis.py asignar).")
    red = run_root / "redaccion"
    notes = []
    for record in records:
        chapter = red / "sections" / f"{record['capitulo']}.tex"
        edited = chapter.is_file() and _hash(chapter.read_text(encoding="utf-8")) \
            != (record.get("importado") or {}).get("sha_capitulo")
        if edited and not replace:
            if pid:
                raise PaperError(f"{chapter.name} ya fue editado. Usá --reemplazar para regenerarlo (queda una copia).")
            notes.append(f"{record['id']}: {chapter.name} ya fue editado; no se tocó (--reemplazar lo regenera).")
            continue
        folder, source, bib = _snapshot(run_root, record)
        store = run_root / PAPERS_DIR
        if edited:
            number = 1
            while (backup := store / f"{record['id']}_previo_{number}.tex").exists():
                number += 1
            shutil.copy2(chapter, backup)
            notes.append(f"{record['id']}: el capítulo editado quedó en {backup.relative_to(run_root)}.")

        used = {k for _, command, keys in check_run.cite_calls(source) if command != "nocite" for k in keys}
        mapping, added = merge_bib(red / "refs.bib", bib, record["id"], used)
        absent = sorted(used - set(mapping))
        if absent:
            notes.append(f"{record['id']}: {len(absent)} claves citadas no están en el .bib del paper: "
                         + ", ".join(absent[:5]))

        target = red / FIGURES_DIR / record["id"]
        figures: dict[str, str] = {}
        taken: set[str] = set()
        for name in dict.fromkeys(m.group(2).strip() for m in GRAPHICS_RE.finditer(source)):
            found = _find_figure(folder, source, name)
            if found is None:
                notes.append(f"{record['id']}: no encuentro la figura {name}.")
                continue
            final = found.name if found.name not in taken else f"{len(taken)}_{found.name}"
            taken.add(final)
            target.mkdir(parents=True, exist_ok=True)
            shutil.copy2(found, target / final)
            figures[name] = (FIGURES_DIR / record["id"] / final).as_posix()

        text, left_out, lost = build_chapter(data, record, source, mapping, figures)
        chapter.parent.mkdir(parents=True, exist_ok=True)
        chapter.write_text(text, encoding="utf-8")
        related = record["secciones"].get("related_work")
        _store_sections(store, record["id"], "related_work", {t: b for t, b in left_out.items() if t == related})
        _store_sections(store, record["id"], "omitidas", {t: b for t, b in left_out.items() if t != related})
        record["importado"] = {"fecha": date.today().isoformat(), "sha_paper": fingerprint(source, bib),
                               "sha_capitulo": _hash(text), "omitidas": list(left_out)}
        notes.append(f"{record['id']}: {chapter.name} con {len(figures)} figuras y {added} referencias nuevas.")
        if left_out:
            notes.append(f"{record['id']}: quedaron fuera del capítulo: {'; '.join(left_out)}.")
        if lost:
            notes.append(f"{record['id']}: referencias que ahora apuntan al estado del arte, revisalas: "
                         + ", ".join(lost))
    notes += shared_preamble(run_root, data["papers"])
    return notes


# --- Checks ---------------------------------------------------------------------------------------
def numbers(text: str, small: bool = True) -> set[str]:
    """Numbers of a text; with small=False, integers up to 12 that are not percentages are ignored."""
    text = re.sub(r"(?<=\d)(?:\{,\}|,|\\,|~)(?=\d{3}(?!\d))", "", text)
    found = set()
    for match in NUMBER_RE.finditer(text):
        value = match.group(0)
        percent = re.match(r"\s*\\?%", text[match.end():]) is not None
        if small or percent or "." in value or int(value) > SMALL_INTEGER:
            found.add(value)
    return found


def _drawing_text(drawing: str) -> str:
    """What a reader reads in a TikZ drawing: the text of its nodes, without coordinates or options."""
    kept = []
    for match in re.finditer(r"\bnode\b", drawing):
        at = match.end()
        while skipped := re.match(r"\s*(?:\[[^\]]*\]|\([^()]*\)|at\b)", drawing[at:]):
            at += skipped.end()
        if opening := re.match(r"\s*\{", drawing[at:]):
            kept.append(braced(drawing, at + opening.end() - 1))
    return " ".join(kept)


def _narrative(text: str) -> str:
    """A chapter without what carries digits that are not results: labels, keys, files, sizes, coordinates."""
    text = strip_comments(text)
    text = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", lambda m: f" {_drawing_text(m.group(0))} ", text, flags=re.S)
    text = check_run.CITE_RE.sub(" ", REF_RE.sub(" ", text))
    text = re.sub(r"\\(?:includegraphics|input|begin|end|vspace|hspace|setlength|resizebox|definecolor|newcommand|def)"
                  r"\*?(?:\s*\[[^\]]*\])?(?:\{[^{}]*\})*", " ", text)
    return re.sub(r"\d*\.?\d+\s*(?:cm|mm|pt|em|ex|in)\b|\d*\.?\d+\s*\\(?:linewidth|textwidth|columnwidth|textheight)", " ", text)


def _supplement(project: Path) -> str:
    """The supplementary material of a paper, which the chapter may also quote."""
    try:
        folder = paper_dir(project)
    except PaperError:
        return ""
    files = [*sorted(folder.glob("supplement*.tex")), *sorted(folder.glob("supplement*/**/*.tex"))]
    return "\n".join(strip_comments(f.read_text(encoding="utf-8", errors="replace")) for f in files)


def changed_since_import(record: dict[str, Any]) -> bool | None:
    """Whether the project differs from what was imported; None when it cannot be read."""
    imported = record.get("importado") or {}
    try:
        folder = Path(record.get("proyecto", ""))
        source = read_source(folder)
        return fingerprint(source, read_bib(folder, source)) != imported.get("sha_paper")
    except (OSError, PaperError):
        return None


def findings(run_root: Path, data: dict[str, Any], texts: dict[str, str],
             final: bool) -> list[tuple[str, str, str, str]]:
    structure = "artefactos/tesis/estructura.json"
    late = "error" if final else "warning"
    out: list[tuple[str, str, str, str]] = []
    allowed_base = numbers(" ".join(str(o.get("texto") or "") for o in data["objetivos"]))
    for record in data["papers"]:
        pid = record.get("id")
        if len(record.get("objetivos") or []) > MAX_OBJECTIVES:
            out.append(("error", "tesis-paper-objetivos",
                        f"{pid} cubre más de {MAX_OBJECTIVES} objetivos.", structure))
        if not record.get("mapa_confirmado"):
            out.append((late, "tesis-paper-sin-confirmar",
                        f"La correspondencia de secciones de {pid} no está confirmada (tesis.py confirmar).", structure))
        if data["modalidad"] != "final" and not record.get("importado"):
            continue  # a proposal takes the related work and, only if the student wants, the chapter
        stem = str(record.get("capitulo"))
        file = f"redaccion/sections/{stem}.tex"
        if not record.get("importado") or stem not in texts:
            out.append((late, "tesis-paper-sin-importar", f"{pid} no tiene capítulo (tesis.py importar).", structure))
            continue
        chapter = strip_comments(texts[stem])
        titles = [re.sub(r"\s+", " ", braced(chapter, m.end() - 1)).strip()
                  for m in re.finditer(r"\\section\*?\s*(?:\[[^\]]*\]\s*)?\{", chapter)]
        if not titles or titles[-1] != "Summary":
            out.append(("error", "tesis-capitulo-sin-summary", f"{stem}.tex no cierra con la sección Summary.", file))
        elif len(re.findall(r"[A-Za-z]{2,}", chapter.rsplit("\\section", 1)[1])) < 60:
            out.append(("error", "tesis-summary-vacio",
                        f"El Summary de {stem}.tex no recoge las conclusiones del paper.", file))
        if any(ROLE_RE["related_work"].match(t) for t in titles):
            out.append(("error", "tesis-capitulo-con-estado-del-arte",
                        f"{stem}.tex repite el estado del arte; su lugar es la sección 1.3.", file))
        snapshot = run_root / PAPERS_DIR / f"{pid}.tex"
        if snapshot.is_file():
            source = snapshot.read_text(encoding="utf-8")
            source += _supplement(Path(record.get("proyecto", "")))
            allowed = numbers(source) | allowed_base | numbers(str(record.get("referencia") or ""))
            foreign = sorted(numbers(_narrative(texts[stem]), small=False) - allowed, key=float)
            if foreign:
                out.append(("error", "tesis-cifra-ajena",
                            f"{stem}.tex trae cifras que no están en su paper: {', '.join(foreign[:8])}.", file))
        changed = changed_since_import(record)
        if changed is None:
            out.append(("warning", "tesis-paper-inaccesible",
                        f"No se pudo leer el proyecto de {pid} para saber si cambió.", structure))
        elif changed:
            out.append(("warning", "tesis-paper-cambio",
                        f"El paper {pid} cambió después de importarlo: revisá el capítulo o volvé a importar.", file))
        if not str(record.get("referencia") or "").strip():
            out.append((late, "tesis-paper-sin-referencia",
                        f"{pid} no declara la referencia del paper en que se basa el capítulo.", structure))
        if not str(record.get("permiso") or "").strip():
            out.append(("warning", "tesis-paper-sin-permiso",
                        f"{pid} no declara el permiso de reutilización de la editorial (o «not required»).", structure))
        pending = figures_pending(Path(record.get("proyecto", "")))
        if pending:
            out.append(("warning", "tesis-figuras-sin-aprobar",
                        f"{pid} tiene {len(pending)} figuras sin aprobar en papersmith.", structure))
    return out


def paper_state(run_root: Path, record: dict[str, Any]) -> dict[str, Any]:
    folder = Path(record.get("proyecto", ""))
    return {
        "id": record.get("id"), "titulo": record.get("titulo"), "objetivos": record.get("objetivos"),
        "capitulo": record.get("capitulo"), "proyecto": folder.parent.name if folder.name == "paper" else folder.name,
        "secciones": record.get("secciones"), "confirmado": bool(record.get("mapa_confirmado")),
        "importado": (record.get("importado") or {}).get("fecha"),
        "cambio": changed_since_import(record) if record.get("importado") else None,
        "figuras_pendientes": len(figures_pending(folder)),
        "referencia": record.get("referencia"), "permiso": record.get("permiso"),
    }

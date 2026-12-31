#!/usr/bin/env python3
"""Graduate defense deck of a run: draft from the manuscript, validation and HTML.

The structure follows a doctoral defense: motivation, problem (one slide per
subproblem and the research question), state of the art, hypotheses, aims,
contributions, data, one block per specific objective (framework with the block
lit, approach, formulation), expected results or chapter results, products,
conclusions, references and backup. It serves the three flows (`base`, `sgr`,
`tesis`) and both thesis modalities. A module with no source is left out.

Usage:
  python3 scripts/presentacion.py borrador  RUN_ROOT [--forzar]
  python3 scripts/presentacion.py registrar RUN_ROOT
  python3 scripts/presentacion.py construir RUN_ROOT
  python3 scripts/presentacion.py estado    RUN_ROOT

Files (under RUN_ROOT):
  artefactos/presentacion/borrador.json      draft: `borrador` extracts it, the
                                             writer edits it, `registrar` records it
  artefactos/presentacion/presentacion.json  written deck (morfeo.presentacion/v1)
                                             with the digest of its sources
  redaccion/presentacion/presentacion.html   the deck, one self-contained file

`construir` uses the recorded deck or, without one, the automatic draft; the
page says which. `registrar` refuses a deck with an unknown citation, an
equation or a figure (number or image) that is not in the manuscript.

Exit codes: 0 done; 1 the deck is invalid; 2 missing input or nothing to do.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any

SCHEMA = "morfeo.presentacion/v1"
FOLDER = Path("artefactos") / "presentacion"
DRAFT_FILE = FOLDER / "borrador.json"
DECK_FILE = FOLDER / "presentacion.json"
HTML_FILE = Path("redaccion") / "presentacion" / "presentacion.html"
FIGURE_DIRS = ("sections/figuras", "logos")

MAX_BULLETS, MAX_BULLET, MAX_EQUATIONS, MAX_CARDS, MAX_TITLE = 6, 280, 3, 6, 130
DRAFT_BULLETS, DRAFT_SENTENCE = 4, 260
MAX_STATEMENT = 700  # a highlighted statement has to be read at a glance
TEXT_KEYS = ("titulo", "antetitulo", "destacado", "mensaje")
SLIDE_KEYS = {"id", "modulo", "objetivo", "vinetas", "ecuaciones", "figura", "tarjetas", "tabla", "activo", "fuente",
              *TEXT_KEYS}


def _sibling(name: str) -> Any:
    path = Path(__file__).resolve().parent / name
    spec = importlib.util.spec_from_file_location(f"_presentacion_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check_run = _sibling("check_run.py")
html = _sibling("presentacion_html.py")

NOT_PROSE = re.compile(
    r"\\begin\{(" + "|".join((*check_run.NON_PROSE_ENVS, "table", "figure", "gather", "multline", "eqnarray", "center",
                             "minipage", "tcolorbox", "quote")) + r")(\*?)\}.*?\\end\{\1\2\}|\\\[.*?\\\]", re.S)
EQUATION_RE = re.compile(
    r"\\begin\{(equation|align|gather|multline)(\*?)\}(.*?)\\end\{\1\2\}|\\\[(.*?)\\\]", re.S)
HEADING_RE = re.compile(r"\\(chapter|section|subsection)\*?(?:\[[^\]]*\])?\{((?:[^{}]|\{[^{}]*\})*)\}")
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+(?=[\"«¿¡(*A-ZÁÉÍÓÚÑ\\$])")
NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)*")
PLACEHOLDER_RE = re.compile(r"\[(?:Por definir|To be defined)|\bTODO\b|\bTBD\b|lorem ipsum", re.I)


class DeckError(Exception):
    """The deck cannot be read or recorded; `problems` lists every reason."""

    def __init__(self, problems: list[str]) -> None:
        super().__init__("\n".join(problems))
        self.problems = problems


# --- Reading the manuscript ---------------------------------------------------

def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def read_json(path: Path) -> Any:
    try:
        return json.loads(read(path) or "null")
    except ValueError:
        return None


def without_comments(tex: str) -> str:
    """Comment lines go whole, so a comment never splits a paragraph; the rest lose their tail."""
    return "\n".join(check_run.strip_comment(line) for line in tex.splitlines() if not line.lstrip().startswith("%"))


def _macro(tex: str, name: str) -> str:
    match = re.search(r"\\newcommand\{\\" + name + r"\}\{(.*)\}[ \t]*(?:%.*)?$", tex, re.M)
    value = match.group(1).strip() if match else ""
    return "" if PLACEHOLDER_RE.search(value) else html.plain(value)


def _group(text: str, start: int) -> tuple[str, int]:
    """Content and end of the {...} that opens at `start`."""
    depth, position = 0, start
    while position < len(text):
        char = text[position]
        if char == "\\":
            position += 2
            continue
        depth += {"{": 1, "}": -1}.get(char, 0)
        position += 1
        if depth == 0:
            return text[start + 1:position - 1], position
    return text[start + 1:], len(text)


def math_macros(tex: str) -> dict[str, Any]:
    """`\\newcommand` and `\\DeclareMathOperator` of the preamble, for MathJax to know them."""
    macros: dict[str, Any] = {}
    preamble = without_comments(tex).split(r"\begin{document}")[0]
    for match in re.finditer(r"\\(?:re)?newcommand\*?\{?\\([A-Za-z]+)\}?(?:\[(\d)\])?\s*(?=\{)", preamble):
        body, _ = _group(preamble, match.end())
        macros[match.group(1)] = [body, int(match.group(2))] if match.group(2) else body
    for match in re.finditer(r"\\DeclareMathOperator(\*?)\{\\([A-Za-z]+)\}\s*(?=\{)", preamble):
        body, _ = _group(preamble, match.end())
        macros[match.group(2)] = rf"\operatorname{match.group(1)}{{{body}}}"
    return macros


class Manuscript:
    """What the deck needs from a run. Sections are read once, without comments."""

    def __init__(self, run_root: Path) -> None:
        self.root = Path(run_root)
        self.redaccion = self.root / "redaccion"
        self.flujo = check_run.detect_flujo(self.root)
        self.lang = _sibling("language.py").run_lang(self.root)
        self.sections = {p.stem: without_comments(read(p)) for p in sorted((self.redaccion / "sections").glob("*.tex"))}
        self.main = read(self.redaccion / "main.tex")
        self.cover = without_comments(read(self.redaccion / "datos_proyecto.tex")) or without_comments(self.main)
        self.bib = html.parse_bib(read(self.redaccion / "refs.bib"))
        data = read_json(self.root / "artefactos" / "tesis" / "estructura.json") if self.flujo == "tesis" else None
        self.thesis = data if isinstance(data, dict) else {}
        self.final = self.thesis.get("modalidad") == "final"

    def tex(self, *names: str) -> str:
        return "\n\n".join(self.sections[n] for n in names if n in self.sections)

    def source(self, *names: str) -> str:
        return ", ".join(f"{n}.tex" for n in names if n in self.sections)

    def figure(self, prefix: str) -> list[str]:
        """Rendered figures `fig_<prefix>*`, as paths under redaccion/."""
        folder = self.redaccion / "sections" / "figuras"
        return [f"sections/figuras/{p.name}" for p in sorted(folder.glob(f"fig_{prefix}*-preview-1.png"))]

    def digests(self) -> dict[str, str]:
        return {name: hashlib.sha256(text.encode("utf-8")).hexdigest() for name, text in self.sections.items()}


def sentences(paragraph: str) -> list[str]:
    parts = SENTENCE_RE.split(paragraph)
    joined: list[str] = []
    for part in parts:  # "et al. (2024)", "e.g. X" and "p. ej. X" do not end a sentence
        if joined and re.search(r"(?:\bal|\bej|\be\.g|\bi\.e|\bvs|\bFig|\bEq|\bDr|\bProf|\b[A-Z])\.$", joined[-1]):
            joined[-1] += " " + part
        else:
            joined.append(part)
    return [s.strip() for s in joined if s.strip()]


def paragraphs(tex: str) -> list[str]:
    """Narrative paragraphs as slide text: math and \\cite stay, other markup goes."""
    tex = NOT_PROSE.sub("\n\n", tex)
    tex = HEADING_RE.sub("\n\n", tex)
    tex = re.sub(r"\\(?:begin|end)\{[^}]*\}(?:\[[^\]]*\])?", "\n\n", tex)
    tex = re.sub(r"\\item(?:\[[^\]]*\])?|\\\\(?:\[[^\]]*\])?", "\n\n", tex)
    tex = re.sub(r"\\(?:input|label|noindent|clearpage|newpage|medskip|bigskip|smallskip|centering|setcounter|vspace|hspace"
                 r"|addcontentsline|renewcommand|setlength|small|footnotesize|normalsize)\*?(?![A-Za-z])(?:\{[^{}]*\})*", " ", tex)
    result = []
    for block in re.split(r"\n\s*\n", tex):
        text = re.sub(r"\s+", " ", html.outside_math(block, html.plain)).strip()
        if len(text.split()) >= 8:
            result.append(text)
    return result


def _speakable(sentence: str) -> bool:
    """A sentence that stands alone on a slide: no cross reference, no markup left, balanced math."""
    left = html.CITE_RE.sub("", html.MATH_RE.sub("", sentence))
    return "\\" not in left and "{" not in left and "$" not in left and len(left.split()) >= 6


def key_sentences(tex: str, limit: int) -> list[str]:
    """One sentence per paragraph, spread evenly over the text: the first that brings evidence
    (a citation or a figure) and fits, else the first that fits."""
    found = []
    for paragraph in paragraphs(tex):
        options = [s for s in sentences(paragraph) if _speakable(s)]
        short = [s for s in options if len(html.CITE_RE.sub("", s)) <= DRAFT_SENTENCE]
        fit = next((s for s in short if html.CITE_RE.search(s) or re.search(r"\d", s)), short[0] if short else None)
        if fit:
            found.append(fit)
    if len(found) <= limit:
        return found
    return [found[round(i * (len(found) - 1) / (limit - 1))] for i in range(limit)] if limit > 1 else found[:1]


def equations(tex: str) -> list[str]:
    """Display equations, literal but for the environment and the \\label."""
    out = []
    for match in EQUATION_RE.finditer(tex):
        body = match.group(3) if match.group(3) is not None else match.group(4)
        body = re.sub(r"\\label\{[^}]*\}|\\(?:nonumber|notag)\b", "", body).strip()
        body = re.sub(r"\n\s*\n", "\n", body)
        if not body:
            continue
        if match.group(1) in ("align", "gather", "multline"):
            inner = "aligned" if match.group(1) == "align" else "gathered"
            body = rf"\begin{{{inner}}}{body}\end{{{inner}}}"
        out.append(body)
    return out


def split_at(tex: str, *levels: str) -> list[tuple[str, str]]:
    """[(title, body)] of the headings of those levels; what precedes the first one has no title."""
    marks = [m for m in HEADING_RE.finditer(tex) if m.group(1) in levels]
    if not marks:
        return [("", tex)]
    blocks = [("", tex[:marks[0].start()])]
    for mark, following in zip(marks, [*marks[1:], None]):
        blocks.append((html.plain(mark.group(2)).strip(), tex[mark.end():following.start() if following else len(tex)]))
    return blocks


def items(tex: str) -> list[str]:
    match = re.search(r"\\begin\{(enumerate|itemize)\}(?:\[[^\]]*\])?(.*?)\\end\{\1\}", tex, re.S)
    if not match:
        return []
    parts = re.split(r"\\item(?:\[[^\]]*\])?", match.group(2))[1:]
    return [re.sub(r"\s+", " ", html.outside_math(p, html.plain)).strip() for p in parts if p.strip()]


def _texts(entries: Any, *keys: str) -> list[str]:
    result = []
    for entry in entries if isinstance(entries, list) else []:
        value = next((str(entry[k]).strip() for k in keys if isinstance(entry, dict) and str(entry.get(k) or "").strip()), "")
        if value:
            result.append(value)
    return result


# --- Draft --------------------------------------------------------------------

T = {
    "es": {"motivacion": "Motivación", "arbol": "Árbol de problemas", "subproblema": "Subproblema {n}",
           "pregunta": "Pregunta de investigación", "arte": "Estado del arte", "mapa": "Mapa de la literatura",
           "hipotesis": "Hipótesis", "general": "Objetivo general", "especificos": "Objetivos específicos",
           "aportes": "Aportes", "marco": "Marco metodológico", "datos": "Datos", "enfoque": "Enfoque y diseño",
           "objetivo": "Objetivo {n}", "formulacion": "Formulación", "esperados": "Resultados esperados",
           "cronograma": "Cronograma", "productos": "Productos", "conclusiones": "Conclusiones",
           "futuro": "Trabajo futuro", "limitaciones": "Limitaciones", "teoria": "Fundamentos", "problema": "Problema"},
    "en": {"motivacion": "Motivation", "arbol": "Problem tree", "subproblema": "Subproblem {n}",
           "pregunta": "Research question", "arte": "State of the art", "mapa": "Literature map",
           "hipotesis": "Hypotheses", "general": "General aim", "especificos": "Specific aims",
           "aportes": "Contributions", "marco": "Methodological framework", "datos": "Data",
           "enfoque": "Approach and design", "objetivo": "Aim {n}", "formulacion": "Formulation",
           "esperados": "Expected results", "cronograma": "Schedule", "productos": "Products",
           "conclusiones": "Conclusions", "futuro": "Future work", "limitaciones": "Limitations",
           "teoria": "Foundations", "problema": "Problem statement"},
}
NAMES = {  # role -> sections, per family of flows
    "propuesta": {"motivacion": ("02_justificacion",), "problema": ("03_descripcion_problema",),
                  "arte": ("04_estado_arte",), "hipotesis": ("05_hipotesis",), "general": ("06_objetivo_general",),
                  "especificos": ("07_objetivos_especificos",), "teoria": ("08_marco_conceptual",),
                  "metodo": ("10_metodologia",), "esperados": ("11_resultados_esperados",),
                  "productos": ("15_productos_esperados",)},
    "tesis": {"motivacion": ("51_motivation",), "problema": ("52_problem_statement",),
              "arte": ("53_state_of_the_art",), "hipotesis": ("54_hypotheses",), "general": ("55_objectives",),
              "especificos": ("55_objectives",), "aportes": ("56_contributions",), "datos": ("57_data",),
              "teoria": ("58_foundations",), "metodo": ("60_methodology",), "esperados": ("61_expected_results",),
              "productos": ("63_academic_products",), "conclusiones": ("64_conclusions",)},
}
DATA_TITLE = re.compile(r"\b(?:datos|data|datasets?|corpus|cohortes?)\b", re.I)
OBJECTIVE_TITLE = re.compile(r"\b(?:OE|SO|Objetivo(?: específico)?|Specific Objective|Objective|Aim)\s*\.?\s*(\d)\b", re.I)


class Drafter:
    def __init__(self, ms: Manuscript) -> None:
        self.ms, self.t = ms, T[ms.lang]
        self.names = NAMES["tesis" if ms.flujo == "tesis" else "propuesta"]
        self.slides: list[dict[str, Any]] = []
        self.objectives = self._objectives()

    def role(self, role: str) -> tuple[str, str]:
        names = self.names.get(role, ())
        return self.ms.tex(*names), self.ms.source(*names)

    def add(self, module: str, slug: str, title: str, source: str = "", **content: Any) -> None:
        """A slide, unless it would be empty. Ids stay unique by suffix."""
        content = {k: v for k, v in content.items() if v}
        if not any(k in content for k in ("vinetas", "ecuaciones", "figura", "tarjetas", "tabla", "destacado")):
            return
        taken = {s["id"] for s in self.slides}
        slide_id, n = slug, 2
        while slide_id in taken:
            slide_id, n = f"{slug}-{n}", n + 1
        self.slides.append({"id": slide_id, "modulo": module, "titulo": title, **content,
                            **({"fuente": source} if source else {})})

    def _objectives(self) -> list[str]:
        structured = _texts(self.ms.thesis.get("objetivos"), "texto")
        return structured or items(self.role("especificos")[0])

    def framework(self, active: int = 0) -> list[dict[str, str]]:
        return [{"titulo": self.t["objetivo"].format(n=n), "texto": text} for n, text in enumerate(self.objectives, 1)]

    def draft(self) -> list[dict[str, Any]]:
        for step in (self.motivation, self.problem, self.literature, self.aims, self.contributions, self.data,
                     self.method, self.outcomes, self.conclusions, self.backup):
            step()
        return self.slides

    def motivation(self) -> None:
        tex, source = self.role("motivacion")
        found = key_sentences(tex, 2 * DRAFT_BULLETS)
        for start in range(0, len(found), DRAFT_BULLETS):
            self.add("motivacion", "motivacion", self.t["motivacion"], source, vinetas=found[start:start + DRAFT_BULLETS])

    def problem(self) -> None:
        tex, source = self.role("problema")
        for figure in self.ms.figure("arbol_problemas"):
            self.add("problema", "arbol-problemas", self.t["arbol"], source, figura={"archivo": figure})
        groups = (read_json(self.ms.redaccion / "specs" / "arbol_problemas.spec.json") or {}).get("groups") or []
        cards = [(re.sub(r"^\s*(?:SP|CD|P)\s*\d\s*[·.:]\s*", "", re.sub(r"\s+", " ", str(g.get("title") or ""))),
                  _texts(g.get("causes"), "text")) for g in groups if isinstance(g, dict)]
        cards = cards or [(title, []) for title in _texts(self.ms.thesis.get("subproblemas"), "titulo")]
        families = [f.get("familias") or [] for f in self.ms.thesis.get("subproblemas") or [] if isinstance(f, dict)]
        for n, (title, causes) in enumerate(cards, start=1):
            bullets = causes or ([str(f) for f in families[n - 1]] if n <= len(families) else [])
            self.add("problema", f"subproblema-{n}", title or self.t["subproblema"].format(n=n), source,
                     antetitulo=self.t["subproblema"].format(n=n), vinetas=bullets[:MAX_BULLETS])
        if not cards:
            self.add("problema", "problema", self.t["problema"], source, vinetas=key_sentences(tex, DRAFT_BULLETS))
        question = str(self.ms.thesis.get("pregunta") or "").strip()
        if not question:
            prose = " ".join(paragraphs(tex))
            asked = re.findall(r"¿[^?]+\?", prose) or [s for s in sentences(prose) if s.endswith("?")]
            question = asked[-1] if asked else ""
        question = re.sub(r"^¿?\w", lambda m: m.group(0).upper(), question)
        self.add("problema", "pregunta", self.t["pregunta"], source, destacado=question)

    def literature(self) -> None:
        tex, source = self.role("arte")
        for figure in self.ms.figure("estado_arte"):
            self.add("estado_arte", "mapa", self.t["mapa"], source, figura={"archivo": figure})
        for title, body in split_at(tex, "subsection") if r"\subsection" in tex else split_at(tex, "section"):
            self.add("estado_arte", "arte", title or self.t["arte"], source, antetitulo=self.t["arte"] if title else "",
                     vinetas=key_sentences(body, DRAFT_BULLETS))
        tex, source = self.role("hipotesis")
        stated = _texts(self.ms.thesis.get("hipotesis"), "texto", "enunciado")
        if stated:
            ids = [str(h.get("id") or f"H{n}") for n, h in enumerate(self.ms.thesis["hipotesis"], 1)]
            self.add("estado_arte", "hipotesis", self.t["hipotesis"], source,
                     tarjetas=[{"titulo": i, "texto": text} for i, text in zip(ids, stated)][:MAX_CARDS])
        else:
            blocks = paragraphs(tex)
            if len(blocks) == 1 and len(blocks[0]) <= MAX_STATEMENT:
                self.add("estado_arte", "hipotesis", self.t["hipotesis"], source, destacado=blocks[0])
            else:
                stated = [s for block in blocks for s in sentences(block) if _speakable(s)]
                # The section argues before it states: start where it names the hypothesis.
                named = next((n for n, s in enumerate(stated) if re.search(r"hip[óo]tesis|hypothes[ie]s", s, re.I)), 0)
                if named + 1 < len(stated) and len(stated[named].split()) < 12:  # it only announces the statement
                    named += 1
                stated = stated[named:]
                self.add("estado_arte", "hipotesis", self.t["hipotesis"], source, vinetas=stated[:DRAFT_BULLETS])

    def aims(self) -> None:
        tex, source = self.role("general")
        general = str(self.ms.thesis.get("objetivo_general") or "").strip() or next(iter(paragraphs(tex)), "")
        self.add("objetivos", "objetivo-general", self.t["general"], source, destacado=general)
        self.add("objetivos", "objetivos-especificos", self.t["especificos"], self.role("especificos")[1],
                 tarjetas=self.framework()[:MAX_CARDS])

    def contributions(self) -> None:
        tex, source = self.role("aportes")
        for figure in self.ms.figure("metodologico"):
            self.add("aportes", "marco-metodologico", self.t["marco"], source, figura={"archivo": figure})
        stated = _texts(self.ms.thesis.get("aportes"), "texto")
        if stated:
            self.add("aportes", "aportes", self.t["aportes"], source, vinetas=stated[:MAX_BULLETS])
            return
        novelty = read_json(self.ms.root / "artefactos" / "novedad" / "novedad.json") or {}
        cards = [{"titulo": str(p.get("titulo") or p.get("nombre") or p.get("id")), "texto": str(p.get("resumen") or "")}
                 for p in novelty.get("pilares") or [] if isinstance(p, dict)] if isinstance(novelty, dict) else []
        self.add("aportes", "aportes", self.t["aportes"], "novedad.json" if cards else source, tarjetas=cards[:MAX_CARDS],
                 vinetas=[] if cards else key_sentences(tex, DRAFT_BULLETS))

    def data(self) -> None:
        tex, source = self.role("datos")
        for entry in self.ms.thesis.get("datasets") or []:
            if isinstance(entry, dict) and entry.get("nombre"):
                self.add("datos", "datos", str(entry["nombre"]), source, antetitulo=self.t["datos"],
                         vinetas=[str(entry[k]) for k in ("descripcion", "licencia", "etica") if entry.get(k)])
        if any(s["modulo"] == "datos" for s in self.slides):
            return
        if tex:
            for title, body in split_at(tex, "subsection"):
                self.add("datos", "datos", title or self.t["datos"], source, vinetas=key_sentences(body, DRAFT_BULLETS))
            return
        tex, source = self.role("metodo")
        for title, body in split_at(tex, "subsection"):
            if DATA_TITLE.search(title) and not OBJECTIVE_TITLE.search(title) and "conse" not in title.lower():
                self.add("datos", "datos", title, source, vinetas=key_sentences(body, DRAFT_BULLETS))

    def _objective_blocks(self) -> list[tuple[int, str, str, str]]:
        """(objective, title, body, source): a chapter per paper in the final thesis, else a heading per objective."""
        if self.ms.final:
            chapters = [n for n in self.ms.sections if re.fullmatch(r"7\d_chapter", n)]
            papers = [p for p in self.ms.thesis.get("papers") or [] if isinstance(p, dict)]
            ids = [o.get("id") for o in self.ms.thesis.get("objetivos") or [] if isinstance(o, dict)]
            by_chapter = {p.get("capitulo"): p for p in papers}
            blocks = []
            for n, name in enumerate(chapters):
                # The papers keep the order they were linked in, not that of the chapters.
                paper = by_chapter.get(name) or (papers[n] if n < len(papers) else {})
                linked = paper.get("objetivos") or []
                active = next((ids.index(o) + 1 for o in linked if o in ids), min(n + 1, len(ids) or n + 1))
                tex = self.ms.sections[name]
                title = next((html.plain(m.group(2)).strip() for m in HEADING_RE.finditer(tex) if m.group(1) == "chapter"), "")
                blocks.append((active, title, tex, self.ms.source(name)))
            return blocks
        tex, source = self.role("metodo")
        level = "subsection" if self.ms.flujo != "tesis" else "section"
        blocks = []
        for title, body in split_at(tex, level):
            match = OBJECTIVE_TITLE.search(title) or re.match(r"\s*\\label\{sec:method-OE(\d)\}", body)
            if match:
                blocks.append((int(match.group(1)), re.sub(r"^\s*(?:OE|SO)\s*\d\s*[.:·]\s*", "", title), body, source))
        return blocks

    def method(self) -> None:
        tex, source = self.role("metodo")
        blocks = self._objective_blocks()
        if not blocks:
            for title, body in split_at(tex, "subsection"):
                if not DATA_TITLE.search(title):
                    self.add("propuesta", "metodo", title or self.t["enfoque"], source, vinetas=key_sentences(body, DRAFT_BULLETS))
                    self.formulation(title, body, source)
            return
        if not self.ms.final:
            opening = [(t, b) for t, b in split_at(tex, "subsection" if self.ms.flujo != "tesis" else "section")
                       if not OBJECTIVE_TITLE.search(t) and r"\label{sec:method-OE" not in b[:80]][:2]
            self.add("propuesta", "enfoque", next((t for t, _ in opening if t), "") or self.t["enfoque"], source,
                     vinetas=key_sentences("\n\n".join(b for _, b in opening), DRAFT_BULLETS))
        for number, title, body, where in blocks:
            kicker = self.t["objetivo"].format(n=number)
            if len(self.objectives) > 1 and number <= len(self.objectives):
                self.add("propuesta", f"oe{number}-marco", title or kicker, where, antetitulo=kicker, objetivo=number,
                         tarjetas=self.framework(), activo=number)
            parts = split_at(body, "section") if self.ms.final else [("", body)]
            for part, text in parts:
                self.add("propuesta", f"oe{number}", part or title or kicker, where, antetitulo=kicker, objetivo=number,
                         vinetas=key_sentences(text, DRAFT_BULLETS if self.ms.final else MAX_BULLETS))
                self.formulation(part or title, text, where, number)

    def formulation(self, title: str, tex: str, source: str, number: int = 0, module: str = "propuesta") -> None:
        found = equations(tex)
        for start in range(0, len(found), MAX_EQUATIONS):
            self.add(module, f"oe{number}-formulacion" if number else "formulacion", title or self.t["formulacion"], source,
                     antetitulo=self.t["formulacion"], objetivo=number,
                     ecuaciones=[{"tex": tex} for tex in found[start:start + MAX_EQUATIONS]])

    def outcomes(self) -> None:
        tex, source = self.role("esperados")
        stated = [r for r in self.ms.thesis.get("resultados") or [] if isinstance(r, dict) and r.get("resultado")]
        if not self.ms.final:
            if stated:
                self.add("resultados", "resultados", self.t["esperados"], source, tarjetas=[
                    {"titulo": self.t["objetivo"].format(n=n), "texto": str(r["resultado"]),
                     "vinetas": [str(r[k]) for k in ("entregable", "verificacion") if r.get(k)]}
                    for n, r in enumerate(stated[:MAX_CARDS], 1)])
            else:
                self.add("resultados", "resultados", self.t["esperados"], source, vinetas=key_sentences(tex, DRAFT_BULLETS + 1))
            for figure in (self.ms.figure("gantt") or self.ms.figure("cronograma"))[:1]:
                self.add("resultados", "cronograma", self.t["cronograma"], figura={"archivo": figure})
        tex, source = self.role("productos")
        products = [p for p in self.ms.thesis.get("productos") or [] if isinstance(p, dict)]
        if products:
            rows = [[str(p.get("tipo") or ""), str(p.get("referencia") or p.get("titulo") or ""), str(p.get("estado") or "")]
                    for p in products]
            self.add("productos", "productos", self.t["productos"], source, tabla=[["Type", "Product", "Status"], *rows])
        else:
            self.add("productos", "productos", self.t["productos"], source, vinetas=key_sentences(tex, DRAFT_BULLETS))

    def conclusions(self) -> None:
        tex, source = self.role("conclusiones")
        for title, body in split_at(tex, "section"):
            if title:
                self.add("conclusiones", "conclusiones", title, source, vinetas=key_sentences(body, DRAFT_BULLETS + 1))

    def backup(self) -> None:
        tex, source = self.role("teoria")
        for title, body in split_at(tex, "subsection"):
            self.formulation(title, body, source, module="respaldo")
        for figure in self.ms.figure("arbol_objetivos"):
            self.add("respaldo", "arbol-objetivos", self.t["especificos"], figura={"archivo": figure})


def cover_of(ms: Manuscript) -> dict[str, Any]:
    tex = ms.cover
    title = _macro(tex, "TituloProyecto")
    lines: list[str] = []
    if ms.flujo == "tesis":
        advisors = [a for a in (_macro(tex, "DirectorTesis"), _macro(tex, "CodirectorTesis")) if a]
        lines = [f"{html.WORDS[ms.lang]['director']}: {', '.join(advisors)}"] if advisors else []
        lines += [v for v in (_macro(tex, m) for m in ("GradoTesis", "GrupoInvestigacion", "Facultad")) if v]
        author, date = _macro(tex, "AutorTesis"), _macro(tex, "FechaEntrega") or _macro(tex, "AnioEntrega")
    else:
        author, date = _macro(tex, "InvestigadorPrincipal"), ""
        lines = [v.strip() for v in re.split(r"\\\\(?:\[[^\]]*\])?", _macro(tex, "AfiliacionProyecto")) if v.strip()]
    if not title:  # runs older than datos_proyecto.tex carry the cover in main.tex
        block = re.search(r"\\begin\{center\}(.*?)\\end\{center\}", tex.split(r"\begin{document}")[-1], re.S)
        groups, position = [], 0
        while block and (start := block.group(1).find("{\\", position)) >= 0:
            body, position = _group(block.group(1), start)
            clean = [html.plain(re.sub(r"^\s*(?:\\[a-zA-Z]+\s*)+", "", part)) for part in re.split(r"\\\\(?:\[[^\]]*\])?", body)]
            groups.append([c for c in (re.sub(r"\s+", " ", c).strip() for c in clean) if c])
        groups = [g for g in groups if g and "\\" not in " ".join(g)]
        title = " ".join(groups[0]) if groups else ""
        author = author or (re.sub(r"^[^:]{0,40}:\s*", "", " ".join(groups[1])) if len(groups) > 1 else "")
        lines = lines or [line for g in groups[2:] for line in g]
    return {"titulo": title, "autor": author, "lineas": lines, "fecha": date}


def draft_deck(ms: Manuscript) -> dict[str, Any]:
    cover = cover_of(ms)
    return {"schema": SCHEMA, "estado": "borrador", "modalidad": "final" if ms.final else "propuesta",
            "titulo": cover.pop("titulo"), "titulo_corto": "", "portada": cover, "diapositivas": Drafter(ms).draft()}


# --- Validation ---------------------------------------------------------------

def _squeeze(tex: str) -> str:
    """An equation without spacing, labels or the wrapper of its environment: what must be literal."""
    tex = re.sub(r"\\label\{[^}]*\}|\\(?:nonumber|notag)\b|\\(?:begin|end)\{(?:aligned|gathered)\}", "", tex)
    return re.sub(r"\s+", "", tex)


def _slide_texts(slide: dict[str, Any]) -> list[str]:
    texts = [slide.get(k) for k in TEXT_KEYS] + list(slide.get("vinetas") or [])
    texts += [value for eq in slide.get("ecuaciones") or [] for value in (eq.get("titulo"), eq.get("nota"))]
    texts += [cell for row in slide.get("tabla") or [] for cell in row]
    for card in slide.get("tarjetas") or []:
        texts += [card.get("titulo"), card.get("texto"), *(card.get("vinetas") or [])]
    texts.append((slide.get("figura") or {}).get("leyenda"))
    return [t for t in texts if t]


def _shape(deck: Any) -> list[str]:
    """Problems of form; with any of them the content is not worth checking."""
    if not isinstance(deck, dict) or deck.get("schema") != SCHEMA:
        return [f"El archivo debe ser un objeto JSON con schema {SCHEMA}."]
    slides, problems = deck.get("diapositivas"), []
    if not isinstance(slides, list) or not slides:
        return ["diapositivas debe ser una lista no vacía."]
    writable = [m for m in html.MODULE_IDS if m not in html.GENERATED]
    seen: set[str] = set()
    for n, slide in enumerate(slides, start=1):
        if not isinstance(slide, dict):
            problems.append(f"La diapositiva {n} debe ser un objeto.")
            continue
        name = f"Diapositiva {n} ({slide.get('id')})"
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", str(slide.get("id") or "")):
            problems.append(f"{name}: id debe usar solo minúsculas, números y guiones.")
        elif slide["id"] in seen:
            problems.append(f"{name}: id repetido.")
        seen.add(str(slide.get("id")))
        if slide.get("modulo") not in writable:
            problems.append(f"{name}: modulo debe ser uno de {', '.join(writable)}.")
        if unknown := set(slide) - SLIDE_KEYS:
            problems.append(f"{name}: campos desconocidos: {', '.join(sorted(unknown))}.")
        if not isinstance(slide.get("titulo"), str) or not slide["titulo"].strip():
            problems.append(f"{name}: falta titulo.")
        bad = [k for k in TEXT_KEYS if not isinstance(slide.get(k, ""), str)]
        bad += [k for k in ("vinetas",) if not _strings(slide.get(k, []))]
        rows = slide.get("tabla", [])
        bad += [] if isinstance(rows, list) and all(_strings(r) for r in rows) else ["tabla"]
        cards = slide.get("tarjetas", [])
        if not isinstance(cards, list) or not all(isinstance(c, dict) and isinstance(c.get("titulo"), str)
                                                  and isinstance(c.get("texto", ""), str)
                                                  and _strings(c.get("vinetas", [])) for c in cards):
            bad.append("tarjetas")
        eqs = slide.get("ecuaciones", [])
        if not isinstance(eqs, list) or not all(isinstance(e, dict) and isinstance(e.get("tex"), str)
                                                and all(isinstance(e.get(k, ""), str) for k in ("titulo", "nota")) for e in eqs):
            bad.append("ecuaciones")
        figure = slide.get("figura")
        if figure is not None and not (isinstance(figure, dict) and isinstance(figure.get("archivo"), str)
                                       and isinstance(figure.get("leyenda", ""), str)):
            bad.append("figura")
        for key in ("objetivo", "activo"):
            if key in slide and (isinstance(slide[key], bool) or not isinstance(slide[key], int)):
                bad.append(key)
        problems += [f"{name}: {key} no tiene la forma esperada." for key in bad]
    return problems


def _strings(value: Any) -> bool:
    return isinstance(value, list) and all(isinstance(v, str) for v in value)


def figure_path(redaccion: Path, name: str) -> Path | None:
    """A figure the deck may embed: an image inside the figure folders of redaccion/."""
    target = (redaccion / name).resolve()
    allowed = any(target.is_relative_to((redaccion / d).resolve()) for d in FIGURE_DIRS)
    return target if allowed and target.suffix.lower() in html.IMAGE_TYPES and target.is_file() else None


def validate(deck: Any, ms: Manuscript, written: bool = True) -> list[str]:
    """Why the deck cannot be used. `written` adds what is asked of a deck written for the talk."""
    problems = _shape(deck)
    if problems:
        return problems
    manuscript = "\n".join([*ms.sections.values(), ms.main, ms.cover, json.dumps(ms.thesis, ensure_ascii=False)])
    specs = "\n".join(read(p) for p in [*(ms.redaccion / "specs").glob("*.json"),
                                       ms.root / "artefactos" / "novedad" / "novedad.json"])
    literal = _squeeze(without_comments(manuscript))
    numbers = set(NUMBER_RE.findall(manuscript + specs))
    order = {m: i for i, m in enumerate(html.MODULE_IDS)}
    last = 0
    for slide in deck["diapositivas"]:
        name = f"{slide['id']}"
        if order[slide["modulo"]] < last:
            problems.append(f"{name}: el módulo {slide['modulo']} está fuera de orden.")
        last = max(last, order[slide["modulo"]])
        texts = _slide_texts(slide)
        joined = "\n".join(texts)
        for match in html.CITE_RE.finditer(joined):
            for key in (k.strip() for k in match.group("keys").split(",")):
                if key and key not in ms.bib:
                    problems.append(f"{name}: la cita {key} no está en refs.bib.")
        for eq in slide.get("ecuaciones") or []:
            if not eq["tex"].strip() or _squeeze(eq["tex"]) not in literal:
                problems.append(f"{name}: la ecuación «{eq['tex'].strip()[:60]}» no es literal del manuscrito.")
        if (figure := slide.get("figura")) and figure_path(ms.redaccion, figure["archivo"]) is None:
            problems.append(f"{name}: la figura {figure['archivo']} no existe en {' ni en '.join(FIGURE_DIRS)}.")
        if not written:
            continue
        spoken = html.CITE_RE.sub("", html.MATH_RE.sub("", joined))
        for number in sorted(set(NUMBER_RE.findall(spoken))):
            if len(number) > 1 and number not in numbers:
                problems.append(f"{name}: la cifra {number} no está en el manuscrito.")
        if re.search(r"\s[—–]\s|--|—", spoken):
            problems.append(f"{name}: usa coma, punto y coma o paréntesis en lugar de rayas.")
        if PLACEHOLDER_RE.search(joined):
            problems.append(f"{name}: queda texto provisional.")
        if len(slide["titulo"]) > MAX_TITLE:
            problems.append(f"{name}: el título pasa de {MAX_TITLE} caracteres.")
        for key, limit in (("vinetas", MAX_BULLETS), ("ecuaciones", MAX_EQUATIONS), ("tarjetas", MAX_CARDS)):
            if len(slide.get(key) or []) > limit:
                problems.append(f"{name}: {key} admite como máximo {limit}; divide la diapositiva.")
        if len(html.CITE_RE.sub("", slide.get("destacado") or "")) > MAX_STATEMENT:
            problems.append(f"{name}: destacado pasa de {MAX_STATEMENT} caracteres.")
        for bullet in slide.get("vinetas") or []:
            if len(html.CITE_RE.sub("", bullet)) > MAX_BULLET:
                problems.append(f"{name}: una viñeta pasa de {MAX_BULLET} caracteres.")
    if written:
        # The defense structure: a module that the manuscript can fill cannot be missing.
        expected = Drafter(ms)
        expected.draft()
        present = {s["modulo"] for s in deck["diapositivas"]}
        for module in dict.fromkeys(s["modulo"] for s in expected.slides if s["modulo"] != "respaldo"):
            if module not in present:
                problems.append(f"Falta el módulo {module}, que sí tiene fuente en el manuscrito.")
        covered = {s.get("objetivo") for s in deck["diapositivas"]}
        for number in sorted({s["objetivo"] for s in expected.slides if s.get("objetivo")}):
            if number not in covered:
                problems.append(f"Ninguna diapositiva desarrolla el objetivo {number} (campo objetivo).")
    return problems


# --- Files ----------------------------------------------------------------------

def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def load_deck(ms: Manuscript) -> tuple[dict[str, Any], bool]:
    """(deck, stale): the recorded deck, or the automatic draft when there is none."""
    path = ms.root / DECK_FILE
    if not path.is_file():
        deck = draft_deck(ms)
        if not deck["diapositivas"]:
            raise DeckError(["El manuscrito no tiene secciones redactadas para armar la presentación."])
        return deck, False
    deck = read_json(path)
    if problems := validate(deck, ms, written=False):
        raise DeckError([f"{DECK_FILE.as_posix()}: {p}" for p in problems])
    return deck, deck.get("digests") != ms.digests()


def state(run_root: Path) -> dict[str, Any]:
    ms = Manuscript(run_root)
    deck, stale = load_deck(ms)
    built = ms.root / HTML_FILE
    return {"estado": "borrador" if deck["estado"] == "borrador" else ("desactualizada" if stale else "redactada"),
            "modalidad": deck["modalidad"], "diapositivas": len(deck["diapositivas"]),
            "html": HTML_FILE.as_posix() if built.is_file() else None}


def page(run_root: Path) -> str:
    """The deck as HTML: the recorded one or, without it, the automatic draft."""
    ms = Manuscript(run_root)
    deck, stale = load_deck(ms)
    return html.render(deck, ms.redaccion, ms.bib, ms.lang, math_macros(ms.main), stale, ms.root.resolve().name)


def build(run_root: Path) -> dict[str, Any]:
    """Write the HTML of the run and return its state."""
    _write(Path(run_root) / HTML_FILE, page(run_root))
    return state(run_root)


def write_draft(run_root: Path, force: bool = False) -> Path:
    """The starting point of the writer: the recorded deck when there is one, else the extraction."""
    ms = Manuscript(run_root)
    path = ms.root / DRAFT_FILE
    if path.exists() and not force:
        raise FileExistsError(f"{DRAFT_FILE.as_posix()} ya existe: edítalo o usa --forzar para extraerlo de nuevo.")
    deck, _ = load_deck(ms) if not force else (draft_deck(ms), False)
    deck.pop("digests", None)
    _write(path, json.dumps(deck, ensure_ascii=False, indent=2) + "\n")
    return path


def record(run_root: Path) -> dict[str, Any]:
    ms = Manuscript(run_root)
    path = ms.root / DRAFT_FILE
    if not path.is_file():
        raise FileNotFoundError(f"No existe {DRAFT_FILE.as_posix()}: corre antes `presentacion.py borrador`.")
    deck = read_json(path)
    if problems := validate(deck, ms):
        raise DeckError(problems)
    deck.update(estado="redactada", digests=ms.digests())
    _write(ms.root / DECK_FILE, json.dumps(deck, ensure_ascii=False, indent=2) + "\n")
    path.unlink()
    return state(run_root)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Graduate defense deck of a run")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("borrador", "registrar", "construir", "estado"):
        command = commands.add_parser(name)
        command.add_argument("run_root", type=Path)
        if name == "borrador":
            command.add_argument("--forzar", action="store_true", help="extract again and overwrite the draft")
    args = parser.parse_args(argv)
    if not (args.run_root / "redaccion").is_dir():
        print(f"error: {args.run_root} no es una corrida (falta redaccion/)", file=sys.stderr)
        return 2
    try:
        if args.command == "borrador":
            print(write_draft(args.run_root, args.forzar))
        else:
            action = {"registrar": record, "construir": build, "estado": state}[args.command]
            print(json.dumps(action(args.run_root), ensure_ascii=False, indent=2))
    except DeckError as err:
        print("\n".join(f"- {p}" for p in err.problems), file=sys.stderr)
        return 1
    except OSError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

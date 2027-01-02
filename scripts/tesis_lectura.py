"""How a thesis reads: headings, running prose, definitions and length (flow `tesis`).

Used by `scripts/tesis.py`. Almost every finding here is a warning: these checks
point at a place to read again, and the writer decides. Only text printed off the
sheet is an error, and only with `--final`. The contract they measure is
the skill `.claude/skills/lectura-tesis/SKILL.md`.

`compare` is the guard of a restructuring: it takes the whole manuscript before
and after, so a sentence may move from one file to another, and reports every
figure, citation and label that was lost or appeared.
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_run  # noqa: E402

SHORT_HEADING = 90  # words of a subsection that stands alone without a table, a figure or an equation
LEVELS = {"chapter": 0, "section": 1, "subsection": 2, "subsubsection": 3}
LOST_TEXT = 15.0  # points: from here on, a page that is too high prints text below the sheet
LAST_PAGE = "tesis:last-page"  # label that plantilla-tesis/main.tex leaves at the end of the document

# Headings the guide asks for, whatever their length.
REQUIRED_LABEL = re.compile(r"sec:(?:soa-|problem-|method-|research-question|objectives|general-objective|specific-objectives)")
REQUIRED_TITLES = {"research question", "open issues", "general objective", "specific objectives", "summary"}
DATA = "57_data"  # one subsection per dataset
FOUNDATIONS = "58_foundations"
AI_DECLARATION = "65_ai_declaration"
# Chapters, methodology, results, schedule, products and conclusions: running prose.
RUNNING_PROSE = re.compile(r"(?:6[0-4]|7\d)_")
# Where a test or a measure is used after the foundations.
AFTER_FOUNDATIONS = re.compile(r"(?:60|64|7\d)_")

HEADING_RE = re.compile(r"\\(chapter|section|subsection|subsubsection)\*?\s*(?:\[[^\]]*\])?\s*"
                        r"\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}")
SUPPORT_RE = re.compile(r"\\begin\{(?:figure|table|longtable|xltabular|sidewaystable|sidewaysfigure|equation|align|gather|"
                        r"multline|tikzpicture|algorithm)\*?\}|\\\[|\\input\{|\\includegraphics")
FLOAT_RE = re.compile(r"\\begin\{(table\*?|figure\*?|longtable|xltabular|sidewaystable|sidewaysfigure|equation\*?|align\*?|"
                      r"gather\*?|multline\*?|algorithm)\}.*?\\end\{\1\}", re.S)
TITLE_IN_PARAGRAPH_RE = re.compile(
    r"\\(?:sub)?paragraph\*?\s*\{(?P<command>[^{}]*)\}"
    r"|(?:^|\n[ \t]*\n)[ \t]*(?:\\noindent\s*)?(?:\\label\{[^}]*\}\s*)?"
    r"\\(?:textbf|textit|emph)\{(?P<run>[^{}]{2,90}[.:])\}"
    r"|(?:^|\n[ \t]*\n)[ \t]*(?:\\noindent\s*)?(?:\\label\{[^}]*\}\s*)?"
    r"\\(?:textbf|textit|emph)\{(?P<colon>[^{}]{2,90})\}[.:]")
DESCRIPTION_RE = re.compile(r"\\begin\{description\}")
REF_RE = re.compile(r"\\(?:[cC]ref|ref|autoref)\*?\{([^}]+)\}")

# Names a chapter may use and the foundations must explain. One pattern for each
# accepted way of writing the same thing.
MEASURES = {
    "Diebold-Mariano test": r"Diebold[\s~-]+(?:and[\s~]+)?Mariano",
    "Wilcoxon test": r"Wilcoxon",
    "Friedman test": r"Friedman",
    "Nemenyi test": r"Nemenyi",
    "Holm correction": r"\bHolm\b",
    "Bonferroni correction": r"Bonferroni",
    "Student t test": r"\bt[\s~-]+test\b|\$t\$[\s~-]+test",
    "ANOVA": r"\bANOVA\b",
    "Mann-Whitney test": r"Mann[\s~-]+Whitney",
    "McNemar test": r"McNemar",
    "Kolmogorov-Smirnov test": r"Kolmogorov",
    "permutation test": r"\bpermutation[\s~]+tests?\b",
    "bootstrap": r"\bbootstrap",
    "confidence interval": r"\bconfidence[\s~]+intervals?\b",
    "MAE": r"\bMAE\b|mean absolute error",
    "RMSE": r"\bRMSE\b|root mean squared error",
    "MAPE": r"\bMAPE\b|mean absolute percentage error",
    "MASE": r"\bMASE\b|mean absolute scaled error",
    "pinball loss": r"\bpinball\b",
    "cross-entropy": r"\bcross[\s~-]+entropy\b",
    "Huber cost": r"\bHuber\b",
    "focal loss": r"\bfocal loss\b",
    "AUC": r"\bAU(?:RO)?C\b|area under the (?:ROC|receiver)",
    "F1 score": r"\bF\$?_?\{?1\}?\$?[\s~-]+(?:score|measure)\b",
    "balanced accuracy": r"\bbalanced accuracy\b",
    "Cohen's kappa": r"\b[Kk]appa\b",
    "intersection over union": r"\bIoU\b|intersection over union",
    "Dice": r"\bDice\b",
}


@dataclass
class Heading:
    level: int
    title: str
    body: str  # up to the next heading of any level
    leaf: bool  # the next heading is not a child of this one


def clean(text: str) -> str:
    return "\n".join(check_run.strip_comment(line) for line in text.splitlines())


def words(text: str) -> int:
    """Words of prose: no tables, drawings, equations, labels or citation keys."""
    body = FLOAT_RE.sub(" ", clean(text))
    body = re.sub(r"\\(?:label|[cC]?ref|eqref|autoref|input|url|href)\*?\{[^}]*\}", " ", body)
    body = re.sub(r"\$[^$]*\$", " ", check_run.CITE_RE.sub(" ", body))
    body = re.sub(r"\\[a-zA-Z]+\*?|[{}~\\]", " ", body)
    return len(re.findall(r"[^\W\d_][\w'’-]*", body))


def headings(text: str) -> list[Heading]:
    source = clean(text)
    marks = list(HEADING_RE.finditer(source))
    found = []
    for index, mark in enumerate(marks):
        following = marks[index + 1] if index + 1 < len(marks) else None
        level = LEVELS[mark.group(1)]
        found.append(Heading(level, re.sub(r"\s+", " ", mark.group(2)).strip(),
                             source[mark.end():following.start() if following else len(source)],
                             following is None or LEVELS[following.group(1)] <= level))
    return found


def _names(titles: list[str]) -> str:
    return "; ".join(f"«{title}»" for title in titles)


def check_headings(out: Any, stem: str, text: str, file: str) -> None:
    short, bare = [], []
    for heading in headings(text):
        label = re.match(r"\s*\\label\{([^}]+)\}", heading.body)
        required = (label and REQUIRED_LABEL.match(label.group(1))) or heading.title.lower() in REQUIRED_TITLES \
            or (stem == DATA and heading.level == 2)
        count, supported = words(heading.body), SUPPORT_RE.search(heading.body)
        if not heading.leaf:
            if count == 0 and not supported:
                bare.append(heading.title)
        elif heading.level >= 2 and not required and not supported and count < SHORT_HEADING:
            short.append(f"{heading.title} ({count})")
    if short:
        out.add("warning", "tesis-apartado-corto",
                f"Apartados de menos de {SHORT_HEADING} palabras y sin tabla, figura ni ecuación: {_names(short)}. "
                "Uní cada uno con su vecino y conservá su \\label al inicio del párrafo.", file)
    if bare:
        out.add("warning", "tesis-encabezados-seguidos",
                f"Encabezados seguidos de otro encabezado, sin texto en medio: {_names(bare)}. "
                "Falta la oración que dice qué reúne el bloque.", file)


def check_running_prose(out: Any, text: str, file: str) -> None:
    source = FLOAT_RE.sub("\n\n", clean(text))
    titles = [next(group for group in match.groups() if group is not None).strip()
              for match in TITLE_IN_PARAGRAPH_RE.finditer(source)]
    if titles:
        out.add("warning", "tesis-titulo-en-parrafo",
                f"Párrafos que abren con un título: {_names(titles[:6])}. Empezá con la afirmación y unila con el párrafo "
                "anterior.", file)
    if DESCRIPTION_RE.search(source):
        out.add("warning", "tesis-titulo-en-parrafo", "Una lista description reemplaza el texto corrido.", file)


def check_self_references(out: Any, text: str, file: str) -> None:
    """A merge can leave a paragraph that sends the reader to the section it is in."""
    for heading in headings(text):
        own = set(re.findall(r"\\label\{(sec:[^}]+|[\w-]+-sec:[^}]+)\}", heading.body))
        for match in REF_RE.finditer(heading.body):
            for label in (key.strip() for key in match.group(1).split(",")):
                if label in own:
                    out.add("warning", "tesis-remision-propia",
                            f"«{heading.title}» remite a {label}, que está en el mismo apartado.", file)


def check_measures(out: Any, texts: dict[str, str], file: str) -> None:
    """Every cost, measure and test a chapter uses is explained in the foundations."""
    if FOUNDATIONS not in texts:
        return
    base = clean(texts[FOUNDATIONS])
    missing: dict[str, list[str]] = {}
    for stem in (s for s in texts if AFTER_FOUNDATIONS.match(s)):
        chapter = clean(texts[stem])
        for name, pattern in MEASURES.items():
            if re.search(pattern, chapter) and not re.search(pattern, base):
                missing.setdefault(name, []).append(stem)
    if missing:
        out.add("warning", "tesis-medida-sin-fundamento",
                "Costos, métricas o pruebas que un capítulo usa y los fundamentos no explican: "
                + "; ".join(f"{name} ({', '.join(stems)})" for name, stems in missing.items()) + ".", file)


def length(run_root: Path) -> dict[str, int | None]:
    """Numbered pages and printed references of the last compilation; None without one."""
    aux = run_root / "redaccion" / "main.aux"
    text = aux.read_text(encoding="utf-8", errors="replace") if aux.is_file() else ""
    page = re.search(rf"\\newlabel\{{{LAST_PAGE}\}}\{{\{{[^{{}}]*\}}\{{(\d+)\}}", text)
    return {"paginas": int(page.group(1)) if page else None,
            "referencias": len(set(re.findall(r"\\bibcite\{([^}]+)\}", text))) or None}


def limits(data: dict[str, Any]) -> dict[str, tuple[int | None, int | None]]:
    """`limites` of the structure: {"paginas": [150, 170], "referencias": [null, 200]}; both are optional."""
    declared = data.get("limites")
    found = {}
    for key in ("paginas", "referencias"):
        value = declared.get(key) if isinstance(declared, dict) else None
        if isinstance(value, list) and len(value) == 2 and \
                all(v is None or (isinstance(v, int) and not isinstance(v, bool)) for v in value):
            found[key] = (value[0], value[1])
    return found


def check_length(out: Any, data: dict[str, Any], run_root: Path) -> None:
    measured = length(run_root)
    for key, (low, high) in limits(data).items():
        value = measured[key]
        if value is None:
            continue
        name = "páginas numeradas" if key == "paginas" else "referencias"
        if low is not None and value < low:
            out.add("warning", "tesis-extension", f"La tesis tiene {value} {name} y el mínimo acordado es {low}.",
                    "redaccion/main.tex")
        if high is not None and value > high:
            out.add("warning", "tesis-extension", f"La tesis tiene {value} {name} y el máximo acordado es {high}.",
                    "redaccion/main.tex")


def check_overflow(out: Any, run_root: Path) -> None:
    """A float and a long table on one page can push the text below it off the sheet.

    LaTeX only leaves an overfull vbox in the log, and the lost lines are missing
    from the PDF without any other warning.
    """
    log = run_root / "redaccion" / "main.log"
    text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    for match in re.finditer(r"Overfull \\vbox \(([\d.]+)pt too high\) has occurred while \\output is active", text):
        if float(match.group(1)) < LOST_TEXT:
            continue
        pages = re.findall(r"\[(\d+)", text[match.end():match.end() + 2000])
        where = f"cerca de la página {pages[0]}" if pages else "en una página"
        out.add("error" if out.final else "warning", "tesis-texto-fuera-de-pagina",
                f"{float(match.group(1)):.0f} pt de texto caen fuera de la hoja {where}. Suele ser una tabla larga "
                "(xltabular o longtable) en la misma página que un flotante: pasala a table o mové la figura.",
                "redaccion/main.tex")


def check(out: Any, data: dict[str, Any], run_root: Path, texts: dict[str, str]) -> None:
    for stem, text in sorted(texts.items()):
        if not re.match(r"(?:5\d|6[0-4]|7\d)_", stem):
            continue
        file = f"redaccion/sections/{stem}.tex"
        check_headings(out, stem, text, file)
        check_self_references(out, text, file)
        if RUNNING_PROSE.match(stem):
            check_running_prose(out, text, file)
    check_measures(out, texts, f"redaccion/sections/{FOUNDATIONS}.tex")
    check_length(out, data, run_root)
    check_overflow(out, run_root)
    if out.final and AI_DECLARATION not in texts:
        out.add("warning", "tesis-sin-declaracion-ia",
                f"No hay declaración de uso de IA ({AI_DECLARATION}.tex, guía §8). Si el programa no la pide, dejalo "
                "escrito en estado_propuesta.md.", f"redaccion/sections/{AI_DECLARATION}.tex")


# --- Before and after a restructuring ------------------------------------------
def _facts(texts: dict[str, str]) -> dict[str, Counter]:
    source = "\n".join(clean(text) for text in texts.values())
    facts = {"etiquetas": Counter(re.findall(r"\\label\{([^}]+)\}", source)),
             "citas": Counter(key for _, command, keys in check_run.cite_calls(source) if command != "nocite"
                              for key in keys)}
    plain = check_run.CITE_RE.sub(" ", source)
    plain = re.sub(r"\\(?:label|[cC]?ref|eqref|autoref|input|includegraphics|url|href)\*?(?:\[[^\]]*\])?\{[^}]*\}", " ", plain)
    facts["cifras"] = Counter(re.findall(r"(?<![\w.])-?\d+(?:[.,]\d+)*%?", plain.replace("\\%", "%")))
    return facts


def compare(before: dict[str, str], after: dict[str, str]) -> dict[str, dict[str, list[str]]]:
    """What the manuscript lost and gained. A citation or figure counts as lost when fewer copies are left."""
    old, new = _facts(before), _facts(after)
    return {kind: {"perdidas": sorted((old[kind] - new[kind]).elements()),
                   "nuevas": sorted((new[kind] - old[kind]).elements())} for kind in old}


def describe(result: dict[str, dict[str, list[str]]], before: dict[str, str], after: dict[str, str]) -> str:
    def count(texts: dict[str, str]) -> int:
        return sum(len(headings(text)) for stem, text in texts.items() if re.match(r"\d\d_", stem))

    lines = [f"Encabezados: {count(before)} antes, {count(after)} después."]
    for kind, change in result.items():
        for side, items in change.items():
            if items:
                shown = ", ".join(items[:20]) + (f" y {len(items) - 20} más" if len(items) > 20 else "")
                lines.append(f"{kind} {side}: {shown}")
    if len(lines) == 1:
        lines.append("Ninguna cifra, cita ni etiqueta cambió.")
    return "\n".join(lines)

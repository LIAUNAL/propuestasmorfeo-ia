#!/usr/bin/env python3
"""Verbatim quote check shared by the draft reconstruction, the jury observations and the response letter.

An element taken from a document (a cause of the problem tree read from a
draft, a jury observation, the excerpt a response letter quotes) is accepted
only when its quote appears in the source, so nothing is invented on the way.
Text extracted from a PDF breaks words at line ends and curls its quotes, and a
LaTeX source wraps words in commands, so both sides are normalized before the
comparison: Unicode NFKC, straight quotes and dashes, words rejoined across a
line-end hyphen, LaTeX comments, citations and commands dropped (their
arguments kept), whitespace collapsed and case folded. Standard library only.

Usage:
  python3 scripts/citas_textuales.py verificar --fuente PATH [--latex] --cita TEXTO [--cita TEXTO ...]
  python3 scripts/citas_textuales.py verificar --fuente PATH [--latex] --citas CITAS.json

A `.tex` source is read as LaTeX without --latex. CITAS.json is a list of
strings. Output is JSON: {"ok", "citas", "problemas": [{"indice", "codigo",
"cita"}]}, where codigo is CITA_AUSENTE (not in the source) or CITA_CORTA (fewer
than MIN_WORDS words, too little to locate). Exit codes: 0 every quote is
present; 1 some quote fails; 2 refused input, printed as {"ok": false, "code",
"message"} (FUENTE_AUSENTE, CITAS_INVALIDAS, SIN_CITAS).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

MIN_WORDS = 3

QUOTES = str.maketrans({"“": '"', "”": '"', "„": '"', "«": '"', "»": '"', "‹": '"', "›": '"',
                        "‘": "'", "’": "'", "‚": "'", "–": "-", "—": "-", "\u00ad": ""})
HYPHEN_BREAK_RE = re.compile(r"(\w)-[ \t]*\n\s*(\w)")
LATEX_COMMENT_RE = re.compile(r"(?<!\\)%.*")
LATEX_DROPPED_RE = re.compile(
    r"\\(?:cite[a-zA-Z]*|[cC]ref|ref|eqref|autoref|pageref|nameref|label|index)\*?(?:\[[^\]]*\])*\{[^}]*\}")
LATEX_SPACE_RE = re.compile(r"\\[,;:! ]|~")
LATEX_ESCAPED_RE = re.compile(r"\\([%&_#$])")
LATEX_COMMAND_RE = re.compile(r"\\[a-zA-Z@]+\*?(?:\[[^\]]*\])?")
WHITESPACE_RE = re.compile(r"\s+")


class Refused(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


def normalize(text: str, latex: bool = False, comments: bool = True) -> str:
    """Comparable form of `text`: what differs between a PDF, a LaTeX file and a typed quote is dropped.

    With `comments` off a bare percent sign is kept: in a quote it is a percentage, not a LaTeX comment.
    """
    text = unicodedata.normalize("NFKC", text).translate(QUOTES)
    if latex:
        if comments:
            text = LATEX_COMMENT_RE.sub("", text)
        text = LATEX_DROPPED_RE.sub("", text)
        text = LATEX_SPACE_RE.sub(" ", text)
        text = LATEX_ESCAPED_RE.sub(r"\1", text)
        text = LATEX_COMMAND_RE.sub("", text)
        text = text.replace("{", "").replace("}", "")
    text = HYPHEN_BREAK_RE.sub(r"\1\2", text)
    return WHITESPACE_RE.sub(" ", text).strip().casefold()


def _needles(quote: str, latex: bool) -> list[str]:
    """Forms a quote may take: as typed and, against a LaTeX source, as copied from the source."""
    forms = [normalize(quote)]
    if latex:
        forms.append(normalize(quote, latex=True, comments=False))
    return forms


def quote_present(quote: str, source: str, latex: bool = False) -> bool:
    """True when `quote` appears in `source` once both are normalized."""
    haystack = normalize(source, latex=latex)
    return any(needle and needle in haystack for needle in _needles(quote, latex))


def check_quotes(quotes: list[str], source: str, latex: bool = False) -> list[dict]:
    """Problems of each quote against `source`; an empty list means every quote holds."""
    haystack = normalize(source, latex=latex)
    problems = []
    for index, quote in enumerate(quotes):
        needles = [n for n in _needles(quote, latex) if len(n.split()) >= MIN_WORDS]
        if not needles:
            problems.append({"indice": index, "codigo": "CITA_CORTA", "cita": quote})
        elif not any(needle in haystack for needle in needles):
            problems.append({"indice": index, "codigo": "CITA_AUSENTE", "cita": quote})
    return problems


def _read_quotes(path: Path) -> list[str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Refused("CITAS_INVALIDAS", f"{path} no es un JSON legible: {exc}") from None
    if not isinstance(data, list) or not all(isinstance(q, str) for q in data):
        raise Refused("CITAS_INVALIDAS", f"{path} debe ser una lista de cadenas.")
    return data


def verify(source_path: Path, quotes: list[str], latex: bool) -> dict:
    if not source_path.is_file():
        raise Refused("FUENTE_AUSENTE", f"No existe la fuente {source_path}.")
    if not quotes:
        raise Refused("SIN_CITAS", "No llegó ninguna cita: usa --cita o --citas.")
    source = source_path.read_text(encoding="utf-8", errors="replace")
    problems = check_quotes(quotes, source, latex=latex or source_path.suffix == ".tex")
    return {"ok": not problems, "citas": len(quotes), "problemas": problems}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    verbs = parser.add_subparsers(dest="verb", required=True)
    check = verbs.add_parser("verificar", help="verifica que cada cita aparezca en la fuente")
    check.add_argument("--fuente", required=True, type=Path)
    check.add_argument("--latex", action="store_true", help="lee la fuente como LaTeX (automático con .tex)")
    check.add_argument("--cita", action="append", default=[])
    check.add_argument("--citas", type=Path, help="lista JSON de citas")
    args = parser.parse_args(argv)
    try:
        quotes = list(args.cita) + (_read_quotes(args.citas) if args.citas else [])
        result = verify(args.fuente, quotes, args.latex)
    except Refused as refusal:
        print(json.dumps({"ok": False, "code": refusal.code, "message": refusal.message}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

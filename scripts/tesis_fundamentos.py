#!/usr/bin/env python3
"""Assemble section 4.2 of a thesis (58_foundations.tex) from its parts.

Long foundations are written in parts, `artefactos/fundamentos/fN_name.tex`, one per
topic, each with its own `*.bib`. This script joins them in the order of their names
and adds the cited references to refs.bib once: a work the thesis already has keeps
its key. The section is then a product, like the generated tables: the parts are
edited, never the section. A section edited by hand is not overwritten unless
--reemplazar is given, and then a copy stays beside the parts.

    tesis_fundamentos.py RUN_ROOT [--reemplazar]

Exit codes: 0 assembled, 2 missing parts or a section edited by hand.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_run  # noqa: E402
from tesis_papers import merge_bib  # noqa: E402

PARTS_DIR = Path("artefactos") / "fundamentos"
SECTION = Path("redaccion") / "sections" / "58_foundations.tex"
HEADER_RE = re.compile(r"% ASSEMBLED by scripts/tesis_fundamentos\.py[^\n]*\n% parts:(\w+) text:(\w+)\n")


class FoundationsError(Exception):
    """A problem the operator can fix; main prints it and exits 2."""


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def parts(run_root: Path) -> list[Path]:
    """The parts in order: f0_notation, f1_..., f10_..."""
    found = [p for p in (run_root / PARTS_DIR).glob("f*.tex") if re.match(r"f\d+_", p.name)]
    return sorted(found, key=lambda p: (int(re.match(r"f(\d+)", p.name).group(1)), p.name))


def _sources(run_root: Path) -> tuple[str, str]:
    """(text of the parts, their references)."""
    text = "\n\n".join(p.read_text(encoding="utf-8").strip() for p in parts(run_root)) + "\n"
    bib = "\n\n".join(p.read_text(encoding="utf-8") for p in sorted((run_root / PARTS_DIR).glob("*.bib")))
    return text, bib


def status(run_root: Path) -> str:
    """`sin-partes`, `sin-armar`, `editada`, `desactualizada` or `al-dia`."""
    if not parts(run_root):
        return "sin-partes"
    section = run_root / SECTION
    if not section.is_file():
        return "sin-armar"
    text = section.read_text(encoding="utf-8")
    header = HEADER_RE.match(text)
    if not header or header.group(2) != _sha(text[header.end():]):
        return "editada"
    return "al-dia" if header.group(1) == _sha("\0".join(_sources(run_root))) else "desactualizada"


def assemble(run_root: Path, replace: bool = False) -> str:
    state = status(run_root)
    if state == "sin-partes":
        raise FoundationsError(f"No hay partes fN_nombre.tex en {PARTS_DIR}.")
    section = run_root / SECTION
    note = ""
    if state == "editada":
        if not replace:
            raise FoundationsError(f"{SECTION.name} se editó a mano. Pasá el cambio a su parte en {PARTS_DIR} y usá "
                                   "--reemplazar (queda una copia).")
        number = 1
        while (backup := run_root / PARTS_DIR / f"previo_{number}.tex").exists():
            number += 1
        backup.write_text(section.read_text(encoding="utf-8"), encoding="utf-8")
        note = f" La versión anterior quedó en {backup.relative_to(run_root)}."
    text, bib = _sources(run_root)
    source_hash = _sha("\0".join((text, bib)))
    used = {k for _, command, keys in check_run.cite_calls(text) if command != "nocite" for k in keys}
    mapping, added = merge_bib(run_root / "redaccion" / "refs.bib", bib, "f", used)

    def rekey(match: re.Match) -> str:
        keys = dict.fromkeys(mapping.get(k.strip(), k.strip()) for k in match.group(2).split(",") if k.strip())
        return match.group(0)[:match.start(2) - match.start(0)] + ",".join(keys) + "}"

    text = check_run.CITE_RE.sub(rekey, text)
    header = ("% ASSEMBLED by scripts/tesis_fundamentos.py from artefactos/fundamentos/. Edit the parts, not this file.\n"
              f"% parts:{source_hash} text:{_sha(text)}\n")
    section.parent.mkdir(parents=True, exist_ok=True)
    section.write_text(header + text, encoding="utf-8")
    return f"{SECTION.name}: {len(parts(run_root))} partes, {added} referencias nuevas.{note}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Arma la sección 4.2 de la tesis desde artefactos/fundamentos/.")
    parser.add_argument("run_root", type=Path)
    parser.add_argument("--reemplazar", action="store_true", help="reemplaza una sección editada a mano (guarda copia)")
    args = parser.parse_args(argv)
    try:
        print(assemble(args.run_root, args.reemplazar))
        return 0
    except (FoundationsError, OSError) as exc:
        print(f"tesis_fundamentos: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

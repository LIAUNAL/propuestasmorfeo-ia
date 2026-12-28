"""Writing structure of each thesis section, for the dashboard sections panel.

It reads the `### Tesis §N Title (`file.tex`)` blocks of `guiaTesis_Agente.md`,
the ones the dispatcher injects into each task, so the panel and the agents
always show and follow the same text. The preliminary pages share the block §0:
there each file takes the list item that names it.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from ..errors import KitError
from ..kit import get_kit_root

GUIDE = "guiaTesis_Agente.md"
_BLOCK = re.compile(r"^### Tesis (§\S+) (.+?)\s*$", re.MULTILINE)
_FILE = re.compile(r"`(\d{2}_\w+)\.tex`")
_END = re.compile(r"^(?:#{1,3} |---\s*$)", re.MULTILINE)
_GENERAL = re.compile(r"^\*\*Directrices generales de la tesis:\*\*\s*$", re.MULTILINE)
_ITEM = re.compile(r"^- (?=`)", re.MULTILINE)


def _until_next(text: str) -> str:
    end = _END.search(text)
    return (text[:end.start()] if end else text).strip()


def _preliminaries(body: str) -> dict[str, str]:
    """File stem -> its list item, for the items that open with a file name."""
    found = {}
    for item in _ITEM.split(body)[1:]:
        text = re.split(r"^- ", item, maxsplit=1, flags=re.MULTILINE)[0].strip()
        name = _FILE.match(text)
        if name:
            found[name.group(1)] = text
    return found


def parse_tesis_guide(text: str) -> dict[str, Any]:
    """`sections`: file stem -> code, title and Markdown body; `general`: the directives of every section."""
    sections: dict[str, dict[str, str]] = {}
    for match in _BLOCK.finditer(text):
        code, heading, body = match.group(1), match.group(2), _until_next(text[match.end():])
        named = _FILE.search(heading)
        if named:
            title = heading[:heading.index("(`")].strip()
            sections[named.group(1)] = {"code": code, "title": title, "body": body}
        else:
            for stem, item in _preliminaries(body).items():
                sections[stem] = {"code": code, "title": "", "body": item}
    general = _GENERAL.search(text)
    return {"sections": sections, "general": _until_next(text[general.end():]) if general else ""}


def load_tesis_guide(workspace: Path) -> dict[str, Any]:
    """The project's guide, else the bundled kit copy, with the `source` used."""
    try:
        kit = get_kit_root()
    except KitError:
        kit = None
    for base, label in ((workspace, GUIDE), (kit, f"kit/{GUIDE}")):
        if base is not None and (base / GUIDE).is_file():
            text = (base / GUIDE).read_text(encoding="utf-8", errors="replace")
            return {**parse_tesis_guide(text), "source": label}
    return {"sections": {}, "general": "", "source": None}

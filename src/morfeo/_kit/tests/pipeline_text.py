"""The `/propuesta` pipeline text, reassembled from its index and fragments.

`.claude/commands/propuesta.md` keeps the shared sections and a `## Pipeline`
index; each **Fase …** block lives in a fragment the index names in the last
cell of a table row (`.claude/commands/_propuesta-*.md`). Tests that pin the
order or the wording of the blocks read the pipeline as one text, with every
such row replaced by its fragment, so a block keeps its place between the
sections around it.
"""

from __future__ import annotations

import re
from pathlib import Path

FRAGMENT_ROW = re.compile(r"^\|.*`\.claude/commands/(_propuesta-[a-z0-9-]+\.md)` \|$")


def fragment_names(repo_root: Path) -> list[str]:
    """File names of the fragments the index points to, in pipeline order."""
    text = (repo_root / ".claude" / "commands" / "propuesta.md").read_text(encoding="utf-8")
    return [m.group(1) for line in text.split("\n") if (m := FRAGMENT_ROW.match(line))]


def read_pipeline(repo_root: Path) -> str:
    """propuesta.md with each fragment row replaced by the fragment's text."""
    commands = repo_root / ".claude" / "commands"
    lines = []
    for line in (commands / "propuesta.md").read_text(encoding="utf-8").split("\n"):
        match = FRAGMENT_ROW.match(line)
        lines.append((commands / match.group(1)).read_text(encoding="utf-8") if match else line)
    return "\n".join(lines)

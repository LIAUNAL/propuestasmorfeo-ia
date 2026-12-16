"""Read budget of the prompt files (method of papersmith 0.88, stages A and C).

An agent body is the system prompt of every dispatch and a skill or command is
read whole, so each one stays at or under READ_BUDGET bytes; text one phase or
one flow needs lives in `referencias/` and the prompt keeps a one-line
`Section reference:` pointer. Every description stays at or under 250
characters, trigger first, because the harness loads all of them each session.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
READ_BUDGET = 51_200
DESCRIPTION_BUDGET = 250
# /propuesta-continuar reads propuesta.md by line ranges (its rule is pinned by
# tests/test_token_budget.py) and about ten tests pin the order of its `Fase`
# blocks, so slicing it is a change of its own.
EXEMPT = {".claude/commands/propuesta.md"}
POINTER_RE = re.compile(r"Section reference: `(referencias/[\w.-]+\.md)`, section «([^»]+)»")


def prompt_files() -> list[Path]:
    files = sorted((REPO / ".claude" / "agents").glob("*.md")) + sorted((REPO / ".claude" / "commands").glob("*.md"))
    files += sorted((REPO / ".claude" / "skills").glob("*/SKILL.md")) + sorted((REPO / "referencias").glob("*.md"))
    return files


def description(path: Path) -> str | None:
    match = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    if not match:
        return None
    found = re.search(r"^description:[ \t]*(.*?)(?=\n[\w-]+:|\Z)", match.group(1), re.S | re.M)
    return found.group(1).strip().strip('"') if found else None


class PromptBudgetTests(unittest.TestCase):
    def test_every_prompt_file_fits_one_read(self) -> None:
        for path in prompt_files():
            name = path.relative_to(REPO).as_posix()
            if name in EXEMPT:
                continue
            with self.subTest(name):
                self.assertLessEqual(path.stat().st_size, READ_BUDGET)

    def test_every_description_is_short(self) -> None:
        for path in prompt_files():
            text = description(path)
            if text is not None:
                with self.subTest(path.relative_to(REPO).as_posix()):
                    self.assertLessEqual(len(text), DESCRIPTION_BUDGET)

    def test_every_section_reference_resolves_and_ships_in_the_kit(self) -> None:
        manifest = json.loads((REPO / "scripts" / "kit-manifest.json").read_text(encoding="utf-8"))
        pointers = 0
        for path in sorted((REPO / ".claude").rglob("*.md")):
            for target, heading in POINTER_RE.findall(path.read_text(encoding="utf-8")):
                pointers += 1
                with self.subTest(f"{path.name} -> {target} «{heading}»"):
                    reference = REPO / target
                    self.assertTrue(reference.is_file())
                    self.assertIn(f"\n## {heading}\n", reference.read_text(encoding="utf-8"))
                    self.assertIn(target, manifest["kit_paths"])
        self.assertGreater(pointers, 0)

    def test_the_sgr_and_novelty_procedures_left_the_investigador_prompt(self) -> None:
        investigador = (REPO / ".claude" / "agents" / "investigador.md").read_text(encoding="utf-8")
        sgr = (REPO / "referencias" / "investigador-sgr.md").read_text(encoding="utf-8")
        novedad = (REPO / "referencias" / "investigador-novedad.md").read_text(encoding="utf-8")
        for marker in ("scripts/cadena_valor_sgr.py", "scripts/requisitos_sgr.py check", "artefactos/sgr/hitos.json"):
            self.assertNotIn(marker, investigador)
            self.assertIn(marker, sgr)
        self.assertNotIn("scripts/novedad.py", investigador)
        self.assertIn("scripts/novedad.py", novedad)


    def test_the_stepped_command_runs_the_checker_before_each_revisor(self) -> None:
        """Deterministic precheck before the LLM gate (papersmith stage B, `write --precheck`)."""
        continuar = (REPO / ".claude" / "commands" / "propuesta-continuar.md").read_text(encoding="utf-8")
        precheck = continuar.index("**Antes del `revisor`.**")
        self.assertLess(precheck, continuar.index("**Latido (obligatorio).**"))
        rule = " ".join(continuar[precheck:continuar.index("**Latido (obligatorio).**")].split())
        for fragment in ("python3 scripts/check_run.py <RUN_ROOT>", "`--final`", "scripts/tesis.py check",
                         "`## Reglas de gate`", "sin gastar un `revisor`"):
            self.assertIn(fragment, rule)


if __name__ == "__main__":
    unittest.main()

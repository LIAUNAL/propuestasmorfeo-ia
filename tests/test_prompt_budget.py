"""Read budget of the prompt files (method of papersmith 0.88, stages A and C).

An agent body is the system prompt of every dispatch and a skill or command is
read whole, so each one stays at or under READ_BUDGET bytes; text one phase or
one flow needs lives in `referencias/` and the prompt keeps a one-line
`Section reference:` pointer. The `/propuesta` pipeline keeps its shared
sections in `propuesta.md` and its **Fase …** blocks in ported fragments. Every description stays at or under 250
characters, trigger first, because the harness loads all of them each session.
"""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tests"))
from pipeline_text import fragment_names, read_pipeline  # noqa: E402

READ_BUDGET = 51_200
DESCRIPTION_BUDGET = 250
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
            with self.subTest(path.relative_to(REPO).as_posix()):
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

    def test_the_pipeline_fragments_ship_in_the_kit_and_in_every_port(self) -> None:
        names = fragment_names(REPO)
        self.assertEqual(names, ["_propuesta-fases-0.md", "_propuesta-fases-1.md", "_propuesta-fases-2-5.md",
                                 "_propuesta-fases-6-7.md", "_propuesta-figuras.md"])
        manifest = json.loads((REPO / "scripts" / "kit-manifest.json").read_text(encoding="utf-8"))
        rules = {port: json.loads((REPO / "scripts" / f"gen-{port}.rules.json").read_text(encoding="utf-8"))
                 for port in ("opencode", "pi", "antigravity")}
        listed = {
            "opencode": rules["opencode"]["paths"]["command_files"],
            "pi": rules["pi"]["paths"]["command_files"],
            "antigravity": rules["antigravity"]["command_files"],
        }
        ports = {"opencode": ".opencode/commands", "pi": ".pi/prompts", "antigravity": ".agent/workflows"}
        for name in names:
            with self.subTest(name):
                self.assertIn(f".claude/commands/{name}", manifest["kit_paths"])
                for port, directory in ports.items():
                    self.assertIn(name, listed[port])
                    self.assertTrue((REPO / directory / name).is_file())

    def test_every_stepped_unit_finds_its_block_in_the_fragment_it_names(self) -> None:
        continuar = (REPO / ".claude" / "commands" / "propuesta-continuar.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| `(fase[\w]+)` \| (Fase [\d.]+[a-z]?(?: SGR)?)\b.*\| `(fases-[\d-]+)` \|$", continuar, re.M)
        self.assertEqual(len(rows), 23)
        for unit, block, fragment in rows:
            with self.subTest(unit):
                text = (REPO / ".claude" / "commands" / f"_propuesta-{fragment}.md").read_text(encoding="utf-8")
                self.assertRegex(text, rf"(?m)^{re.escape(block)}\s")

    def test_the_reassembled_pipeline_keeps_every_phase_in_order(self) -> None:
        pipeline = read_pipeline(REPO)
        starts = [pipeline.index(f"\n{block}") for block in (
            "Fase 0  ──→", "Fase 0.5 [COMPUERTA G0.5]", "Fase 1a [COMPUERTA COMBINADA G1a]", "Fase 1  (en AMBAS rutas)",
            "Fase 2  Task", "Fase 5.5 SGR", "Fase 6  Task", "Fase 7  ──→", "## Reglas de dependencia")]
        self.assertEqual(starts, sorted(starts))
        self.assertLess(pipeline.index("## Raíz de corrida"), starts[0])
        self.assertIn("**Un solo procedimiento**, referenciado por las Fases 1", pipeline)


if __name__ == "__main__":
    unittest.main()

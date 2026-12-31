"""The README and the operator documents match the code they describe.

These documents fell behind once: they counted 16 agents when there were 18 and
listed options of a command line that no longer exists. Every check reads the
source of truth and compares the text with it.
"""

from __future__ import annotations

import argparse
import json
import re
import unittest
from pathlib import Path

from morfeo.cli import build_parser
from morfeo.core.pipeline_units import canonical_gates, units_for_flujo

REPO = Path(__file__).resolve().parents[1]
FLOWS = {"base": ("base", None), "sgr": ("sgr", None),
         "propuesta": ("tesis", "propuesta"), "final": ("tesis", "final")}


def read(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


def subcommands() -> dict[str, argparse.ArgumentParser]:
    action = next(a for a in build_parser()._actions if isinstance(a, argparse._SubParsersAction))
    return action.choices


class DocsMatchTheCode(unittest.TestCase):
    def test_the_agent_count_and_table_are_current(self) -> None:
        agents = sorted(p.stem for p in (REPO / ".claude" / "agents").glob("*.md"))
        readme = read("README.md")
        self.assertEqual({int(n) for n in re.findall(r"\*\*(\d+) (?:\w+ )?(?:sub)?agents", readme)}, {len(agents)})
        self.assertIn(f"**{len(agents)} agentes**", read("AGENTS.md"))
        for agent in agents:
            model = re.search(r"^model: (\w+)$", read(f".claude/agents/{agent}.md"), re.M).group(1)
            self.assertRegex(readme, rf"\| `{agent}` \| {model.capitalize()} \|")

    def test_every_command_and_skill_is_listed(self) -> None:
        readme, playbook = read("README.md"), read("AGENTS.md")
        for path in (REPO / ".claude" / "commands").glob("[!_]*.md"):
            with self.subTest(command=path.stem):
                self.assertRegex(readme, rf"\| `/{path.stem}[ `]")
                self.assertRegex(playbook, rf"\| `/{path.stem}[ `]")
        for path in (REPO / ".claude" / "skills").glob("*/SKILL.md"):
            with self.subTest(skill=path.parent.name):
                self.assertIn(f"`{path.parent.name}`", readme)

    def test_the_pipeline_size_is_current(self) -> None:
        text = read("docs/usage-modes.md")
        for key, (flow, mode) in FLOWS.items():
            units, gates = len(units_for_flujo(flow, mode)), len(canonical_gates(flow, mode))
            with self.subTest(flow=key):
                self.assertRegex(text, rf"\| `{key}` \|[^\n]*\| {units} \| {gates} \|")
        base = f"{len(units_for_flujo('base'))} units of the base pipeline"
        self.assertIn(base, read("README.md"))
        self.assertIn(f"of its {len(canonical_gates('base'))} gates", read("README.md"))

    def test_the_cli_reference_lists_exactly_the_real_commands_and_options(self) -> None:
        text, readme = read("docs/marco-cli.md"), read("README.md")
        documented = re.split(r"^### 2\.\d+ `morfeo (\w+)`.*$", text.split("\n## 3.")[0], flags=re.M)
        sections = dict(zip(documented[1::2], documented[2::2]))
        self.assertEqual(set(sections), set(subcommands()))
        for name, parser in subcommands().items():
            real = {o for a in parser._actions for o in a.option_strings if o.startswith("--")} - {"--help"}
            with self.subTest(command=name):
                table = set(re.findall(r"^\| `(?:-\w`, `)?(--[a-z-]+)", sections[name], re.M))
                self.assertEqual(table, real)
                self.assertIn(f"`morfeo {name} ", readme)

    def test_the_kit_size_is_current(self) -> None:
        kit = json.loads(read("scripts/kit-manifest.json"))["kit_paths"]
        self.assertIn(f"the {len(kit)} files of the framework", read("README.md"))

    def test_the_operator_documents_use_the_run_folder(self) -> None:
        for rel in ("README.md", "REQUIREMENTS.md", "docs/marco-cli.md", "docs/usage-modes.md"):
            with self.subTest(doc=rel):
                self.assertNotRegex(read(rel), r"cd proposal\b|marco guide|--list-presets|--model-preset")

    def test_the_embedded_diagram_is_its_source(self) -> None:
        block = re.search(r"```mermaid\n(.*?)```", read("docs/pipeline-flow.md"), re.S).group(1)
        self.assertEqual(block.strip(), read("docs/pipeline-flow.mmd").strip())

    def test_what_github_shows_is_in_english(self) -> None:
        """Function words of Spanish prose; quoted names and program output may stay."""
        spanish = re.compile(r"\b(?:los|las|una|para|que|del|con|cada|también|según)\b")
        for path in (REPO / "README.md", REPO / "REQUIREMENTS.md", *(REPO / "docs").glob("*.md"), REPO / "docs/diagrams/README.md"):
            prose = re.sub(r"```.*?```|`[^`]*`|«[^»]*»|\"[^\"\n]*\"|“[^”]*”|\]\([^)]*\)", " ", path.read_text(encoding="utf-8"), flags=re.S)
            with self.subTest(doc=path.name):
                self.assertEqual([line.strip()[:90] for line in prose.splitlines() if len(spanish.findall(line)) >= 2], [])

    def test_every_local_link_leads_somewhere(self) -> None:
        def anchors(path: Path) -> set[str]:
            heads = re.findall(r"^#+ (.+)$", re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S), re.M)
            return {re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-") for h in heads}

        for path in (REPO / "README.md", REPO / "REQUIREMENTS.md", *(REPO / "docs").glob("*.md"), REPO / "docs/diagrams/README.md"):
            text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
            for link in re.findall(r"\]\(([^)\s]+)\)|(?:src|href)=\"([^\"]+)\"", text):
                target, _, anchor = (link[0] or link[1]).partition("#")
                if re.match(r"[a-z]+:", target):
                    continue
                with self.subTest(doc=path.name, link=link):
                    file = (path.parent / target).resolve() if target else path
                    self.assertTrue(file.exists())
                    if anchor and file.suffix == ".md":
                        self.assertIn(anchor, anchors(file))


if __name__ == "__main__":
    unittest.main()

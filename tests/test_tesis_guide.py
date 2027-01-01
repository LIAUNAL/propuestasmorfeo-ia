"""The writing structure of each thesis section, read from guiaTesis_Agente.md."""

from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))

from morfeo.core.pipeline_units import units_for_flujo  # noqa: E402
from morfeo.core.status import SECTION_TITLES  # noqa: E402
from morfeo.core.tesis_guide import load_tesis_guide, parse_tesis_guide  # noqa: E402

GUIDE = (REPO / "guiaTesis_Agente.md").read_text(encoding="utf-8")
TESIS_STEMS = {s for s in SECTION_TITLES if re.match(r"(4[6-8]|5\d|6\d|90)_", s)} | {"70_chapter"}


class GuideTest(unittest.TestCase):
    def test_every_thesis_section_has_its_own_block(self) -> None:
        sections = parse_tesis_guide(GUIDE)["sections"]
        self.assertEqual(set(sections), TESIS_STEMS)
        for stem, block in sections.items():
            self.assertGreater(len(block["body"]), 60, stem)

    def test_a_block_carries_its_code_title_and_only_its_text(self) -> None:
        sections = parse_tesis_guide(GUIDE)["sections"]
        problem = sections["52_problem_statement"]
        self.assertEqual((problem["code"], problem["title"]), ("§1.2", "Problem Statement"))
        self.assertIn("tres subproblemas mutuamente excluyentes", problem["body"])
        self.assertIn("P4", problem["body"])
        self.assertIn("No describe los datos", sections["54_hypotheses"]["body"])
        self.assertNotIn("### ", problem["body"])
        self.assertNotIn("---", problem["body"])
        self.assertEqual(sections["60_methodology"]["code"], "§5P")
        self.assertEqual(sections["70_chapter"]["code"], "§5F")

    def test_a_preliminary_page_gets_its_own_item(self) -> None:
        sections = parse_tesis_guide(GUIDE)["sections"]
        self.assertEqual(sections["48_resumen"]["code"], "§0")
        self.assertIn("en español", sections["48_resumen"]["body"])
        self.assertNotIn("Keywords", sections["48_resumen"]["body"])
        self.assertIn("250 y 400 palabras", sections["50_abstract"]["body"])

    def test_the_general_directives_come_apart(self) -> None:
        general = parse_tesis_guide(GUIDE)["general"]
        self.assertTrue(general.startswith("1. **Inglés siempre.**"))
        self.assertIn("10. **Aportes sin concesiones.**", general)
        self.assertNotIn("Capítulos comunes", general)

    def test_the_project_guide_wins_over_the_kit_copy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(load_tesis_guide(root)["source"], "kit/guiaTesis_Agente.md")
            (root / "guiaTesis_Agente.md").write_text("### Tesis §1.1 Motivation (`51_motivation.tex`)\n\nMine.\n",
                                                      encoding="utf-8")
            guide = load_tesis_guide(root)
            self.assertEqual(guide["source"], "guiaTesis_Agente.md")
            self.assertEqual(guide["sections"]["51_motivation"]["body"], "Mine.")

    def test_every_section_of_the_units_is_in_the_guide(self) -> None:
        codes = {stem[:2] for stem in parse_tesis_guide(GUIDE)["sections"]}
        for modalidad in ("propuesta", "final"):
            for unit in units_for_flujo("tesis", modalidad):
                self.assertLessEqual(set(unit["sections"]), codes, unit["id"])


if __name__ == "__main__":
    unittest.main()

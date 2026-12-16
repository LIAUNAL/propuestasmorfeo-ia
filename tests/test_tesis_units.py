"""The thesis inventory matches its step table and filters by modality."""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tesis_fixtures import load_script  # noqa: E402

from morfeo.core import tesis_units  # noqa: E402
from morfeo.core.flujos import MODALIDADES  # noqa: E402
from morfeo.core.pipeline_units import canonical_gates, normalise_gate, units_for_flujo  # noqa: E402
from morfeo.core.status import SECTION_TITLES, get_project_status, read_modalidad  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
STEPS = REPO / ".claude" / "commands" / "_tesis-steps.md"
GUIDE = REPO / "guiaTesis_Agente.md"


def table() -> dict[str, tuple[str, list[str]]]:
    rows = {}
    for line in STEPS.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if line.startswith("| `fase_t") and len(cells) == 4:
            rows[cells[0].strip("`")] = (cells[2], re.findall(r"`(fase_t\w+|done)`", cells[3]))
    return rows


class InventoryTest(unittest.TestCase):
    def test_the_table_and_the_inventory_agree(self) -> None:
        rows = table()
        steps = [u for u in tesis_units.UNITS if u["kind"] == "step"]
        self.assertEqual(list(rows), [u["id"] for u in steps])
        self.assertEqual({k: v[0] for k, v in rows.items()}, {u["id"]: u["gate"] for u in steps})
        for modalidad in MODALIDADES:
            for unit in tesis_units.units_for_modalidad(modalidad):
                if unit["kind"] == "step":
                    with self.subTest(modalidad=modalidad, unit=unit["id"]):
                        self.assertIn(unit["next"], rows[unit["id"]][1])

    def test_each_modality_is_a_chain_from_intake_to_done(self) -> None:
        for modalidad, own, other in (("propuesta", "fase_t6_propuesta", "fase_t6_final"),
                                      ("final", "fase_t6_final", "fase_t6_propuesta")):
            units = units_for_flujo("tesis", modalidad)
            ids = [u["id"] for u in units]
            self.assertIn(own, ids)
            self.assertNotIn(other, ids)
            self.assertEqual([u["next"] for u in units], ids[1:] + ["done"])

    def test_gates_are_recognised_and_belong_to_the_thesis_only(self) -> None:
        gates = [g["id"] for g in canonical_gates("tesis", "final")]
        self.assertEqual(gates, ["GT1", "GT2", "GT3", "GT4", "GT5", "GT8", "GT9", "GT10", "GT11", "GT12"])
        self.assertTrue(all(normalise_gate(g) == g for g in gates))
        for flujo in (None, "base", "sgr"):
            self.assertFalse([g for g in canonical_gates(flujo) if g["id"].startswith("GT1")])

    def test_sections_match_the_script_the_titles_and_the_template(self) -> None:
        script = load_script("tesis")
        main = (REPO / "plantilla-tesis" / "main.tex").read_text()
        for modalidad in MODALIDADES:
            expected = set(script.COMMON_SECTIONS + script.MODALITY_SECTIONS[modalidad])
            numbers = {n for u in units_for_flujo("tesis", modalidad) for n in u["sections"]}
            self.assertLessEqual({stem[:2] for stem in expected}, numbers)
            for stem in expected:
                self.assertIn(stem, SECTION_TITLES)
                self.assertIn(f"\\SeccionSiExiste{{{stem}}}", main)

    def test_every_dispatched_agent_exists_and_the_guide_covers_every_section(self) -> None:
        agents = {p.stem for p in (REPO / ".claude" / "agents").glob("*.md")}
        for unit in tesis_units.UNITS:
            self.assertLessEqual(set(unit["agents"]), agents)
        guide = GUIDE.read_text(encoding="utf-8")
        for block in ("§0", "§1.1", "§1.2", "§1.3", "§2.1", "§2.2", "§3", "§4.1", "§4.2", "§4.3",
                      "§5P", "§6P", "§7P", "§5F", "§6F", "§7F"):
            self.assertIn(f"### Tesis {block} ", guide)
        self.assertNotIn(" — ", guide)


class StatusTest(unittest.TestCase):
    def test_the_status_follows_the_modality_of_the_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".morfeo").mkdir()
            (root / ".morfeo" / "config.json").write_text(
                json.dumps({"flujo": "tesis", "lang": "en", "modalidad": "propuesta"}))
            run = root / "proposals" / "2026-01-t"
            (run / "artefactos" / "tesis").mkdir(parents=True)
            sections = run / "redaccion" / "sections"
            sections.mkdir(parents=True)
            (sections / "70_chapter.tex").write_text(r"\chapter{Gated Fusion}\label{ch:p1} text")
            (sections / "tab_products.tex").write_text("x")
            (root / "proposals" / ".current-run").write_text("2026-01-t")
            self.assertEqual(read_modalidad(root, run), "propuesta")
            (run / "artefactos" / "tesis" / "estructura.json").write_text('{"modalidad": "final"}')
            status = get_project_status(root)
            self.assertEqual(status["modalidad"], "final")
            self.assertIn("fase_t7_final", [u["id"] for u in status["pipeline_units"]])
            self.assertEqual([(s["id"], s["title"]) for s in status["sections"]], [("70_chapter", "Gated Fusion")])

    def test_other_flows_have_no_modality(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(read_modalidad(Path(tmp)))


if __name__ == "__main__":
    unittest.main()

"""Foundations written in parts: scripts/tesis_fundamentos.py and its checks."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tesis_fixtures import codes, filled_proposal, load_script, make_run  # noqa: E402

tesis = load_script("tesis")
fundamentos = load_script("tesis_fundamentos")

BIB = "@article{new2020, title={A new work}, author={New, N.}, journal={J}, year={2020}}\n"


class FoundationsTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.run = make_run(Path(tmp.name))
        tesis.save(self.run, filled_proposal(tesis.empty_structure()))
        self.parts = self.run / "artefactos" / "fundamentos"
        self.parts.mkdir(parents=True)
        self.section = self.run / "redaccion" / "sections" / "58_foundations.tex"
        self.refs = self.run / "redaccion" / "refs.bib"
        self.write("f1_models", "\\section{Models}\\label{sec:models}\nA model \\citep{new2020}.\n")
        self.write("f0_notation", "\\section{Notation}\\label{sec:foundations}\nSymbols.\n")
        (self.parts / "f1.bib").write_text(BIB)

    def write(self, name: str, text: str) -> None:
        (self.parts / f"{name}.tex").write_text(text, encoding="utf-8")

    def assemble(self, *args: str) -> int:
        return fundamentos.main([str(self.run), *args])

    def found(self, severity: str | None = None) -> set[str]:
        return codes(tesis.findings(self.run), severity)

    def test_the_parts_are_joined_in_order_with_their_references(self) -> None:
        self.assertEqual(self.assemble(), 0)
        text = self.section.read_text()
        self.assertLess(text.index("{Notation}"), text.index("{Models}"))
        self.assertIn("new2020", self.refs.read_text())
        self.assertNotIn("tesis-fundamentos-desactualizados", self.found())

    def test_assembling_twice_changes_nothing(self) -> None:
        self.assemble()
        before = (self.section.read_text(), self.refs.read_text())
        self.assertEqual(self.assemble(), 0)
        self.assertEqual((self.section.read_text(), self.refs.read_text()), before)

    def test_a_work_the_thesis_already_has_keeps_its_key(self) -> None:
        self.refs.write_text("@article{mine, title={A New Work}, year={2020}}\n")
        self.assemble()
        self.assertIn("\\citep{mine}", self.section.read_text())
        self.assertNotIn("new2020", self.refs.read_text())

    def test_works_with_one_title_and_different_authors_stay_apart(self) -> None:
        self.write("f1_models", "\\section{Models}\\label{sec:models}\nPrices \\citep{acme2026,zeta2026,qu2020}.\n")
        (self.parts / "f1.bib").write_text("@misc{acme2026, author={{Acme AI}}, title={Pricing}, year={2026}}\n"
                       "@misc{zeta2026, author={{Zeta}}, title={Pricing}, year={2026}}\n"
                       "@article{qu2020, author={Jane Qu{\\'e} and B. Li}, title={One title}, year={2020}}\n")
        self.refs.write_text("@article{other, author={Qué, Jane}, title={One title}, year={2020}}\n")
        self.assemble()
        self.assertIn("\\citep{acme2026,zeta2026,other}", self.section.read_text())
        self.assertIn("zeta2026", self.refs.read_text())

    def test_a_section_edited_by_hand_is_not_overwritten(self) -> None:
        self.assemble()
        self.section.write_text(self.section.read_text() + "By hand.\n")
        self.assertIn("tesis-fundamentos-desactualizados", self.found("error"))
        self.assertEqual(self.assemble(), 2)
        self.assertIn("By hand.", self.section.read_text())
        self.assertEqual(self.assemble("--reemplazar"), 0)
        self.assertNotIn("By hand.", self.section.read_text())
        self.assertIn("By hand.", (self.parts / "previo_1.tex").read_text())

    def test_a_part_changed_after_assembling_is_reported(self) -> None:
        self.assemble()
        self.write("f1_models", "\\section{Models}\\label{sec:models}\nAnother model.\n")
        self.assertIn("tesis-fundamentos-desactualizados", self.found("error"))
        self.assertEqual(self.assemble(), 0)
        self.assertNotIn("tesis-fundamentos-desactualizados", self.found())

    def test_without_parts_the_section_is_written_directly(self) -> None:
        for path in self.parts.iterdir():
            path.unlink()
        self.section.write_text("\\section{Foundations}\\label{sec:foundations}\n")
        self.assertNotIn("tesis-fundamentos-desactualizados", self.found())
        self.assertEqual(self.assemble(), 2)

    def test_a_label_defined_twice_is_an_error(self) -> None:
        self.write("f1_models", "\\section{Models}\\label{sec:foundations}\nA model.\n")
        self.assemble()
        self.assertIn("etiqueta-repetida", self.found("error"))


if __name__ == "__main__":
    unittest.main()

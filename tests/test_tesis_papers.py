"""Papersmith projects linked to the objectives of a thesis and imported as chapters."""

from __future__ import annotations

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tesis_fixtures import BIB, PAPER, codes, filled, load_script, make_project, make_run  # noqa: E402

tesis = load_script("tesis")
papers = load_script("tesis_papers")


def tree_hash(folder: Path) -> dict[str, str]:
    return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.rglob("*")) if p.is_file()}


class Base(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.run = make_run(self.root, "final")
        tesis.save(self.run, filled(tesis.empty_structure("final")))
        self.project = make_project(self.root)
        self.red = self.run / "redaccion"

    def cli(self, *args: object) -> int:
        return tesis.main([str(args[0]), str(self.run), *map(str, args[1:])])

    def imported(self, objectives: str = "OE1") -> str:
        self.assertEqual(self.cli("vincular", self.project, "--objetivos", objectives), 0)
        self.assertEqual(self.cli("confirmar", "p1"), 0)
        self.assertEqual(self.cli("importar"), 0)
        return self.chapter().read_text(encoding="utf-8")

    def chapter(self) -> Path:
        return self.red / "sections" / f"{tesis.load(self.run)['papers'][0]['capitulo']}.tex"


class LinkTest(Base):
    def test_one_paper_covers_one_or_two_objectives(self) -> None:
        self.assertEqual(self.cli("vincular", self.project, "--objetivos", "OE1,OE2,OE3"), 2)
        self.assertEqual(self.cli("vincular", self.project, "--objetivos", "OE9"), 2)
        self.assertEqual(self.cli("vincular", self.project, "--objetivos", "OE3,OE2"), 0)
        record = tesis.load(self.run)["papers"][0]
        self.assertEqual(record["objetivos"], ["OE2", "OE3"])
        self.assertEqual(record["capitulo"], "73_chapter")  # opens with its first objective
        self.assertEqual(record["titulo"], "Reliability-Gated Fusion of Field Views")
        self.assertEqual(record["secciones"], {"introduction": "Introduction", "related_work": "Related Work",
                                               "conclusions": "Conclusions"})

    def test_the_same_project_is_not_linked_twice(self) -> None:
        self.assertEqual(self.cli("vincular", self.project, "--objetivos", "OE1"), 0)
        self.assertEqual(self.cli("vincular", self.project, "--objetivos", "OE2"), 2)

    def test_linking_needs_the_final_modality_and_a_written_paper(self) -> None:
        empty = make_project(self.root, "paperB", source="")
        self.assertEqual(self.cli("vincular", empty, "--objetivos", "OE1"), 2)
        self.assertEqual(self.cli("modalidad", "propuesta"), 0)
        self.assertEqual(self.cli("vincular", self.project, "--objetivos", "OE1"), 2)

    def test_nothing_is_imported_before_the_map_is_confirmed(self) -> None:
        self.cli("vincular", self.project, "--objetivos", "OE1")
        self.assertEqual(self.cli("importar"), 2)

    def test_a_paper_without_conclusions_cannot_be_confirmed(self) -> None:
        project = make_project(self.root, "paperB", source=PAPER.replace("{Conclusions}", "{Closing}"))
        self.cli("vincular", project, "--objetivos", "OE1")
        self.assertEqual(self.cli("confirmar", "p1"), 2)
        self.assertEqual(self.cli("confirmar", "p1", "--seccion", "conclusions=Nope"), 2)
        self.assertEqual(self.cli("confirmar", "p1", "--seccion", "conclusions=Closing"), 0)

    def test_inputs_outside_the_project_are_refused(self) -> None:
        (self.root / "secret.tex").write_text("secret")
        project = make_project(self.root, "paperB", source=PAPER.replace("{methods}", "{../../secret}"))
        self.assertEqual(self.cli("vincular", project, "--objetivos", "OE1"), 2)


class ImportTest(Base):
    def test_the_chapter_follows_the_paper_and_closes_with_summary(self) -> None:
        text = self.imported()
        self.assertIn(r"\chapter{Reliability-Gated Fusion of Field Views}\label{ch:p1}", text)
        self.assertIn("Specific Objective 1", text)
        order = [text.index(f"\\section{{{t}}}") for t in ("Introduction", "Materials and Methods", "Results", "Summary")]
        self.assertEqual(order, sorted(order))
        self.assertIn("This paper proposed", text[order[-1]:])
        self.assertIn(r"\begin{equation}", text)  # \input expanded
        for absent in ("Related Work", "Acknowledgments", "paper-writing", "55555", "Conclusions", "figure*"):
            self.assertNotIn(absent, text)

    def test_labels_citations_and_figures_are_rewritten(self) -> None:
        text = self.imported()
        self.assertIn(r"\label{p1:fig:main}", text)
        self.assertIn(r"\cref{p1:eq:gate}", text)
        self.assertIn(r"\Cref{sec:state-of-the-art}", text)
        self.assertIn(r"\citep{alfa2021}", text)
        self.assertIn(r"\citet{beta2022}", text)
        self.assertIn("{figuras/p1/main.pdf}", text)
        self.assertTrue((self.red / "figuras" / "p1" / "main.pdf").is_file())

    def test_the_related_work_is_kept_for_section_1_3(self) -> None:
        self.imported()
        store = self.run / papers.PAPERS_DIR
        self.assertIn("gamma2020", (store / "p1_related_work.tex").read_text())
        self.assertIn("55555", (store / "p1_omitidas.tex").read_text())

    def test_used_macros_are_local_and_packages_shared(self) -> None:
        text = self.imported()
        self.assertIn(r"\newcommand{\model}{GateNet}", text)
        self.assertIn(r"\newcommand{\softmax}{\operatorname{softmax}}", text)
        self.assertNotIn(r"\unused", text)
        self.assertLess(text.index(r"\begingroup"), text.index(r"\newcommand{\model}"))
        self.assertTrue(text.rstrip().endswith(r"\endgroup"))
        preamble = (self.red / "preambulo_papers.tex").read_text()
        self.assertIn(r"\usepackage{wasysym}", preamble)
        self.assertNotIn("natbib", preamble)

    def test_the_bibliography_reuses_works_and_renames_clashes(self) -> None:
        (self.red / "refs.bib").write_text(
            "@article{mine, title={Other}, doi={https://doi.org/10.1/ALFA}, year={2021}}\n"
            "@article{beta2022, title={A different work}, year={1999}}\n")
        text = self.imported()
        self.assertIn(r"\citep{mine}", text)
        self.assertIn(r"\citet{beta2022_p1}", text)
        keys = papers.parse_bib((self.red / "refs.bib").read_text())
        self.assertEqual(set(keys), {"mine", "beta2022", "beta2022_p1", "gamma2020"})

    def test_the_project_is_never_written(self) -> None:
        before = tree_hash(self.project)
        self.imported("OE1,OE2")
        tesis.findings(self.run, True)
        tesis.state(self.run)
        self.assertEqual(tree_hash(self.project), before)

    def test_an_edited_chapter_survives_a_new_import(self) -> None:
        self.imported()
        chapter = self.chapter()
        edited = chapter.read_text() + "\n% mine\n"
        chapter.write_text(edited)
        self.assertEqual(self.cli("importar", "p1"), 2)
        self.assertEqual(self.cli("importar"), 0)
        self.assertEqual(chapter.read_text(), edited)
        self.assertEqual(self.cli("importar", "p1", "--reemplazar"), 0)
        self.assertNotEqual(chapter.read_text(), edited)
        self.assertEqual((self.run / papers.PAPERS_DIR / "p1_previo_1.tex").read_text(), edited)


class FindingsTest(Base):
    def found(self, severity: str | None = None, final: bool = False) -> set[str]:
        return codes(tesis.findings(self.run, final), severity)

    def test_every_objective_needs_a_paper_at_the_end(self) -> None:
        self.assertIn("tesis-objetivo-sin-paper", self.found("warning"))
        self.assertIn("tesis-objetivo-sin-paper", self.found("error", final=True))

    def test_an_imported_chapter_has_no_errors(self) -> None:
        self.imported()
        (self.red / "sections" / "53_state_of_the_art.tex").unlink(missing_ok=True)
        tesis.render(self.run)
        self.assertEqual(self.found("error"), set())
        self.assertIn("tesis-figuras-sin-aprobar", self.found("warning"))

    def test_a_number_that_is_not_in_the_paper_is_an_error(self) -> None:
        text = self.imported()
        self.chapter().write_text(text.replace("91.4\\% on the field", "93.8\\% on the field"))
        self.assertIn("tesis-cifra-ajena", self.found("error"))
        self.chapter().write_text(text.replace("1,240 plots", "1240 plots"))
        self.assertNotIn("tesis-cifra-ajena", self.found("error"))

    def test_the_chapter_must_close_with_summary_and_hold_no_state_of_the_art(self) -> None:
        text = self.imported()
        self.chapter().write_text(text.replace(r"\section{Summary}", r"\section{Conclusions}"))
        self.assertIn("tesis-capitulo-sin-summary", self.found("error"))
        self.chapter().write_text(text.replace(r"\section{Results}", r"\section{Related Work}"))
        self.assertIn("tesis-capitulo-con-estado-del-arte", self.found("error"))

    def test_a_paper_that_changes_or_disappears_is_reported(self) -> None:
        self.imported()
        self.assertNotIn("tesis-paper-cambio", self.found())
        main = self.project / "paper" / "main.tex"
        main.write_text(main.read_text().replace("1,240", "1,250"))
        self.assertIn("tesis-paper-cambio", self.found("warning"))
        self.assertTrue(tesis.state(self.run)["papers"][0]["cambio"])
        main.unlink()
        self.assertIn("tesis-paper-inaccesible", self.found("warning"))

    def test_verdicts_point_to_evidence_that_exists(self) -> None:
        self.imported()
        data = tesis.load(self.run)
        data["hipotesis"][0].update(veredicto="supported", evidencia="p1:fig:none")
        tesis.save(self.run, data)
        self.assertIn("tesis-evidencia-inexistente", self.found("error"))
        data["hipotesis"][0]["evidencia"] = "p1:fig:main"
        tesis.save(self.run, data)
        self.assertNotIn("tesis-evidencia-inexistente", self.found("error"))

    def test_products_declare_a_known_state(self) -> None:
        data = tesis.load(self.run)
        data["productos"] = [{"tipo": "Article", "titulo": "T", "estado": "soon", "objetivos": ["OE1"]}]
        tesis.save(self.run, data)
        self.assertIn("tesis-producto-estado", self.found("error"))


class BibTest(unittest.TestCase):
    def test_entries_are_read_with_nested_braces(self) -> None:
        self.assertEqual(list(papers.parse_bib(BIB)), ["alfa2021", "beta2022", "gamma2020"])
        self.assertIn("{Sensors}", papers.parse_bib(BIB)["alfa2021"])


if __name__ == "__main__":
    unittest.main()

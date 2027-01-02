"""Papersmith projects linked to the objectives of a thesis and imported as chapters."""

from __future__ import annotations

import contextlib
import hashlib
import io
import shlex
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tesis_fixtures import BIB, PAPER, REPO, codes, filled, load_script, make_project, make_run  # noqa: E402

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

    def test_a_paper_linked_without_objectives_is_assigned_not_unlinked(self) -> None:
        self.assertEqual(self.cli("vincular", self.project), 0)
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            self.assertEqual(self.cli("vincular", self.project, "--objetivos", "OE1"), 2)
        self.assertIn("tesis.py asignar RUN_ROOT p1 --objetivos OE1", errors.getvalue())

    def test_linking_needs_a_written_paper(self) -> None:
        empty = make_project(self.root, "paperB", source="")
        self.assertEqual(self.cli("vincular", empty, "--objetivos", "OE1"), 2)

    def test_the_proposal_may_import_the_chapters_of_finished_papers(self) -> None:
        self.assertEqual(self.cli("modalidad", "propuesta"), 0)
        self.assertEqual(self.cli("vincular", self.project, "--objetivos", "OE1"), 0)
        self.assertEqual(self.cli("confirmar", "p1"), 0)
        found = codes(tesis.findings(self.run, final=True))  # a proposal does not owe chapters
        self.assertNotIn("tesis-paper-sin-importar", found)
        self.assertNotIn("tesis-paper-sin-referencia", found)
        self.assertEqual(self.cli("importar"), 0)
        text = self.chapter().read_text()
        self.chapter().write_text(text.replace("91.4\\% on the field", "93.8\\% on the field"))
        self.assertIn("tesis-cifra-ajena", codes(tesis.findings(self.run), "error"))

    def test_a_paper_can_be_linked_before_the_objectives_exist(self) -> None:
        self.assertEqual(self.cli("vincular", self.project), 0)
        record = tesis.load(self.run)["papers"][0]
        self.assertEqual((record["objetivos"], record["capitulo"]), ([], ""))
        self.assertIn("tesis-paper-sin-objetivo", codes(tesis.findings(self.run), "warning"))
        self.assertIn("tesis-paper-sin-objetivo", codes(tesis.findings(self.run, final=True), "error"))
        self.assertEqual(self.cli("confirmar", "p1"), 0)
        self.assertEqual(self.cli("importar"), 2)
        self.assertEqual(self.cli("asignar", "p1", "--objetivos", "OE1,OE2,OE3"), 2)
        self.assertEqual(self.cli("asignar", "p1", "--objetivos", "OE2"), 0)
        record = tesis.load(self.run)["papers"][0]
        self.assertEqual((record["objetivos"], record["capitulo"]), (["OE2"], "73_chapter"))
        self.assertEqual(self.cli("importar"), 0)
        self.assertEqual(self.cli("asignar", "p1", "--objetivos", "OE1"), 2)  # its chapter is already written

    def test_confirming_leaves_the_related_work_for_the_state_of_the_art(self) -> None:
        self.cli("vincular", self.project)
        self.assertEqual(self.cli("confirmar", "p1"), 0)
        store = self.run / "artefactos" / "tesis" / "papers"
        self.assertIn("77.7", (store / "p1_related_work.tex").read_text())
        self.assertIn("gamma2020", (store / "p1.bib").read_text())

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


class PlanTest(Base):
    """Papers the thesis plans to write with papersmith."""

    ITEM = {"id": "pp1", "objetivos": ["OE1"], "titulo": "Gated Fusion: What's Next?", "tipo": "experimental",
            "idea": "Views fail in the field. A gate may keep accuracy.", "hipotesis": ["H1"], "datos": "Field_set"}

    def plan(self, **changes: object) -> dict:
        data = tesis.load(self.run)
        data["plan_papers"] = [{**self.ITEM, **changes}]
        tesis.save(self.run, data)
        return data

    def item(self) -> dict:
        return tesis.state(self.run)["plan_papers"][0]

    def test_an_old_structure_has_an_empty_plan(self) -> None:
        data = tesis.load(self.run)
        del data["plan_papers"]
        tesis.save(self.run, data)
        self.assertEqual(tesis.state(self.run)["plan_papers"], [])
        self.assertEqual(self.cli("plan"), 0)

    def test_the_plan_goes_from_proposed_to_imported(self) -> None:
        self.plan()
        self.assertEqual((self.item()["estado"], self.item()["comando"]), ("propuesto", ""))
        self.assertIn("tesis-plan-sin-aprobar", codes(tesis.findings(self.run), "warning"))
        self.assertEqual(self.cli("plan", "--aprobar", "pp1"), 0)
        item = self.item()
        self.assertEqual(item["estado"], "aprobado")
        self.assertEqual(Path(item["carpeta"]).parent, self.root.resolve().parent)
        words = shlex.split(item["comando"])
        self.assertEqual(words[:5], ["smith", "init", item["carpeta"], "--kind", "experimental"])
        self.assertEqual(words[6], self.ITEM["titulo"])
        self.assertEqual(words[8], self.ITEM["idea"])
        self.assertFalse(Path(item["carpeta"]).exists(), "Morfeo never creates the project")

        self.assertEqual(self.cli("plan", "--carpeta", f"pp1={self.root / 'new'}"), 0)
        (self.root / "new").mkdir()
        (self.root / "new" / "papersmith.yaml").write_text("version: 1\n")
        self.assertEqual(self.item()["estado"], "en curso")
        project = make_project(self.root, "new2", source=PAPER.replace("{Conclusions}", "{Draft}"))
        self.cli("plan", "--carpeta", f"pp1={project}")
        self.assertEqual(self.item()["estado"], "en curso", "a manuscript without conclusions is not finished")
        self.cli("plan", "--carpeta", f"pp1={self.project}")
        self.assertEqual(self.item()["estado"], "manuscrito")

        self.assertEqual(self.cli("vincular", self.project), 0)  # its objectives come from the plan
        self.assertEqual(tesis.load(self.run)["papers"][0]["objetivos"], ["OE1"])
        self.assertEqual((self.item()["estado"], self.item()["paper"]), ("vinculado", "p1"))
        self.assertEqual(self.cli("plan", "--carpeta", "pp1=/elsewhere"), 2)
        self.cli("confirmar", "p1")
        self.assertEqual(self.cli("importar"), 0)
        self.assertEqual(self.item()["estado"], "importado")

    def test_a_paper_in_another_folder_is_linked_to_its_plan(self) -> None:
        self.plan()
        self.assertEqual(self.cli("vincular", self.project, "--plan", "pp9"), 2)
        self.assertEqual(self.cli("vincular", self.project, "--plan", "pp1"), 0)
        self.assertEqual((self.item()["estado"], self.item()["aprobado"]), ("vinculado", True))
        self.assertEqual(self.cli("desvincular", "p1"), 0)
        self.assertEqual(self.item()["estado"], "manuscrito")

    def test_broken_plans_are_errors_and_cannot_be_approved(self) -> None:
        for changes, code in (({"titulo": ""}, "tesis-campo-vacio"), ({"idea": " "}, "tesis-campo-vacio"),
                              ({"tipo": "poem"}, "tesis-plan-tipo"), ({"hipotesis": ["H9"]}, "tesis-plan-hipotesis"),
                              ({"objetivos": ["OE9"]}, "tesis-objetivo-inexistente"),
                              ({"objetivos": []}, "tesis-sin-objetivo"),
                              ({"objetivos": ["OE1", "OE2", "OE3"]}, "tesis-paper-objetivos")):
            with self.subTest(changes=changes):
                self.plan(**changes)
                self.assertIn(code, codes(tesis.findings(self.run), "error"))
                self.assertEqual(self.cli("plan", "--aprobar", "todos"), 2)
                self.assertFalse(tesis.load(self.run)["plan_papers"][0].get("aprobado"))
        self.assertEqual(self.cli("plan", "--aprobar", "pp7"), 2)

    def test_the_proposal_warns_about_objectives_without_a_paper(self) -> None:
        self.cli("modalidad", "propuesta")
        self.plan(objetivos=["OE1", "OE2"])
        found = [f for f in tesis.findings(self.run, final=True) if f["code"] == "tesis-objetivo-sin-plan"]
        self.assertEqual([(f["severity"], f["message"][:3]) for f in found], [("warning", "OE3")])
        data = tesis.load(self.run)
        data["plan_papers"] = []
        tesis.save(self.run, data)
        self.assertNotIn("tesis-objetivo-sin-plan", codes(tesis.findings(self.run)), "papers are optional")

    def test_two_papers_never_share_a_folder(self) -> None:
        data = self.plan()
        data["plan_papers"].append({**self.ITEM, "id": "pp2", "objetivos": ["OE2"]})
        tesis.save(self.run, data)
        self.assertEqual(self.cli("plan", "--aprobar", "todos"), 0)
        folders = {p["carpeta"] for p in tesis.load(self.run)["plan_papers"]}
        self.assertEqual(len(folders), 2)
        self.assertEqual(self.cli("plan", "--carpeta", f"pp2={sorted(folders)[0]}", "--carpeta",
                                  f"pp1={sorted(folders)[0]}"), 2)

    def test_the_paper_kinds_are_those_of_papersmith(self) -> None:
        guide = (REPO / "guiaTesis_Agente.md").read_text(encoding="utf-8")
        self.assertEqual([k for k in papers.SMITH_KINDS if f"`{k}`" not in guide], [])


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

    def test_the_coordinates_of_a_drawing_are_not_figures_but_its_text_is(self) -> None:
        text = self.imported()
        drawing = ("\\begin{tikzpicture}[scale=0.77]\n\\draw[line width=1.37pt] (7.75,-4.85) -- (8.25,13.9);\n"
                   "\\node[box,inner sep=3.33pt] (a) at (4.85,-2.6) {Accuracy %s\\\\{\\scriptsize on the field}};\n"
                   "\\end{tikzpicture}\n")
        place = "\\section{Summary}"
        self.chapter().write_text(text.replace(place, drawing % "91.4\\%" + place))
        self.assertNotIn("tesis-cifra-ajena", self.found("error"))
        self.chapter().write_text(text.replace(place, drawing % "93.8\\%" + place))
        self.assertIn("tesis-cifra-ajena", self.found("error"))

    def test_a_figure_of_the_supplement_belongs_to_the_paper(self) -> None:
        text = self.imported()
        self.chapter().write_text(text.replace("91.4\\% on the field", "91.4\\% (77.123 elsewhere) on the field"))
        self.assertIn("tesis-cifra-ajena", self.found("error"))
        folder = papers.paper_dir(Path(tesis.load(self.run)["papers"][0]["proyecto"])) / "supplement"
        folder.mkdir()
        (folder / "s-1.tex").write_text("The second site reached 77.123.")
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

    def test_an_undecided_hypothesis_is_a_verdict(self) -> None:
        self.imported()
        data = tesis.load(self.run)
        data["hipotesis"][0].update(veredicto="undecided", evidencia="p1:fig:main")
        tesis.save(self.run, data)
        self.assertNotIn("tesis-hipotesis-sin-veredicto", self.found())

    def test_an_activity_named_in_the_text_exists_in_the_schedule(self) -> None:
        text = self.imported()
        data = tesis.load(self.run)
        data["actividades"] = [{"id": "E1.1", "objetivo": "OE1", "texto": "Test", "inicio": 1, "fin": 2}]
        tesis.save(self.run, data)
        self.chapter().write_text(text + "\nE1.1 is complete. % E1.9 is a comment\nMODE1.7 is a name.\n")
        self.assertNotIn("tesis-actividad-desconocida", self.found())
        self.chapter().write_text(text + "\nE1.1 and E1.4 are complete.\n")
        self.assertIn("tesis-actividad-desconocida", self.found("warning"))

    def test_a_long_chapter_title_needs_a_short_running_head(self) -> None:
        text = self.imported()
        long = "Reliability-Gated Fusion of Field Views under Missing Sensors and Changing Seasons"
        text = text.replace("{Reliability-Gated Fusion of Field Views}", "{" + long + "}")
        self.chapter().write_text(text)
        self.assertIn("tesis-encabezado-largo", self.found("warning"))
        self.chapter().write_text(text.replace("\\label{ch:p1}", "\\label{ch:p1}\\chaptermark{Gated Fusion}"))
        self.assertNotIn("tesis-encabezado-largo", self.found())

    def test_products_declare_a_known_state(self) -> None:
        data = tesis.load(self.run)
        data["productos"] = [{"tipo": "Article", "titulo": "T", "estado": "soon", "objetivos": ["OE1"]}]
        tesis.save(self.run, data)
        self.assertIn("tesis-producto-estado", self.found("error"))


class TitleTest(unittest.TestCase):
    def test_an_empty_title_gives_way_to_the_one_of_the_publisher(self) -> None:
        self.assertEqual(papers.paper_title("\\title{}\n\\Title{A Real Title}"), "A Real Title")
        self.assertEqual(papers.paper_title("\\title{}"), "")


class BibTest(unittest.TestCase):
    def test_entries_are_read_with_nested_braces(self) -> None:
        self.assertEqual(list(papers.parse_bib(BIB)), ["alfa2021", "beta2022", "gamma2020"])
        self.assertIn("{Sensors}", papers.parse_bib(BIB)["alfa2021"])


if __name__ == "__main__":
    unittest.main()

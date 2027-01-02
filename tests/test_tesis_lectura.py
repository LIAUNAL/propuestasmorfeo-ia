"""scripts/tesis_lectura.py: how a thesis reads, and the guard of a restructuring."""

from __future__ import annotations

import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tesis_fixtures import REPO, codes, filled_proposal, load_script, make_run  # noqa: E402

tesis = load_script("tesis")
lectura = sys.modules["tesis_lectura"]
LONG = "The pooled network keeps its accuracy on every held-out place. " * 12
READING = {"tesis-apartado-corto", "tesis-encabezados-seguidos", "tesis-titulo-en-parrafo", "tesis-remision-propia",
           "tesis-medida-sin-fundamento", "tesis-extension", "tesis-texto-fuera-de-pagina", "tesis-sin-declaracion-ia"}


class Base(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.run = make_run(Path(tmp.name))
        self.sections = self.run / "redaccion" / "sections"

    def write(self, stem: str, text: str) -> None:
        (self.sections / f"{stem}.tex").write_text(text, encoding="utf-8")

    def found(self, final: bool = False) -> dict[str, str]:
        return {f["code"]: f["message"] for f in tesis.findings(self.run, final) if f["code"] in READING}


class HeadingTest(Base):
    def test_a_short_subsection_is_a_warning(self) -> None:
        self.write("70_chapter", f"\\section{{Method}}\\label{{sec:m}}\n{LONG}\n\\subsection{{Folds}}\nOne fold per year.\n"
                                 f"\\subsection{{Loss}}\n{LONG}\n")
        found = self.found()
        self.assertIn("«Folds (4)»", found["tesis-apartado-corto"])
        self.assertNotIn("Loss", found["tesis-apartado-corto"])
        self.assertEqual({f["severity"] for f in tesis.findings(self.run) if f["code"] in READING}, {"warning"})

    def test_a_table_a_figure_or_an_equation_justifies_a_short_one(self) -> None:
        for block in ("\\begin{table}a\\end{table}", "\\input{sections/fig_x}", "\\begin{equation}a\\end{equation}"):
            self.write("70_chapter", f"\\subsection{{Folds}}\nShort. {block}\n")
            self.assertNotIn("tesis-apartado-corto", self.found(), block)

    def test_the_headings_of_the_guide_are_never_short(self) -> None:
        self.write("52_problem_statement", "\\subsection{Research Question}\\label{sec:research-question}\nHow?\n")
        self.write("53_state_of_the_art", "\\subsection{A}\\label{sec:soa-P1}\nLead.\n\\subsection{Open Issues}\nTwo.\n")
        self.write("55_objectives", "\\subsection{General Objective}\nTo build.\n")
        self.write("57_data", "\\subsection{Field Set}\nPlots.\n")
        self.assertNotIn("tesis-apartado-corto", self.found())

    def test_two_headings_in_a_row_need_a_sentence(self) -> None:
        self.write("70_chapter", f"\\section{{Results}}\\label{{sec:r}}\n% note\n\\subsection{{Accuracy}}\n{LONG}\n")
        self.assertIn("«Results»", self.found()["tesis-encabezados-seguidos"])
        self.write("70_chapter", f"\\section{{Results}}\nThe average led.\n\\subsection{{Accuracy}}\n{LONG}\n")
        self.assertNotIn("tesis-encabezados-seguidos", self.found())

    def test_a_reference_to_its_own_section(self) -> None:
        self.write("70_chapter", f"\\section{{Results}}\n\\label{{sec:acc}}{LONG} See \\cref{{sec:acc,fig:a}}.\n"
                                 f"\\section{{Use}}\n{LONG} See \\cref{{sec:acc}}.\n")
        self.assertIn("«Results» remite a sec:acc", self.found()["tesis-remision-propia"])


class RunningProseTest(Base):
    def test_titles_inside_paragraphs(self) -> None:
        for opening in ("\\paragraph{Scope.} The", "\\textbf{Use in practice.} The", "\\emph{Dividing.} The",
                        "\\label{sec:x}\\textbf{Scope}. The", "\\noindent\\textit{Limits:} the"):
            self.write("76_chapter", f"\\section{{Discussion}}\n{LONG}\n\n{opening} {LONG}\n")
            self.assertIn("tesis-titulo-en-parrafo", self.found(), opening)
        self.write("76_chapter", "\\section{Discussion}\n\\begin{description}\\item[Dates.] Public.\\end{description}\n")
        self.assertIn("tesis-titulo-en-parrafo", self.found())

    def test_emphasis_inside_a_sentence_is_not_a_title(self) -> None:
        self.write("76_chapter", f"\\section{{Discussion}}\n\\emph{{Persistence}} repeats the last rate. {LONG}\n\n"
                                 "\\textbf{Two} members agree, and \\emph{both count.} They differ.\n")
        self.assertNotIn("tesis-titulo-en-parrafo", self.found())

    def test_the_foundations_may_label_their_definitions(self) -> None:
        self.write("58_foundations", f"\\section{{Foundations}}\\label{{sec:foundations}}\n\\paragraph{{Idea.}} {LONG}\n")
        self.assertNotIn("tesis-titulo-en-parrafo", self.found())


class MeasureTest(Base):
    def test_a_test_or_a_measure_without_foundations(self) -> None:
        self.write("70_chapter", f"\\section{{Results}}\n{LONG} A paired $t$ test and the Diebold--Mariano test agree "
                                 "on the MAE, and the macro F1 score rises.\n")
        self.assertNotIn("tesis-medida-sin-fundamento", self.found())  # nothing to compare with yet
        self.write("58_foundations", f"\\section{{Foundations}}\n{LONG} The mean absolute error (MAE) is an average.\n")
        message = self.found()["tesis-medida-sin-fundamento"]
        for name in ("Student t test (70_chapter)", "Diebold-Mariano test", "F1 score"):
            self.assertIn(name, message)
        self.assertNotIn("MAE", message)

    def test_codes_and_other_words_are_not_measures(self) -> None:
        self.write("58_foundations", f"\\section{{Foundations}}\n{LONG}\n")
        self.write("79_chapter", f"\\section{{Platform}}\n{LONG} Functions F1 to F4 pass an independent test.\n")
        self.assertNotIn("tesis-medida-sin-fundamento", self.found())


class LengthTest(Base):
    def setUp(self) -> None:
        super().setUp()
        data = filled_proposal(tesis.empty_structure())
        data["limites"] = {"paginas": [150, 170], "referencias": [None, 2]}
        tesis.save(self.run, data)
        self.red = self.run / "redaccion"

    def aux(self, page: int, references: int) -> None:
        (self.red / "main.aux").write_text(
            f"\\newlabel{{tesis:last-page}}{{{{11.2}}{{{page}}}{{Title {{\\em x}}}}{{section.11.2}}{{}}}}\n"
            + "".join(f"\\bibcite{{k{n}}}{{{{1}}{{2024}}{{}}{{}}}}\n" for n in range(references)))

    def test_the_agreed_length_is_read_from_the_last_compilation(self) -> None:
        self.assertNotIn("tesis-extension", self.found())  # not compiled yet
        self.aux(169, 2)
        self.assertEqual(lectura.length(self.run), {"paginas": 169, "referencias": 2})
        self.assertNotIn("tesis-extension", self.found())
        self.aux(171, 2)
        self.assertIn("171 páginas numeradas y el máximo acordado es 170", self.found()["tesis-extension"])
        self.aux(149, 2)
        self.assertIn("mínimo acordado es 150", self.found()["tesis-extension"])
        self.aux(160, 3)
        self.assertIn("3 referencias y el máximo", self.found()["tesis-extension"])
        self.assertEqual(tesis.state(self.run)["extension"]["paginas"], 160)

    def test_limits_are_optional_and_a_malformed_one_is_ignored(self) -> None:
        for value in (None, [], {"paginas": "170"}, {"paginas": [1]}, {"paginas": [True, 2]}):
            self.assertEqual(lectura.limits({"limites": value}), {})
        self.assertEqual(lectura.limits({}), {})

    def test_text_printed_off_the_sheet(self) -> None:
        log = self.red / "main.log"
        log.write_text("Overfull \\vbox (3.2pt too high) has occurred while \\output is active []\n [150]\n"
                       "Overfull \\vbox (40.0pt too high) detected at line 12\n")
        self.assertNotIn("tesis-texto-fuera-de-pagina", self.found())
        log.write_text("Overfull \\vbox (214.87451pt too high) has occurred while \\output is active []\n\n\n [151]\n")
        self.assertIn("215 pt de texto caen fuera de la hoja cerca de la página 151",
                      self.found()["tesis-texto-fuera-de-pagina"])
        self.assertIn("tesis-texto-fuera-de-pagina", codes(tesis.findings(self.run, True), "error"))


class DeclarationTest(Base):
    def test_only_a_final_check_asks_for_the_declaration_on_ai(self) -> None:
        self.assertNotIn("tesis-sin-declaracion-ia", self.found())
        self.assertIn("tesis-sin-declaracion-ia", self.found(final=True))
        self.write("65_ai_declaration", "\\section*{Use of Artificial Intelligence}\\label{sec:ai-declaration}\nAgents.\n")
        self.assertNotIn("tesis-sin-declaracion-ia", self.found(final=True))


class CompareTest(Base):
    def compare(self, before: Path) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = tesis.main(["comparar", str(self.run), str(before)])
        return code, out.getvalue()

    def test_text_may_move_between_files_but_nothing_may_be_lost(self) -> None:
        self.write("58_foundations", "\\section{A}\\label{sec:a}\nError of 0.948~pp \\citep{k1}.\n\\subsection{B}\\label{sec:b}\n"
                                     "It rose 12\\% in 2024.\n")
        before = self.run.parent / "before"
        shutil.copytree(self.sections, before)
        self.write("58_foundations", "\\section{A}\\label{sec:a}\nError of 0.948~pp \\citep{k1}.\n")
        self.write("70_chapter", "\\section{C}\n\\label{sec:b}It rose 12\\% in 2024.\n")
        code, text = self.compare(before)
        self.assertEqual(code, 0, text)
        self.assertIn("Ninguna cifra, cita ni etiqueta cambió", text)
        self.write("70_chapter", "\\section{C}\nIt rose 13\\%.\n")
        code, text = self.compare(before)
        self.assertEqual(code, 1)
        for line in ("etiquetas perdidas: sec:b", "cifras perdidas: 12%, 2024", "cifras nuevas: 13%"):
            self.assertIn(line, text)

    def test_an_empty_folder_is_a_usage_error(self) -> None:
        empty = self.run.parent / "empty"
        empty.mkdir()
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(tesis.main(["comparar", str(self.run), str(empty)]), 2)


class ContractTest(unittest.TestCase):
    def test_the_skill_names_the_findings_and_reaches_every_port(self) -> None:
        skill = (REPO / ".claude" / "skills" / "lectura-tesis" / "SKILL.md").read_text(encoding="utf-8")
        for code in ("tesis-apartado-corto", "tesis-encabezados-seguidos", "tesis-titulo-en-parrafo",
                     "tesis-remision-propia", "tesis.py comparar"):
            self.assertIn(code, skill)
        for port in (".pi/skills", ".agent/skills", "src/morfeo/_kit/.claude/skills"):
            self.assertTrue((REPO / port / "lectura-tesis" / "SKILL.md").is_file(), port)

    def test_the_guide_asks_for_what_the_script_checks(self) -> None:
        guide = (REPO / "guiaTesis_Agente.md").read_text(encoding="utf-8")
        for text in ("`limites` de `estructura.json`", "65_ai_declaration.tex", "**Costos, medidas y pruebas.**",
                     "**Documentos.**", "**Texto corrido.**"):
            self.assertIn(text, guide)


if __name__ == "__main__":
    unittest.main()

"""plantilla/scripts/prep_docx.py names cross-references in the run's language (S3).

Pandoc does not know cleveref, so prep_docx rewrites `\\cref{fig:x}` into
`<noun>~\\ref{fig:x}` before the conversion. The noun follows the babel
language of main.tex: Spanish nouns for a Spanish run (unchanged), English
nouns for a run created in English.
"""

from __future__ import annotations

import importlib.util
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "plantilla" / "scripts" / "prep_docx.py"


def _load():
    spec = importlib.util.spec_from_file_location("prep_docx_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class CrefNounTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.m = _load()

    TEXT = r"See \Cref{fig:a}, \cref{tab:b} and \cref{sec:c}."

    def test_spanish_nouns_stay_the_default(self) -> None:
        self.assertEqual(self.m.resolve_cref(self.TEXT),
                         r"See Figura~\ref{fig:a}, tabla~\ref{tab:b} and sección~\ref{sec:c}.")
        self.assertEqual(self.m.resolve_cref(self.TEXT, "es"), self.m.resolve_cref(self.TEXT))

    def test_english_nouns(self) -> None:
        self.assertEqual(self.m.resolve_cref(self.TEXT, "en"),
                         r"See Figure~\ref{fig:a}, table~\ref{tab:b} and section~\ref{sec:c}.")

    def test_the_language_comes_from_babel(self) -> None:
        self.assertEqual(self.m.document_language(r"\usepackage[english]{babel}"), "en")
        self.assertEqual(self.m.document_language(r"\usepackage[spanish,es-noindentfirst]{babel}"), "es")
        self.assertEqual(self.m.document_language(r"% \usepackage[english]{babel}" "\n"), "es")
        self.assertEqual(self.m.document_language(""), "es")


class AssemblyTest(unittest.TestCase):
    """Pandoc never evaluates \\IfFileExists, so the staged main.tex names its files plainly."""

    def setUp(self) -> None:
        self.m = _load()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name) / "redaccion"
        (self.project / "sections").mkdir(parents=True)
        self.stage = Path(tmp.name) / "stage"
        self.m.PROP = self.project
        self.m.rasterize_diagrams = lambda sections: None

    def write(self, name: str, text: str) -> None:
        path = self.project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def staged_body(self) -> str:
        return self.m.build_stage(self.stage).read_text(encoding="utf-8").split(r"\begin{document}")[1]

    def test_base_sections_and_diagrams_are_named_plainly(self) -> None:
        shutil.copy2(REPO / "plantilla" / "main.tex", self.project / "main.tex")
        self.write("datos_proyecto.tex", r"\newcommand{\TituloProyecto}{T}")
        self.write("sections/02_justificacion.tex", "Texto")
        self.write("sections/diag_arbol_objetivos.tex", "x")
        self.write("sections/diag_arbol_objetivos_caption.tex", r"\caption{C}")
        body = self.staged_body()
        self.assertIn(r"\input{sections/02_justificacion}", body)
        self.assertIn(r"\input{sections/diag_arbol_objetivos_caption}", body)
        self.assertNotIn("SiExiste", body)
        self.assertNotIn("03_descripcion_problema", body)
        self.assertTrue((self.stage / "datos_proyecto.tex").is_file())

    def test_thesis_modality_optional_chapters_and_paper_figures(self) -> None:
        shutil.copy2(REPO / "plantilla-tesis" / "main.tex", self.project / "main.tex")
        self.write("datos_proyecto.tex", "")
        self.write("modalidad.tex", "% note\n\\tesisfinaltrue\n")
        self.write("sections/50_abstract.tex", "A")
        self.write("sections/70_chapter.tex", r"\chapter{One}\includegraphics{figuras/p1/main.png}")
        self.write("figuras/p1/main.png", "png")
        body = self.staged_body()
        self.assertIn(r"\chapter{Abstract}", body)
        self.assertIn(r"\input{sections/50_abstract}", body)
        self.assertIn(r"\input{sections/70_chapter}", body)
        self.assertIn("Thesis submitted", body)
        self.assertIn(r"\chapter*{Declaración}", body)
        self.assertNotIn("escudo_unal", body)
        self.assertNotIn(r"\chapter{Methodology}", body)
        self.assertNotIn("Symbols and Abbreviations", body)
        self.assertNotIn("IfFileExists", body)
        self.assertTrue((self.stage / "figuras" / "p1" / "main.png").is_file())
        self.write("modalidad.tex", "\\tesisfinalfalse\n")
        self.assertIn(r"\chapter{Methodology}", self.staged_body())

    def test_thesis_proposal_keeps_the_unal_front_matter_without_the_declaration(self) -> None:
        shutil.copy2(REPO / "plantilla-tesis" / "main.tex", self.project / "main.tex")
        self.write("datos_proyecto.tex", "")
        self.write("modalidad.tex", "\\tesisfinalfalse\n")
        self.write("logos/escudo_unal.jpg", "jpg")
        self.write("sections/48_resumen.tex", "R")
        self.write("sections/50_abstract.tex", "A")
        self.write("sections/90_appendices.tex", r"\chapter{Data sheets}")
        body = self.staged_body()
        self.assertIn(r"\includegraphics[width=8cm]{logos/escudo_unal.jpg}", body)
        self.assertIn("Thesis proposal submitted", body)
        self.assertNotIn("Declaración", body)
        self.assertIn(r"\chapter{Resumen}", body)
        self.assertIn(r"\input{sections/48_resumen}", body)
        self.assertIn(r"\appendix\input{sections/90_appendices}", body)
        self.assertNotIn("Acknowledgements", body)
        self.assertTrue((self.stage / "logos" / "escudo_unal.jpg").is_file())

    def test_a_field_that_ends_in_a_line_break_does_not_stop_the_export(self) -> None:
        fields = "\\newcommand{\\Extra}{Line one\\\\}\n\\newcommand{\\CodirectorTesis}{}\n" \
                 "\\renewcommand{\\CodirectorTesis}{Prof. Two\\\\}\n"
        self.write("datos_proyecto.tex", fields)
        for template in ("plantilla", "plantilla-tesis"):
            with self.subTest(template=template):
                shutil.copy2(REPO / template / "main.tex", self.project / "main.tex")
                body = self.staged_body()
        self.assertIn("Co-advisor", body)

    def test_optional_cover_fields_follow_the_project_data(self) -> None:
        shutil.copy2(REPO / "plantilla-tesis" / "main.tex", self.project / "main.tex")
        self.write("modalidad.tex", "\\tesisfinalfalse\n")
        fields = ("\\newcommand{\\GrupoInvestigacion}{GA}\n%% \\newcommand{\\CodirectorTesis}{No}\n"
                  "\\newcommand{\\CodirectorTesis}{%s}%% optional\n\\newcommand{\\CodirectorAfiliacion}{}\n"
                  "\\newcommand{\\GrupoInvestigacionDos}{%s}%% optional\n")
        self.write("datos_proyecto.tex", fields % ("Prof. {\\'O} Two", "GB"))
        body = self.staged_body()
        self.assertNotIn("ifdefempty", body)
        self.assertIn(r"\textbf{Co-advisor:}\par\CodirectorTesis", body)
        self.assertNotIn(r"\CodirectorAfiliacion", body)
        self.assertIn(r"Research groups:", body)
        self.assertIn(r"\GrupoInvestigacion{} and \GrupoInvestigacionDos", body)
        self.write("datos_proyecto.tex", fields % ("", ""))
        body = self.staged_body()
        self.assertNotIn("Co-advisor", body)
        self.assertIn(r"Research group:", body)
        self.assertNotIn(r"\GrupoInvestigacionDos", body)


if __name__ == "__main__":
    unittest.main()

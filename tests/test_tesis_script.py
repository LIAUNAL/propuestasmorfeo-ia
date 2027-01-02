"""scripts/tesis.py: the structure of a thesis, its checks and its generated tables."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tesis_fixtures import REPO, codes, filled, filled_proposal, load_script, make_run, with_fourth_pair  # noqa: E402

tesis = load_script("tesis")
check_run = load_script("check_run")
HAS_TEX = shutil.which("latexmk") is not None and shutil.which("pdflatex") is not None


class Base(unittest.TestCase):
    modalidad = "propuesta"

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.run = make_run(self.root, self.modalidad)
        self.sections = self.run / "redaccion" / "sections"

    def save(self, data: dict) -> None:
        tesis.save(self.run, data)

    def write(self, stem: str, text: str) -> None:
        (self.sections / f"{stem}.tex").write_text(text, encoding="utf-8")


class InitTest(Base):
    def test_the_run_starts_with_the_book_the_modality_and_the_structure(self) -> None:
        data = tesis.load(self.run)
        self.assertEqual(data["modalidad"], "propuesta")
        self.assertEqual([o["subproblema"] for o in data["objetivos"]], ["P1", "P2", "P3"])
        main = (self.run / "redaccion" / "main.tex").read_text()
        self.assertIn("{book}", main)
        # English is the main language (babel's last option); Spanish serves the Resumen.
        self.assertIn("[spanish,es-noshorthands,english]{babel}", main)
        self.assertIn(r"\tesisfinalfalse", (self.run / "redaccion" / "modalidad.tex").read_text())
        self.assertIn("| idioma | en |", (self.run / "_run.md").read_text())
        for shared in ("build.sh", "logos/logo_unal.png", "logos/escudo_unal.jpg", "scripts/figura.py"):
            self.assertTrue((self.run / "redaccion" / shared).exists(), shared)

    def test_init_never_overwrites_the_structure(self) -> None:
        data = tesis.load(self.run)
        data["pregunta"] = "Mine"
        self.save(data)
        self.assertFalse(tesis.init(self.run))
        self.assertEqual(tesis.load(self.run)["pregunta"], "Mine")

    def test_changing_the_modality_changes_the_document_too(self) -> None:
        self.assertEqual(tesis.main(["modalidad", str(self.run), "final"]), 0)
        self.assertEqual(tesis.load(self.run)["modalidad"], "final")
        self.assertIn(r"\tesisfinaltrue", (self.run / "redaccion" / "modalidad.tex").read_text())

    def test_a_broken_structure_is_an_error_not_a_crash(self) -> None:
        (self.run / tesis.DATA_FILE).write_text("{")
        self.assertEqual(codes(tesis.findings(self.run)), {"tesis-estructura"})
        self.assertEqual(tesis.main(["render", str(self.run)]), 2)


class StructureTest(Base):
    def test_a_fresh_thesis_has_warnings_but_no_errors(self) -> None:
        self.assertEqual(codes(tesis.findings(self.run), "error"), set())
        self.assertIn("tesis-sin-hipotesis", codes(tesis.findings(self.run), "warning"))

    def test_final_turns_what_is_missing_into_errors(self) -> None:
        errors = codes(tesis.findings(self.run, final=True), "error")
        self.assertLessEqual({"seccion-faltante", "tesis-campo-vacio", "tesis-sin-actividades"}, errors)

    def test_traceability_breaks_are_errors(self) -> None:
        cases = {
            "tesis-subproblemas": lambda d: d["subproblemas"].pop(),
            "tesis-objetivo-subproblema": lambda d: d["objetivos"][1].update(subproblema="P1"),
            "tesis-objetivo-inexistente": lambda d: d["aportes"][0].update(objetivos=["OE9"]),
            "tesis-sin-objetivo": lambda d: d["hipotesis"][0].update(objetivos=[]),
            "tesis-hipotesis-sin-comprobacion": lambda d: d["hipotesis"][0].update(comprobacion=""),
            "tesis-dataset-incompleto": lambda d: d["datasets"][0].update(licencia=""),
            "tesis-actividad-fechas": lambda d: d["actividades"][2].update(fin=40),
            "tesis-id-repetido": lambda d: d["aportes"][1].update(id="A1"),
        }
        for code, mutate in cases.items():
            with self.subTest(code=code):
                data = filled_proposal(tesis.empty_structure())
                mutate(data)
                self.save(data)
                self.assertIn(code, codes(tesis.findings(self.run), "error"))

    def test_a_complete_structure_has_no_structural_errors(self) -> None:
        self.save(filled_proposal(tesis.empty_structure()))
        tesis.render(self.run)
        self.assertEqual(codes(tesis.findings(self.run)), set())

    def test_a_fourth_pair_is_optional_and_complete(self) -> None:
        self.assertEqual(len(tesis.empty_structure()["objetivos"]), 3)
        self.save(with_fourth_pair(filled_proposal(tesis.empty_structure())))
        tesis.render(self.run)
        self.assertEqual(codes(tesis.findings(self.run)), set())
        trace = (self.sections / "tab_traceability.tex").read_text()
        self.assertRegex(trace, r"SO4\}? & To explore the transfer to possible users\. & H4 & A tested transfer\.")

    def test_the_fourth_objective_needs_its_hypothesis(self) -> None:
        data = with_fourth_pair(filled_proposal(tesis.empty_structure()))
        data["hipotesis"].pop()
        self.save(data)
        self.assertIn("tesis-sin-hipotesis", codes(tesis.findings(self.run), "warning"))

    def test_two_or_five_pairs_are_errors(self) -> None:
        for size in (2, 5):
            with self.subTest(size=size):
                data = filled_proposal(tesis.empty_structure())
                for key, prefix in (("subproblemas", "P"), ("objetivos", "OE")):
                    data[key] = [{**data[key][0], "id": f"{prefix}{n}", "subproblema": f"P{n}"}
                                 for n in range(1, size + 1)]
                self.save(data)
                self.assertLessEqual({"tesis-subproblemas", "tesis-objetivos"},
                                     codes(tesis.findings(self.run), "error"))

    def test_the_hypotheses_do_not_name_a_dataset_before_the_data_section(self) -> None:
        data = filled_proposal(tesis.empty_structure())
        data["datasets"].append({**data["datasets"][0], "id": "D2", "nombre": "Two Views"})
        self.save(data)
        for text, expected in (("On D1, the gate keeps accuracy.", True), ("The gate is tested on Field\\_set.", True),
                               ("The gate is tested on the Two\nViews set.", True),
                               ("The gate is tested on Two~Views.", True),
                               ("The gate keeps accuracy in D10 cases.", False),
                               ("A known bound \\citep{D1} and \\eqref{eq:D1} apply.", False),
                               ("The data are described in \\cref{sec:data-D1}. % D1", False)):
            with self.subTest(text=text):
                self.write("54_hypotheses", "\\section{Hypotheses}\\label{sec:hypotheses}\n" + text + "\n")
                found = codes(tesis.findings(self.run), "warning")
                self.assertEqual("tesis-hipotesis-datos" in found, expected)


class TablesTest(Base):
    def setUp(self) -> None:
        super().setUp()
        self.save(filled_proposal(tesis.empty_structure()))

    def test_render_writes_the_tables_of_the_modality(self) -> None:
        self.assertEqual(tesis.render(self.run),
                         ["tab_datasets", "tab_expected_results", "tab_schedule", "tab_traceability"])
        trace = (self.sections / "tab_traceability.tex").read_text()
        self.assertIn(r"50\% \& more", trace)
        self.assertIn("SO1", trace)
        self.assertIn("Deliverable 1", trace)
        self.assertIn(r"Field\_set", (self.sections / "tab_datasets.tex").read_text())
        self.assertIn(r"\textbf{License}", (self.sections / "tab_datasets.tex").read_text())
        schedule = (self.sections / "tab_schedule.tex").read_text()
        self.assertEqual(schedule.count(r"\cellcolor"), 12)  # 36 months in quarters, 12 per year-long activities
        self.assertIn("quarters", schedule)

    def test_a_table_edited_by_hand_or_stale_is_an_error(self) -> None:
        tesis.render(self.run)
        data = tesis.load(self.run)
        data["aportes"][0]["texto"] = "Another"
        self.save(data)
        self.assertIn("tesis-tabla-desactualizada", codes(tesis.findings(self.run), "error"))

    def test_the_section_must_include_its_table(self) -> None:
        tesis.render(self.run)
        self.write("56_contributions", "Text.")
        self.assertIn("tesis-tabla-sin-incluir", codes(tesis.findings(self.run), "error"))
        self.write("56_contributions", "Text.\n\\input{sections/tab_traceability}\n")
        self.assertNotIn("tesis-tabla-sin-incluir", codes(tesis.findings(self.run)))

    def test_objectives_are_copied_verbatim(self) -> None:
        self.write("55_objectives", "To build something else.")
        self.assertIn("tesis-objetivo-distinto", codes(tesis.findings(self.run), "error"))


def soa(words: int = 5400, keys: int = 45, tables: bool = True, described: bool = True, families: int = 2) -> str:
    per_paragraph = words // (3 * families * 3)
    out, key = ["\\section{State of the Art}\\label{sec:state-of-the-art}\nThe search covers 2015 to 2026."], 0
    for n in (1, 2, 3):
        out.append(f"\\subsection{{Problem {n}}}\\label{{sec:soa-P{n}}}\nTwo families answer it.")
        for family in range(families):
            out.append(f"\\subsubsection{{Family {family}}}")
            for _ in range(3):
                cites = " ".join(f"\\citep{{k{(key + i) % keys}}}" for i in range(3))
                key += 3
                out.append("word " * per_paragraph + cites + ".\n")
        if described:
            out.append(f"\\Cref{{tab:p{n}}} compares them.\n")
        if tables:
            out.append(f"\\begin{{table}}\\caption{{C}}\\label{{tab:p{n}}}\\begin{{tabular}}{{l}}a\\end{{tabular}}"
                       "\\end{table}")
    return "\n".join(out)


class StateOfTheArtTest(Base):
    def setUp(self) -> None:
        super().setUp()
        self.save(filled_proposal(tesis.empty_structure()))
        tesis.render(self.run)
        (self.run / "redaccion" / "refs.bib").write_text(
            "\n".join(f"@article{{k{n}, title={{T{n}}}, year={{2024}}}}" for n in range(60)))

    def found(self, text: str, severity: str = "error") -> set[str]:
        self.write("53_state_of_the_art", text)
        return codes(tesis.findings(self.run), severity)

    def test_a_state_of_the_art_that_meets_the_contract_passes(self) -> None:
        self.assertEqual(self.found(soa()), set())
        self.assertEqual(self.found(soa(), "warning"), set())

    def test_length_references_tables_and_families(self) -> None:
        self.assertIn("tesis-arte-corto", self.found(soa(words=3000)))
        self.assertIn("tesis-arte-largo", self.found(soa(words=9000), "warning"))
        self.assertIn("tesis-arte-referencias", self.found(soa(keys=39)))
        self.assertIn("tesis-arte-sin-tabla", self.found(soa(tables=False)))
        self.assertIn("tesis-arte-tabla-sin-describir", self.found(soa(described=False)))
        self.assertIn("tesis-arte-familias", self.found(soa(families=1)))
        self.assertIn("tesis-arte-sin-bloque", self.found(soa().replace("sec:soa-P2", "sec:other")))

    def test_forty_references_are_enough(self) -> None:
        self.assertNotIn("tesis-arte-referencias", self.found(soa(keys=40)))


class TextTest(Base):
    def test_citations_references_and_dashes(self) -> None:
        self.write("51_motivation", "As \\cite{x} and \\citep{missing} show --- see \\ref{sec:none}.\n")
        errors = codes(tesis.findings(self.run), "error")
        self.assertLessEqual({"cite-generico", "cita-sin-referencia", "raya-en-prosa"}, errors)
        self.assertIn("referencia-rota", codes(tesis.findings(self.run), "warning"))

    def test_english_en_dash_between_words_and_numbers_is_allowed(self) -> None:
        self.write("51_motivation", "The train--test split of 2015--2025 in \\cref{ch:materials}.\n")
        self.assertNotIn("raya-en-prosa", codes(tesis.findings(self.run)))
        self.assertNotIn("referencia-rota", codes(tesis.findings(self.run)))


class CheckRunTest(Base):
    def test_check_run_applies_the_thesis_rules_and_not_the_proposal_ones(self) -> None:
        self.write("53_state_of_the_art", soa(words=3000))
        report = check_run.run_checks(self.run, True)
        found = codes(report.findings)
        self.assertEqual(report.flujo, "tesis")
        self.assertIn("tesis-arte-corto", found)
        self.assertIn("portada-sin-completar", found)
        self.assertFalse({"piso-referencias", "setcounter-ausente", "trl-ausente"} & found)
        self.assertFalse([f for f in report.findings if "02_justificacion" in f["message"]])

    def test_the_command_line_exits_one_on_errors(self) -> None:
        result = subprocess.run([sys.executable, "scripts/check_run.py", str(self.run), "--final", "--json"],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(json.loads(result.stdout)["flujo"], "tesis")


@unittest.skipUnless(HAS_TEX and shutil.which("pdftotext"), "latexmk/pdflatex/pdftotext not installed")
class CoverTest(Base):
    """The covers take one sheet, front and back, also with a long title and every optional field."""

    def pages(self, *extra: str) -> list[str]:
        redaccion = self.run / "redaccion"
        words = "Uncertainty-Aware Fusion of Aerial and Ground Views for Crop Disease Monitoring in Small Farms"
        fields = {"TituloProyecto": words, "TituloEspanol": "Un título", "AutorTesis": "Ada Author",
                  "GradoTesis": "Doctor en Ingeniería", "DirectorTesis": "Prof. One", "DirectorAfiliacion": "Department",
                  "CodirectorTesis": "Prof. Two", "CodirectorAfiliacion": "Associate Professor - Another Department",
                  "LineaInvestigacion": "Learning", "GrupoInvestigacion": "GA", "GrupoInvestigacionDos": "GB",
                  "Facultad": "Facultad", "Departamento": "Departamento", "SedeTesis": "Manizales",
                  "AnioEntrega": "2027", "FechaEntrega": "January 2027"}
        # Written as a thesis started before the optional title macros existed.
        (redaccion / "datos_proyecto.tex").write_text(
            "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in fields.items()) + "".join(extra), encoding="utf-8")
        self.write("48_resumen", "Un resumen.")
        self.write("50_abstract", "An abstract.")
        result = subprocess.run(["bash", "build.sh"], cwd=redaccion, capture_output=True, text=True,
                                env=dict(os.environ, SKIP_DOI_REPAIR="1"), timeout=300)
        self.assertEqual(result.returncode, 0, result.stdout[-2000:])
        text = subprocess.run(["pdftotext", "-layout", "main.pdf", "-"], cwd=redaccion, capture_output=True, text=True)
        return text.stdout.split("\f")

    def test_both_covers_fit_on_one_sheet(self) -> None:
        pages = self.pages()
        self.assertIn("2027", pages[0])
        self.assertIn("Prof. Two", pages[1])
        self.assertIn("2027", pages[1])
        self.assertIn("Resumen", pages[2])

    def test_the_short_title_heads_the_preliminary_pages(self) -> None:
        pages = self.pages("\\newcommand{\\TituloCorto}{Short Running Title}\n",
                           "\\newcommand{\\TituloPortada}{Cover\\\\ Title}\n")
        self.assertIn("Cover", pages[0])
        self.assertIn("Short Running Title", pages[2])

    def test_a_note_under_the_title_stays_on_one_line_and_on_the_same_sheet(self) -> None:
        for note in ("(Version for Qualifying Examination)", "(Version for the Qualifying Examination of the Doctoral "
                     "Program in Engineering)"):
            pages = self.pages(f"\\newcommand{{\\NotaPortada}}{{{note}}}\n")
            for page in pages[:2]:
                self.assertTrue([line for line in page.splitlines() if line.strip() == note], page)
                self.assertIn("2027", page)
            self.assertIn("Resumen", pages[2])

    def test_a_proposal_may_bring_conclusions_and_the_declaration_closes_the_text(self) -> None:
        self.write("64_conclusions", "\\section{Conclusions}\\label{sec:conclusions}\nIt holds.")
        self.write("65_ai_declaration", "\\section*{Use of Artificial Intelligence}\\label{sec:ai-declaration}\nAgents.")
        pages = self.pages()
        text = "\f".join(pages)
        body = text[text.rindex("Schedule"):]
        self.assertLess(body.index("It holds."), body.index("Use of Artificial Intelligence"))
        printed = [line.strip() for line in text.rstrip("\f").splitlines() if line.strip()][-1]
        self.assertEqual(tesis.lectura.length(self.run)["paginas"], int(printed))


class TemplateTest(unittest.TestCase):
    MAIN = (REPO / "plantilla-tesis" / "main.tex").read_text(encoding="utf-8")

    def test_paper_chapters_belong_to_both_modalities(self) -> None:
        body = self.MAIN[self.MAIN.index("\\chapter{Materials and Methods}"):]
        self.assertLess(body.index("{79_chapter}"), body.index("\\iftesisfinal"))

    def test_chapter_titles_are_not_hyphenated_and_diagram_styles_are_loaded(self) -> None:
        self.assertIn("\\raggedright\\hyphenpenalty=10000", self.MAIN)
        self.assertIn("\\input{estilo_diagramas}", self.MAIN)


@unittest.skipUnless(HAS_TEX, "latexmk/pdflatex not installed")
class CompileTest(Base):
    def test_an_empty_thesis_and_one_with_tables_compile(self) -> None:
        def build() -> subprocess.CompletedProcess:
            return subprocess.run(["bash", "build.sh"], cwd=self.run / "redaccion", capture_output=True, text=True,
                                  env=dict(os.environ, SKIP_DOI_REPAIR="1"), timeout=300)
        result = build()
        self.assertEqual(result.returncode, 0, result.stdout[-2000:])
        self.save(filled_proposal(tesis.empty_structure()))
        tesis.render(self.run)
        for table, section in tesis.TABLES.items():
            if (self.sections / f"{table}.tex").is_file():
                self.write(section, f"Text.\n\\input{{sections/{table}}}\n")
        result = build()
        self.assertEqual(result.returncode, 0, result.stdout[-2000:])
        self.assertNotIn("real(es)", result.stdout)


if __name__ == "__main__":
    unittest.main()

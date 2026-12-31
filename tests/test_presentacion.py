"""Graduate defense deck: scripts/presentacion.py and scripts/presentacion_html.py."""

from __future__ import annotations

import base64
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "presentacion.py"
spec = importlib.util.spec_from_file_location("presentacion", SCRIPT)
presentacion = importlib.util.module_from_spec(spec)
spec.loader.exec_module(presentacion)
html = presentacion.html

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
BIB = r"""@article{perez2024,
  author = {P{\'e}rez, Ana and Li, Bo and Gómez, Carla},
  title = {Speech {AI} for screening},
  journal = {Scientific Reports}, year = {2024}, doi = {10.1/x}
}
@article{solo2025, author = {Solo, Han}, title = {Edge inference}, journal = {Sensors}, year = 2025}
"""
LOSS = r"\mathcal{L}(\theta) = \sum_{n<N} \lVert y_n - \hat{y}_n \rVert^2"
SECTIONS = {
    "02_justificacion": r"""\section{Justificación}
% comentario que no debe salir
La depresión tiene una carga elevada en la población joven del país. Solo el 9,1\,\% recibe tratamiento adecuado
en el mundo \citep{perez2024}.

La Figura~\ref{fig:x} resume la situación de los servicios en la región cafetera.
""",
    "03_descripcion_problema": r"""\section{Problema}
El tamizaje depende de personal escaso y de conectividad estable en terreno. ¿Cómo identificar patrones de depresión
con inferencia local?
""",
    "04_estado_arte": r"""\section{Estado del arte}
\subsection*{Fusión multimodal}
\citet{solo2025} desplegó un modelo ligero con inferencia en el dispositivo.
""",
    "05_hipotesis": r"\section{Hipótesis}" "\nLa alineación explícita entre habla e ítems mejora la identificación de patrones.\n",
    "06_objetivo_general": r"\section{Objetivo general}" "\nDesarrollar un sistema portable que identifique patrones de depresión en el habla.\n",
    "07_objetivos_especificos": r"""\section{Objetivos}
\begin{enumerate}[label=OE\arabic*.]
  \item Desarrollar una estrategia multimodal.
  \item Diseñar un despliegue portable.
  \item Implementar la transferencia local.
\end{enumerate}
""",
    "10_metodologia": r"""\section{Metodología}
\subsection*{Enfoque y diseño}
La unidad de análisis es el sujeto y su entrevista completa de 45 minutos.
\subsection*{Bases de datos}
El proyecto usa 80 entrevistas nuevas y dos corpus públicos de referencia.
\subsection*{OE1. Procesado multimodal}
El codificador resume cada segmento de habla en un vector $\mathbf{z}_n$ de tamaño fijo.
\begin{equation}\label{eq:loss}
  """ + LOSS + r"""
\end{equation}
\subsection*{OE2. Despliegue portable}
El modelo se comprime y se mide su latencia en el teléfono de campo.
\subsection*{OE3. Transferencia}
La cohorte local se contrasta con la entrevista convencional de referencia.
""",
    "11_resultados_esperados": r"\section{Resultados}" "\nEl proyecto entrega un sistema en TRL 6 validado con usuarios reales.\n",
    "15_productos_esperados": r"\section{Productos}" "\nEl proyecto entrega dos artículos y un registro de software libre.\n",
}


def make_run(folder: Path, flujo: str = "base") -> Path:
    (folder / ".morfeo").mkdir()
    (folder / ".morfeo" / "config.json").write_text(json.dumps({"flujo": flujo}), encoding="utf-8")
    run = folder / "proposals" / "2026-12-demo"
    figures = run / "redaccion" / "sections" / "figuras"
    figures.mkdir(parents=True)
    (run / "redaccion" / "specs").mkdir()
    for name, tex in SECTIONS.items():
        (run / "redaccion" / "sections" / f"{name}.tex").write_text(tex, encoding="utf-8")
    (figures / "fig_arbol_problemas-preview-1.png").write_bytes(PNG)
    groups = [{"id": f"SP{n}", "title": f"SP{n} · Causa\nnúmero {n}", "causes": [{"id": "r", "text": f"Raíz {n}"}]}
              for n in (1, 2, 3)]
    (run / "redaccion" / "specs" / "arbol_problemas.spec.json").write_text(json.dumps({"groups": groups}), encoding="utf-8")
    (run / "redaccion" / "refs.bib").write_text(BIB, encoding="utf-8")
    (run / "redaccion" / "main.tex").write_text(
        "\\newcommand{\\vect}[1]{\\mathbf{#1}}\n\\DeclareMathOperator*{\\argmin}{arg\\,min}\n\\begin{document}\n", encoding="utf-8")
    (run / "redaccion" / "datos_proyecto.tex").write_text(
        "\\newcommand{\\TituloProyecto}{Sistema portable <IA> \\& habla}\n"
        "\\newcommand{\\InvestigadorPrincipal}{Andr\\'es P\\'erez}\n"
        "\\newcommand{\\AfiliacionProyecto}{[Por definir: grupo]}\n", encoding="utf-8")
    return run


class DeckCase(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.run_root = make_run(Path(temporary.name))
        self.ms = presentacion.Manuscript(self.run_root)

    def by_id(self, deck: dict) -> dict:
        return {s["id"]: s for s in deck["diapositivas"]}

    def page(self) -> str:
        presentacion.build(self.run_root)
        return (self.run_root / presentacion.HTML_FILE).read_text(encoding="utf-8")


class DraftTest(DeckCase):
    def test_modules_follow_the_order_of_a_defense(self) -> None:
        modules = list(dict.fromkeys(s["modulo"] for s in presentacion.draft_deck(self.ms)["diapositivas"]))
        self.assertEqual(modules, ["motivacion", "problema", "estado_arte", "objetivos", "datos", "propuesta",
                                   "resultados", "productos"])

    def test_problem_has_the_tree_a_slide_per_subproblem_and_the_question(self) -> None:
        slides = self.by_id(presentacion.draft_deck(self.ms))
        self.assertEqual(slides["subproblema-2"]["titulo"], "Causa número 2")
        self.assertEqual(slides["subproblema-2"]["vinetas"], ["Raíz 2"])
        self.assertIn("fig_arbol_problemas", slides["arbol-problemas"]["figura"]["archivo"])
        self.assertEqual(slides["pregunta"]["destacado"], "¿Cómo identificar patrones de depresión con inferencia local?")

    def test_each_objective_opens_with_the_framework_and_its_block_lit(self) -> None:
        slides = self.by_id(presentacion.draft_deck(self.ms))
        for n in (1, 2, 3):
            self.assertEqual(slides[f"oe{n}-marco"]["activo"], n)
            self.assertEqual(len(slides[f"oe{n}-marco"]["tarjetas"]), 3)
            self.assertTrue(slides[f"oe{n}"]["vinetas"])

    def test_equations_are_literal_and_belong_to_their_objective(self) -> None:
        slide = self.by_id(presentacion.draft_deck(self.ms))["oe1-formulacion"]
        self.assertEqual(slide["ecuaciones"], [{"tex": LOSS}])
        self.assertEqual(slide["objetivo"], 1)

    def test_bullets_prefer_evidence_and_skip_cross_references_and_comments(self) -> None:
        bullets = self.by_id(presentacion.draft_deck(self.ms))["motivacion"]["vinetas"]
        self.assertEqual(bullets, [r"Solo el 9,1 % recibe tratamiento adecuado en el mundo \citep{perez2024}."])

    def test_a_long_hypothesis_section_shows_its_statement_not_its_background(self) -> None:
        background = "La literatura revisada converge en carencias que ninguna línea resuelve en conjunto. " * 9
        path = self.run_root / "redaccion" / "sections" / "05_hipotesis.tex"
        path.write_text(background + "Sobre ese diagnóstico descansa la hipótesis de trabajo. "
                        "El sistema alineará cada segmento de habla con su ítem.", encoding="utf-8")
        slides = self.by_id(presentacion.draft_deck(presentacion.Manuscript(self.run_root)))
        self.assertEqual(slides["hipotesis"]["vinetas"], ["El sistema alineará cada segmento de habla con su ítem."])

    def test_placeholders_of_the_cover_are_not_shown(self) -> None:
        cover = presentacion.cover_of(self.ms)
        self.assertEqual((cover["autor"], cover["lineas"]), ("Andrés Pérez", []))

    def test_the_automatic_draft_can_always_be_built(self) -> None:
        self.assertEqual(presentacion.validate(presentacion.draft_deck(self.ms), self.ms, written=False), [])

    def test_a_run_without_sections_says_so(self) -> None:
        for path in (self.run_root / "redaccion" / "sections").glob("*.tex"):
            path.unlink()
        (self.run_root / "redaccion" / "specs" / "arbol_problemas.spec.json").unlink()
        (self.run_root / "redaccion" / "sections" / "figuras" / "fig_arbol_problemas-preview-1.png").unlink()
        with self.assertRaises(presentacion.DeckError):
            presentacion.build(self.run_root)


class ThesisTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.run_root = make_run(Path(temporary.name), "tesis")
        sections = self.run_root / "redaccion" / "sections"
        for path in sections.glob("*.tex"):
            path.unlink()
        self.structure = {
            "schema": "morfeo.tesis/v1", "modalidad": "final", "pregunta": "How can speech support screening?",
            "objetivo_general": "To develop a portable system.",
            "subproblemas": [{"id": f"P{n}", "titulo": f"Gap {n}", "familias": ["CNN", "MIL"]} for n in (1, 2, 3)],
            "objetivos": [{"id": f"OE{n}", "texto": f"To solve gap {n}."} for n in (1, 2, 3)],
            "hipotesis": [{"id": "H1", "texto": "Alignment helps."}], "aportes": [{"id": "A1", "texto": "A loss."}],
            "datasets": [{"nombre": "Corpus A", "descripcion": "80 interviews", "licencia": "CC BY"}],
            "papers": [{"id": "p1", "objetivos": ["OE2"]}],
            "productos": [{"tipo": "Article", "titulo": "Speech paper", "estado": "published"}],
        }
        folder = self.run_root / "artefactos" / "tesis"
        folder.mkdir(parents=True)
        (folder / "estructura.json").write_text(json.dumps(self.structure), encoding="utf-8")
        (sections / "70_chapter.tex").write_text(
            "\\chapter{Portable inference}\n\\section{Methods}\nThe encoder maps every speech segment to a fixed vector.\n"
            "\\section{Results}\nThe model reaches 0.91 of area under the curve in the test split.\n", encoding="utf-8")
        (sections / "64_conclusions.tex").write_text(
            "\\section{Conclusions}\nSpeech supports screening when every segment is aligned to an item.\n"
            "\\section{Future Work}\nFuture work extends the system to other languages and regions.\n", encoding="utf-8")

    def test_final_thesis_has_a_block_per_chapter_products_and_conclusions(self) -> None:
        deck = presentacion.draft_deck(presentacion.Manuscript(self.run_root))
        slides = {s["id"]: s for s in deck["diapositivas"]}
        self.assertEqual(deck["modalidad"], "final")
        self.assertEqual(slides["oe2-marco"]["titulo"], "Portable inference")
        self.assertEqual(slides["oe2-2"]["titulo"], "Results")
        self.assertEqual(slides["productos"]["tabla"][1], ["Article", "Speech paper", "published"])
        self.assertEqual([slides["conclusiones"]["titulo"], slides["conclusiones-2"]["titulo"]], ["Conclusions", "Future Work"])
        self.assertNotIn("resultados", {s["modulo"] for s in deck["diapositivas"]})

    def test_chapters_find_their_paper_whatever_the_order_they_were_linked_in(self) -> None:
        self.structure["papers"] = [{"id": "p1", "capitulo": "76_chapter", "objetivos": ["OE3"]},
                                    {"id": "p2", "capitulo": "70_chapter", "objetivos": ["OE1"]}]
        (self.run_root / "artefactos" / "tesis" / "estructura.json").write_text(json.dumps(self.structure), encoding="utf-8")
        sections = self.run_root / "redaccion" / "sections"
        (sections / "76_chapter.tex").write_text(
            (sections / "70_chapter.tex").read_text(encoding="utf-8").replace("Portable inference", "Calibration"), encoding="utf-8")
        slides = {s["id"]: s for s in presentacion.draft_deck(presentacion.Manuscript(self.run_root))["diapositivas"]}
        self.assertEqual([slides["oe1-marco"]["titulo"], slides["oe3-marco"]["titulo"]], ["Portable inference", "Calibration"])

    def test_the_deck_is_in_english_with_the_final_label(self) -> None:
        presentacion.build(self.run_root)
        page = (self.run_root / presentacion.HTML_FILE).read_text(encoding="utf-8")
        self.assertIn('<html lang="en">', page)
        self.assertIn("Proposal and results", page)


class RecordTest(DeckCase):
    def setUp(self) -> None:
        super().setUp()
        self.path = presentacion.write_draft(self.run_root)
        self.deck = json.loads(self.path.read_text(encoding="utf-8"))

    def problems(self) -> str:
        return "\n".join(presentacion.validate(self.deck, self.ms))

    def slide(self, slide_id: str) -> dict:
        return self.by_id(self.deck)[slide_id]

    def test_record_keeps_the_deck_and_marks_it_stale_when_a_section_changes(self) -> None:
        self.assertEqual(presentacion.record(self.run_root)["estado"], "redactada")
        self.assertFalse(self.path.exists())
        self.assertNotIn('data-status="', self.page())
        section = self.run_root / "redaccion" / "sections" / "02_justificacion.tex"
        section.write_text(section.read_text(encoding="utf-8") + "\nOtro párrafo.\n", encoding="utf-8")
        self.assertEqual(presentacion.state(self.run_root)["estado"], "desactualizada")
        self.assertIn('data-status="desactualizada"', self.page())

    def test_rejects_what_the_manuscript_does_not_say(self) -> None:
        self.slide("motivacion")["vinetas"] = [r"Una cifra de 87,3 % \citep{nadie2020}."]
        self.slide("oe1-formulacion")["ecuaciones"] = [{"tex": "E = mc^2"}]
        self.slide("arbol-problemas")["figura"]["archivo"] = "../../secreto.png"
        found = self.problems()
        for expected in ("cifra 87,3", "nadie2020", "no es literal", "secreto.png"):
            self.assertIn(expected, found)

    def test_an_equation_may_change_only_its_spacing(self) -> None:
        self.slide("oe1-formulacion")["ecuaciones"] = [{"tex": LOSS.replace(" ", ""), "titulo": "Pérdida", "nota": "Error medio."}]
        self.assertEqual(self.problems(), "")

    def test_rejects_a_missing_module_and_a_missing_objective(self) -> None:
        self.deck["diapositivas"] = [s for s in self.deck["diapositivas"]
                                     if s["modulo"] != "datos" and s.get("objetivo") != 3]
        self.assertIn("Falta el módulo datos", self.problems())
        self.assertIn("objetivo 3", self.problems())

    def test_rejects_disorder_repeated_ids_and_crowded_slides(self) -> None:
        self.slide("motivacion")["vinetas"] = ["Una viñeta corta."] * 7
        self.deck["diapositivas"].reverse()
        self.assertIn("fuera de orden", self.problems())
        self.assertIn("como máximo 6", self.problems())
        self.deck["diapositivas"].append(dict(self.deck["diapositivas"][0]))
        self.assertIn("id repetido", self.problems())

    def test_malformed_decks_are_reported_not_raised(self) -> None:
        for broken in (None, [], {"schema": "otro"}, {"schema": presentacion.SCHEMA, "diapositivas": [1]},
                       {"schema": presentacion.SCHEMA, "diapositivas": [
                           {"id": "a", "modulo": "problema", "titulo": "T", "vinetas": "x", "tarjetas": [1],
                            "ecuaciones": [{}], "figura": "f", "tabla": ["x"], "activo": "1"}]}):
            self.assertTrue(presentacion.validate(broken, self.ms))

    def test_an_invalid_draft_is_not_recorded_and_the_cli_lists_why(self) -> None:
        self.slide("motivacion")["vinetas"] = [r"Dato \citep{nadie2020}."]
        self.path.write_text(json.dumps(self.deck), encoding="utf-8")
        result = subprocess.run([sys.executable, str(SCRIPT), "registrar", str(self.run_root)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("nadie2020", result.stderr)
        self.assertTrue(self.path.exists())
        self.assertFalse((self.run_root / presentacion.DECK_FILE).exists())

    def test_a_draft_in_progress_is_not_overwritten(self) -> None:
        with self.assertRaises(FileExistsError):
            presentacion.write_draft(self.run_root)


class PageTest(DeckCase):
    def test_the_page_is_self_contained_and_marks_the_draft(self) -> None:
        page = self.page()
        self.assertNotRegex(page, r'<script[^>]+src=|<link[^>]+href="(?!https://fonts\.)')
        self.assertEqual(re.findall(r'<img[^>]+src="(?!data:)', page), [])
        self.assertIn('data-status="borrador"', page)
        self.assertEqual(page.count("</script>"), 3)

    def test_text_is_escaped_and_citations_become_author_year(self) -> None:
        page = self.page()
        self.assertIn("Sistema portable &lt;IA&gt; &amp; habla", page)
        self.assertIn('<span class="cite">(Pérez et al., 2024)</span>', page)
        self.assertIn('<span class="cite">Solo (2025)</span>', page)

    def test_bibtex_others_reads_as_et_al(self) -> None:
        entry = {"author": "Levis, Brooke and others", "title": "Cutoffs", "year": "2024"}
        self.assertEqual(html.cite_text(entry, "k", "es"), ("Levis et al.", "2024"))
        self.assertTrue(html.reference_line(entry, "k", "es").startswith("Levis, B., et al. (2024)"))

    def test_references_list_only_the_cited_works(self) -> None:
        presentacion.write_draft(self.run_root)
        deck = presentacion.draft_deck(self.ms)
        deck["diapositivas"] = [s for s in deck["diapositivas"] if s["modulo"] == "motivacion"]
        page = html.render(deck, self.ms.redaccion, self.ms.bib, "es")
        self.assertIn("Speech AI for screening", page)
        self.assertNotIn("Edge inference", page)

    def test_equations_reach_mathjax_escaped_with_the_macros_of_the_manuscript(self) -> None:
        page = self.page()
        self.assertIn(r"$$\mathcal{L}(\theta) = \sum_{n&lt;N}", page)
        self.assertIn(r'"vect": ["\\mathbf{#1}", 1]', page)
        self.assertIn(r'"argmin": "\\operatorname*{arg\\,min}"', page)


if __name__ == "__main__":
    unittest.main()

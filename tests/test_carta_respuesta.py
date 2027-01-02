"""scripts/carta_respuesta.py: the response letter to the jurors and the manuscript with its changes in blue (odd/tasks/reconstruccion-borrador.md, S6).

The letter follows a fixed structure: title and the list of reviewers, the
thanks with the note that the changes are highlighted in blue, a general
clarification of the cross-cutting changes, and then, one page per juror, each
point with the juror's verbatim words, the response and the sections of the
manuscript where the change can be seen. The script only assembles it: the answers come from the improvement plan,
the quotes from the recorded observations, and the redactor writes only the
thanks and the general clarification. The tests run the real scripts as
subprocesses against a throwaway run.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.test_evaluaciones import JUROR_A, JUROR_B, observations

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"
OLD_BUDGET = "Párrafo inicial del presupuesto, que no cambia."
NEW_BUDGET = "Los sensores se justifican con tres cotizaciones del mercado local."
NEW_SCHEDULE = "La fase de campo dura ahora seis meses."
TOC = ("\\contentsline {section}{\\numberline {12}Presupuesto y \\emph {rubros}}{21}{section.12}%\n"
       "\\contentsline {subsection}{\\numberline {12.1}Costos de campo}{22}{subsection.12.1}%\n"
       "\\contentsline {section}{\\numberline {13}Cronograma de actividades}{24}{section.13}%\n")


def call(script: str, *args: str) -> tuple[int, dict]:
    result = subprocess.run([sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True)
    try:
        return result.returncode, json.loads(result.stdout)
    except ValueError:
        raise AssertionError(f"stdout no es JSON: {result.stdout!r} {result.stderr!r}") from None


def texts() -> dict:
    return {
        "schema": "morfeo.carta-textos/v1", "ronda": 1, "titulo": "Alertas tempranas de avenidas torrenciales en Caldas",
        "agradecimiento": "El equipo agradece a los evaluadores la lectura cuidadosa de la propuesta y sus comentarios.",
        "aclaracion_general": "Además de los cambios pedidos, la terminología del proyecto se unificó en todo el documento.",
        "jurados": {"evaluador-a": "Se agradece al evaluador A el reconocimiento de la pertinencia regional.",
                    "evaluador-b": "Se agradece al evaluador B la revisión detallada del cronograma."},
    }


class LetterTestCase(unittest.TestCase):
    lang = "es"

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        (self.tmp / ".morfeo").mkdir()
        (self.tmp / ".morfeo" / "config.json").write_text(json.dumps({"flujo": "base", "lang": self.lang}),
                                                          encoding="utf-8")
        self.run_root = self.tmp / "proposals" / "demo"
        self.r = str(self.run_root)
        (self.run_root / "artefactos").mkdir(parents=True)
        zone = self.run_root / "insumos" / "evaluaciones" / "ronda-1"
        for juror, text in (("evaluador-a", JUROR_A), ("evaluador-b", JUROR_B)):
            (zone / juror).mkdir(parents=True)
            (zone / juror / "concepto.md").write_text(text, encoding="utf-8")
        red = self.run_root / "redaccion"
        (red / "sections").mkdir(parents=True)
        shutil.copy(REPO / "plantilla" / "main.tex", red / "main.tex")
        (red / "refs.bib").write_text("@article{perez2020,\n  author = {Pérez, Ana},\n  title = {Redes},\n"
                                      "  journal = {Agua},\n  year = {2020}\n}\n", encoding="utf-8")
        self.budget = red / "sections" / "13_presupuesto.tex"
        self.budget.write_text(OLD_BUDGET + "\n", encoding="utf-8")
        call("evaluaciones.py", "extraer", self.r)
        call("evaluaciones.py", "paquete", self.r)
        package = json.loads((self.run_root / "artefactos" / "evaluaciones" / "ronda-1" / "paquete.json")
                             .read_text(encoding="utf-8"))
        data = observations()
        data["indice_sha256"] = package["indice_sha256"]
        (self.run_root / "artefactos" / "evaluaciones" / "ronda-1" / "observaciones_borrador.json").write_text(
            json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(call("evaluaciones.py", "registrar", self.r)[0], 0)
        self.assertEqual(call("evaluaciones.py", "plan", self.r)[0], 0)
        call("plan_mejora.py", "agregar", self.r, "--fuente", "operador",
             "--texto", "Unificar la terminología del proyecto.")
        self.assertEqual(call("plan_mejora.py", "aprobar", self.r)[0], 0)
        self.budget.write_text(f"{OLD_BUDGET}\n\n{NEW_BUDGET}\n\n\\begin{{table}}\nRubros\n\\end{{table}}\n",
                               encoding="utf-8")
        (red / "sections" / "14_cronograma_actividades.tex").write_text(
            "\\section{Cronograma de actividades}\n\n" + NEW_SCHEDULE + "\n", encoding="utf-8")
        (red / "main.toc").write_text(TOC, encoding="utf-8")

    def resolve(self, item: str, estado: str, respuesta: str, *quotes: str, ver: tuple[str, ...] = ()) -> None:
        args = [a for q in quotes for a in ("--cita", q)] + [a for v in ver for a in ("--ver", v)]
        code, data = call("plan_mejora.py", "resolver", self.r, item, "--estado", estado, "--respuesta", respuesta, *args)
        self.assertEqual(code, 0, data)

    def resolve_all(self, schedule_answer: str = "El cronograma amplía la fase de campo \\citep{perez2020}.") -> None:
        self.resolve("p1", "aplicado", "Se agradece el comentario sobre la pertinencia.")
        self.resolve("p2", "aplicado", "La justificación de los sensores se agregó al presupuesto.", NEW_BUDGET,
                     ver=("12.1: las tres cotizaciones de los sensores", "12: el total ajustado"))
        self.resolve("p3", "aplazado", "La sostenibilidad cubre el 50 % & $ del costo y se acordará después.")
        self.resolve("p4", "aplicado", schedule_answer, NEW_SCHEDULE)
        self.resolve("p5", "aplicado", "Se unificó la terminología en todo el documento.")

    def write_texts(self, data: dict) -> None:
        path = self.run_root / "artefactos" / "evaluaciones" / "ronda-1" / "carta_textos_borrador.json"
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def letter(self) -> str:
        return (self.run_root / "redaccion" / "respuesta" / "ronda-1" / "carta.tex").read_text(encoding="utf-8")


class PackageTests(LetterTestCase):
    def test_the_letter_needs_every_point_answered(self) -> None:
        self.resolve("p1", "aplicado", "Se agradece el comentario sobre la pertinencia.")
        code, data = call("carta_respuesta.py", "paquete", self.r)
        self.assertEqual((code, data["code"]), (1, "PUNTOS_ABIERTOS"))
        self.assertIn("p2", data["message"])
        self.assertIn("p4", data["message"])

    def test_the_package_lists_each_point_with_its_answer_and_the_cross_cutting_changes(self) -> None:
        self.resolve_all()
        code, data = call("carta_respuesta.py", "paquete", self.r)
        self.assertEqual(code, 0, data)
        package = json.loads((self.run_root / "artefactos" / "evaluaciones" / "ronda-1" / "carta_paquete.json")
                             .read_text(encoding="utf-8"))
        first = package["jurados"][0]
        self.assertEqual((first["id"], first["tratamiento"], len(first["puntos"])), ("evaluador-a", "Evaluador A", 3))
        budget = first["puntos"][1]
        self.assertEqual((budget["item"], budget["estado"], budget["citas"]), ("p2", "aplicado", [NEW_BUDGET]))
        self.assertEqual([t["item"] for t in package["transversales"]], ["p5"])


class LetterTests(LetterTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.resolve_all()
        self.assertEqual(call("carta_respuesta.py", "paquete", self.r)[0], 0)

    def test_the_letter_follows_the_structure(self) -> None:
        self.write_texts(texts())
        code, data = call("carta_respuesta.py", "armar", self.r)
        self.assertEqual(code, 0, data)
        letter = self.letter()
        ordered = ["Alertas tempranas de avenidas torrenciales en Caldas", "Evaluador A", "Evaluador B",
                   texts()["agradecimiento"], "resaltados en azul", texts()["aclaracion_general"],
                   "punto por punto", "\\clearpage", texts()["jurados"]["evaluador-a"], "Punto 1.",
                   "La propuesta es pertinente para la región", "Respuesta.", "Punto 2.",
                   "Dónde ver los cambios:", "Sección 12.1, \\emph{Costos de campo} (p.~22): las tres cotizaciones de los sensores.",
                   "Sección 12, \\emph{Presupuesto y \\emph {rubros}} (p.~21): el total ajustado.", "Punto 3.", texts()["jurados"]["evaluador-b"], "Punto 1.",
                   "El cronograma es demasiado optimista"]
        position = 0
        for fragment in ordered:
            found = letter.find(fragment, position)
            self.assertGreaterEqual(found, 0, f"falta o está fuera de orden: {fragment!r}")
            position = found + len(fragment)
        self.assertEqual(letter.count("\\clearpage"), 2)
        self.assertFalse((self.run_root / "artefactos" / "evaluaciones" / "ronda-1" / "carta_textos_borrador.json").exists())

    def test_the_letter_points_to_sections_and_never_prints_the_quote(self) -> None:
        self.write_texts(texts())
        code, data = call("carta_respuesta.py", "armar", self.r)
        self.assertEqual(code, 0, data)
        letter = self.letter()
        self.assertNotIn("color{blue}", letter)
        self.assertNotIn(NEW_BUDGET, letter)
        self.assertIn("las secciones donde puede verse el cambio", letter)

    def test_without_ver_the_letter_falls_back_to_the_changed_sections_of_the_item(self) -> None:
        self.write_texts(texts())
        code, data = call("carta_respuesta.py", "armar", self.r)
        self.assertEqual(code, 0, data)
        self.assertIn("\\item Sección 13, \\emph{Cronograma de actividades} (p.~24).", self.letter())
        self.assertEqual(data["sin_ubicacion"], ["p1"])

    def test_a_section_missing_from_the_compiled_manuscript_is_refused(self) -> None:
        self.resolve("p2", "aplicado", "La justificación se agregó.", ver=("99.9: nada",))
        self.write_texts(texts())
        code, result = call("carta_respuesta.py", "armar", self.r)
        self.assertEqual(code, 1)
        self.assertEqual([(p["codigo"], p["donde"]) for p in result["problemas"]], [("SECCION_DESCONOCIDA", "p2")])

    def test_the_letter_needs_the_compiled_contents_to_name_a_section(self) -> None:
        (self.run_root / "redaccion" / "main.toc").unlink()
        self.write_texts(texts())
        code, result = call("carta_respuesta.py", "armar", self.r)
        self.assertEqual((code, result["problemas"][0]["codigo"]), (1, "MANUSCRITO_SIN_COMPILAR"))

    def test_answers_are_escaped_and_keep_known_citations(self) -> None:
        self.write_texts(texts())
        call("carta_respuesta.py", "armar", self.r)
        letter = self.letter()
        self.assertIn("50 \\% \\& \\$ del costo", letter)
        self.assertIn("\\citep{perez2020}", letter)
        self.assertIn("\\bibliography{../../refs}", letter)

    def test_missing_texts_and_dashes_are_refused_and_nothing_is_written(self) -> None:
        data = texts()
        del data["jurados"]["evaluador-b"]
        data["agradecimiento"] = "El equipo agradece — de corazón — la lectura."
        self.write_texts(data)
        code, result = call("carta_respuesta.py", "armar", self.r)
        self.assertEqual(code, 1)
        self.assertEqual(sorted(p["codigo"] for p in result["problemas"]), ["RAYA_PROHIBIDA", "TEXTO_FALTANTE"])
        self.assertFalse((self.run_root / "redaccion" / "respuesta" / "ronda-1" / "carta.tex").exists())

    def test_the_changes_are_marked_in_blue_in_a_copy_of_the_manuscript(self) -> None:
        self.write_texts(texts())
        code, data = call("carta_respuesta.py", "armar", self.r)
        self.assertEqual(code, 0, data)
        marked = self.run_root / "redaccion" / "respuesta" / "ronda-1" / "cambios" / "sections"
        budget = (marked / "13_presupuesto.tex").read_text(encoding="utf-8")
        self.assertIn(OLD_BUDGET + "\n", budget)
        self.assertNotIn("{\\color{blue}" + OLD_BUDGET, budget)
        self.assertIn("{\\color{blue}" + NEW_BUDGET + "}", budget)
        self.assertIn("\\begin{table}\nRubros\n\\end{table}", budget)
        self.assertIn("{\\color{blue}" + NEW_SCHEDULE + "}", (marked / "14_cronograma_actividades.tex").read_text(encoding="utf-8"))
        self.assertEqual(data["sin_resaltar"], ["sections/13_presupuesto.tex", "sections/14_cronograma_actividades.tex"])
        main = (self.run_root / "redaccion" / "main_cambios.tex").read_text(encoding="utf-8")
        self.assertIn("{respuesta/ronda-1/cambios/sections/", main)
        self.assertNotIn("{sections/", main)
        self.assertEqual(self.budget.read_text(encoding="utf-8").count("\\color{blue}"), 0)


class UnknownCitationTests(LetterTestCase):
    def test_a_citation_must_exist_in_refs_bib(self) -> None:
        self.resolve_all(schedule_answer="El cronograma se ajustó \\citep{nadie1999}.")
        call("carta_respuesta.py", "paquete", self.r)
        self.write_texts(texts())
        code, result = call("carta_respuesta.py", "armar", self.r)
        self.assertEqual(code, 1)
        self.assertEqual([p["codigo"] for p in result["problemas"]], ["CITA_BIB_DESCONOCIDA"])


class EnglishLetterTests(LetterTestCase):
    lang = "en"

    def test_the_labels_follow_the_language_of_the_run(self) -> None:
        self.resolve_all()
        call("carta_respuesta.py", "paquete", self.r)
        self.write_texts(texts())
        code, data = call("carta_respuesta.py", "armar", self.r)
        self.assertEqual(code, 0, data)
        letter = self.letter()
        for label in ("Point 1.", "Response.", "highlighted in blue", "point-by-point", "Where to see the changes:",
                      "Section 12.1, \\emph{Costos de campo} (p.~22)"):
            self.assertIn(label, letter)
        self.assertNotIn("Punto 1.", letter)


if __name__ == "__main__":
    unittest.main()

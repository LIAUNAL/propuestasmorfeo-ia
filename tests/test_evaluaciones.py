"""scripts/evaluaciones.py: external jury evaluations into quoted observations and plan items (odd/tasks/reconstruccion-borrador.md, S4).

Each juror's report sits in `insumos/evaluaciones/ronda-N/<jurado>/`. The
script reads it once, the insumos-observador agent splits it into
observations, and the script accepts them only when each one quotes its own
juror verbatim, names sections of the proposal type and carries an action
(praise excepted). `plan` then turns every observation into an item of the
improvement plan with the source `jurado:<id>`, so the response letter can
answer each point. The tests run the real script as a subprocess.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "evaluaciones.py"

JUROR_A = """Concepto del evaluador A.

La propuesta es pertinente para la región y el problema está bien delimitado.
Sin embargo, el presupuesto no justifica la compra de los sensores.
¿Cómo se garantiza la sostenibilidad de la red después del proyecto?
"""

JUROR_B = "El cronograma es demasiado optimista para la fase de campo."


def run(run_root: Path, *args: str) -> tuple[int, dict]:
    result = subprocess.run([sys.executable, str(SCRIPT), args[0], str(run_root), *args[1:]],
                            capture_output=True, text=True)
    try:
        return result.returncode, json.loads(result.stdout)
    except ValueError:
        raise AssertionError(f"stdout no es JSON: {result.stdout!r} {result.stderr!r}") from None


class JuryTestCase(unittest.TestCase):
    flujo = "base"

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        (self.tmp / ".morfeo").mkdir()
        (self.tmp / ".morfeo" / "config.json").write_text(json.dumps({"flujo": self.flujo}), encoding="utf-8")
        self.run_root = self.tmp / "proposals" / "demo"
        (self.run_root / "artefactos").mkdir(parents=True)
        self.zone = self.run_root / "insumos" / "evaluaciones"
        self.out = self.run_root / "artefactos" / "evaluaciones"

    def deposit(self, ronda: int, jurado: str, name: str, text: str) -> Path:
        folder = self.zone / f"ronda-{ronda}" / jurado
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / name
        path.write_text(text, encoding="utf-8")
        return path

    def two_jurors(self) -> None:
        self.deposit(1, "evaluador-a", "concepto.md", JUROR_A)
        path = self.zone / "ronda-1" / "evaluador-b" / "concepto.docx"
        path.parent.mkdir(parents=True)
        body = ('<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
                f'<w:p><w:r><w:t>{JUROR_B}</w:t></w:r></w:p></w:body></w:document>')
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("word/document.xml", body)


class ExtractTests(JuryTestCase):
    def test_each_juror_folder_is_read_into_the_index(self) -> None:
        self.two_jurors()
        code, data = run(self.run_root, "extraer")
        self.assertEqual(code, 0, data)
        self.assertEqual((data["ronda"], data["jurados"]), (1, ["evaluador-a", "evaluador-b"]))
        index = json.loads((self.out / "ronda-1" / "indice.json").read_text(encoding="utf-8"))
        self.assertEqual(index["schema"], "morfeo.evaluaciones-indice/v1")
        self.assertEqual([a["formato"] for j in index["jurados"] for a in j["archivos"]], ["md", "docx"])
        self.assertIn("presupuesto no justifica", (self.out / "ronda-1" / "evaluador-a.txt").read_text(encoding="utf-8"))
        self.assertIn(JUROR_B, (self.out / "ronda-1" / "evaluador-b.txt").read_text(encoding="utf-8"))

    def test_the_latest_round_is_the_default_and_another_can_be_chosen(self) -> None:
        self.deposit(1, "evaluador-a", "c.md", JUROR_A)
        self.deposit(2, "evaluador-a", "c.md", JUROR_B)
        self.assertEqual(run(self.run_root, "extraer")[1]["ronda"], 2)
        self.assertEqual(run(self.run_root, "extraer", "--ronda", "1")[1]["ronda"], 1)

    def test_a_wrong_layout_is_refused(self) -> None:
        code, data = run(self.run_root, "extraer")
        self.assertEqual((code, data["code"]), (2, "SIN_EVALUACIONES"))
        (self.zone / "ronda-1").mkdir(parents=True)
        (self.zone / "ronda-1" / "suelto.md").write_text(JUROR_B, encoding="utf-8")
        code, data = run(self.run_root, "extraer")
        self.assertEqual((code, data["code"]), (1, "JURADO_SIN_CARPETA"))
        (self.zone / "ronda-1" / "suelto.md").unlink()
        self.deposit(1, "jurado uno", "c.md", JUROR_B)
        code, data = run(self.run_root, "extraer")
        self.assertEqual((code, data["code"]), (1, "JURADO_INVALIDO"))


def observations() -> dict:
    return {
        "schema": "morfeo.evaluaciones/v1", "ronda": 1,
        "jurados": [
            {"id": "evaluador-a", "tratamiento": "Evaluador A", "tono": "constructivo",
             "sintesis": "Valora la pertinencia y pide justificar el presupuesto y la sostenibilidad.",
             "observaciones": [
                 {"id": "evaluador-a-1", "tipo": "elogio", "secciones": ["02_justificacion"], "accion": None,
                  "cita": "La propuesta es pertinente para la región",
                  "resumen": "Reconoce la pertinencia regional de la propuesta."},
                 {"id": "evaluador-a-2", "tipo": "fondo", "secciones": ["13_presupuesto"],
                  "cita": "el presupuesto no justifica la compra de los sensores",
                  "resumen": "El presupuesto no justifica los sensores.",
                  "accion": "Justificar la compra de sensores con cotizaciones y su uso en la metodología."},
                 {"id": "evaluador-a-3", "tipo": "pregunta", "secciones": [],
                  "cita": "¿Cómo se garantiza la sostenibilidad de la red después del proyecto?",
                  "resumen": "Pregunta por la sostenibilidad de la red.",
                  "accion": "Explicar quién opera y financia la red al terminar el proyecto."},
             ]},
            {"id": "evaluador-b", "tratamiento": "Evaluador B", "tono": "constructivo",
             "sintesis": "Considera optimista el cronograma de campo.",
             "observaciones": [
                 {"id": "evaluador-b-1", "tipo": "forma", "secciones": ["14_cronograma_actividades"],
                  "cita": "El cronograma es demasiado optimista",
                  "resumen": "El cronograma de campo es optimista.",
                  "accion": "Ampliar la fase de campo en el cronograma con holgura para lluvias."},
             ]},
        ],
    }


class ObservationTests(JuryTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.two_jurors()
        run(self.run_root, "extraer")
        code, data = run(self.run_root, "paquete")
        self.assertEqual(code, 0, data)
        self.package = json.loads((self.out / "ronda-1" / "paquete.json").read_text(encoding="utf-8"))

    def problems(self, data: dict) -> list[str]:
        data.setdefault("indice_sha256", self.package["indice_sha256"])
        (self.out / "ronda-1" / "observaciones_borrador.json").write_text(json.dumps(data, ensure_ascii=False),
                                                                          encoding="utf-8")
        code, result = run(self.run_root, "registrar")
        self.assertEqual(code, 1 if result["problemas"] else 0, result)
        return [p["codigo"] for p in result["problemas"]]

    def test_the_package_carries_each_juror_and_the_sections_of_the_type(self) -> None:
        self.assertEqual(self.package["tipo"], "base")
        self.assertEqual([j["id"] for j in self.package["jurados"]], ["evaluador-a", "evaluador-b"])
        self.assertIn("13_presupuesto", self.package["secciones"])
        self.assertIn("presupuesto no justifica", self.package["jurados"][0]["texto"])

    def test_quoted_observations_are_recorded(self) -> None:
        self.assertEqual(self.problems(observations()), [])
        saved = json.loads((self.out / "ronda-1" / "observaciones.json").read_text(encoding="utf-8"))
        self.assertEqual(len(saved["jurados"][0]["observaciones"]), 3)
        self.assertIn("fecha", saved)
        self.assertFalse((self.out / "ronda-1" / "observaciones_borrador.json").exists())

    def test_a_quote_must_come_from_its_own_juror(self) -> None:
        data = observations()
        data["jurados"][0]["observaciones"][1]["cita"] = "El cronograma es demasiado optimista"
        self.assertEqual(self.problems(data), ["CITA_AUSENTE"])

    def test_every_juror_appears_once_with_numbered_observations(self) -> None:
        data = observations()
        data["jurados"] = data["jurados"][:1]
        self.assertEqual(self.problems(data), ["JURADO_FALTANTE"])
        data = observations()
        data["jurados"][1]["id"] = "evaluador-c"
        self.assertEqual(sorted(self.problems(data)), ["JURADO_DESCONOCIDO", "JURADO_FALTANTE"])
        data = observations()
        data["jurados"][0]["observaciones"][2]["id"] = "evaluador-a-7"
        self.assertEqual(self.problems(data), ["ID_INVALIDO"])

    def test_sections_belong_to_the_type_and_only_praise_goes_without_action(self) -> None:
        data = observations()
        data["jurados"][0]["observaciones"][1]["secciones"] = ["99_inventada"]
        data["jurados"][1]["observaciones"][0]["accion"] = None
        self.assertEqual(sorted(self.problems(data)), ["ACCION_REQUERIDA", "SECCION_DESCONOCIDA"])

    def test_observations_of_an_older_extraction_are_stale(self) -> None:
        data = observations()
        data["indice_sha256"] = "0" * 64
        self.assertEqual(self.problems(data), ["OBSERVACIONES_DESACTUALIZADAS"])


class PlanTests(JuryTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.two_jurors()
        run(self.run_root, "extraer")
        run(self.run_root, "paquete")
        package = json.loads((self.out / "ronda-1" / "paquete.json").read_text(encoding="utf-8"))
        data = observations()
        data["indice_sha256"] = package["indice_sha256"]
        (self.out / "ronda-1" / "observaciones_borrador.json").write_text(json.dumps(data, ensure_ascii=False),
                                                                          encoding="utf-8")
        code, result = run(self.run_root, "registrar")
        self.assertEqual(code, 0, result)

    def items(self) -> dict:
        plan = json.loads((self.run_root / "artefactos" / "mejora" / "plan.json").read_text(encoding="utf-8"))
        return {i["fuente"]: i for i in plan["items"]}

    def test_every_observation_becomes_an_item_with_its_source(self) -> None:
        code, data = run(self.run_root, "plan")
        self.assertEqual((code, data["agregados"], data["duplicados"]), (0, 4, 0))
        items = self.items()
        budget = items["jurado:evaluador-a-2"]
        self.assertEqual((budget["unidad"], budget["agente"], budget["secciones"], budget["prioridad"]),
                         ("fase6_4", "presupuestador", ["13_presupuesto"], "alta"))
        self.assertEqual(budget["texto"], "Justificar la compra de sensores con cotizaciones y su uso en la metodología.")
        general = items["jurado:evaluador-a-3"]
        self.assertEqual((general["unidad"], general["agente"], general["secciones"], general["prioridad"]),
                         (None, None, [], "media"))
        praise = items["jurado:evaluador-a-1"]
        self.assertEqual(praise["prioridad"], "baja")
        self.assertIn("Reconoce la pertinencia regional", praise["texto"])
        self.assertEqual(items["jurado:evaluador-b-1"]["prioridad"], "baja")

    def test_seeding_twice_adds_nothing(self) -> None:
        run(self.run_root, "plan")
        code, data = run(self.run_root, "plan")
        self.assertEqual((code, data["agregados"], data["duplicados"]), (0, 0, 4))

    def test_a_new_extraction_makes_the_observations_stale(self) -> None:
        self.deposit(1, "evaluador-a", "anexo.md", "Una nota adicional del evaluador sobre los datos.")
        run(self.run_root, "extraer")
        code, data = run(self.run_root, "plan")
        self.assertEqual((code, data["code"]), (1, "OBSERVACIONES_DESACTUALIZADAS"))


class SgrJuryTests(JuryTestCase):
    flujo = "sgr"

    def test_without_a_reconstruction_the_sections_come_from_the_project_flow(self) -> None:
        self.deposit(1, "par-1", "c.txt", JUROR_B)
        run(self.run_root, "extraer")
        code, data = run(self.run_root, "paquete")
        self.assertEqual(code, 0, data)
        package = json.loads((self.out / "ronda-1" / "paquete.json").read_text(encoding="utf-8"))
        self.assertEqual(package["tipo"], "sgr")
        self.assertIn("25_marco_logico", package["secciones"])


if __name__ == "__main__":
    unittest.main()

"""scripts/reconstruccion.py: base draft extraction, proposal type and verified reconstruction (odd/tasks/reconstruccion-borrador.md, S1, S2).

The draft is read once into plain text; a deterministic score over the type
catalogue suggests investigación aplicada en IA (`base`), regalías (`sgr`) or
tesis de posgrado (`tesis`), and the operator agrees the type without the flow
of the project ever changing by itself. The investigador agent then writes the
reconstruction (problem tree, objectives, hypotheses and a map of the draft to
the sections of the type); the script accepts it only when every element
quotes the draft verbatim or is named as unclear. The tests run the real
script as a subprocess against throwaway run folders.
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "reconstruccion.py"
CATALOGUE = REPO / "scripts" / "tipos_propuesta.json"

SGR_DRAFT = """# Proyecto de inversión del Sistema General de Regalías

## 1. Problema central
La red de monitoreo del departamento de Caldas no anticipa las avenidas torrenciales.
El árbol de problemas de la metodología MGA del DNP identifica tres causas directas.
Causa 1: las estaciones no transmiten datos horarios a la entidad territorial.

## 2. Objetivo general
Fortalecer la gestión del riesgo con alertas tempranas basadas en datos para el OCAD.
La cadena de valor y la matriz de marco lógico se presentan en los anexos MGA.
"""

THESIS_DRAFT = """Tesis de Doctorado en Ingeniería, línea de automática.

Capítulo 1. Introducción
Esta tesis doctoral estudia el aprendizaje con múltiples anotadores en agricultura de precisión.
El candidato presenta tres capítulos derivados de artículos y la respuesta a los jurados.
Capítulo 2. Estado del arte
"""

BASE_DRAFT = """Propuesta de investigación aplicada en inteligencia artificial para la convocatoria institucional.

El prototipo alcanza TRL 6 y busca transferencia tecnológica a una empresa aliada.
La propuesta entrega un producto tecnológico validado en entorno relevante con cofinanciación.
"""


def run(run_root: Path, *args: str, env: dict | None = None) -> tuple[int, dict]:
    result = subprocess.run([sys.executable, str(SCRIPT), args[0], str(run_root), *args[1:]],
                            capture_output=True, text=True, env=env)
    try:
        return result.returncode, json.loads(result.stdout)
    except ValueError:
        raise AssertionError(f"stdout no es JSON: {result.stdout!r} {result.stderr!r}") from None


class RunTestCase(unittest.TestCase):
    flujo = "base"

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        (self.tmp / ".morfeo").mkdir()
        (self.tmp / ".morfeo" / "config.json").write_text(json.dumps({"flujo": self.flujo}), encoding="utf-8")
        self.run_root = self.tmp / "proposals" / "demo"
        (self.run_root / "insumos" / "draft").mkdir(parents=True)
        (self.run_root / "artefactos").mkdir()
        self.out = self.run_root / "artefactos" / "reconstruccion"

    def draft(self, name: str, text: str) -> Path:
        path = self.run_root / "insumos" / "draft" / name
        path.write_text(text, encoding="utf-8")
        return path


class ExtractTests(RunTestCase):
    def test_a_markdown_draft_is_read_with_its_headings_and_hash(self) -> None:
        self.draft("borrador.md", SGR_DRAFT)
        code, data = run(self.run_root, "extraer")
        self.assertEqual(code, 0, data)
        meta = json.loads((self.out / "borrador.json").read_text(encoding="utf-8"))
        self.assertEqual((meta["schema"], meta["formato"], meta["archivo"]),
                         ("morfeo.borrador/v1", "md", "insumos/draft/borrador.md"))
        self.assertEqual(len(meta["sha256"]), 64)
        self.assertIn("1. Problema central", meta["encabezados"])
        self.assertEqual((self.out / "borrador.txt").read_text(encoding="utf-8"), SGR_DRAFT)

    def test_a_docx_draft_is_read_without_external_tools(self) -> None:
        path = self.run_root / "insumos" / "draft" / "borrador.docx"
        body = ('<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
                '<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>Planteamiento del problema</w:t></w:r></w:p>'
                '<w:p><w:r><w:t xml:space="preserve">Las estaciones no </w:t></w:r><w:r><w:t>transmiten datos.</w:t></w:r></w:p>'
                '</w:body></w:document>')
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("word/document.xml", body)
        code, data = run(self.run_root, "extraer")
        self.assertEqual(code, 0, data)
        text = (self.out / "borrador.txt").read_text(encoding="utf-8")
        self.assertIn("Las estaciones no transmiten datos.", text)
        meta = json.loads((self.out / "borrador.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["encabezados"], ["Planteamiento del problema"])

    def test_a_pdf_goes_through_pdftotext_and_its_absence_is_typed(self) -> None:
        self.draft("borrador.pdf", "%PDF-1.4 falso")
        fake_bin = self.tmp / "bin"
        fake_bin.mkdir()
        tool = fake_bin / "pdftotext"
        tool.write_text("#!/bin/sh\nprintf 'Texto extraído del PDF de prueba.\\n'\n", encoding="utf-8")
        tool.chmod(tool.stat().st_mode | stat.S_IEXEC)
        code, data = run(self.run_root, "extraer", env={**os.environ, "PATH": str(fake_bin)})
        self.assertEqual(code, 0, data)
        self.assertEqual((self.out / "borrador.txt").read_text(encoding="utf-8"), "Texto extraído del PDF de prueba.\n")
        empty_bin = self.tmp / "vacio"
        empty_bin.mkdir()
        shutil.rmtree(self.out)
        code, data = run(self.run_root, "extraer", env={**os.environ, "PATH": str(empty_bin)})
        self.assertEqual((code, data["code"]), (2, "HERRAMIENTA_AUSENTE"))
        self.assertFalse((self.out / "borrador.txt").exists())

    def test_no_draft_several_drafts_and_unsupported_formats_are_refused(self) -> None:
        code, data = run(self.run_root, "extraer")
        self.assertEqual((code, data["code"]), (2, "BORRADOR_AUSENTE"))
        self.draft("a.md", BASE_DRAFT)
        self.draft("b.txt", BASE_DRAFT)
        code, data = run(self.run_root, "extraer")
        self.assertEqual((code, data["code"]), (1, "BORRADOR_AMBIGUO"))
        self.assertIn("insumos/draft/b.txt", data["message"])
        code, data = run(self.run_root, "extraer", "--archivo", str(self.run_root / "insumos" / "draft" / "b.txt"))
        self.assertEqual(code, 0, data)
        odt = self.draft("c.odt", "x")
        code, data = run(self.run_root, "extraer", "--archivo", str(odt))
        self.assertEqual((code, data["code"]), (1, "FORMATO_NO_SOPORTADO"))


class TypeTests(RunTestCase):
    def suggest(self, text: str) -> dict:
        self.draft("borrador.md", text)
        run(self.run_root, "extraer")
        code, data = run(self.run_root, "tipo")
        self.assertEqual(code, 0, data)
        return data

    def test_each_kind_of_draft_suggests_its_flow(self) -> None:
        for text, expected in ((SGR_DRAFT, "sgr"), (THESIS_DRAFT, "tesis"), (BASE_DRAFT, "base")):
            with self.subTest(expected):
                shutil.rmtree(self.out, ignore_errors=True)
                for old in (self.run_root / "insumos" / "draft").iterdir():
                    old.unlink()
                data = self.suggest(text)
                self.assertEqual(data["sugerido"], expected, data["puntajes"])
                self.assertIn(data["confianza"], ("alta", "media"))

    def test_the_type_file_records_scores_signals_and_the_project_flow(self) -> None:
        self.suggest(SGR_DRAFT)
        saved = json.loads((self.out / "tipo.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["schema"], "morfeo.tipo-propuesta/v1")
        self.assertEqual((saved["flujo_proyecto"], saved["coincide"], saved["acordado"]), ("base", False, None))
        self.assertGreater(saved["senales"]["sgr"]["sistema general de regalias"], 0)

    def test_a_draft_without_signals_suggests_nothing(self) -> None:
        data = self.suggest("Notas sueltas sobre la reunión del lunes y la lista de pendientes del grupo.\n")
        self.assertEqual((data["sugerido"], data["confianza"]), (None, "baja"))

    def test_agreeing_a_type_other_than_the_project_flow_warns_and_never_switches_it(self) -> None:
        self.suggest(SGR_DRAFT)
        code, data = run(self.run_root, "acordar", "--tipo", "sgr")
        self.assertEqual(code, 0, data)
        self.assertEqual(data["acordado"]["tipo"], "sgr")
        self.assertIn("morfeo init --sgr", data["advertencia"])
        config = json.loads((self.tmp / ".morfeo" / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(config["flujo"], "base")
        code, data = run(self.run_root, "acordar", "--tipo", "otro")
        self.assertEqual((code, data["code"]), (1, "TIPO_DESCONOCIDO"))


class SgrProjectTests(RunTestCase):
    flujo = "sgr"

    def test_agreeing_the_project_flow_has_no_warning(self) -> None:
        self.draft("borrador.md", SGR_DRAFT)
        run(self.run_root, "extraer")
        run(self.run_root, "tipo")
        code, data = run(self.run_root, "acordar", "--tipo", "sgr")
        self.assertEqual(code, 0, data)
        self.assertIsNone(data["advertencia"])


class ReconstructionBase(RunTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.draft("borrador.md", SGR_DRAFT)
        run(self.run_root, "extraer")
        run(self.run_root, "tipo")
        run(self.run_root, "acordar", "--tipo", "base")
        self.sha = json.loads((self.out / "borrador.json").read_text(encoding="utf-8"))["sha256"]
        self.sections = [s["seccion"] for s in
                         json.loads(CATALOGUE.read_text(encoding="utf-8"))["tipos"][0]["secciones"]]

    def valid(self) -> dict:
        sections = [{"seccion": s, "estado": "ausente"} for s in self.sections]
        sections[2] = {"seccion": "03_descripcion_problema", "estado": "parcial",
                       "cita": "La red de monitoreo del departamento de Caldas no anticipa las avenidas torrenciales."}
        return {
            "schema": "morfeo.reconstruccion/v1", "tipo": "base", "borrador_sha256": self.sha,
            "problema_central": {"texto": "La red de monitoreo no anticipa las avenidas torrenciales en Caldas.",
                                 "cita": "no anticipa las avenidas torrenciales"},
            "causas": [{"texto": "Las estaciones no transmiten datos horarios.",
                        "cita": "las estaciones no transmiten datos horarios"}],
            "efectos": [],
            "objetivo_general": {"texto": "Fortalecer la gestión del riesgo con alertas tempranas.",
                                 "cita": "Fortalecer la gestión del riesgo con alertas tempranas"},
            "objetivos_especificos": [],
            "hipotesis": [],
            "secciones": sections,
            "no_claro": [{"area": "efectos", "razon": "El borrador no describe los efectos del problema."},
                         {"area": "objetivos_especificos", "razon": "Solo aparece el objetivo general."},
                         {"area": "hipotesis", "razon": "El borrador no formula ninguna hipótesis."}],
        }

    def write(self, data: dict) -> None:
        (self.out / "reconstruccion_borrador.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def record(self) -> None:
        self.write(self.valid())
        code, data = run(self.run_root, "registrar")
        self.assertEqual(code, 0, data)


class ReconstructionTests(ReconstructionBase):

    def problems(self, data: dict) -> list[str]:
        self.write(data)
        code, result = run(self.run_root, "verificar")
        self.assertEqual(code, 1 if result["problemas"] else 0)
        return [p["codigo"] for p in result["problemas"]]

    def test_the_package_lists_the_sections_of_the_agreed_type_with_their_unit_and_agent(self) -> None:
        code, data = run(self.run_root, "paquete")
        self.assertEqual(code, 0, data)
        package = json.loads((self.out / "paquete.json").read_text(encoding="utf-8"))
        self.assertEqual((package["tipo"], package["borrador_sha256"]), ("base", self.sha))
        first = package["secciones_esperadas"][2]
        self.assertEqual(first, {"seccion": "03_descripcion_problema", "unidad": "fase1", "agente": "investigador"})
        self.assertIn("no anticipa las avenidas", package["texto"])

    def test_the_package_needs_an_agreed_type(self) -> None:
        tipo = json.loads((self.out / "tipo.json").read_text(encoding="utf-8"))
        tipo["acordado"] = None
        (self.out / "tipo.json").write_text(json.dumps(tipo), encoding="utf-8")
        code, data = run(self.run_root, "paquete")
        self.assertEqual((code, data["code"]), (1, "TIPO_SIN_ACORDAR"))

    def test_a_reconstruction_with_quotes_or_named_gaps_passes_and_is_recorded(self) -> None:
        self.assertEqual(self.problems(self.valid()), [])
        code, data = run(self.run_root, "registrar")
        self.assertEqual(code, 0, data)
        record = json.loads((self.out / "reconstruccion.json").read_text(encoding="utf-8"))
        self.assertEqual(record["tipo"], "base")
        self.assertIn("fecha", record)
        self.assertFalse((self.out / "reconstruccion_borrador.json").exists())

    def test_an_invented_quote_is_refused(self) -> None:
        data = self.valid()
        data["causas"][0]["cita"] = "los sensores fueron robados en 2021"
        self.assertEqual(self.problems(data), ["CITA_AUSENTE"])

    def test_an_empty_area_must_be_named_as_unclear(self) -> None:
        data = self.valid()
        data["no_claro"] = data["no_claro"][:1]
        self.assertEqual(self.problems(data), ["AREA_SIN_EXPLICAR", "AREA_SIN_EXPLICAR"])

    def test_every_section_of_the_type_is_classified_once_and_only_known_ones(self) -> None:
        data = self.valid()
        data["secciones"] = data["secciones"][:-1] + [{"seccion": "99_inventada", "estado": "ausente"}]
        self.assertEqual(sorted(self.problems(data)), ["SECCION_DESCONOCIDA", "SECCION_SIN_CLASIFICAR"])
        data = self.valid()
        data["secciones"][2] = {"seccion": "03_descripcion_problema", "estado": "presente"}
        self.assertEqual(self.problems(data), ["CITA_REQUERIDA"])

    def test_a_reconstruction_of_an_older_draft_is_stale(self) -> None:
        data = self.valid()
        data["borrador_sha256"] = "0" * 64
        self.assertEqual(self.problems(data), ["RECONSTRUCCION_DESACTUALIZADA"])

    def test_an_invalid_reconstruction_is_not_recorded(self) -> None:
        data = self.valid()
        data["tipo"] = "sgr"
        self.write(data)
        code, result = run(self.run_root, "registrar")
        self.assertEqual(code, 1)
        self.assertIn("TIPO_DISTINTO", [p["codigo"] for p in result["problemas"]])
        self.assertFalse((self.out / "reconstruccion.json").exists())


JUDGE = REPO / "scripts" / "juez_avance.py"


def judge_draft() -> dict:
    return {
        "schema": "morfeo.juez-avance/v1", "etapa": "borrador", "puntaje": 41,
        "veredicto": "Problema claro y anclado al territorio; faltan presupuesto y magnitud.",
        "resumen_idea": "Alertas tempranas de avenidas torrenciales en Caldas a partir de la red de monitoreo existente.",
        "fortalezas": [{"texto": "El problema está situado en un territorio concreto.",
                        "evidencia": "no anticipa las avenidas torrenciales"}],
        "debilidades": [
            {"texto": "El borrador no tiene presupuesto.", "evidencia": "No hay rubros ni montos en el documento.",
             "accion": "Escribir el presupuesto por rubros ligado a la metodología.", "seccion": "13_presupuesto"},
            {"texto": "El problema no tiene magnitud con fuente.",
             "evidencia": "La red de monitoreo del departamento de Caldas no anticipa",
             "accion": "Agregar la frecuencia de avenidas con su fuente y año.", "seccion": "03_descripcion_problema"},
        ],
        "alertas": [{"nivel": "media", "texto": "El objetivo general no nombra la población.", "donde": "objetivo general"}],
    }


class DraftJudgeTests(ReconstructionBase):
    """juez_avance.py --etapa borrador judges the base draft against its recorded reconstruction."""

    def judge(self, data: dict, etapa: str = "borrador") -> subprocess.CompletedProcess:
        path = self.run_root / "artefactos" / "juez" / f"avance_{etapa}_borrador.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return subprocess.run([sys.executable, str(JUDGE), "registrar", str(self.run_root), "--etapa", etapa],
                              capture_output=True, text=True)

    def test_a_quoted_judgment_is_recorded_round_after_round(self) -> None:
        self.record()
        for ronda in (1, 2):
            proc = self.judge(judge_draft())
            self.assertEqual(proc.returncode, 0, proc.stderr)
        saved = json.loads((self.run_root / "artefactos" / "juez" / "avance_borrador.json").read_text(encoding="utf-8"))
        self.assertEqual((saved["etapa"], saved["ronda"], len(saved["historial"])), ("borrador", 2, 1))
        self.assertEqual(saved["debilidades"][0]["seccion"], "13_presupuesto")

    def test_the_draft_judge_needs_a_current_reconstruction(self) -> None:
        proc = self.judge(judge_draft())
        self.assertEqual(proc.returncode, 2)
        self.assertIn("reconstruccion.json", proc.stderr)
        self.record()
        (self.run_root / "insumos" / "draft" / "borrador.md").write_text(SGR_DRAFT + "\nOtra versión.\n", encoding="utf-8")
        run(self.run_root, "extraer")
        proc = self.judge(judge_draft())
        self.assertEqual(proc.returncode, 2)
        self.assertIn("reconstruccion.py", proc.stderr)

    def test_a_strength_must_quote_the_draft(self) -> None:
        self.record()
        data = judge_draft()
        data["fortalezas"][0]["evidencia"] = "los sensores fueron robados en 2021"
        proc = self.judge(data)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("fortalezas[1].evidencia", proc.stderr)

    def test_a_weakness_names_a_section_of_the_type_and_quotes_it_unless_it_is_absent(self) -> None:
        self.record()
        data = judge_draft()
        del data["debilidades"][0]["seccion"]
        data["debilidades"][1]["seccion"] = "99_inventada"
        proc = self.judge(data)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("debilidades[1].seccion: falta", proc.stderr)
        self.assertIn("debilidades[2].seccion", proc.stderr)
        data = judge_draft()
        data["debilidades"][1]["evidencia"] = "Falta la magnitud del problema."
        proc = self.judge(data)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("debilidades[2].evidencia", proc.stderr)

    def test_other_stages_still_refuse_a_section_on_a_weakness(self) -> None:
        data = judge_draft()
        data["etapa"] = "arbol"
        proc = self.judge(data, etapa="arbol")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("campo desconocido «seccion»", proc.stderr)


class PlanTests(ReconstructionBase):
    """reconstruccion.py plan seeds the improvement plan from the reconstruction and the draft judge."""

    def setUp(self) -> None:
        super().setUp()
        self.record()

    def judged(self) -> None:
        proc = DraftJudgeTests.judge(self, judge_draft())
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def plan(self) -> dict:
        return json.loads((self.run_root / "artefactos" / "mejora" / "plan.json").read_text(encoding="utf-8"))

    def test_the_plan_needs_the_draft_judge(self) -> None:
        code, data = run(self.run_root, "plan")
        self.assertEqual((code, data["code"]), (2, "JUEZ_AUSENTE"))

    def test_gaps_and_weaknesses_become_items_with_their_source_unit_and_agent(self) -> None:
        self.judged()
        code, data = run(self.run_root, "plan")
        self.assertEqual(code, 0, data)
        self.assertEqual(data["por_fuente"], {"borrador": 21, "juez": 2})
        items = {i["fuente"]: i for i in self.plan()["items"]}
        absent = items["borrador:13_presupuesto"]
        self.assertEqual((absent["unidad"], absent["agente"], absent["secciones"], absent["prioridad"]),
                         ("fase6_4", "presupuestador", ["13_presupuesto"], "alta"))
        partial = items["borrador:03_descripcion_problema"]
        self.assertEqual(partial["prioridad"], "media")
        area = items["borrador:hipotesis"]
        self.assertEqual((area["secciones"], area["unidad"], area["agente"]),
                         (["05_hipotesis"], "fase2", "investigador"))
        self.assertIn("ninguna hipótesis", area["texto"])
        judged = [i for i in self.plan()["items"] if i["fuente"] == "juez:borrador"]
        self.assertEqual(judged[0]["texto"], "Escribir el presupuesto por rubros ligado a la metodología.")
        self.assertEqual((judged[0]["secciones"], judged[0]["agente"]), (["13_presupuesto"], "presupuestador"))

    def test_seeding_twice_adds_nothing_and_an_approved_plan_is_left_alone(self) -> None:
        self.judged()
        run(self.run_root, "plan")
        before = len(self.plan()["items"])
        code, data = run(self.run_root, "plan")
        self.assertEqual((code, data["agregados"], data["duplicados"]), (0, 0, before))
        self.assertEqual(len(self.plan()["items"]), before)
        subprocess.run([sys.executable, str(REPO / "scripts" / "plan_mejora.py"), "aprobar", str(self.run_root)],
                       capture_output=True, text=True, check=True)
        code, data = run(self.run_root, "plan")
        self.assertEqual((code, data["code"]), (1, "PLAN_APROBADO"))


class CatalogueTests(unittest.TestCase):
    def test_the_catalogue_names_the_three_flows_with_known_units_and_agents(self) -> None:
        catalogue = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        self.assertEqual([t["id"] for t in catalogue["tipos"]], ["base", "sgr", "tesis"])
        steps = (REPO / ".claude" / "commands" / "_propuesta-steps.md").read_text(encoding="utf-8") + \
            (REPO / ".claude" / "commands" / "_tesis-steps.md").read_text(encoding="utf-8")
        for tipo in catalogue["tipos"]:
            sections = tipo["secciones"] + [s for m in tipo.get("modalidades", {}).values() for s in m]
            for section in sections:
                with self.subTest(tipo=tipo["id"], seccion=section["seccion"]):
                    self.assertIn(f"| `{section['unidad']}` |", steps)
                    self.assertIn(section["agente"], ("redactor", "investigador", "presupuestador",
                                                      "bibliografo-propuesta"))

    def test_every_area_of_the_reconstruction_points_to_a_section_of_its_type(self) -> None:
        catalogue = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        areas = ("problema_central", "causas", "efectos", "objetivo_general", "objetivos_especificos", "hipotesis")
        for tipo in catalogue["tipos"]:
            names = {s["seccion"] for s in tipo["secciones"]}
            self.assertEqual(tuple(tipo["areas"]), areas)
            for area, section in tipo["areas"].items():
                with self.subTest(tipo=tipo["id"], area=area):
                    self.assertIn(section, names)


if __name__ == "__main__":
    unittest.main()

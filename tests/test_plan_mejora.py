"""scripts/plan_mejora.py: improvement plan with provenance and manuscript copies (odd/tasks/reconstruccion-borrador.md, S8).

One plan gathers what the judge, the external juries and the draft gaps ask
for. Every item keeps its source, its pipeline unit and its agent; closing an
item needs an answer, which later becomes the body of the response letter.
Approving the plan copies `redaccion/` with the sha256 of each file, so the
changes made while applying it can be listed. The tests run the real script as
a subprocess against a throwaway run folder.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "plan_mejora.py"


def run(run_root: Path, *args: str) -> tuple[int, dict]:
    result = subprocess.run([sys.executable, str(SCRIPT), args[0], str(run_root), *args[1:]],
                            capture_output=True, text=True)
    try:
        data = json.loads(result.stdout)
    except ValueError:
        raise AssertionError(f"stdout no es JSON: {result.stdout!r} {result.stderr!r}") from None
    return result.returncode, data


class PlanTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.run_root = self.tmp / "proposals" / "demo"
        sections = self.run_root / "redaccion" / "sections"
        sections.mkdir(parents=True)
        (self.run_root / "artefactos").mkdir()
        (sections / "03_planteamiento.tex").write_text("Texto inicial del planteamiento.\n", encoding="utf-8")
        (sections / "07_objetivos_especificos.tex").write_text("Objetivos.\n", encoding="utf-8")
        (self.run_root / "redaccion" / "refs.bib").write_text("@article{a,title={A}}\n", encoding="utf-8")
        (self.run_root / "redaccion" / "main.tex").write_text("\\documentclass{article}\n", encoding="utf-8")
        self.plan_file = self.run_root / "artefactos" / "mejora" / "plan.json"

    def add(self, source: str, text: str, *extra: str) -> tuple[int, dict]:
        return run(self.run_root, "agregar", "--fuente", source, "--texto", text, *extra)


class AddAndEditTests(PlanTestCase):
    def test_an_item_keeps_its_source_unit_agent_sections_and_priority(self) -> None:
        code, data = self.add("jurado:J1-o3", "Formular las hipótesis de forma explícita.", "--unidad", "fase2",
                              "--agente", "investigador", "--seccion", "05_hipotesis", "--prioridad", "alta")
        self.assertEqual(code, 0, data)
        self.assertEqual(data["item"]["id"], "p1")
        plan = json.loads(self.plan_file.read_text(encoding="utf-8"))
        self.assertEqual(plan["schema"], "morfeo.plan-mejora/v1")
        self.assertEqual((plan["ronda"], plan["estado"]), (1, "borrador"))
        item = plan["items"][0]
        self.assertEqual({k: item[k] for k in ("fuente", "unidad", "agente", "secciones", "prioridad", "estado")},
                         {"fuente": "jurado:J1-o3", "unidad": "fase2", "agente": "investigador",
                          "secciones": ["05_hipotesis"], "prioridad": "alta", "estado": "abierto"})
        self.assertEqual(item["historial"][0]["accion"], "agregado")

    def test_the_same_source_and_text_is_added_once(self) -> None:
        self.add("juez:final", "Citar la fuente de la magnitud del problema.")
        code, data = self.add("juez:final", "Citar  la fuente de la magnitud del problema.")
        self.assertEqual(code, 0)
        self.assertTrue(data["duplicado"])
        self.assertEqual(len(json.loads(self.plan_file.read_text(encoding="utf-8"))["items"]), 1)

    def test_unknown_source_unit_or_agent_are_refused_and_nothing_is_written(self) -> None:
        for args, code_name in ((("revista:x", "Texto suficiente del ítem."), "FUENTE_INVALIDA"),
                                (("operador", "Texto suficiente del ítem.", "--unidad", "fase99"), "UNIDAD_DESCONOCIDA"),
                                (("operador", "Texto suficiente del ítem.", "--agente", "orquestador"), "AGENTE_DESCONOCIDO")):
            with self.subTest(code_name):
                code, data = self.add(*args)
                self.assertEqual((code, data["ok"], data["code"]), (1, False, code_name))
        self.assertFalse(self.plan_file.exists())

    def test_thesis_units_are_known_too(self) -> None:
        code, data = self.add("borrador:capitulo-2", "Escribir el estado del arte por familias.", "--unidad", "fase_t2")
        self.assertEqual(code, 0, data)

    def test_import_adds_every_item_or_none(self) -> None:
        batch = self.tmp / "items.json"
        batch.write_text(json.dumps([
            {"fuente": "juez:borrador", "texto": "Agregar la tabla de indicadores con su fuente.", "unidad": "fase1"},
            {"fuente": "juez:borrador", "texto": "Corto"},
        ]), encoding="utf-8")
        code, data = run(self.run_root, "importar", "--archivo", str(batch))
        self.assertEqual((code, data["code"]), (1, "ITEM_INVALIDO"))
        self.assertIn("[1]", data["message"])
        self.assertFalse(self.plan_file.exists())
        batch.write_text(json.dumps([
            {"fuente": "juez:borrador", "texto": "Agregar la tabla de indicadores con su fuente.", "unidad": "fase1"},
            {"fuente": "borrador:07_objetivos_especificos", "texto": "Redactar el tercer objetivo específico.",
             "secciones": ["07_objetivos_especificos"]},
        ]), encoding="utf-8")
        code, data = run(self.run_root, "importar", "--archivo", str(batch))
        self.assertEqual(code, 0, data)
        self.assertEqual([i["id"] for i in data["agregados"]], ["p1", "p2"])

    def test_edit_keeps_history_and_an_unknown_id_is_refused(self) -> None:
        self.add("operador", "Reforzar la justificación con cifras.")
        code, data = run(self.run_root, "editar", "p1", "--texto", "Reforzar la justificación con cifras del DANE.",
                         "--prioridad", "alta")
        self.assertEqual(code, 0, data)
        item = data["item"]
        self.assertEqual(item["texto"], "Reforzar la justificación con cifras del DANE.")
        self.assertEqual([h["accion"] for h in item["historial"]], ["agregado", "editado"])
        self.assertIn("Reforzar la justificación con cifras.", item["historial"][1]["detalle"])
        code, data = run(self.run_root, "editar", "p9", "--texto", "Otro texto cualquiera.")
        self.assertEqual((code, data["code"]), (1, "ITEM_DESCONOCIDO"))


class ApprovalTests(PlanTestCase):
    def test_an_empty_plan_cannot_be_approved(self) -> None:
        code, data = run(self.run_root, "aprobar")
        self.assertEqual((code, data["code"]), (1, "PLAN_VACIO"))

    def test_approval_copies_the_manuscript_with_hashes_and_freezes_the_plan(self) -> None:
        self.add("operador", "Precisar el alcance del planteamiento.")
        code, data = run(self.run_root, "aprobar")
        self.assertEqual(code, 0, data)
        self.assertEqual(data["iteracion"], 1)
        copy_dir = self.run_root / "artefactos" / "mejora" / "iteraciones" / "01"
        manifest = json.loads((copy_dir / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(manifest["archivos"]),
                         ["main.tex", "refs.bib", "sections/03_planteamiento.tex", "sections/07_objetivos_especificos.tex"])
        self.assertEqual(len(manifest["archivos"]["main.tex"]), 64)
        self.assertTrue((copy_dir / "redaccion" / "sections" / "03_planteamiento.tex").is_file())
        plan = json.loads(self.plan_file.read_text(encoding="utf-8"))
        self.assertEqual((plan["estado"], plan["aprobado"]["iteracion"]), ("aprobado", 1))
        for args in (("agregar", "--fuente", "operador", "--texto", "Un ítem más tarde."),
                     ("editar", "p1", "--texto", "Cambiar el texto ya aprobado."), ("aprobar",)):
            with self.subTest(args[0]):
                code, data = run(self.run_root, *args)
                self.assertEqual((code, data["code"]), (1, "PLAN_APROBADO"))


class ResolveTests(PlanTestCase):
    def test_closing_an_item_needs_an_answer(self) -> None:
        self.add("jurado:J2-o1", "Separar la frase larga del resumen.")
        code, data = run(self.run_root, "resolver", "p1", "--estado", "descartado", "--respuesta", " ")
        self.assertEqual((code, data["code"]), (1, "RESPUESTA_REQUERIDA"))

    def test_applied_and_deferred_wait_for_the_approval_but_discarded_does_not(self) -> None:
        self.add("jurado:J2-o1", "Separar la frase larga del resumen.")
        self.add("juez:borrador", "Quitar la cifra sin fuente del resumen.")
        code, data = run(self.run_root, "resolver", "p1", "--estado", "aplicado", "--respuesta", "Hecho.")
        self.assertEqual((code, data["code"]), (1, "PLAN_NO_APROBADO"))
        code, data = run(self.run_root, "resolver", "p2", "--estado", "descartado",
                         "--respuesta", "La cifra tiene fuente en la Tabla 2.")
        self.assertEqual(code, 0, data)
        self.assertEqual((data["item"]["estado"], data["item"]["respuesta"]),
                         ("descartado", "La cifra tiene fuente en la Tabla 2."))

    def test_an_applied_item_records_the_files_changed_since_the_approval(self) -> None:
        self.add("jurado:J1-o2", "Explicitar el control de fuga de información.",
                 "--seccion", "03_planteamiento")
        run(self.run_root, "aprobar")
        section = self.run_root / "redaccion" / "sections" / "03_planteamiento.tex"
        section.write_text("Texto inicial del planteamiento, con control de fuga.\n", encoding="utf-8")
        (self.run_root / "redaccion" / "sections" / "07_objetivos_especificos.tex").write_text("Otros.\n",
                                                                                              encoding="utf-8")
        code, data = run(self.run_root, "resolver", "p1", "--estado", "aplicado",
                         "--respuesta", "Se agregó el control de fuga en la sección 3.")
        self.assertEqual(code, 0, data)
        self.assertEqual(data["item"]["cambios"], ["sections/03_planteamiento.tex"])
        code, data = run(self.run_root, "cambios")
        self.assertEqual(code, 0, data)
        self.assertEqual(data["modificados"], ["sections/03_planteamiento.tex", "sections/07_objetivos_especificos.tex"])
        self.assertEqual((data["nuevos"], data["eliminados"]), ([], []))


class ApplyTests(PlanTestCase):
    """lote orders the approved plan by pipeline unit; resolver --cita quotes the new text of the manuscript."""

    def test_batches_follow_the_pipeline_order_with_unassigned_items_last(self) -> None:
        self.add("juez:borrador", "Escribir el presupuesto por rubros.", "--unidad", "fase6_4",
                 "--agente", "presupuestador", "--seccion", "13_presupuesto")
        self.add("jurado:J1-1", "Explicar la sostenibilidad de la red.")
        self.add("borrador:hipotesis", "Formular la hipótesis del proyecto.", "--unidad", "fase2",
                 "--agente", "investigador", "--seccion", "05_hipotesis", "--prioridad", "alta")
        self.add("jurado:J2-1", "Ajustar el presupuesto de sensores.", "--unidad", "fase6_4",
                 "--agente", "presupuestador", "--seccion", "13_presupuesto")
        code, data = run(self.run_root, "lote")
        self.assertEqual((code, data["code"]), (1, "PLAN_NO_APROBADO"))
        run(self.run_root, "aprobar")
        run(self.run_root, "resolver", "p4", "--estado", "descartado", "--respuesta", "Ya está en la Tabla 3.")
        code, data = run(self.run_root, "lote")
        self.assertEqual(code, 0, data)
        self.assertEqual([b["unidad"] for b in data["lotes"]], ["fase2", "fase6_4", None])
        budget = data["lotes"][1]
        self.assertEqual((budget["agentes"], budget["secciones"], [i["id"] for i in budget["items"]]),
                         (["presupuestador"], ["13_presupuesto"], ["p1"]))
        self.assertEqual(data["abiertos"], 3)

    def test_an_applied_item_can_quote_the_new_text_of_its_sections(self) -> None:
        self.add("jurado:J1-1", "Explicitar el control de fuga de información.", "--seccion", "03_planteamiento")
        run(self.run_root, "aprobar")
        section = self.run_root / "redaccion" / "sections" / "03_planteamiento.tex"
        section.write_text("El protocolo separa los datos de prueba \\citep{x} antes del ajuste.\n", encoding="utf-8")
        code, data = run(self.run_root, "resolver", "p1", "--estado", "aplicado", "--respuesta", "Se agregó.",
                         "--cita", "un texto que nunca se escribió en la sección")
        self.assertEqual((code, data["code"]), (1, "CITA_AUSENTE"))
        self.assertEqual(json.loads(self.plan_file.read_text(encoding="utf-8"))["items"][0]["estado"], "abierto")
        code, data = run(self.run_root, "resolver", "p1", "--estado", "aplicado", "--respuesta", "Se agregó.",
                         "--cita", "El protocolo separa los datos de prueba antes del ajuste.")
        self.assertEqual(code, 0, data)
        self.assertEqual(data["item"]["citas"], ["El protocolo separa los datos de prueba antes del ajuste."])

    def test_an_applied_item_names_the_sections_where_the_change_can_be_seen(self) -> None:
        self.add("jurado:J1-1", "Explicitar el control de fuga de información.")
        self.add("operador", "Revisar el título de la propuesta.")
        run(self.run_root, "aprobar")
        code, data = run(self.run_root, "resolver", "p1", "--estado", "aplicado", "--respuesta", "Se agregó.",
                         "--ver", "la sección de métodos")
        self.assertEqual((code, data["code"]), (1, "UBICACION_INVALIDA"))
        code, data = run(self.run_root, "resolver", "p1", "--estado", "aplicado", "--respuesta", "Se agregó.",
                         "--ver", "4.2.3: el protocolo de separación.", "--ver", "7")
        self.assertEqual(code, 0, data)
        self.assertEqual(data["item"]["ubicaciones"], [{"seccion": "4.2.3", "que": "el protocolo de separación"},
                                                       {"seccion": "7", "que": ""}])
        code, data = run(self.run_root, "resolver", "p2", "--estado", "descartado", "--respuesta", "No aplica.",
                         "--ver", "1.1: el título")
        self.assertEqual((code, data["code"]), (1, "UBICACION_SIN_CAMBIO"))

    def test_a_quote_only_goes_with_an_applied_item(self) -> None:
        self.add("operador", "Revisar el título de la propuesta.")
        code, data = run(self.run_root, "resolver", "p1", "--estado", "descartado", "--respuesta", "No aplica.",
                         "--cita", "Texto citado de alguna parte.")
        self.assertEqual((code, data["code"]), (1, "CITA_SIN_CAMBIO"))


class RoundTests(PlanTestCase):
    def test_a_new_round_archives_the_plan_and_carries_the_open_items(self) -> None:
        self.add("operador", "Primer ítem que se aplica.")
        self.add("operador", "Segundo ítem que queda abierto.")
        code, data = run(self.run_root, "nueva-ronda")
        self.assertEqual((code, data["code"]), (1, "PLAN_NO_APROBADO"))
        run(self.run_root, "aprobar")
        run(self.run_root, "resolver", "p1", "--estado", "aplicado", "--respuesta", "Aplicado en la sección 2.")
        code, data = run(self.run_root, "nueva-ronda")
        self.assertEqual(code, 0, data)
        archived = self.run_root / "artefactos" / "mejora" / "planes" / "ronda-01.json"
        self.assertEqual(json.loads(archived.read_text(encoding="utf-8"))["estado"], "aprobado")
        plan = json.loads(self.plan_file.read_text(encoding="utf-8"))
        self.assertEqual((plan["ronda"], plan["estado"], plan["aprobado"]), (2, "borrador", None))
        self.assertEqual([i["id"] for i in plan["items"]], ["p2"])
        code, data = self.add("operador", "Ítem nuevo de la segunda ronda.")
        self.assertEqual(data["item"]["id"], "p3")

    def test_status_summarises_the_plan(self) -> None:
        self.add("juez:borrador", "Agregar la magnitud con su fuente.")
        self.add("jurado:J1-o1", "Aclarar la población objetivo.")
        code, data = run(self.run_root, "estado")
        self.assertEqual(code, 0, data)
        self.assertEqual(data["por_estado"], {"abierto": 2})
        self.assertEqual(data["por_fuente"], {"juez": 1, "jurado": 1})
        self.assertEqual(data["iteraciones"], [])

    def test_a_missing_run_is_a_refusal_with_exit_2(self) -> None:
        code, data = run(self.tmp / "no-existe", "estado")
        self.assertEqual((code, data["code"]), (2, "CORRIDA_AUSENTE"))


if __name__ == "__main__":
    unittest.main()

"""Reconstruction panel of the dashboard: core loader and HTTP route (odd/tasks/reconstruccion-borrador.md, T6: S7).

S7: «el tablero muestra el tipo, el puntaje, el árbol reconstruido, el plan, las
observaciones por jurado y la carta». GET /api/reconstruccion reads what
scripts/reconstruccion.py, plan_mejora.py, evaluaciones.py and
carta_respuesta.py wrote; the score comes from the existing
GET /api/judge-avance?etapa=borrador, which keeps answering.
"""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from morfeo.core.reconstruccion import RECONSTRUIR_COMMAND, load_reconstruccion  # noqa: E402

SHA = "a" * 64
ITEM = lambda i, fuente, estado, **kw: {  # noqa: E731
    "id": f"p{i}", "fuente": fuente, "texto": f"Acción {i} del plan de mejora.", "unidad": "fase6_presupuesto",
    "agente": "presupuestador", "secciones": ["13_presupuesto"], "prioridad": "alta", "estado": estado,
    "respuesta": kw.get("respuesta"), "historial": []}


def make_workspace(tmp: Path) -> tuple[Path, Path]:
    run = tmp / "proposals" / "run-reconstruccion"
    (run / "artefactos").mkdir(parents=True)
    (tmp / "proposals" / ".current-run").write_text(run.name, encoding="utf-8")
    return tmp, run


def put(run: Path, rel: str, data) -> None:
    path = run / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False), encoding="utf-8")


def element(texto: str, **kw) -> dict:
    return {"texto": texto, "cita": f"cita de {texto}", **kw}


def write_full(run: Path, *, tree_sha: str = SHA) -> None:
    put(run, "artefactos/reconstruccion/borrador.json",
        {"schema": "morfeo.borrador/v1", "archivo": "insumos/draft/borrador.pdf", "formato": "pdf",
         "palabras": 4200, "sha256": SHA})
    put(run, "artefactos/reconstruccion/tipo.json",
        {"schema": "morfeo.tipo-propuesta/v1", "borrador_sha256": SHA, "sugerido": "sgr", "confianza": 0.8,
         "puntajes": {"sgr": 8, "base": 2, "tesis": 0}, "flujo_proyecto": "sgr", "coincide": True,
         "acordado": {"tipo": "sgr", "fecha": "2026-12-16"}, "fecha": "2026-12-16"})
    put(run, "artefactos/reconstruccion/reconstruccion.json", {
        "schema": "morfeo.reconstruccion/v1", "tipo": "sgr", "borrador_sha256": tree_sha,
        "problema_central": element("La red no anticipa las avenidas torrenciales."),
        "causas": [element("Sensores escasos en las cuencas altas.")],
        "efectos": [element("Pérdidas en los municipios ribereños.")],
        "objetivo_general": None,
        "objetivos_especificos": [element("Instalar una red densa de sensores.", causa=0)],
        "hipotesis": [],
        "secciones": [{"seccion": "13_presupuesto", "estado": "parcial", "cita": "cita del presupuesto"},
                      {"seccion": "14_cronograma_actividades", "estado": "ausente"}],
        "no_claro": [{"area": "objetivo_general", "razon": "El borrador no enuncia un objetivo general."},
                     {"area": "hipotesis", "razon": "El borrador no formula hipótesis."}],
        "fecha": "2026-12-16"})
    put(run, "artefactos/mejora/plan.json", {
        "schema": "morfeo.plan-mejora/v1", "ronda": 1, "estado": "aprobado",
        "aprobado": {"fecha": "2026-12-16", "iteracion": 1}, "siguiente": 4,
        "items": [ITEM(1, "jurado:evaluador-a-1", "aplicado", respuesta="Se agregó la justificación."),
                  ITEM(2, "juez:borrador", "abierto"),
                  ITEM(3, "operador", "aplazado", respuesta="Queda para la segunda ronda.")]})
    put(run, "artefactos/evaluaciones/ronda-1/observaciones.json", {"schema": "morfeo.evaluaciones/v1", "ronda": 1})
    put(run, "artefactos/evaluaciones/ronda-2/observaciones.json", {
        "schema": "morfeo.evaluaciones/v1", "ronda": 2, "indice_sha256": SHA, "fecha": "2026-12-16",
        "jurados": [{"id": "evaluador-a", "tratamiento": "Evaluador A", "tono": "constructivo",
                     "sintesis": "Pide justificar el presupuesto.",
                     "observaciones": [
                         {"id": "evaluador-a-1", "tipo": "fondo", "cita": "el presupuesto no justifica los sensores",
                          "resumen": "Justificar los sensores.", "secciones": ["13_presupuesto"],
                          "accion": "Justificar la compra."},
                         {"id": "evaluador-a-2", "tipo": "pregunta", "cita": "¿Quién mantiene la red?",
                          "resumen": "Sostenibilidad.", "secciones": [], "accion": "Responder."}]}]})
    put(run, "artefactos/evaluaciones/ronda-2/carta_textos.json", {
        "schema": "morfeo.carta-textos/v1", "ronda": 2, "titulo": "Alertas tempranas",
        "agradecimiento": "El equipo agradece la lectura.", "aclaracion_general": "La terminología se unificó.",
        "jurados": {"evaluador-a": "Se agradece al evaluador A."}})
    put(run, "redaccion/respuesta/ronda-2/carta.tex", "\\documentclass{article}")
    put(run, "redaccion/main_cambios.tex", "\\documentclass{article}")


class TestLoadReconstruccion(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        _, self.run = make_workspace(Path(self.tmp.name))

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_a_run_without_reconstruction_is_an_empty_state_with_the_command(self) -> None:
        data = load_reconstruccion(self.run)
        self.assertEqual(data, {"disponible": False, "borrador": None, "tipo": None, "arbol": None, "vigente": None,
                                "plan": None, "evaluaciones": None, "carta": None,
                                "comando": RECONSTRUIR_COMMAND, "errores": []})
        self.assertEqual(RECONSTRUIR_COMMAND, "/propuesta-reconstruir")

    def test_it_shows_the_type_the_tree_the_plan_the_jurors_and_the_letter(self) -> None:
        write_full(self.run)
        data = load_reconstruccion(self.run)
        self.assertTrue(data["disponible"])
        self.assertEqual(data["errores"], [])
        self.assertEqual(data["borrador"], {"archivo": "insumos/draft/borrador.pdf", "formato": "pdf",
                                            "palabras": 4200, "sha256": SHA})
        self.assertEqual(data["tipo"], {"sugerido": "sgr", "confianza": 0.8, "flujo_proyecto": "sgr",
                                        "coincide": True, "acordado": {"tipo": "sgr", "fecha": "2026-12-16"}})
        self.assertEqual(data["arbol"]["problema_central"]["texto"], "La red no anticipa las avenidas torrenciales.")
        self.assertEqual([s["estado"] for s in data["arbol"]["secciones"]], ["parcial", "ausente"])
        self.assertIs(data["vigente"], True)
        plan = data["plan"]
        self.assertEqual((plan["ronda"], plan["estado"]), (1, "aprobado"))
        self.assertEqual(plan["conteo"], {"abierto": 1, "aplicado": 1, "aplazado": 1, "descartado": 0})
        self.assertEqual([i["id"] for i in plan["items"]], ["p1", "p2", "p3"])
        evals = data["evaluaciones"]
        self.assertEqual(evals["ronda"], 2, "the latest round is shown")
        juror = evals["jurados"][0]
        self.assertEqual((juror["id"], juror["tono"]), ("evaluador-a", "constructivo"))
        self.assertEqual([o["item"] for o in juror["observaciones"]],
                         [{"id": "p1", "estado": "aplicado", "respuesta": "Se agregó la justificación."}, None])
        self.assertEqual(data["carta"], {
            "ronda": 2, "tex": "redaccion/respuesta/ronda-2/carta.tex", "pdf": None,
            "manuscrito_cambios": "redaccion/main_cambios.tex",
            "textos": {"titulo": "Alertas tempranas", "agradecimiento": "El equipo agradece la lectura.",
                       "aclaracion_general": "La terminología se unificó.",
                       "jurados": {"evaluador-a": "Se agradece al evaluador A."}}})

    def test_a_compiled_letter_points_to_its_pdf(self) -> None:
        write_full(self.run)
        put(self.run, "redaccion/respuesta/ronda-2/carta.pdf", "%PDF")
        self.assertEqual(load_reconstruccion(self.run)["carta"]["pdf"], "redaccion/respuesta/ronda-2/carta.pdf")

    def test_a_tree_of_an_older_draft_is_marked_stale(self) -> None:
        write_full(self.run, tree_sha="b" * 64)
        self.assertIs(load_reconstruccion(self.run)["vigente"], False)

    def test_jurors_without_a_letter_leave_the_letter_empty(self) -> None:
        write_full(self.run)
        (self.run / "redaccion/respuesta/ronda-2/carta.tex").unlink()
        data = load_reconstruccion(self.run)
        self.assertIsNone(data["carta"])
        self.assertEqual(data["evaluaciones"]["ronda"], 2)

    def test_a_damaged_file_is_reported_and_the_rest_still_loads(self) -> None:
        write_full(self.run)
        put(self.run, "artefactos/mejora/plan.json", "{no es json")
        put(self.run, "artefactos/reconstruccion/tipo.json", {"schema": "otro/v1"})
        data = load_reconstruccion(self.run)
        self.assertIsNone(data["plan"])
        self.assertIsNone(data["tipo"])
        self.assertEqual(data["arbol"]["tipo"], "sgr")
        self.assertEqual(len(data["errores"]), 2)
        self.assertTrue(data["errores"][0].startswith("artefactos/reconstruccion/tipo.json no declara el esquema"))
        self.assertTrue(data["errores"][1].startswith("artefactos/mejora/plan.json no es un JSON válido: "))


class TestReconstruccionRoute(unittest.TestCase):
    def serve(self, workspace: Path) -> str:
        from morfeo.dashboard.server import MorfeoDashboardHandler
        handler = type("H", (MorfeoDashboardHandler,), {"workspace_dir": workspace})
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_address[1]}"

    def get(self, url: str) -> tuple[int, dict]:
        try:
            with urllib.request.urlopen(url) as res:
                return res.status, json.loads(res.read())
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read())

    def test_the_route_returns_the_active_run_and_the_judge_keeps_the_borrador_stage(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace, run = make_workspace(Path(tmp))
            write_full(run)
            base = self.serve(workspace)
            status, body = self.get(f"{base}/api/reconstruccion")
            self.assertEqual(status, 200)
            self.assertEqual((body["ok"], body["run"], body["evaluaciones"]["ronda"]), (True, run.name, 2))
            status, body = self.get(f"{base}/api/judge-avance?etapa=borrador")
            self.assertEqual((status, body["etapa"], body["disponible"]), (200, "borrador", False))

    def test_without_an_active_run_the_route_answers_404(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = self.serve(Path(tmp))
            status, body = self.get(f"{base}/api/reconstruccion")
            self.assertEqual((status, body["ok"]), (404, False))

    def test_errors_are_translated_with_lang_en(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace, run = make_workspace(Path(tmp))
            put(run, "artefactos/mejora/plan.json", "{no es json")
            base = self.serve(workspace)
            _, body = self.get(f"{base}/api/reconstruccion?lang=en")
            self.assertTrue(body["errores"][0].startswith("artefactos/mejora/plan.json is not valid JSON: "))


if __name__ == "__main__":
    unittest.main()

"""The Archify flow of «Flujo general»: one for the thesis flow, one for the rest."""

from __future__ import annotations

import http.client
import json
import re
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from morfeo.core.pipeline_units import units_for_flujo
from morfeo.core.status import parse_run_metadata
from morfeo.dashboard import server as server_module
from morfeo.dashboard.server import MorfeoDashboardHandler

REPO = Path(__file__).resolve().parent.parent
DIAGRAMS = REPO / "docs" / "diagrams"
STATIC = REPO / "src" / "morfeo" / "dashboard" / "static"
GENERAL, TESIS = "morfeo-pipeline-flow.html", "morfeo-tesis-flow.html"
GENERAL_EN, TESIS_EN = "morfeo-pipeline-flow.en.html", "morfeo-tesis-flow.en.html"


def labels(candidate: str) -> set[str]:
    doc = json.loads((DIAGRAMS / candidate).read_text(encoding="utf-8"))
    return {word for c in doc["components"] for word in c["label"].split()}


class FlowDiagramTest(unittest.TestCase):
    def _assert_gates(self, general: set[str], tesis: set[str]) -> None:
        for flujo in ("base", "sgr"):
            for unit in units_for_flujo(flujo):
                if unit["gate"]:
                    self.assertIn(unit["gate"], general, unit["id"])
        for modalidad in ("propuesta", "final"):
            for unit in units_for_flujo("tesis", modalidad):
                if unit["gate"]:
                    self.assertIn(unit["gate"], tesis, unit["id"])

    def test_every_gate_of_a_flow_is_in_its_diagram(self) -> None:
        self._assert_gates(labels("candidate.json"), labels("tesis-candidate.json"))

    def test_every_gate_of_a_flow_is_in_its_english_diagram(self) -> None:
        self._assert_gates(labels("candidate.en.json"), labels("tesis-candidate.en.json"))
        for candidate, name in (("candidate.en.json", GENERAL_EN), ("tesis-candidate.en.json", TESIS_EN)):
            html = (DIAGRAMS / name).read_text(encoding="utf-8")
            doc = json.loads((DIAGRAMS / candidate).read_text(encoding="utf-8"))
            for component in doc["components"]:
                self.assertIn(f'data-node-id="{component["id"]}"', html, name)

    def test_the_english_diagrams_have_no_spanish_text(self) -> None:
        for name in (GENERAL_EN, TESIS_EN):
            html = (DIAGRAMS / name).read_text(encoding="utf-8")
            found = [html[max(0, m.start() - 30):m.end() + 30]
                     for m in re.finditer("[áéíóúñÁÉÍÓÚÑ¿¡«»]", html)]
            self.assertEqual(found, [], name)

    def test_the_dashboard_copy_is_the_published_diagram(self) -> None:
        for name in (GENERAL, TESIS, GENERAL_EN, TESIS_EN):
            self.assertEqual((DIAGRAMS / name).read_bytes(), (STATIC / name).read_bytes(), name)

    def _served(self, workspace: Path, query: str = "theme=dark") -> bytes:
        handler = type("Handler", (MorfeoDashboardHandler,),
                       {"workspace_dir": workspace, "log_message": lambda *a, **k: None})
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            conn = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=10)
            conn.request("GET", f"/api/flow?{query}")
            response = conn.getresponse()
            self.assertEqual(response.status, 200)
            return response.read()
        finally:
            server.shutdown()
            server.server_close()

    def test_each_flow_gets_its_own_diagram(self) -> None:
        for flujo, name in ((None, GENERAL), ("sgr", GENERAL), ("tesis", TESIS)):
            with self.subTest(flujo=flujo), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / ".morfeo").mkdir()
                (root / ".morfeo" / "config.json").write_text(json.dumps({"flujo": flujo} if flujo else {}))
                self.assertEqual(self._served(root), (STATIC / name).read_bytes())
                own = root / "docs" / "diagrams"
                own.mkdir(parents=True)
                (own / name).write_text("<p>own</p>")
                self.assertEqual(self._served(root), b"<p>own</p>")

    def test_an_english_request_gets_the_english_diagram(self) -> None:
        for flujo, name, english in ((None, GENERAL, GENERAL_EN), ("sgr", GENERAL, GENERAL_EN),
                                     ("tesis", TESIS, TESIS_EN)):
            with self.subTest(flujo=flujo), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / ".morfeo").mkdir()
                (root / ".morfeo" / "config.json").write_text(json.dumps({"flujo": flujo} if flujo else {}))
                query = "theme=dark&lang=en"
                self.assertEqual(self._served(root, query), (STATIC / english).read_bytes())
                own = root / "docs" / "diagrams"
                own.mkdir(parents=True)
                (own / name).write_text("<p>propio</p>")
                self.assertEqual(self._served(root, query), (STATIC / english).read_bytes())
                (own / english).write_text("<p>own</p>")
                self.assertEqual(self._served(root, query), b"<p>own</p>")
                self.assertEqual(self._served(root), b"<p>propio</p>")

    def test_an_english_request_without_an_english_file_gets_the_spanish_one(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "static").mkdir()
            (root / "static" / GENERAL).write_text("<p>es</p>")
            with mock.patch.object(server_module, "__file__", str(root / "server.py")):
                self.assertEqual(self._served(root, "lang=en"), b"<p>es</p>")

    def test_a_title_still_to_be_defined_is_not_the_title_of_the_run(self) -> None:
        for placeholder in ("[Por definir: título del proyecto]", "[To be defined: thesis title in English]"):
            with self.subTest(placeholder), tempfile.TemporaryDirectory() as tmp:
                run = Path(tmp)
                (run / "redaccion").mkdir()
                (run / "_run.md").write_text("| Idea | Fusion of field sensors |\n", encoding="utf-8")
                (run / "redaccion" / "datos_proyecto.tex").write_text(
                    "\\newcommand{\\TituloProyecto}{%s}\n" % placeholder, encoding="utf-8")
                self.assertEqual(parse_run_metadata(run)["title"], "Fusion of field sensors")


if __name__ == "__main__":
    unittest.main()

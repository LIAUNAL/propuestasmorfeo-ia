"""The Archify flow of «Flujo general»: one for the thesis flow, one for the rest."""

from __future__ import annotations

import http.client
import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

from morfeo.core.pipeline_units import units_for_flujo
from morfeo.core.status import parse_run_metadata
from morfeo.dashboard.server import MorfeoDashboardHandler

REPO = Path(__file__).resolve().parent.parent
DIAGRAMS = REPO / "docs" / "diagrams"
STATIC = REPO / "src" / "morfeo" / "dashboard" / "static"
GENERAL, TESIS = "morfeo-pipeline-flow.html", "morfeo-tesis-flow.html"


def labels(candidate: str) -> set[str]:
    doc = json.loads((DIAGRAMS / candidate).read_text(encoding="utf-8"))
    return {word for c in doc["components"] for word in c["label"].split()}


class FlowDiagramTest(unittest.TestCase):
    def test_every_gate_of_a_flow_is_in_its_diagram(self) -> None:
        general, tesis = labels("candidate.json"), labels("tesis-candidate.json")
        for flujo in ("base", "sgr"):
            for unit in units_for_flujo(flujo):
                if unit["gate"]:
                    self.assertIn(unit["gate"], general, unit["id"])
        for modalidad in ("propuesta", "final"):
            for unit in units_for_flujo("tesis", modalidad):
                if unit["gate"]:
                    self.assertIn(unit["gate"], tesis, unit["id"])

    def test_the_dashboard_copy_is_the_published_diagram(self) -> None:
        for name in (GENERAL, TESIS):
            self.assertEqual((DIAGRAMS / name).read_bytes(), (STATIC / name).read_bytes(), name)

    def _served(self, workspace: Path) -> bytes:
        handler = type("Handler", (MorfeoDashboardHandler,),
                       {"workspace_dir": workspace, "log_message": lambda *a, **k: None})
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            conn = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=10)
            conn.request("GET", "/api/flow?theme=dark")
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

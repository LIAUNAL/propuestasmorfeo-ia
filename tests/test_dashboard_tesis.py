"""GET /api/tesis: the thesis structure, its findings and its papers, read only."""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tesis_fixtures import filled, load_script, make_project, make_run  # noqa: E402

from morfeo.core.tesis import load_tesis  # noqa: E402
from morfeo.dashboard.server import MorfeoDashboardHandler  # noqa: E402

tesis = load_script("tesis")


class LoadTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.run = make_run(self.root, "final")

    def test_structure_counters_and_papers(self) -> None:
        tesis.save(self.run, filled(tesis.empty_structure("final")))
        self.assertEqual(tesis.main(["vincular", str(self.run), str(make_project(self.root)), "--objetivos", "OE1"]), 0)
        data = load_tesis(self.run)
        self.assertTrue(data["disponible"])
        self.assertEqual(data["estructura"]["modalidad"], "final")
        self.assertEqual(data["estado_arte"]["minimo_referencias"], 40)
        paper = data["papers"][0]
        self.assertEqual((paper["id"], paper["proyecto"], paper["confirmado"], paper["figuras_pendientes"]),
                         ("p1", "paperA", False, 1))

    def test_a_broken_structure_is_reported(self) -> None:
        (self.run / tesis.DATA_FILE).write_text("{")
        data = load_tesis(self.run)
        self.assertFalse(data["disponible"])
        self.assertIn("no es JSON válido", data["errores"][0])

    def test_other_flows_answer_without_data(self) -> None:
        (self.root / ".morfeo" / "config.json").write_text('{"flujo": "base"}')
        self.assertEqual(load_tesis(self.run), {"flujo": "base", "disponible": False, "errores": []})

    def test_the_route_serves_the_active_run(self) -> None:
        handler = type("H", (MorfeoDashboardHandler,), {"workspace_dir": self.root})
        handler.log_message = lambda *a, **k: None
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        with urllib.request.urlopen(f"http://127.0.0.1:{httpd.server_address[1]}/api/tesis") as res:
            data = json.loads(res.read())
        self.assertTrue(data["ok"])
        self.assertEqual(data["run"], self.run.name)


if __name__ == "__main__":
    unittest.main()

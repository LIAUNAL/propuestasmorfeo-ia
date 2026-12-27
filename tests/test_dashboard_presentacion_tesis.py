"""Thesis defense deck of the dashboard: POST builds the file, GET shows it.

The content is covered by tests/test_presentacion.py; here only the two routes.
"""

from __future__ import annotations

import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from morfeo.dashboard.server import MorfeoDashboardHandler
from tests.test_presentacion import make_run

HTML = Path("redaccion") / "presentacion" / "presentacion.html"


class ThesisDeckEndpointTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.run_dir = make_run(self.root)
        self.pointer = self.root / "proposals" / ".current-run"
        self.pointer.write_text(self.run_dir.name + "\n", encoding="utf-8")
        handler = type("H", (MorfeoDashboardHandler,), {"workspace_dir": self.root})
        handler.log_message = lambda *a, **k: None
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.base = f"http://127.0.0.1:{server.server_address[1]}"

    def request(self, path: str, data: bytes | None = None, origin: str | None = None) -> tuple[int, str]:
        headers = {"Content-Type": "application/json", **({"Origin": origin} if origin else {})}
        try:
            with urllib.request.urlopen(urllib.request.Request(self.base + path, data=data, headers=headers)) as res:
                return res.status, res.read().decode("utf-8")
        except urllib.error.HTTPError as err:
            return err.code, err.read().decode("utf-8")

    def test_post_builds_the_file_and_reports_the_automatic_draft(self) -> None:
        status, body = self.request("/api/presentation/thesis/build", b"{}")
        data = json.loads(body)
        self.assertEqual((status, data["ok"], data["estado"]), (200, True, "borrador"))
        self.assertEqual(data["html"], HTML.as_posix())
        self.assertIn("Sistema portable", (self.run_dir / HTML).read_text(encoding="utf-8"))

    def test_get_shows_the_deck_without_writing(self) -> None:
        status, body = self.request("/presentacion/tesis")
        self.assertEqual(status, 200)
        self.assertIn('data-status="borrador"', body)
        self.assertFalse((self.run_dir / HTML).exists())

    def test_a_deck_that_cannot_be_built_explains_why(self) -> None:
        folder = self.run_dir / "artefactos" / "presentacion"
        folder.mkdir(parents=True)
        (folder / "presentacion.json").write_text("{", encoding="utf-8")
        status, body = self.request("/api/presentation/thesis/build", b"{}")
        self.assertEqual(status, 422)
        self.assertIn("presentacion.json", json.loads(body)["error"])
        self.assertEqual(self.request("/presentacion/tesis")[0], 422)

    def test_needs_an_active_run_and_the_same_origin(self) -> None:
        self.assertEqual(self.request("/api/presentation/thesis/build", b"{}", origin="http://evil.example")[0], 403)
        self.pointer.unlink()
        for path in self.run_dir.parent.iterdir():
            path.rename(self.root / path.name)
        self.assertEqual(self.request("/api/presentation/thesis/build", b"{}")[0], 404)
        self.assertEqual(self.request("/presentacion/tesis")[0], 404)


if __name__ == "__main__":
    unittest.main()

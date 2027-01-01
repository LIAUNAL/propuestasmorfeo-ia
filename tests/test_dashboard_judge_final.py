"""Final judge of the dashboard: core loader and HTTP routes (odd/tasks/juez-final-tesis.md, S12)."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from morfeo.core.judge_final import JUDGE_FINAL_COMMAND, fingerprint, load_judge_final  # noqa: E402

SPEC = importlib.util.spec_from_file_location("juez_final_board", REPO / "scripts" / "juez_final.py")
jf = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(jf)


def make_workspace(tmp: str, flujo: str = "tesis") -> tuple[Path, Path]:
    root = Path(tmp)
    run = root / "proposals" / "run-final"
    (run / "redaccion" / "sections").mkdir(parents=True)
    (run / "redaccion" / "sections" / "51_motivation.tex").write_text("Text.\n", encoding="utf-8")
    (root / ".morfeo").mkdir()
    (root / ".morfeo" / "config.json").write_text(json.dumps({"flujo": flujo}), encoding="utf-8")
    (root / "proposals" / ".current-run").write_text(run.name, encoding="utf-8")
    return root, run


def write_record(run: Path, huella: str | None = None, text: str | None = None) -> None:
    folder = run / "artefactos" / "juez"
    folder.mkdir(parents=True, exist_ok=True)
    rounds = [{"ronda": n, "fecha": "2027-01-01", "puntaje": 50 + n, "veredicto": "cambios mayores",
               "huella": huella or fingerprint(run), "criterios": [], "revisiones": []} for n in (1, 2)]
    data = text if text is not None else json.dumps(
        {"schema": "morfeo.juez-final/v1", "rubrica": "tesis-propuesta", "rondas": rounds})
    (folder / "final.json").write_text(data, encoding="utf-8")


class LoadTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root, self.run_dir = make_workspace(tmp.name)

    def test_without_a_record(self):
        data = load_judge_final(self.run_dir)
        self.assertEqual((data["flujo"], data["disponible"], data["errores"]), ("tesis", False, []))

    def test_the_last_round_with_history_and_freshness(self):
        write_record(self.run_dir)
        data = load_judge_final(self.run_dir)
        self.assertEqual((data["evaluacion"]["ronda"], data["vigente"]), (2, True))
        self.assertEqual([r["ronda"] for r in data["historial"]], [1])
        (self.run_dir / "redaccion/sections/51_motivation.tex").write_text("Changed.\n", encoding="utf-8")
        self.assertFalse(load_judge_final(self.run_dir)["vigente"])

    def test_the_fingerprint_matches_the_script(self):
        self.assertEqual(fingerprint(self.run_dir), jf.fingerprint(self.run_dir))

    def test_damaged_records_are_errors_not_exceptions(self):
        for text, code in (("{broken", "json"), ('{"schema": "otro"}', "esquema"),
                           ('{"schema": "morfeo.juez-final/v1", "rondas": []}', "esquema")):
            with self.subTest(text=text):
                write_record(self.run_dir, text=text)
                data = load_judge_final(self.run_dir)
                self.assertFalse(data["disponible"])
                self.assertEqual(data["errores"][0]["codigo"], code)


class HttpTest(unittest.TestCase):
    def serve(self, workspace: Path) -> str:
        from morfeo.dashboard.server import MorfeoDashboardHandler

        handler = type("H", (MorfeoDashboardHandler,), {"workspace_dir": workspace})
        handler.log_message = lambda *a, **k: None
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_address[1]}"

    def test_get_and_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, run = make_workspace(tmp)
            base = self.serve(root)
            write_record(run)
            with urllib.request.urlopen(base + "/api/judge-final") as resp:
                data = json.loads(resp.read())
            self.assertEqual((data["ok"], data["run"], data["evaluacion"]["puntaje"]), (True, run.name, 52))
            request = urllib.request.Request(base + "/api/judge-final/run", data=b"{}", method="POST",
                                             headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(request) as resp:
                self.assertEqual(json.loads(resp.read()), {"ok": True, "prompt": JUDGE_FINAL_COMMAND})
            self.assertEqual(JUDGE_FINAL_COMMAND, "/propuesta-juez-final")


if __name__ == "__main__":
    unittest.main()

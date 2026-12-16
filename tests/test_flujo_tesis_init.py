"""Tests for the thesis flow at project level (specs S1 and S2 of flujo-tesis).

`morfeo init --flujo tesis [--modalidad propuesta|final]` records the flow and
the modality in both configs; the thesis manuscript is always English. The flow
list lives in `morfeo.core.flujos` and every copy of it is pinned here.
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))

from morfeo.cli import main  # noqa: E402
from morfeo.core import flujos  # noqa: E402
from morfeo.core.language import lang_of as package_lang_of  # noqa: E402
from morfeo.core.status import get_project_status, read_flujo  # noqa: E402
from morfeo.core.upgrade import upgrade_project  # noqa: E402


def _script(name: str):
    spec = importlib.util.spec_from_file_location(f"_tesis_{name}", REPO / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _run(*argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = main(list(argv))
        except SystemExit as exc:
            code = int(exc.code or 0)
    return code, out.getvalue(), err.getvalue()


def _configs(target: Path) -> list[dict]:
    return [json.loads((target / m / "config.json").read_text(encoding="utf-8")) for m in (".morfeo", ".marco")]


class FlowRegistry(unittest.TestCase):
    def test_registry_lists_the_three_flows(self) -> None:
        self.assertEqual(flujos.FLUJOS, ("base", "sgr", "tesis"))
        self.assertEqual(flujos.FORCED_LANG, {"sgr": "es", "tesis": "en"})
        self.assertEqual(flujos.MODALIDADES, ("propuesta", "final"))

    def test_every_copy_of_the_list_matches_the_registry(self) -> None:
        self.assertEqual(_script("check_run").FLUJOS, flujos.FLUJOS)
        self.assertEqual(_script("language").FORCED_LANG, flujos.FORCED_LANG)
        shell = (REPO / "scripts" / "init-run.sh").read_text(encoding="utf-8")
        found = re.search(r'v in \(([^)]*)\)', shell)
        self.assertEqual(tuple(re.findall(r'"(\w+)"', found.group(1))), flujos.FLUJOS)


class InitThesis(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ws = Path(tmp.name) / "ws"

    def init(self, *extra: str):
        return _run("init", str(self.ws), "--tools", "claude", *extra)

    def test_thesis_records_flow_modality_and_english(self) -> None:
        code, out, _ = self.init("--flujo", "tesis")
        self.assertEqual(code, 0)
        for cfg in _configs(self.ws):
            self.assertEqual((cfg["flujo"], cfg["modalidad"], cfg["lang"]), ("tesis", "propuesta", "en"))
        self.assertIn("Flujo: tesis de posgrado", out)
        self.assertIn("Modalidad: propuesta", out)
        self.assertIn("Idioma de redacción: en", out)
        self.assertEqual(read_flujo(self.ws), "tesis")
        self.assertEqual(get_project_status(self.ws, force_refresh=True)["flujo"], "tesis")

    def test_final_modality(self) -> None:
        self.assertEqual(self.init("--flujo", "tesis", "--modalidad", "final")[0], 0)
        self.assertEqual([c["modalidad"] for c in _configs(self.ws)], ["final", "final"])

    def test_thesis_rejects_spanish(self) -> None:
        code, _, err = self.init("--flujo", "tesis", "--lang", "es")
        self.assertNotEqual(code, 0)
        self.assertIn("solo en inglés", err)
        self.assertFalse(self.ws.exists())

    def test_modality_needs_the_thesis_flow(self) -> None:
        code, _, err = self.init("--modalidad", "final")
        self.assertNotEqual(code, 0)
        self.assertIn("--flujo tesis", err)

    def test_sgr_flag_conflicts_with_the_thesis_flow(self) -> None:
        self.assertNotEqual(self.init("--sgr", "--flujo", "tesis")[0], 0)

    def test_flujo_sgr_equals_the_sgr_flag(self) -> None:
        self.assertEqual(self.init("--flujo", "sgr")[0], 0)
        for cfg in _configs(self.ws):
            self.assertEqual((cfg["flujo"], cfg["lang"]), ("sgr", "es"))
            self.assertNotIn("modalidad", cfg)

    def test_base_project_keeps_its_config_keys(self) -> None:
        self.assertEqual(self.init()[0], 0)
        for cfg in _configs(self.ws):
            self.assertEqual(sorted(cfg), ["flujo", "lang", "preset", "title", "tools", "version"])
            self.assertEqual((cfg["flujo"], cfg["lang"]), ("base", "es"))

    def test_config_lang_refuses_spanish_and_upgrade_keeps_everything(self) -> None:
        self.init("--flujo", "tesis", "--modalidad", "final")
        before = _configs(self.ws)
        code, _, err = _run("config", "lang", "es", "--dir", str(self.ws))
        self.assertNotEqual(code, 0)
        self.assertIn("solo en inglés", err)
        self.assertEqual(upgrade_project(self.ws, quiet=True), 0)
        self.assertEqual(_configs(self.ws), before)


class ForcedLanguage(unittest.TestCase):
    def test_both_language_modules_force_english(self) -> None:
        script = _script("language")
        for lang_of in (package_lang_of, script.lang_of):
            self.assertEqual(lang_of({"flujo": "tesis", "lang": "es"}), "en")
            self.assertEqual(lang_of({"flujo": "sgr", "lang": "en"}), "es")
            self.assertEqual(lang_of({"flujo": "base", "lang": "en"}), "en")

    def test_a_thesis_run_is_english_whatever_its_manifest_says(self) -> None:
        from morfeo.core.language import read_run_lang
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".morfeo").mkdir()
            (root / ".morfeo" / "config.json").write_text('{"flujo": "tesis"}', encoding="utf-8")
            run = root / "proposals" / "demo"
            run.mkdir(parents=True)
            (run / "_run.md").write_text("| run-id | `demo` |\n", encoding="utf-8")
            self.assertEqual(_script("language").run_lang(run), "en")
            self.assertEqual(read_run_lang(run, root), "en")


if __name__ == "__main__":
    unittest.main()

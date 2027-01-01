"""scripts/citas_textuales.py: verbatim quote check (odd/tasks/reconstruccion-borrador.md, S8).

A reconstruction element, a jury observation or a letter excerpt is accepted
only when its quote appears in the source. Text extracted from a PDF breaks
words at line ends and curls its quotes, and a LaTeX source wraps words in
commands, so the comparison normalizes both sides first. The tests drive the
script as a subprocess (its public interface) and call `normalize` directly
for the normalization rules.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "citas_textuales.py"

PDF_TEXT = """El proyecto propone un sistema de alerta tem-
prana para la cuenca del río Chinchiná. Según el diagnóstico, “la mayoría de
los municipios carece de datos horarios” y no hay modelos calibrados.
"""

TEX_TEXT = r"""\section{Planteamiento}
El sistema usa \textbf{redes neuronales} recurrentes~\citep{lee2023} sobre
series de caudal. % comentario que no cuenta
La cobertura llega al 80\,\% de las estaciones.
"""


def load():
    spec = importlib.util.spec_from_file_location("citas_textuales", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


class NormalizeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.mod = load()

    def test_line_end_hyphenation_curly_quotes_case_and_spacing_do_not_count(self) -> None:
        source = self.mod.normalize(PDF_TEXT)
        for quote in ("sistema de alerta temprana", "\"La mayoría de los municipios carece de datos horarios\""):
            self.assertIn(self.mod.normalize(quote), source)

    def test_latex_commands_comments_and_spacing_macros_are_dropped(self) -> None:
        source = self.mod.normalize(TEX_TEXT, latex=True)
        self.assertIn("usa redes neuronales recurrentes sobre series de caudal", source)
        self.assertIn("llega al 80 % de las estaciones", source)
        self.assertNotIn("comentario", source)
        self.assertNotIn("lee2023", source)


class CheckCommandTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.pdf = self.tmp / "borrador.txt"
        self.pdf.write_text(PDF_TEXT, encoding="utf-8")
        self.tex = self.tmp / "planteamiento.tex"
        self.tex.write_text(TEX_TEXT, encoding="utf-8")

    def test_quotes_present_in_the_source_pass(self) -> None:
        result = run("verificar", "--fuente", str(self.pdf), "--cita", "sistema de alerta temprana",
                     "--cita", "carece de datos horarios")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout), {"ok": True, "citas": 2, "problemas": []})

    def test_an_absent_or_too_short_quote_is_reported_and_exits_1(self) -> None:
        result = run("verificar", "--fuente", str(self.pdf), "--cita", "modelos calibrados con radar",
                     "--cita", "río")
        self.assertEqual(result.returncode, 1)
        data = json.loads(result.stdout)
        self.assertFalse(data["ok"])
        self.assertEqual([(p["indice"], p["codigo"]) for p in data["problemas"]],
                         [(0, "CITA_AUSENTE"), (1, "CITA_CORTA")])

    def test_latex_sources_are_read_as_latex_by_their_extension(self) -> None:
        result = run("verificar", "--fuente", str(self.tex), "--cita", "redes neuronales recurrentes sobre series")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_a_quote_copied_from_the_latex_source_matches_it(self) -> None:
        self.tex.write_text("The error was 0.80~pp, or 23\\% of the mean, for \\textit{all} cities.", encoding="utf-8")
        for quote in ("The error was 0.80~pp, or 23\\% of the mean", "0.80 pp, or 23% of the mean",
                      "for \\textit{all} cities"):
            result = run("verificar", "--fuente", str(self.tex), "--cita", quote)
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_text_after_a_percent_sign_still_counts_in_a_typed_quote(self) -> None:
        self.tex.write_text("The error was 23\\% of the mean.", encoding="utf-8")
        result = run("verificar", "--fuente", str(self.tex), "--cita", "The error was 23% of an invented total")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["problemas"][0]["codigo"], "CITA_AUSENTE")

    def test_quotes_can_come_from_a_json_list(self) -> None:
        quotes = self.tmp / "citas.json"
        quotes.write_text(json.dumps(["sistema de alerta temprana", "no aparece en ninguna parte"]), encoding="utf-8")
        result = run("verificar", "--fuente", str(self.pdf), "--citas", str(quotes))
        self.assertEqual(result.returncode, 1)
        self.assertEqual([p["indice"] for p in json.loads(result.stdout)["problemas"]], [1])

    def test_a_missing_source_is_a_refusal_with_its_code(self) -> None:
        result = run("verificar", "--fuente", str(self.tmp / "no.txt"), "--cita", "algo de texto aquí")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["code"], "FUENTE_AUSENTE")


if __name__ == "__main__":
    unittest.main()

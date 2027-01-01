"""scripts/juez_final.py: rubrics, derived score and verdict, strict draft, plan, rounds (S2 to S11)."""

from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

SPEC = importlib.util.spec_from_file_location("juez_final", REPO / "scripts" / "juez_final.py")
jf = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(jf)

QUOTE = "the proposed model reduces the error"
SECTION = "\\section{Intro}\nIn this work \\textbf{the proposed} model reduces the error of the baseline.\n"
IDS = ("propuesta", "tesis-propuesta", "tesis-final")


def write(path: Path, text) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text if isinstance(text, str) else json.dumps(text, ensure_ascii=False), encoding="utf-8")


def make_run(tmp: str, flujo: str = "base", modalidad: str = "propuesta") -> Path:
    root = Path(tmp)
    write(root / ".morfeo" / "config.json", {"flujo": flujo} if flujo != "base" else {})
    run = root / "proposals" / "run-x"
    write(run / "redaccion" / "sections" / "02_justificacion.tex", SECTION)
    if flujo == "tesis":
        write(run / "artefactos" / "tesis" / "estructura.json", {
            "schema": "morfeo.tesis/v1", "modalidad": modalidad, "objetivo_general": "To study the thing.",
            "subproblemas": [{"id": "P1", "titulo": "Scarce labels"}],
            "objetivos": [{"id": "OE1", "texto": "To label.", "subproblema": "P1"}],
            "hipotesis": [{"id": "H1", "texto": "Labels help.", "objetivos": ["OE1"]}],
            "aportes": [{"id": "A1", "texto": "A dataset.", "objetivos": ["OE1"]}],
            "actividades": [{"id": "AC1", "texto": "Collect data.", "objetivo": "OE1"}],
            "resultados": [{"objetivo": "OE1", "resultado": "A labelled set."}],
        })
    return run


def draft(run: Path, level: int = 3, **extra) -> dict:
    rubric = jf.load_rubric(run)
    items = jf.plan_items(run)
    data = {
        "criterios": [{"id": c["id"], "nivel": level, "justificacion": "Se sostiene con el texto citado.",
                       "evidencia": [{"seccion": "02_justificacion", "cita": QUOTE}]} for c in rubric["criterios"]],
        "resumen": "El documento propone un modelo que reduce el error frente a la línea base.",
        "fortalezas": ["Compara contra una línea base."],
        "debilidades": ["No declara la licencia de los datos."],
        "preguntas": ["¿Cuál es la línea base?", "¿Qué pasa con otros datos?", "¿Qué métrica se usa?"],
        "errores": [],
        "confianza": 4,
        "revisiones": [{"id": "R1", "gravedad": "mayor", "seccion": "02_justificacion",
                        "accion": "Declarar la licencia de los datos.", "agente": "redactor"}],
        "plan": [{"id": i["id"], "estado": "cumplido", "citas": [{"seccion": "02_justificacion", "cita": QUOTE}]}
                 for i in items],
    }
    data.update(extra)
    return data


def cli(*args) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = jf.main([str(a) for a in args])
    return code, out.getvalue(), err.getvalue()


def register(run: Path, data: dict) -> tuple[int, str, str]:
    write(run / jf.DRAFT_FILE, data)
    return cli("registrar", run)


class Tmp(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = self._tmp.name


class RubricTest(unittest.TestCase):
    def test_each_rubric_is_complete_and_adds_up_to_100(self):
        for ident in IDS:
            with self.subTest(ident=ident):
                data = json.loads((REPO / "scripts" / "rubricas_final" / f"{ident}.json").read_text(encoding="utf-8"))
                self.assertEqual(data["id"], ident)
                self.assertEqual(sum(c["peso"] for c in data["criterios"]), 100)
                self.assertTrue(any(c["critico"] for c in data["criterios"]))
                self.assertEqual(len({c["id"] for c in data["criterios"]}), len(data["criterios"]))
                for c in data["criterios"]:
                    self.assertTrue(c["titulo"] and c["pregunta"])
                    self.assertEqual(sorted(c["niveles"]), ["1", "2", "3", "4"])

    def test_the_rubric_follows_flow_and_modality(self):
        cases = (("base", "propuesta", "propuesta"), ("tesis", "propuesta", "tesis-propuesta"),
                 ("tesis", "final", "tesis-final"))
        for flujo, modalidad, ident in cases:
            with tempfile.TemporaryDirectory() as tmp:
                self.assertEqual(jf.load_rubric(make_run(tmp, flujo, modalidad))["id"], ident)


class VerdictTest(unittest.TestCase):
    RUBRIC = {"criterios": [{"id": "a", "peso": 60, "critico": True}, {"id": "b", "peso": 40, "critico": False}]}

    def judge(self, a: int, b: int):
        return jf.derive(self.RUBRIC, {"a": a, "b": b})

    def test_the_score_is_the_weighted_level(self):
        self.assertEqual(self.judge(4, 4)[0], 100)
        self.assertEqual(self.judge(1, 1)[0], 0)
        self.assertEqual(self.judge(3, 2)[0], 53)

    def test_every_branch_of_the_verdict(self):
        self.assertEqual(self.judge(1, 4)[1], "no lista")          # critical at 1
        self.assertEqual(self.judge(3, 1), (40, "no lista"))       # score < 50
        self.assertEqual(self.judge(2, 4), (60, "cambios mayores"))  # critical at 2
        self.assertEqual(self.judge(3, 3), (67, "cambios mayores"))  # score < 70
        self.assertEqual(self.judge(4, 3), (87, "lista"))
        self.assertEqual(self.judge(4, 2), (73, "cambios menores"))  # a criterion at 2
        self.assertEqual(self.judge(3, 4), (80, "cambios menores"))  # score < 85
        self.assertEqual(self.judge(4, 4), (100, "lista"))

    def test_below_50_is_not_ready(self):
        rubric = {"criterios": [{"id": "a", "peso": 100, "critico": False}]}
        self.assertEqual(jf.derive(rubric, {"a": 2}), (33, "no lista"))


class DraftTest(Tmp):
    def errors(self, run, data):
        return jf.validate_draft(run, data)

    def test_a_complete_draft_is_valid_and_registered_with_derived_score(self):
        run = make_run(self.tmp)
        code, out, err = register(run, draft(run, level=3))
        self.assertEqual(code, 0, err)
        record = json.loads((run / jf.RECORD_FILE).read_text(encoding="utf-8"))
        self.assertEqual((record["schema"], record["rubrica"]), ("morfeo.juez-final/v1", "propuesta"))
        round_ = record["rondas"][0]
        self.assertEqual((round_["ronda"], round_["puntaje"], round_["veredicto"]), (1, 67, "cambios mayores"))
        self.assertEqual(len(round_["huella"]), 64)
        first = round_["criterios"][0]
        self.assertTrue(first["titulo"] and first["peso"] and "critico" in first)
        self.assertFalse((run / jf.DRAFT_FILE).exists())
        self.assertEqual([p.name for p in (run / jf.JUEZ_DIR).iterdir()], ["final.json"])

    def test_a_score_or_verdict_in_the_draft_is_refused(self):
        run = make_run(self.tmp)
        for key, value in (("puntaje", 90), ("veredicto", "lista")):
            with self.subTest(key=key):
                errors = self.errors(run, draft(run, **{key: value}))
                self.assertTrue(any(key in e for e in errors), errors)
        data = draft(run)
        data["criterios"][0]["puntaje"] = 4
        self.assertTrue(any("puntaje" in e for e in self.errors(run, data)))

    def test_all_errors_are_listed_and_nothing_is_written(self):
        run = make_run(self.tmp)
        data = draft(run, confianza=9, preguntas=["¿una?"])
        code, _, err = register(run, data)
        self.assertEqual(code, 1)
        self.assertIn("confianza", err)
        self.assertIn("preguntas", err)
        self.assertFalse((run / jf.RECORD_FILE).exists())
        self.assertTrue((run / jf.DRAFT_FILE).exists())

    def test_a_quote_that_is_not_in_the_section_is_refused(self):
        run = make_run(self.tmp)
        for evidence, needle in (({"seccion": "02_justificacion", "cita": "this sentence was never written here"}, "CITA_AUSENTE"),
                                 ({"seccion": "02_justificacion", "cita": "the proposed model reduces"}, "cinco palabras"),
                                 ({"seccion": "99_nada", "cita": QUOTE}, "99_nada"),
                                 ({"seccion": "../x", "cita": QUOTE}, "../x")):
            with self.subTest(evidence=evidence):
                data = draft(run)
                data["criterios"][0]["evidencia"] = [evidence]
                errors = self.errors(run, data)
                self.assertTrue(any(needle in e for e in errors), errors)

    def test_inputs_are_resolved_and_commented_inputs_are_not(self):
        run = make_run(self.tmp)
        sections = run / "redaccion" / "sections"
        write(sections / "70_chapter.tex", "\\input{sections/70_body}\n% \\input{sections/70_old}\n")
        write(sections / "70_body.tex", "The body of the chapter says something measurable here.\n")
        write(sections / "70_old.tex", "An old paragraph that is no longer compiled at all.\n")
        data = draft(run)
        data["criterios"][0]["evidencia"] = [{"seccion": "70_chapter", "cita": "The body of the chapter says"}]
        self.assertEqual(self.errors(run, data), [])
        data["criterios"][0]["evidencia"] = [{"seccion": "70_chapter", "cita": "An old paragraph that is"}]
        self.assertTrue(self.errors(run, data))

    def test_an_absent_criterion_needs_level_1_and_no_quote(self):
        run = make_run(self.tmp)
        data = draft(run)
        data["criterios"][0].update({"nivel": 1, "ausente": True, "evidencia": []})
        self.assertEqual(self.errors(run, data), [])
        data["criterios"][0]["nivel"] = 2
        self.assertTrue(any("ausente" in e for e in self.errors(run, data)))
        data["criterios"][0] = {**data["criterios"][0], "ausente": False, "nivel": 1}
        self.assertTrue(any("evidencia" in e for e in self.errors(run, data)))

    def test_every_criterion_once_with_an_integer_level(self):
        run = make_run(self.tmp)
        data = draft(run)
        missing = data["criterios"].pop()
        self.assertTrue(any(missing["id"] in e for e in self.errors(run, data)))
        data = draft(run)
        data["criterios"][0]["nivel"] = 5
        self.assertTrue(any("nivel" in e for e in self.errors(run, data)))
        data = draft(run)
        data["criterios"][0]["id"] = "inventado"
        self.assertTrue(any("inventado" in e for e in self.errors(run, data)))

    def test_revisions_are_required_unless_the_verdict_is_ready(self):
        run = make_run(self.tmp)
        self.assertTrue(any("revisiones" in e for e in self.errors(run, draft(run, level=3, revisiones=[]))))
        self.assertEqual(self.errors(run, draft(run, level=4, revisiones=[])), [])

    def test_errors_of_the_document_are_checked(self):
        run = make_run(self.tmp)
        good = {"seccion": "02_justificacion", "cita": QUOTE, "problema": "La cifra no coincide.",
                "verificacion": "Se recalculó con la tabla."}
        self.assertEqual(self.errors(run, draft(run, errores=[good])), [])
        bad = {**good, "cita": "never written in this section"}
        self.assertTrue(self.errors(run, draft(run, errores=[bad])))
        self.assertTrue(self.errors(run, draft(run, errores=[{**good, "verificacion": ""}])))


class PlanTest(Tmp):
    def test_thesis_items_come_from_the_structure(self):
        run = make_run(self.tmp, "tesis")
        ids = [i["id"] for i in jf.plan_items(run)]
        self.assertEqual(ids, ["subproblema:P1", "objetivo-general", "objetivo:OE1", "hipotesis:H1", "aporte:A1",
                               "actividad:AC1", "resultado:OE1"])

    def test_base_items_come_from_the_trees_and_the_novelty(self):
        run = make_run(self.tmp)
        write(run / "redaccion/specs/arbol_problemas.spec.json", {
            "trunk": {"text": "Alto error"}, "groups": [{"id": "CD1", "title": "Pocos datos",
            "causes": [{"id": "CI1", "text": "Sin sensores"}]}], "branches": [{"id": "E1", "text": "Pérdidas"}],
            "crown": {"text": "Daño"}})
        write(run / "artefactos/arboles/arbol_objetivos.json", {
            "trunk": {"text": "Bajo error"}, "groups": [{"id": "OE1", "objective": "Tener datos",
            "means": [{"id": "M1", "text": "Con sensores"}]}], "branches": [], "crown": {"text": ""}})
        write(run / "artefactos/novedad/novedad.json", {
            "pilares": [{"id": "P1", "nombre": "Fusión", "resumen": "de señales"}],
            "hipotesis": [{"id": "H1", "enunciado": "La fusión ayuda."}]})
        ids = [i["id"] for i in jf.plan_items(run)]
        for expected in ("problema:central", "problema:CD1", "problema:CI1", "problema:E1", "problema:fin",
                         "objetivo:central", "objetivo:OE1", "objetivo:M1", "pilar:P1", "hipotesis:H1"):
            self.assertIn(expected, ids)
        self.assertNotIn("objetivo:fin", ids)

    def test_the_plan_command_says_when_there_is_none(self):
        run = make_run(self.tmp)
        code, out, _ = cli("plan", run, "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["items"], [])
        self.assertIn("No hay plan", data["aviso"])

    def test_every_item_is_answered_for_both_flows(self):
        for flujo in ("tesis", "base"):
            with self.subTest(flujo=flujo), tempfile.TemporaryDirectory() as tmp:
                run = make_run(tmp, flujo)
                if flujo == "base":
                    write(run / "artefactos/novedad/novedad.json", {"pilares": [], "hipotesis": [
                        {"id": "H1", "enunciado": "La fusión ayuda."}]})
                data = draft(run)
                self.assertEqual(jf.validate_draft(run, data), [])
                left_out = data["plan"].pop()
                self.assertTrue(any(left_out["id"] in e for e in jf.validate_draft(run, data)))
                data = draft(run)
                data["plan"].append({"id": "x:9", "estado": "ausente", "nota": "No está."})
                self.assertTrue(any("x:9" in e for e in jf.validate_draft(run, data)))

    def test_quotes_and_notes_follow_the_state(self):
        run = make_run(self.tmp, "tesis")
        data = draft(run)
        data["plan"][0] = {"id": data["plan"][0]["id"], "estado": "ausente", "nota": "No aparece."}
        self.assertEqual(jf.validate_draft(run, data), [])
        data["plan"][0].pop("nota")
        self.assertTrue(any("nota" in e for e in jf.validate_draft(run, data)))
        data["plan"][0] = {"id": data["plan"][0]["id"], "estado": "parcial", "nota": "Incompleto."}
        self.assertTrue(any("citas" in e for e in jf.validate_draft(run, data)))


class RoundsTest(Tmp):
    FOLLOW = [{"id": "R1", "veredicto": "parcial", "evidencia": "La licencia sigue sin nombre."}]

    def test_round_2_answers_every_revision(self):
        run = make_run(self.tmp)
        self.assertEqual(register(run, draft(run))[0], 0)
        for follow, needle in (([], "R1"), (self.FOLLOW + [{"id": "R9", "veredicto": "resuelta", "evidencia": "ok ok"}], "R9")):
            code, _, err = register(run, draft(run, seguimiento=follow))
            self.assertEqual(code, 1)
            self.assertIn(needle, err)
        code, _, err = register(run, draft(run, seguimiento=self.FOLLOW))
        self.assertEqual(code, 0, err)
        record = json.loads((run / jf.RECORD_FILE).read_text(encoding="utf-8"))
        self.assertEqual([r["ronda"] for r in record["rondas"]], [1, 2])

    def test_a_revision_the_operator_closed_is_a_follow_up_verdict(self):
        run = make_run(self.tmp)
        register(run, draft(run))
        closed = [{"id": "R1", "veredicto": "descartada", "evidencia": "El operador decidió no declararla aquí."}]
        code, _, err = register(run, draft(run, seguimiento=closed))
        self.assertEqual(code, 0, err)
        cli("preparar", run)
        self.assertEqual(json.loads((run / jf.CHECKS_FILE).read_text(encoding="utf-8"))["arrastre"], [])

    def test_what_stayed_open_reaches_the_next_round_without_the_old_levels(self):
        run = make_run(self.tmp)
        register(run, draft(run))
        register(run, draft(run, seguimiento=self.FOLLOW))
        cli("preparar", run)
        data = json.loads((run / jf.CHECKS_FILE).read_text(encoding="utf-8"))
        self.assertEqual([(r["ronda"], r["id"], r["veredicto"], r["accion"]) for r in data["arrastre"]],
                         [(1, "R1", "parcial", "Declarar la licencia de los datos.")])
        self.assertFalse({"criterios", "puntaje", "veredicto"} & set(data["ronda_anterior"]))

    def test_an_empty_state_file_is_reported(self):
        run = make_run(self.tmp)
        state = run / "artefactos/estado_propuesta.md"
        write(state, "")
        cli("preparar", run)
        self.assertIn("decisiones", json.loads((run / jf.CHECKS_FILE).read_text(encoding="utf-8"))["decisiones_aviso"])
        state.write_text("El objetivo 4 es exploratorio.", encoding="utf-8")
        cli("preparar", run)
        self.assertIsNone(json.loads((run / jf.CHECKS_FILE).read_text(encoding="utf-8"))["decisiones_aviso"])

    def test_the_plan_of_a_thesis_hypothesis_carries_its_check(self):
        run = make_run(self.tmp, "tesis")
        check = "Supported if the interval of both margins excludes zero."
        data = jf.tesis.load(run)
        data["hipotesis"][0]["comprobacion"] = check
        jf.tesis.save(run, data)
        text = next(i["texto"] for i in jf.plan_items(run) if i["id"] == "hipotesis:H1")
        self.assertIn(check, text)

    def test_round_1_carries_no_follow_up(self):
        run = make_run(self.tmp)
        self.assertTrue(any("R1" in e for e in jf.validate_draft(run, draft(run, seguimiento=self.FOLLOW))))

    def test_a_damaged_record_is_never_overwritten(self):
        run = make_run(self.tmp)
        write(run / jf.RECORD_FILE, "{broken")
        code, _, _ = register(run, draft(run))
        self.assertEqual(code, 2)
        self.assertEqual((run / jf.RECORD_FILE).read_text(encoding="utf-8"), "{broken")

    def test_estado_reports_a_stale_record(self):
        run = make_run(self.tmp)
        code, out, _ = cli("estado", run, "--json")
        self.assertEqual((code, json.loads(out)["disponible"]), (0, False))
        register(run, draft(run))
        data = json.loads(cli("estado", run, "--json")[1])
        self.assertTrue(data["vigente"])
        self.assertEqual(data["ronda"], 1)
        write(run / "redaccion/sections/02_justificacion.tex", SECTION + "One more sentence.\n")
        self.assertFalse(json.loads(cli("estado", run, "--json")[1])["vigente"])


class PrepareTest(Tmp):
    def test_the_sgr_flow_is_sent_to_its_own_judge(self):
        run = make_run(self.tmp, "sgr")
        code, _, err = cli("preparar", run)
        self.assertEqual(code, 2)
        self.assertIn("/propuesta-juez", err)
        self.assertFalse((run / jf.JUEZ_DIR).exists())

    def test_preparar_gathers_the_checks(self):
        run = make_run(self.tmp, "tesis", "final")
        code, out, err = cli("preparar", run, "--json")
        self.assertEqual(code, 0, err)
        data = json.loads((run / jf.CHECKS_FILE).read_text(encoding="utf-8"))
        self.assertEqual(data["rubrica"]["id"], "tesis-final")
        self.assertIn("hallazgos", data["check_run"])
        self.assertIsInstance(data["tesis_check"], list)
        self.assertIsNone(data["estilo"])
        self.assertIn("No hay reporte", data["estilo_motivo"])
        self.assertIn("70_chapter", data["secciones"]["faltantes"])
        self.assertTrue(data["plan"]["items"])
        self.assertEqual((data["ronda_siguiente"], data["revisiones_abiertas"]), (1, []))

    def test_preparar_brings_the_previous_round_and_a_fresh_style_report(self):
        run = make_run(self.tmp)
        register(run, draft(run))
        report = run / "artefactos/estilo/reporte.json"
        write(report, {"alcance": "documento", "indice": 71, "veredicto": "irregular", "hallazgos": [], "secciones": []})
        later = report.stat().st_mtime + 60
        os.utime(report, (later, later))
        cli("preparar", run)
        data = json.loads((run / jf.CHECKS_FILE).read_text(encoding="utf-8"))
        self.assertEqual(data["estilo"]["indice"], 71)
        self.assertIsNone(data["estilo_motivo"])
        self.assertEqual(data["ronda_siguiente"], 2)
        self.assertEqual(data["revisiones_abiertas"][0]["id"], "R1")
        section = run / "redaccion/sections/02_justificacion.tex"
        os.utime(section, (later + 60, later + 60))
        cli("preparar", run)
        data = json.loads((run / jf.CHECKS_FILE).read_text(encoding="utf-8"))
        self.assertIsNone(data["estilo"])
        self.assertIn("anterior", data["estilo_motivo"])

    def test_missing_inputs_exit_2(self):
        self.assertEqual(cli("preparar", Path(self.tmp) / "no")[0], 2)
        run = make_run(self.tmp, "tesis")
        (run / "artefactos/tesis/estructura.json").unlink()
        self.assertEqual(cli("preparar", run)[0], 2)
        self.assertEqual(cli("registrar", make_run(self.tmp))[0], 2)  # no draft


if __name__ == "__main__":
    unittest.main()

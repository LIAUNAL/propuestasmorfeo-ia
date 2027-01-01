#!/usr/bin/env python3
"""Deterministic half of the final judge (juez-final), flows `base` and `tesis`.

The juez-final agent rates every criterion of the rubric of the document (1 to
4, with a justification and verbatim quotes), lists strengths, weaknesses,
errors, questions and revisions, answers the items of the approved plan and,
from round 2 on, every revision of the previous round. It writes only the
draft. This script does what must not depend on the model: it chooses the
rubric from the flow and the modality, gathers the deterministic checks before
the agent runs, validates the draft strictly, looks every quote up in the
section it names, derives the score and the verdict and records the round.
Advisory: nothing here touches a gate. Standard library only.

Usage:
  python3 scripts/juez_final.py preparar  RUN_ROOT [--json]
  python3 scripts/juez_final.py plan      RUN_ROOT [--json]
  python3 scripts/juez_final.py validar   RUN_ROOT [--borrador PATH] [--json]
  python3 scripts/juez_final.py registrar RUN_ROOT [--borrador PATH] [--json]
  python3 scripts/juez_final.py estado    RUN_ROOT [--json]

Files (under RUN_ROOT/artefactos/juez/):
  final_verificaciones.json  written by `preparar`, read by the agent
  final_borrador.json        written by the agent; removed once recorded
  final.json                 record (morfeo.juez-final/v1), written here

Score: round(sum(peso x (nivel - 1) / 3)). Verdict: a critical criterion at 1
or score < 50, `no lista`; a critical criterion at 2 or score < 70, `cambios
mayores`; score < 85 or any criterion at 2 or less, `cambios menores`; else
`lista`.

Exit codes: 0 done; 1 the draft or record is invalid (every error is listed);
2 missing or unusable input, including a run of the SGR flow.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_run  # noqa: E402
import citas_textuales  # noqa: E402
import language  # noqa: E402
import tesis  # noqa: E402

SCHEMA = "morfeo.juez-final/v1"
CHECKS_SCHEMA = "morfeo.juez-final-verificaciones/v1"
RUBRICS_DIR = Path(__file__).resolve().parent / "rubricas_final"
JUEZ_DIR = Path("artefactos") / "juez"
RECORD_FILE = JUEZ_DIR / "final.json"
DRAFT_FILE = JUEZ_DIR / "final_borrador.json"
CHECKS_FILE = JUEZ_DIR / "final_verificaciones.json"
SECTIONS_DIR = Path("redaccion") / "sections"
STYLE_REPORT = Path("artefactos") / "estilo" / "reporte.json"
PROBLEM_SPEC = Path("redaccion") / "specs" / "arbol_problemas.spec.json"
OBJECTIVES_FILE = Path("artefactos") / "arboles" / "arbol_objetivos.json"
NOVELTY_FILE = Path("artefactos") / "novedad" / "novedad.json"

VERDICTS = ("no lista", "cambios mayores", "cambios menores", "lista")
SEVERITIES = ("mayor", "menor")
FOLLOW_UP = ("resuelta", "parcial", "no resuelta", "descartada")
STILL_OPEN = ("parcial", "no resuelta")
STATE_FILE = Path("artefactos") / "estado_propuesta.md"
PLAN_STATES = ("cumplido", "parcial", "cambiado", "ausente")
AGENTS = ("investigador", "redactor", "bibliografo-propuesta", "presupuestador", "disenador-tikz",
          "insumos-observador", "grant-flow-auditor", "usuario")
QUOTE_WORDS = 5  # evidence of a criterion or of a plan item
ERROR_WORDS = 3  # an error may point at a short passage
SECTION_RE = re.compile(r"^[A-Za-z0-9_-]+$")
REVISION_RE = re.compile(r"^R\d{1,2}$")
INPUT_RE = re.compile(r"\\input\{\s*sections/([A-Za-z0-9_-]+)(?:\.tex)?\s*\}")

DRAFT_KEYS = ("schema", "rubrica", "criterios", "resumen", "fortalezas", "debilidades", "preguntas", "errores",
              "confianza", "revisiones", "seguimiento", "plan")
CRITERION_KEYS = ("id", "nivel", "justificacion", "evidencia", "ausente")
NO_SCORE = "el puntaje y el veredicto los deriva el script; no van en el borrador"


class JuezFinalError(Exception):
    """Missing or unusable input: the command stops with exit code 2."""


# --- Files --------------------------------------------------------------------

def write_atomic(path: Path, data) -> None:
    """Write JSON through a temporary file in the same folder and os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _read_json(path: Path, label: str):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise JuezFinalError(f"No existe {label} ({path}).") from None
    except (OSError, ValueError) as exc:
        raise JuezFinalError(f"{path.name} no es un JSON válido: {exc}") from None


def _optional_json(path: Path) -> dict | None:
    if not path.is_file():
        return None
    data = _read_json(path, path.name)
    return data if isinstance(data, dict) else None


# --- Flow, rubric and sections --------------------------------------------------

def flow_of(run: Path) -> tuple[str, str | None]:
    """(flow, modality) of the run; the SGR flow has its own judge."""
    flujo = check_run.detect_flujo(run)
    if flujo == "sgr":
        raise JuezFinalError("El flujo SGR se juzga con la rúbrica de la convocatoria: usa /propuesta-juez "
                             "(agente juez-sgr).")
    if flujo != "tesis":
        return flujo, None
    try:
        return flujo, tesis.load(run)["modalidad"]
    except tesis.TesisError as exc:
        raise JuezFinalError(str(exc)) from None


def load_rubric(run: Path) -> dict:
    flujo, modalidad = flow_of(run)
    ident = f"tesis-{modalidad}" if flujo == "tesis" else "propuesta"
    return _read_json(RUBRICS_DIR / f"{ident}.json", f"la rúbrica {ident}")


def section_text(run: Path, name: str, seen: set[str] | None = None) -> str:
    """The section file with its `\\input{sections/...}` files in place, comments dropped."""
    seen = (seen or set()) | {name}
    path = run / SECTIONS_DIR / f"{name}.tex"
    text = tesis.clean_tex(path.read_text(encoding="utf-8", errors="replace"))

    def include(match: re.Match) -> str:
        child = match.group(1)
        if child in seen or not (run / SECTIONS_DIR / f"{child}.tex").is_file():
            return ""
        return section_text(run, child, seen)

    return INPUT_RE.sub(include, text)


def fingerprint(run: Path) -> str:
    """SHA-256 of the sections judged: every .tex of redaccion/sections, name and content."""
    digest = hashlib.sha256()
    for path in sorted((run / SECTIONS_DIR).glob("*.tex")):
        digest.update(path.name.encode("utf-8") + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()


def expected_sections(flujo: str, modalidad: str | None, present: set[str]) -> list[str]:
    if flujo != "tesis":
        return list(check_run.CANONICAL_SECTIONS)
    names = list(tesis.COMMON_SECTIONS + tesis.MODALITY_SECTIONS[modalidad])
    if modalidad == "final":
        chapters = sorted(n for n in present if re.fullmatch(r"7\d_chapter", n))
        names += chapters or ["70_chapter"]
    return names


# --- Approved plan ------------------------------------------------------------

def _dicts(value) -> list[dict]:
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


def _tree_items(prefix: str, tree: dict, group_key: str, leaf_key: str) -> list[tuple[str, str, str]]:
    def text(node, key="text") -> str:
        return str(node.get(key) or "") if isinstance(node, dict) else ""

    items = [(f"{prefix}:central", prefix, text(tree.get("trunk")))]
    for group in _dicts(tree.get("groups")):
        items.append((f"{prefix}:{group.get('id')}", prefix, text(group, group_key)))
        items += [(f"{prefix}:{leaf.get('id')}", prefix, text(leaf)) for leaf in _dicts(group.get(leaf_key))]
    items += [(f"{prefix}:{b.get('id')}", prefix, text(b)) for b in _dicts(tree.get("branches"))]
    items.append((f"{prefix}:fin", prefix, text(tree.get("crown"))))
    return items


def _with_check(item: dict):
    """The statement of an item and, in a hypothesis, the check the plan fixed for it."""
    text, check = item.get("texto"), item.get("comprobacion")
    return f"{text} [Comprobación: {check.strip()}]" if text and isinstance(check, str) and check.strip() else text


def plan_items(run: Path) -> list[dict]:
    """The items of the approved plan that exist on disk, each with a unique id."""
    flujo, _ = flow_of(run)
    raw: list[tuple[str, str, str]] = []
    if flujo == "tesis":
        data = tesis.load(run)
        raw += [(f"subproblema:{x.get('id')}", "subproblema", x.get("titulo")) for x in data["subproblemas"]]
        raw.append(("objetivo-general", "objetivo-general", data.get("objetivo_general")))
        for key, label in (("objetivos", "objetivo"), ("hipotesis", "hipotesis"), ("aportes", "aporte"),
                           ("actividades", "actividad")):
            raw += [(f"{label}:{x.get('id')}", label, _with_check(x)) for x in data[key]]
        raw += [(f"resultado:{x.get('objetivo')}", "resultado", x.get("resultado")) for x in data["resultados"]]
    else:
        problem = _optional_json(run / PROBLEM_SPEC)
        if problem:
            raw += _tree_items("problema", problem, "title", "causes")
        objectives = _optional_json(run / OBJECTIVES_FILE)
        if objectives:
            raw += _tree_items("objetivo", objectives, "objective", "means")
        novelty = _optional_json(run / NOVELTY_FILE) or {}
        raw += [(f"pilar:{x.get('id')}", "pilar",
                 ": ".join(filter(None, (x.get("nombre"), x.get("resumen")))))
                for x in _dicts(novelty.get("pilares"))]
        raw += [(f"hipotesis:{x.get('id')}", "hipotesis", x.get("enunciado"))
                for x in _dicts(novelty.get("hipotesis"))]
    items: list[dict] = []
    seen: dict[str, int] = {}
    for ident, kind, text in raw:
        if not isinstance(text, str) or not text.strip():
            continue
        seen[ident] = seen.get(ident, 0) + 1
        if seen[ident] > 1:
            ident = f"{ident}#{seen[ident]}"
        items.append({"id": ident, "tipo": kind, "texto": text.strip()})
    return items


# --- Score and verdict ----------------------------------------------------------

def derive(rubric: dict, levels: dict[str, int]) -> tuple[int, str]:
    total = sum(c["peso"] * (levels[c["id"]] - 1) for c in rubric["criterios"])
    score = (total + 1) // 3
    critical = [levels[c["id"]] for c in rubric["criterios"] if c["critico"]]
    if 1 in critical or score < 50:
        return score, "no lista"
    if 2 in critical or score < 70:
        return score, "cambios mayores"
    if score < 85 or min(levels[c["id"]] for c in rubric["criterios"]) <= 2:
        return score, "cambios menores"
    return score, "lista"


# --- Validation -----------------------------------------------------------------

def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _text(errors: list[str], where: str, value, low: int = 5, high: int = 1500) -> None:
    if not isinstance(value, str):
        errors.append(f"{where}: debe ser texto.")
    elif not low <= len(value.strip()) <= high:
        errors.append(f"{where}: debe tener entre {low} y {high} caracteres (tiene {len(value.strip())}).")


def _list(errors: list[str], where: str, value, low: int, high: int) -> list:
    if not isinstance(value, list):
        errors.append(f"{where}: debe ser una lista.")
        return []
    if not low <= len(value) <= high:
        errors.append(f"{where}: debe tener entre {low} y {high} elementos (tiene {len(value)}).")
    return value


def _objects(errors: list[str], where: str, value, low: int, high: int, keys: tuple[str, ...]):
    for index, item in enumerate(_list(errors, where, value, low, high), 1):
        here = f"{where}[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{here}: debe ser un objeto.")
            continue
        errors.extend(f"{here}: campo desconocido «{k}» (se esperan {', '.join(keys)})."
                      for k in item if k not in keys)
        yield here, item


def _enum(errors: list[str], where: str, value, allowed: tuple[str, ...]) -> None:
    if value not in allowed:
        errors.append(f"{where}: debe ser {', '.join(allowed)} (es {value!r}).")


def _section_exists(run: Path, name) -> bool:
    return isinstance(name, str) and bool(SECTION_RE.match(name)) and (run / SECTIONS_DIR / f"{name}.tex").is_file()


def _section(errors: list[str], run: Path, where: str, name) -> bool:
    if _section_exists(run, name):
        return True
    errors.append(f"{where}: la sección {name!r} no existe en {SECTIONS_DIR.as_posix()}.")
    return False


def _quote(errors: list[str], run: Path, where: str, section, quote, words: int) -> None:
    if not _section(errors, run, f"{where}.seccion", section):
        return
    if not isinstance(quote, str):
        errors.append(f"{where}.cita: debe ser texto.")
        return
    if len(citas_textuales.normalize(quote).split()) < words:
        errors.append(f"{where}.cita: se piden {'cinco' if words == QUOTE_WORDS else 'tres'} palabras o más: "
                      f"{quote[:120]!r}.")
        return
    for problem in citas_textuales.check_quotes([quote], section_text(run, section), latex=True):
        errors.append(f"{where}.cita: no está textual en {section} ({problem['codigo']}): {quote[:120]!r}.")


def _quotes(errors: list[str], run: Path, where: str, value, low: int) -> None:
    for here, item in _objects(errors, where, value, low, 8, ("seccion", "cita")):
        _quote(errors, run, here, item.get("seccion"), item.get("cita"), QUOTE_WORDS)


def _criteria(errors: list[str], run: Path, rubric: dict, value) -> dict[str, int]:
    known = [c["id"] for c in rubric["criterios"]]
    levels: dict[str, int] = {}
    seen: set[str] = set()
    for here, item in _objects(errors, "criterios", value, len(known), len(known), CRITERION_KEYS):
        ident = item.get("id")
        if ident not in known:
            errors.append(f"{here}.id: el criterio {ident!r} no está en la rúbrica {rubric['id']}.")
            continue
        if ident in seen:
            errors.append(f"{here}.id: el criterio {ident} está repetido.")
            continue
        seen.add(ident)
        where = f"criterios[{ident}]"
        level = item.get("nivel")
        if not _is_int(level) or not 1 <= level <= 4:
            errors.append(f"{where}.nivel: debe ser un entero de 1 a 4 (es {level!r}).")
        else:
            levels[ident] = level
        _text(errors, f"{where}.justificacion", item.get("justificacion"), 10)
        absent = item.get("ausente", False)
        if not isinstance(absent, bool):
            errors.append(f"{where}.ausente: debe ser true o false.")
            absent = False
        if absent and level != 1:
            errors.append(f"{where}.ausente: solo vale con nivel 1.")
        _quotes(errors, run, f"{where}.evidencia", item.get("evidencia", []), 0 if absent and level == 1 else 1)
    errors.extend(f"criterios: falta el criterio {i}." for i in known if i not in seen)
    return levels


def _follow_up(errors: list[str], value, previous: dict | None) -> None:
    expected = [r["id"] for r in (previous or {}).get("revisiones") or []]
    seen: set[str] = set()
    for here, item in _objects(errors, "seguimiento", value, 0, 20, ("id", "veredicto", "evidencia")):
        ident = item.get("id")
        if ident not in expected:
            errors.append(f"{here}.id: {ident!r} no es una revisión de la ronda anterior.")
        elif ident in seen:
            errors.append(f"{here}.id: {ident} está repetido.")
        seen.add(str(ident))
        _enum(errors, f"{here}.veredicto", item.get("veredicto"), FOLLOW_UP)
        _text(errors, f"{here}.evidencia", item.get("evidencia"))
    errors.extend(f"seguimiento: falta juzgar la revisión {i} de la ronda anterior." for i in expected if i not in seen)


def _plan(errors: list[str], run: Path, value, items: list[dict]) -> None:
    expected = [i["id"] for i in items]
    seen: set[str] = set()
    for here, item in _objects(errors, "plan", value, 0, max(len(expected), 1), ("id", "estado", "citas", "nota")):
        ident = item.get("id")
        if ident not in expected:
            errors.append(f"{here}.id: {ident!r} no es un punto del plan (juez_final.py plan).")
            continue
        if ident in seen:
            errors.append(f"{here}.id: {ident} está repetido.")
        seen.add(ident)
        state = item.get("estado")
        _enum(errors, f"plan[{ident}].estado", state, PLAN_STATES)
        _quotes(errors, run, f"plan[{ident}].citas", item.get("citas", []), 0 if state == "ausente" else 1)
        if state != "cumplido":
            _text(errors, f"plan[{ident}].nota", item.get("nota"))
    errors.extend(f"plan: falta responder el punto {i}." for i in expected if i not in seen)


def validate_draft(run: Path, data, previous: dict | None = None) -> list[str]:
    """Errors of an agent draft; an empty list means it can be recorded."""
    rubric = load_rubric(run)
    if previous is None:
        previous = _last_round(run)
    if not isinstance(data, dict):
        return ["El borrador debe ser un objeto JSON."]
    errors: list[str] = []
    for key in data:
        if key in ("puntaje", "veredicto"):
            errors.append(f"{key}: {NO_SCORE}.")
        elif key not in DRAFT_KEYS:
            errors.append(f"{key}: campo desconocido (la ronda, la fecha y la huella las pone el script).")
    if "schema" in data and data["schema"] != SCHEMA:
        errors.append(f"schema: debe ser {SCHEMA} (es {data['schema']!r}).")
    if "rubrica" in data and data["rubrica"] != rubric["id"]:
        errors.append(f"rubrica: esta corrida se juzga con {rubric['id']} (dice {data['rubrica']!r}).")
    levels = _criteria(errors, run, rubric, data.get("criterios"))
    _text(errors, "resumen", data.get("resumen"), 20, 3000)
    for key, low, high in (("fortalezas", 1, 10), ("debilidades", 1, 10), ("preguntas", 3, 5)):
        for index, text in enumerate(_list(errors, key, data.get(key), low, high), 1):
            _text(errors, f"{key}[{index}]", text)
    for here, item in _objects(errors, "errores", data.get("errores"), 0, 40,
                               ("seccion", "cita", "problema", "verificacion")):
        _quote(errors, run, here, item.get("seccion"), item.get("cita"), ERROR_WORDS)
        _text(errors, f"{here}.problema", item.get("problema"))
        _text(errors, f"{here}.verificacion", item.get("verificacion"))
    confidence = data.get("confianza")
    if not _is_int(confidence) or not 1 <= confidence <= 5:
        errors.append(f"confianza: debe ser un entero de 1 a 5 (es {confidence!r}).")
    ready = len(levels) == len(rubric["criterios"]) and derive(rubric, levels)[1] == "lista"
    ids: set[str] = set()
    for here, item in _objects(errors, "revisiones", data.get("revisiones", []), 0 if ready else 1, 20,
                               ("id", "gravedad", "seccion", "accion", "agente")):
        ident = item.get("id")
        if not isinstance(ident, str) or not REVISION_RE.match(ident):
            errors.append(f"{here}.id: debe ser R1, R2, ... (es {ident!r}).")
        elif ident in ids:
            errors.append(f"{here}.id: {ident} está repetido.")
        ids.add(str(ident))
        _enum(errors, f"{here}.gravedad", item.get("gravedad"), SEVERITIES)
        # A revision may ask for a section that does not exist yet.
        if not isinstance(item.get("seccion"), str) or not SECTION_RE.match(item["seccion"]):
            errors.append(f"{here}.seccion: debe ser el nombre de una sección (es {item.get('seccion')!r}).")
        _text(errors, f"{here}.accion", item.get("accion"))
        _enum(errors, f"{here}.agente", item.get("agente"), AGENTS)
    _follow_up(errors, data.get("seguimiento", []), previous)
    _plan(errors, run, data.get("plan", []), plan_items(run))
    return errors


# --- Record ---------------------------------------------------------------------

def load_record(run: Path) -> dict | None:
    path = run / RECORD_FILE
    if not path.exists():
        return None
    data = _read_json(path, f"el registro {path.name}")
    errors = validate_record(data)
    if errors:
        raise JuezFinalError(f"{path.name} existe pero no es válido y no se sobrescribe: {errors[0]} "
                             "Corrígelo o muévelo antes de registrar una ronda nueva.")
    return data


def validate_record(data) -> list[str]:
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        return [f"el registro no declara el esquema {SCHEMA}."]
    rounds = data.get("rondas")
    if not isinstance(rounds, list) or not rounds:
        return ["rondas: debe ser una lista no vacía."]
    errors = []
    for number, item in enumerate(rounds, 1):
        if not (isinstance(item, dict) and item.get("ronda") == number and _is_int(item.get("puntaje"))
                and item.get("veredicto") in VERDICTS and isinstance(item.get("huella"), str)
                and isinstance(item.get("criterios"), list) and isinstance(item.get("revisiones"), list)
                and all(isinstance(r, dict) and isinstance(r.get("id"), str) for r in item["revisiones"])):
            errors.append(f"rondas[{number}]: incompleta o fuera de orden.")
    return errors


def _last_round(run: Path) -> dict | None:
    record = load_record(run)
    return record["rondas"][-1] if record else None


def build_round(run: Path, draft: dict, number: int) -> dict:
    rubric = load_rubric(run)
    given = {c["id"]: c for c in draft["criterios"]}
    criteria = [{"id": c["id"], "titulo": c["titulo"], "peso": c["peso"], "critico": c["critico"],
                 "nivel": given[c["id"]]["nivel"], "justificacion": given[c["id"]]["justificacion"],
                 "evidencia": given[c["id"]].get("evidencia", []), "ausente": given[c["id"]].get("ausente", False)}
                for c in rubric["criterios"]]
    score, verdict = derive(rubric, {c["id"]: c["nivel"] for c in criteria})
    answers = {p["id"]: p for p in draft.get("plan", [])}
    return {
        "ronda": number, "fecha": datetime.date.today().isoformat(), "rubrica": rubric["id"],
        "idioma": language.run_lang(run), "puntaje": score, "veredicto": verdict, "huella": fingerprint(run),
        "criterios": criteria,
        **{key: draft[key] for key in ("resumen", "fortalezas", "debilidades", "preguntas", "errores", "confianza")},
        "revisiones": draft.get("revisiones", []),
        "seguimiento": draft.get("seguimiento", []),
        "plan": [{**answers[i["id"]], "texto": i["texto"]} for i in plan_items(run)],
    }


# --- Commands -------------------------------------------------------------------

def _fresh_style(run: Path) -> tuple[dict | None, str | None]:
    """The style report, only when it covers the document and no section changed after it; else why not."""
    path = run / STYLE_REPORT
    if not path.is_file():
        return None, "No hay reporte de estilo de esta corrida."
    written = path.stat().st_mtime
    if any(p.stat().st_mtime > written for p in (run / SECTIONS_DIR).glob("*.tex")):
        return None, "El reporte de estilo es anterior al último cambio de las secciones."
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None, "El reporte de estilo no se puede leer."
    if not isinstance(data, dict) or data.get("alcance") not in (None, "documento"):
        return None, "El reporte de estilo cubre solo una parte del documento."
    return {"indice": data.get("indice"), "veredicto": data.get("veredicto"), "secciones": data.get("secciones", []),
            "hallazgos": len(data.get("hallazgos") or []),
            "aviso": "Solo contexto: no cambia el veredicto del juez."}, None


def _run_check_run(run: Path) -> dict:
    try:
        report = check_run.run_checks(run, final=False)
    except Exception as exc:  # the judge must not die because a sibling check failed
        return {"error": f"check_run falló: {exc}", "hallazgos": []}
    return {"errores": report.errors(), "avisos": len(report.findings) - report.errors(), "hallazgos": report.findings}


def plan_report(run: Path) -> dict:
    items = plan_items(run)
    report = {"items": items}
    if not items:
        report["aviso"] = "No hay plan aprobado en disco: la comparación queda vacía."
    return report


def carried_over(record: dict | None) -> list[dict]:
    """Revisions the last round still found open, with the action the round before had asked for."""
    rounds = record["rondas"] if record else []
    if len(rounds) < 2:
        return []
    asked = {r["id"]: r for r in rounds[-2].get("revisiones") or []}
    return [{"ronda": rounds[-2]["ronda"], "id": s["id"], "veredicto": s["veredicto"], "evidencia": s.get("evidencia"),
             "accion": asked.get(s["id"], {}).get("accion"), "seccion": asked.get(s["id"], {}).get("seccion")}
            for s in rounds[-1].get("seguimiento") or [] if s.get("veredicto") in STILL_OPEN]


def _decisions_notice(run: Path) -> str | None:
    path = run / STATE_FILE
    if path.is_file() and path.read_text(encoding="utf-8", errors="replace").strip():
        return None
    return (f"{STATE_FILE.as_posix()} no existe o está vacío: las decisiones del operador no llegan al juez. "
            "El dispatcher las anota ahí antes de despacharlo.")


def cmd_preparar(run: Path, as_json: bool) -> int:
    flujo, modalidad = flow_of(run)
    rubric = load_rubric(run)
    present = {p.stem for p in (run / SECTIONS_DIR).glob("*.tex")}
    expected = expected_sections(flujo, modalidad, present)
    record = load_record(run)
    previous = record["rondas"][-1] if record else None
    style, style_reason = _fresh_style(run)
    data = {
        "schema": CHECKS_SCHEMA, "fecha": datetime.date.today().isoformat(), "flujo": flujo, "modalidad": modalidad,
        "idioma": language.run_lang(run), "rubrica": rubric,
        "check_run": _run_check_run(run),
        "tesis_check": tesis.findings(run) if flujo == "tesis" else None,
        "estilo": style, "estilo_motivo": style_reason,
        "secciones": {"esperadas": expected, "presentes": sorted(present),
                      "faltantes": [n for n in expected if n not in present]},
        "ronda_siguiente": previous["ronda"] + 1 if previous else 1,
        # Sin niveles ni puntaje: la ronda nueva se califica sola.
        "ronda_anterior": {k: v for k, v in previous.items() if k not in ("criterios", "puntaje", "veredicto")}
        if previous else None,
        "revisiones_abiertas": previous["revisiones"] if previous else [],
        "arrastre": carried_over(record),
        "decisiones_aviso": _decisions_notice(run),
        "plan": plan_report(run),
    }
    write_atomic(run / CHECKS_FILE, data)
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(f"Juez final: rúbrica {rubric['id']}, ronda {data['ronda_siguiente']}; "
              f"{len(data['secciones']['faltantes'])} secciones faltantes, {len(data['plan']['items'])} puntos del plan. "
              f"Verificaciones: {CHECKS_FILE.as_posix()}")
        if data["decisiones_aviso"]:
            print(f"Aviso: {data['decisiones_aviso']}")
    return 0


def cmd_plan(run: Path, as_json: bool) -> int:
    report = plan_report(run)
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    print(report.get("aviso") or "\n".join(f"{i['id']}: {i['texto']}" for i in report["items"]))
    return 0


def _report_errors(label: str, errors: list[str], as_json: bool) -> int:
    if as_json:
        print(json.dumps({"ok": False, "errores": errors}, ensure_ascii=False, indent=2))
    print(f"Juez final: {label} no es válido ({len(errors)} errores):", file=sys.stderr)
    for error in errors:
        print(f"  - {error}", file=sys.stderr)
    return 1


def cmd_validar(run: Path, draft: Path | None, as_json: bool) -> int:
    if draft is not None:
        label = f"el borrador {draft.name}"
        errors = validate_draft(run, _read_json(draft, "el borrador"))
    else:
        label = f"el registro {RECORD_FILE.name}"
        errors = validate_record(_read_json(run / RECORD_FILE, f"el registro {RECORD_FILE.name}"))
    if errors:
        return _report_errors(label, errors, as_json)
    print(json.dumps({"ok": True, "errores": []}) if as_json else f"Juez final: {label} es válido.")
    return 0


def cmd_registrar(run: Path, draft: Path | None, as_json: bool) -> int:
    flow_of(run)
    source = draft if draft is not None else run / DRAFT_FILE
    data = _read_json(source, f"el borrador {source.name}")
    record = load_record(run)
    previous = record["rondas"][-1] if record else None
    errors = validate_draft(run, data, previous)
    if errors:
        return _report_errors(f"el borrador {source.name}", errors, as_json)
    rounds = record["rondas"] if record else []
    new = build_round(run, data, len(rounds) + 1)
    write_atomic(run / RECORD_FILE, {"schema": SCHEMA, "rubrica": new["rubrica"], "rondas": rounds + [new]})
    try:
        source.unlink()
    except OSError:
        pass
    if as_json:
        print(json.dumps({"ok": True, "ronda": new["ronda"], "puntaje": new["puntaje"],
                          "veredicto": new["veredicto"], "archivo": RECORD_FILE.as_posix()},
                         ensure_ascii=False, indent=2))
    else:
        print(f"Juez final, ronda {new['ronda']}: {new['puntaje']}/100, {new['veredicto']}. "
              f"Registro: {RECORD_FILE.as_posix()}")
    return 0


def cmd_estado(run: Path, as_json: bool) -> int:
    last = _last_round(run)
    if last is None:
        print(json.dumps({"disponible": False}) if as_json else "Juez final: todavía no hay rondas registradas.")
        return 0
    current = last["huella"] == fingerprint(run)
    if as_json:
        print(json.dumps({"disponible": True, "vigente": current, **last}, ensure_ascii=False, indent=2))
    else:
        print(f"Juez final, ronda {last['ronda']} ({last['fecha']}): {last['puntaje']}/100, {last['veredicto']}."
              + ("" if current else " El manuscrito cambió desde esta ronda."))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("comando", choices=("preparar", "plan", "validar", "registrar", "estado"))
    parser.add_argument("run_root", help="carpeta de la corrida (proposals/<run-id>)")
    parser.add_argument("--borrador", help="ruta del borrador (por defecto artefactos/juez/final_borrador.json)")
    parser.add_argument("--json", action="store_true", help="salida en JSON")
    args = parser.parse_args(argv)
    run = Path(args.run_root).resolve()
    try:
        if not run.is_dir():
            raise JuezFinalError(f"No existe la corrida {run}.")
        draft = Path(args.borrador).resolve() if args.borrador else None
        if args.comando == "preparar":
            return cmd_preparar(run, args.json)
        if args.comando == "plan":
            return cmd_plan(run, args.json)
        if args.comando == "validar":
            return cmd_validar(run, draft, args.json)
        if args.comando == "registrar":
            return cmd_registrar(run, draft, args.json)
        return cmd_estado(run, args.json)
    except (JuezFinalError, tesis.TesisError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

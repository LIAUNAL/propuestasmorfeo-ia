#!/usr/bin/env python3
"""External jury evaluations: read them, record quoted observations and seed the improvement plan.

Each juror's report goes in `insumos/evaluaciones/ronda-N/<jurado>/` (PDF,
DOCX, TEX, MD or TXT; the folder name is the juror id). `extraer` reads every
juror once, with the document reader of `scripts/reconstruccion.py`. The
insumos-observador agent (`MODE=evaluaciones`) splits each report into
observations from `paquete.json`, and `registrar` accepts them only when each
one quotes its own juror verbatim, names sections of the proposal type (the
type agreed for a rebuilt draft or, without one, the type of the project flow)
and carries an action, praise excepted. `plan` turns every observation into an
item of `scripts/plan_mejora.py` with the source `jurado:<id>`, so the response
letter answers every point. Standard library only.

Usage:
  python3 scripts/evaluaciones.py extraer   [RUN_ROOT] [--ronda N]
  python3 scripts/evaluaciones.py paquete   [RUN_ROOT] [--ronda N]
  python3 scripts/evaluaciones.py verificar [RUN_ROOT] [--ronda N] [--archivo PATH]
  python3 scripts/evaluaciones.py registrar [RUN_ROOT] [--ronda N]
  python3 scripts/evaluaciones.py plan      [RUN_ROOT] [--ronda N]
  python3 scripts/evaluaciones.py estado    [RUN_ROOT]

Without --ronda, the latest `ronda-N` folder. Files, under
RUN_ROOT/artefactos/evaluaciones/ronda-N/:
  <jurado>.txt                  the text of each juror
  indice.json                   jurors, files and hashes (morfeo.evaluaciones-indice/v1)
  paquete.json                  what the agent reads
  observaciones_borrador.json   written by the agent; removed once recorded
  observaciones.json            the verified observations (morfeo.evaluaciones/v1)

Output is JSON on stdout. Exit codes: 0 done; 1 refused by a rule or invalid
observations ({"ok": false, "code", "message"} or the list of "problemas"); 2
missing input or a missing tool.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ZONE = Path("insumos") / "evaluaciones"
OUT_DIR = Path("artefactos") / "evaluaciones"
ROUND_RE = re.compile(r"^ronda-(\d+)$")
JUROR_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
TIPOS = ("fondo", "forma", "pregunta", "elogio")
TONOS = ("aprobacion", "constructivo")
PRIORITY = {"fondo": "alta", "pregunta": "media", "forma": "baja", "elogio": "baja"}
TOP_KEYS = ("schema", "ronda", "indice_sha256", "jurados", "fecha")
JUROR_KEYS = ("id", "tratamiento", "tono", "sintesis", "observaciones")
OBS_KEYS = ("id", "tipo", "cita", "resumen", "secciones", "accion")
LIMITS = {"tratamiento": (2, 120), "sintesis": (10, 1500), "resumen": (10, 1000), "accion": (10, 2000)}


def _load_script(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


REC = _load_script("reconstruccion")
Refused = REC.Refused
_write_json = REC._write_json
_read_json = REC._read_json


def _now() -> str:
    return datetime.datetime.now().isoformat(timespec="seconds")


def _rounds(run: Path) -> dict[int, Path]:
    zone = run / ZONE
    found = {}
    for folder in zone.iterdir() if zone.is_dir() else []:
        match = ROUND_RE.match(folder.name)
        if folder.is_dir() and match:
            found[int(match.group(1))] = folder
    return found


def _round(run: Path, ronda: int | None, from_artifacts: bool = False) -> int:
    if from_artifacts:
        numbers = [int(m.group(1)) for p in (run / OUT_DIR).glob("ronda-*")
                   if (m := ROUND_RE.match(p.name)) and (p / "indice.json").is_file()]
    else:
        numbers = list(_rounds(run))
    if ronda is not None:
        if ronda not in numbers:
            raise Refused("RONDA_DESCONOCIDA", f"no hay una ronda {ronda}.", 2)
        return ronda
    if not numbers:
        if from_artifacts:
            raise Refused("SIN_EXTRAER", "corre evaluaciones.py extraer primero.", 2)
        raise Refused("SIN_EVALUACIONES", f"no hay evaluaciones: deja cada concepto en {ZONE}/ronda-1/<jurado>/.", 2)
    return max(numbers)


def _out(run: Path, ronda: int) -> Path:
    return run / OUT_DIR / f"ronda-{ronda}"


def extract(run: Path, ronda: int | None) -> dict:
    ronda = _round(run, ronda)
    folder = _rounds(run)[ronda]
    loose = sorted(p.name for p in folder.iterdir() if p.is_file() and not p.name.startswith("."))
    if loose:
        raise Refused("JURADO_SIN_CARPETA", f"{', '.join(loose)} está suelto en ronda-{ronda}/: cada concepto va en "
                                            "la carpeta de su jurado (ronda-N/<jurado>/).")
    jurors = []
    for juror in sorted(p for p in folder.iterdir() if p.is_dir() and not p.name.startswith(".")):
        if not JUROR_RE.match(juror.name):
            raise Refused("JURADO_INVALIDO", f"carpeta {juror.name!r}: usa letras, números, punto, guion o guion bajo, "
                                             "sin espacios (por ejemplo evaluador-1).")
        files = sorted(p for p in juror.rglob("*") if p.is_file() and not p.name.startswith("."))
        if not files:
            continue
        parts, archivos = [], []
        for path in files:
            text, formato, _ = REC.read_document(path, "el concepto de un jurado")
            parts.append(text.strip())
            archivos.append({"archivo": path.relative_to(run).as_posix(), "formato": formato,
                             "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        jurors.append({"id": juror.name, "archivos": archivos, "texto": "\n\n".join(parts) + "\n"})
    if not jurors:
        raise Refused("SIN_EVALUACIONES", f"ronda-{ronda}/ no tiene conceptos de ningún jurado.", 2)
    out = _out(run, ronda)
    out.mkdir(parents=True, exist_ok=True)
    for juror in jurors:
        (out / f"{juror['id']}.txt").write_text(juror["texto"], encoding="utf-8")
    digest = hashlib.sha256("\0".join(f"{j['id']}\0{j['texto']}" for j in jurors).encode("utf-8")).hexdigest()
    index = {"schema": "morfeo.evaluaciones-indice/v1", "ronda": ronda, "sha256": digest, "fecha": _now(),
             "jurados": [{"id": j["id"], "archivos": j["archivos"], "palabras": len(j["texto"].split())}
                         for j in jurors]}
    _write_json(out / "indice.json", index)
    return {"ok": True, "ronda": ronda, "jurados": [j["id"] for j in jurors], "sha256": digest}


def _index(run: Path, ronda: int) -> tuple[dict, dict[str, str]]:
    out = _out(run, ronda)
    index = _read_json(out / "indice.json", "SIN_EXTRAER", "el índice de evaluaciones (corre evaluaciones.py extraer)")
    texts = {}
    for juror in index["jurados"]:
        try:
            texts[juror["id"]] = (out / f"{juror['id']}.txt").read_text(encoding="utf-8")
        except OSError:
            raise Refused("SIN_EXTRAER", f"falta el texto de {juror['id']} (corre evaluaciones.py extraer).", 2) from None
    return index, texts


def package(run: Path, ronda: int | None) -> dict:
    ronda = _round(run, ronda, from_artifacts=True)
    index, texts = _index(run, ronda)
    tipo = REC.current_type(run)
    data = {"schema": "morfeo.paquete-evaluaciones/v1", "ronda": ronda, "indice_sha256": index["sha256"],
            "tipo": tipo["id"], "secciones": [s["seccion"] for s in REC.expected_sections(run, tipo)],
            "tipos_observacion": list(TIPOS), "tonos": list(TONOS),
            "jurados": [{"id": j, "texto": t} for j, t in texts.items()],
            "salida": (OUT_DIR / f"ronda-{ronda}" / "observaciones_borrador.json").as_posix()}
    _write_json(_out(run, ronda) / "paquete.json", data)
    return {"ok": True, "ronda": ronda, "tipo": tipo["id"], "jurados": list(texts)}


def _problem(problems: list, code: str, where: str, message: str) -> None:
    problems.append({"codigo": code, "donde": where, "mensaje": message})


def _text(problems: list, where: str, value, key: str) -> None:
    low, high = LIMITS[key]
    if not isinstance(value, str) or not low <= len(value.strip()) <= high:
        _problem(problems, "TEXTO_INVALIDO", where, f"texto de {low} a {high} caracteres.")


def validate(run: Path, ronda: int, data) -> list[dict]:
    """Problems of the agent's observations; an empty list means they can be recorded."""
    index, texts = _index(run, ronda)
    sections = {s["seccion"] for s in REC.expected_sections(run, REC.current_type(run))}
    check_quotes = REC._quotes_module().check_quotes
    problems: list[dict] = []
    if not isinstance(data, dict):
        _problem(problems, "ESQUEMA_INVALIDO", "raíz", "las observaciones son un objeto JSON.")
        return problems
    for key in set(data) - set(TOP_KEYS):
        _problem(problems, "CAMPO_DESCONOCIDO", key, "campo desconocido.")
    if data.get("schema") != "morfeo.evaluaciones/v1":
        _problem(problems, "ESQUEMA_INVALIDO", "schema", "debe ser morfeo.evaluaciones/v1.")
    if data.get("ronda") != ronda:
        _problem(problems, "RONDA_DISTINTA", "ronda", f"las observaciones son de la ronda {ronda}.")
    if data.get("indice_sha256") != index["sha256"]:
        _problem(problems, "OBSERVACIONES_DESACTUALIZADAS", "indice_sha256",
                 "los conceptos cambiaron desde el paquete; rehaz las observaciones sobre el paquete vigente.")
        return problems
    jurors = data.get("jurados") if isinstance(data.get("jurados"), list) else []
    seen = set()
    for j, juror in enumerate(jurors):
        where = f"jurados[{j}]"
        if not isinstance(juror, dict):
            _problem(problems, "ESQUEMA_INVALIDO", where, "cada jurado es un objeto.")
            continue
        juror_id = juror.get("id")
        if juror_id not in texts:
            _problem(problems, "JURADO_DESCONOCIDO", where, f"{juror_id!r} no es una carpeta de la ronda {ronda}.")
            continue
        if juror_id in seen:
            _problem(problems, "JURADO_DUPLICADO", where, f"{juror_id} aparece dos veces.")
        seen.add(juror_id)
        for key in set(juror) - set(JUROR_KEYS):
            _problem(problems, "CAMPO_DESCONOCIDO", f"{where}.{key}", "campo desconocido.")
        _text(problems, f"{where}.tratamiento", juror.get("tratamiento"), "tratamiento")
        _text(problems, f"{where}.sintesis", juror.get("sintesis"), "sintesis")
        if juror.get("tono") not in TONOS:
            _problem(problems, "TONO_INVALIDO", f"{where}.tono", f"usa {', '.join(TONOS)}.")
        items = juror.get("observaciones")
        if not isinstance(items, list) or not items:
            _problem(problems, "SIN_OBSERVACIONES", where, "cada jurado tiene al menos una observación.")
            continue
        quotes = []
        for n, obs in enumerate(items, 1):
            at = f"{where}.observaciones[{n - 1}]"
            if not isinstance(obs, dict):
                _problem(problems, "ESQUEMA_INVALIDO", at, "cada observación es un objeto.")
                continue
            for key in set(obs) - set(OBS_KEYS):
                _problem(problems, "CAMPO_DESCONOCIDO", f"{at}.{key}", "campo desconocido.")
            if obs.get("id") != f"{juror_id}-{n}":
                _problem(problems, "ID_INVALIDO", f"{at}.id", f"debe ser {juror_id}-{n}, en orden.")
            if obs.get("tipo") not in TIPOS:
                _problem(problems, "TIPO_INVALIDO", f"{at}.tipo", f"usa {', '.join(TIPOS)}.")
            _text(problems, f"{at}.resumen", obs.get("resumen"), "resumen")
            if obs.get("accion") is None:
                if obs.get("tipo") != "elogio":
                    _problem(problems, "ACCION_REQUERIDA", f"{at}.accion", "solo un elogio va sin acción.")
            else:
                _text(problems, f"{at}.accion", obs["accion"], "accion")
            secciones = obs.get("secciones")
            if not isinstance(secciones, list):
                _problem(problems, "SECCION_DESCONOCIDA", f"{at}.secciones", "una lista, vacía si es general.")
            else:
                for name in secciones:
                    if name not in sections:
                        _problem(problems, "SECCION_DESCONOCIDA", f"{at}.secciones",
                                 f"{name!r} no es una sección del tipo.")
            if isinstance(obs.get("cita"), str) and obs["cita"].strip():
                quotes.append((f"{at}.cita", obs["cita"]))
            else:
                _problem(problems, "CITA_REQUERIDA", f"{at}.cita", "cada observación cita a su jurado.")
        for found in check_quotes([q for _, q in quotes], texts[juror_id], latex=False):
            _problem(problems, found["codigo"], quotes[found["indice"]][0],
                     f"la cita no aparece textual en el concepto de {juror_id}: {found['cita'][:120]!r}.")
    for juror_id in texts:
        if juror_id not in seen:
            _problem(problems, "JURADO_FALTANTE", juror_id, "cada jurado de la ronda tiene sus observaciones.")
    return problems


def verify(run: Path, ronda: int | None, chosen: Path | None) -> dict:
    ronda = _round(run, ronda, from_artifacts=True)
    out = _out(run, ronda)
    path = chosen or next((p for p in (out / "observaciones_borrador.json", out / "observaciones.json")
                           if p.is_file()), None)
    if path is None or not path.is_file():
        raise Refused("OBSERVACIONES_AUSENTES", f"el agente escribe {out.relative_to(run) / 'observaciones_borrador.json'}.", 2)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {"ok": False, "archivo": path.name, "problemas": [{"codigo": "JSON_INVALIDO", "donde": path.name,
                                                                  "mensaje": str(exc)}]}
    problems = validate(run, ronda, data)
    return {"ok": not problems, "archivo": path.name, "problemas": problems}


def record(run: Path, ronda: int | None) -> dict:
    ronda = _round(run, ronda, from_artifacts=True)
    draft = _out(run, ronda) / "observaciones_borrador.json"
    if not draft.is_file():
        raise Refused("OBSERVACIONES_AUSENTES", f"el agente no escribió {draft.relative_to(run)}.", 2)
    result = verify(run, ronda, draft)
    if not result["ok"]:
        return result
    data = json.loads(draft.read_text(encoding="utf-8"))
    data["fecha"] = _now()
    _write_json(_out(run, ronda) / "observaciones.json", data)
    draft.unlink()
    return {"ok": True, "ronda": ronda, "problemas": [],
            "observaciones": {j["id"]: len(j["observaciones"]) for j in data["jurados"]}}


def plan_items(run: Path, ronda: int) -> list[dict]:
    index, _ = _index(run, ronda)
    data = _read_json(_out(run, ronda) / "observaciones.json", "OBSERVACIONES_AUSENTES",
                      "las observaciones registradas (corre evaluaciones.py registrar)")
    if data.get("indice_sha256") != index["sha256"]:
        raise Refused("OBSERVACIONES_DESACTUALIZADAS", "los conceptos cambiaron desde que se registraron las "
                                                       "observaciones; rehazlas sobre el paquete vigente.")
    sections = {s["seccion"]: s for s in REC.expected_sections(run, REC.current_type(run))}
    items = []
    for juror in data["jurados"]:
        for obs in juror["observaciones"]:
            first = sections.get(obs["secciones"][0]) if obs["secciones"] else None
            text = obs["accion"] if obs["accion"] else f"Agradecer la observación: {obs['resumen']}"
            items.append({"fuente": f"jurado:{obs['id']}", "texto": text,
                          "unidad": first["unidad"] if first else None, "agente": first["agente"] if first else None,
                          "secciones": obs["secciones"], "prioridad": PRIORITY[obs["tipo"]]})
    return items


def seed_plan(run: Path, ronda: int | None) -> dict:
    ronda = _round(run, ronda, from_artifacts=True)
    items = plan_items(run, ronda)
    batch = _out(run, ronda) / "plan_semilla.json"
    batch.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    plan = _load_script("plan_mejora")
    try:
        result = plan.import_items(run, batch)
    except plan.Refused as refusal:
        raise Refused(refusal.code, refusal.message, refusal.exit_code) from None
    finally:
        batch.unlink(missing_ok=True)
    return {"ok": True, "ronda": ronda, "agregados": len(result["agregados"]),
            "duplicados": len(result["duplicados"]), "plan": (Path("artefactos") / "mejora" / "plan.json").as_posix()}


def status(run: Path) -> dict:
    rounds = []
    for folder in sorted((run / OUT_DIR).glob("ronda-*")):
        if not (folder / "indice.json").is_file():
            continue
        index = json.loads((folder / "indice.json").read_text(encoding="utf-8"))
        entry = {"ronda": index.get("ronda"), "jurados": [j["id"] for j in index.get("jurados", [])],
                 "observaciones": None}
        if (folder / "observaciones.json").is_file():
            data = json.loads((folder / "observaciones.json").read_text(encoding="utf-8"))
            entry["observaciones"] = {"vigentes": data.get("indice_sha256") == index.get("sha256"),
                                      "por_jurado": {j["id"]: len(j["observaciones"]) for j in data.get("jurados", [])}}
        rounds.append(entry)
    return {"ok": True, "rondas_en_insumos": sorted(_rounds(run)), "rondas": rounds}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    verbs = parser.add_subparsers(dest="verb", required=True)
    for name in ("extraer", "paquete", "verificar", "registrar", "plan", "estado"):
        sub = verbs.add_parser(name)
        sub.add_argument("run_root", nargs="?", metavar="RUN_ROOT")
        if name != "estado":
            sub.add_argument("--ronda", type=int)
        if name == "verificar":
            sub.add_argument("--archivo", type=Path)
    args = parser.parse_args(argv)
    try:
        run = Path(args.run_root) if args.run_root else REC._active_run()
        if not run.is_dir():
            raise Refused("CORRIDA_AUSENTE", f"no existe la corrida {run}.", 2)
        if args.verb == "extraer":
            result = extract(run, args.ronda)
        elif args.verb == "paquete":
            result = package(run, args.ronda)
        elif args.verb == "verificar":
            result = verify(run, args.ronda, args.archivo)
        elif args.verb == "registrar":
            result = record(run, args.ronda)
        elif args.verb == "plan":
            result = seed_plan(run, args.ronda)
        else:
            result = status(run)
    except Refused as refusal:
        print(json.dumps({"ok": False, "code": refusal.code, "message": refusal.message}, ensure_ascii=False))
        return refusal.exit_code
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())

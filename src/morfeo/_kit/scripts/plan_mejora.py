#!/usr/bin/env python3
"""Improvement plan of a run: items with provenance, approval with a manuscript copy, answers per item.

One plan gathers what the judge, the external juries and the gaps of a base
draft ask for. Every item keeps its source (`juez:<etapa>`, `jurado:<obs>`,
`borrador:<seccion>` or `operador`), the pipeline unit that will apply it, the
agent and the sections it touches. Approving the plan freezes it and copies
`redaccion/` (main.tex, refs.bib, sections/) with the sha256 of each file, so
the files changed while applying it can be listed per item. Closing an item
(`aplicado`, `aplazado` or `descartado`) needs a written answer, which is the
body of the response letter; an applied item also names with `--ver "4.2.3: what
to see there"` the numbered sections where the change can be seen, which the
letter lists, and can quote (`--cita`) the new text, checked verbatim against the
manuscript, as evidence that it was written. `lote` orders the open items of an approved plan by pipeline unit, so
they are applied in the order the pipeline writes the sections. Nothing is deleted: a discarded item stays with
its answer, and every change is kept in the item's `historial`. Standard
library only, like the rest of Morfeo's scripts; this is the deterministic
half the agents and the dashboard call, never a gate by itself.

Usage:
  python3 scripts/plan_mejora.py agregar     [RUN_ROOT] --fuente F --texto T [--unidad U] [--agente A]
                                             [--seccion S ...] [--prioridad alta|media|baja]
  python3 scripts/plan_mejora.py importar    [RUN_ROOT] --archivo ITEMS.json
  python3 scripts/plan_mejora.py editar      [RUN_ROOT] ID [--texto T] [--unidad U] [--agente A]
                                             [--seccion S ...] [--prioridad P]
  python3 scripts/plan_mejora.py resolver    [RUN_ROOT] ID --estado aplicado|aplazado|descartado --respuesta R
                                             [--ver "SECCION: QUE SE VE" ...] [--cita TEXTO ...]
  python3 scripts/plan_mejora.py lote        [RUN_ROOT]
  python3 scripts/plan_mejora.py aprobar     [RUN_ROOT]
  python3 scripts/plan_mejora.py nueva-ronda [RUN_ROOT]
  python3 scripts/plan_mejora.py estado      [RUN_ROOT]
  python3 scripts/plan_mejora.py cambios     [RUN_ROOT] [--iteracion N]

RUN_ROOT defaults to the run named in proposals/.current-run. Files, under
RUN_ROOT/artefactos/mejora/: plan.json (morfeo.plan-mejora/v1),
planes/ronda-NN.json (each approved plan when a new round starts) and
iteraciones/NN/ (manifest.json and the copy of redaccion/).

Rules: `agregar` is idempotent on (source, text); items are added and edited
only before the approval; `aplicado` and `aplazado` wait for the approval,
`descartado` does not; `nueva-ronda` archives the approved plan and carries the
open and deferred items. The pipeline units are those of the step tables
(.claude/commands/_propuesta-steps.md and _tesis-steps.md).

Output is JSON on stdout. Exit codes: 0 done; 1 refused by a rule, printed as
{"ok": false, "code", "message"}; 2 missing or unreadable input, same shape.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

SCHEMA = "morfeo.plan-mejora/v1"
MEJORA_DIR = Path("artefactos") / "mejora"
STEP_TABLES = (Path(".claude") / "commands" / "_propuesta-steps.md",
               Path(".claude") / "commands" / "_tesis-steps.md")
PROJECT_ROOT = Path(__file__).resolve().parent.parent

AGENTES = ("redactor", "investigador", "presupuestador", "disenador-tikz", "bibliografo-propuesta",
           "grant-flow-auditor", "usuario")
PRIORIDADES = ("alta", "media", "baja")
ESTADOS = ("abierto", "aplicado", "aplazado", "descartado")
CERRADOS = ESTADOS[1:]
TEXTO = (10, 2000)
RESPUESTA = 4000
VER_RE = re.compile(r"(\d+(?:\.\d+)*|[A-Z](?:\.\d+)*)(?:\s*:\s*(.{1,200}))?")

FUENTE_RE = re.compile(r"^(?:juez:[a-z0-9_-]+|jurado:[A-Za-z0-9_.-]+|borrador:[A-Za-z0-9_.-]+|operador)$")
SECCION_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
UNIT_ROW_RE = re.compile(r"^\| `(fase[0-9a-z_]+)` \|", re.M)
UNIT_RE = re.compile(r"^fase[0-9a-z_]+$")
ITEM_KEYS = ("fuente", "texto", "unidad", "agente", "secciones", "prioridad")


class Refused(Exception):
    def __init__(self, code: str, message: str, exit_code: int = 1) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message
        self.exit_code = exit_code


def _now() -> str:
    return datetime.datetime.now().isoformat(timespec="seconds")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _key(text: str) -> str:
    return " ".join(text.split()).casefold()


# --- Files ---------------------------------------------------------------------

def _paths(run: Path) -> dict[str, Path]:
    base = run / MEJORA_DIR
    return {"base": base, "plan": base / "plan.json", "planes": base / "planes", "iteraciones": base / "iteraciones"}


def _empty_plan() -> dict:
    return {"schema": SCHEMA, "ronda": 1, "estado": "borrador", "aprobado": None, "siguiente": 1, "items": []}


def _load(run: Path) -> dict:
    path = _paths(run)["plan"]
    if not path.exists():
        return _empty_plan()
    try:
        plan = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Refused("PLAN_ILEGIBLE", f"{path} no es un JSON legible: {exc}", 2) from None
    if not isinstance(plan, dict) or plan.get("schema") != SCHEMA or not isinstance(plan.get("items"), list):
        raise Refused("PLAN_ILEGIBLE", f"{path} no tiene el esquema {SCHEMA}; no se sobrescribe.", 2)
    return plan


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        os.replace(temp, path)
    except BaseException:
        Path(temp).unlink(missing_ok=True)
        raise


def _save(run: Path, plan: dict) -> None:
    _write_json(_paths(run)["plan"], plan)


# --- Validation ----------------------------------------------------------------

def unit_order() -> list[str] | None:
    """Unit ids in the order of the step tables, or None when no table is installed."""
    units: list[str] = []
    found = False
    for table in STEP_TABLES:
        path = PROJECT_ROOT / table
        if path.is_file():
            found = True
            units += [u for u in UNIT_ROW_RE.findall(path.read_text(encoding="utf-8")) if u not in units]
    return units if found else None


def known_units() -> set[str] | None:
    """Unit ids of the step tables, or None when no table is installed (any `fase…` id is then accepted)."""
    order = unit_order()
    return set(order) if order is not None else None


def _check_fields(fields: dict, units: set[str] | None, partial: bool = False) -> dict:
    """Normalized copy of `fields`; raises Refused with the code of the first problem."""
    clean: dict = {}
    if not partial or "fuente" in fields:
        fuente = fields.get("fuente")
        if not isinstance(fuente, str) or not FUENTE_RE.match(fuente):
            raise Refused("FUENTE_INVALIDA", f"fuente {fuente!r}: usa juez:<etapa>, jurado:<observación>, "
                                             "borrador:<sección> u operador.")
        clean["fuente"] = fuente
    if not partial or "texto" in fields:
        texto = fields.get("texto")
        if not isinstance(texto, str) or not TEXTO[0] <= len(texto.strip()) <= TEXTO[1]:
            raise Refused("TEXTO_INVALIDO", f"el texto lleva entre {TEXTO[0]} y {TEXTO[1]} caracteres.")
        clean["texto"] = " ".join(texto.split())
    if not partial or fields.get("unidad") is not None:
        unidad = fields.get("unidad")
        if unidad is not None and (not isinstance(unidad, str) or not UNIT_RE.match(unidad)
                                   or (units is not None and unidad not in units)):
            raise Refused("UNIDAD_DESCONOCIDA", f"unidad {unidad!r}: no está en las tablas de pasos.")
        clean["unidad"] = unidad
    if not partial or fields.get("agente") is not None:
        agente = fields.get("agente")
        if agente is not None and agente not in AGENTES:
            raise Refused("AGENTE_DESCONOCIDO", f"agente {agente!r}: usa {', '.join(AGENTES)}.")
        clean["agente"] = agente
    if not partial or fields.get("secciones") is not None:
        secciones = fields.get("secciones") or []
        if not isinstance(secciones, list) or not all(isinstance(s, str) and SECCION_RE.match(s) for s in secciones):
            raise Refused("SECCION_INVALIDA", f"secciones {secciones!r}: nombres de archivo sin extensión.")
        clean["secciones"] = list(dict.fromkeys(secciones))
    if not partial or fields.get("prioridad") is not None:
        prioridad = fields.get("prioridad") or "media"
        if prioridad not in PRIORIDADES:
            raise Refused("PRIORIDAD_INVALIDA", f"prioridad {prioridad!r}: usa {', '.join(PRIORIDADES)}.")
        clean["prioridad"] = prioridad
    unknown = sorted(set(fields) - set(ITEM_KEYS))
    if unknown:
        raise Refused("CAMPO_DESCONOCIDO", f"campos desconocidos: {', '.join(unknown)}.")
    return clean


def _require_draft(plan: dict) -> None:
    if plan["estado"] == "aprobado":
        raise Refused("PLAN_APROBADO", f"el plan de la ronda {plan['ronda']} ya está aprobado; "
                                       "abre una ronda nueva para cambiarlo.")


def _find(plan: dict, item_id: str) -> dict:
    for item in plan["items"]:
        if item["id"] == item_id:
            return item
    raise Refused("ITEM_DESCONOCIDO", f"no hay un ítem {item_id!r} en el plan.")


# --- Manuscript copies ------------------------------------------------------------

def manuscript_files(run: Path) -> dict[str, str]:
    """sha256 of each file of the manuscript, keyed by its path relative to redaccion/."""
    red = run / "redaccion"
    files = [red / "main.tex", red / "refs.bib"]
    if (red / "sections").is_dir():
        files += sorted((red / "sections").rglob("*.tex"))
    return {p.relative_to(red).as_posix(): _sha256(p) for p in files if p.is_file()}


def _iterations(run: Path) -> list[dict]:
    root = _paths(run)["iteraciones"]
    found = []
    for folder in sorted(root.glob("[0-9][0-9]")) if root.is_dir() else []:
        try:
            found.append(json.loads((folder / "manifest.json").read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
    return found


def _snapshot(run: Path, plan: dict) -> dict:
    number = len(list(_paths(run)["iteraciones"].glob("[0-9][0-9]"))) + 1 if _paths(run)["iteraciones"].is_dir() else 1
    folder = _paths(run)["iteraciones"] / f"{number:02d}"
    files = manuscript_files(run)
    for relative in files:
        target = folder / "redaccion" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(run / "redaccion" / relative, target)
    manifest = {"iteracion": number, "ronda": plan["ronda"], "fecha": _now(), "archivos": files}
    _write_json(folder / "manifest.json", manifest)
    return manifest


def changes(run: Path, iteration: int | None, plan: dict | None = None) -> dict:
    plan = plan if plan is not None else _load(run)
    available = {m["iteracion"]: m for m in _iterations(run)}
    if iteration is None:
        iteration = (plan.get("aprobado") or {}).get("iteracion") or (max(available) if available else None)
    if iteration is None or iteration not in available:
        raise Refused("SIN_COPIA", "no hay una copia del manuscrito para comparar; se crea al aprobar el plan.")
    before = available[iteration]["archivos"]
    now = manuscript_files(run)
    return {"ok": True, "iteracion": iteration,
            "modificados": sorted(p for p in now if p in before and now[p] != before[p]),
            "nuevos": sorted(p for p in now if p not in before),
            "eliminados": sorted(p for p in before if p not in now)}


# --- Commands ---------------------------------------------------------------------

def _new_item(plan: dict, clean: dict) -> dict:
    item = {"id": f"p{plan['siguiente']}", **{k: clean.get(k) for k in ITEM_KEYS}, "estado": "abierto",
            "respuesta": None, "cambios": [], "ronda": plan["ronda"],
            "historial": [{"fecha": _now(), "accion": "agregado", "detalle": clean["fuente"]}]}
    plan["siguiente"] += 1
    plan["items"].append(item)
    return item


def _duplicate(plan: dict, clean: dict) -> dict | None:
    key = (clean["fuente"], _key(clean["texto"]))
    return next((i for i in plan["items"] if (i["fuente"], _key(i["texto"])) == key), None)


def add(run: Path, fields: dict) -> dict:
    plan = _load(run)
    _require_draft(plan)
    clean = _check_fields(fields, known_units())
    existing = _duplicate(plan, clean)
    if existing:
        return {"ok": True, "duplicado": True, "item": existing}
    item = _new_item(plan, clean)
    _save(run, plan)
    return {"ok": True, "duplicado": False, "item": item}


def import_items(run: Path, path: Path) -> dict:
    try:
        batch = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Refused("ARCHIVO_AUSENTE", f"no existe {path}.", 2) from None
    except (OSError, ValueError) as exc:
        raise Refused("ARCHIVO_ILEGIBLE", f"{path} no es un JSON legible: {exc}", 2) from None
    if not isinstance(batch, list) or not batch:
        raise Refused("ITEM_INVALIDO", f"{path} debe ser una lista no vacía de ítems.")
    plan = _load(run)
    _require_draft(plan)
    units = known_units()
    cleaned = []
    for index, fields in enumerate(batch):
        if not isinstance(fields, dict):
            raise Refused("ITEM_INVALIDO", f"[{index}] cada ítem es un objeto JSON.")
        try:
            cleaned.append(_check_fields(fields, units))
        except Refused as refusal:
            raise Refused("ITEM_INVALIDO", f"[{index}] {refusal.code}: {refusal.message}") from None
    added, repeated = [], []
    for clean in cleaned:
        existing = _duplicate(plan, clean)
        (repeated if existing else added).append(existing or _new_item(plan, clean))
    _save(run, plan)
    return {"ok": True, "agregados": added, "duplicados": [i["id"] for i in repeated]}


def edit(run: Path, item_id: str, fields: dict) -> dict:
    plan = _load(run)
    _require_draft(plan)
    item = _find(plan, item_id)
    given = {k: v for k, v in fields.items() if v is not None}
    if not given:
        raise Refused("NADA_QUE_EDITAR", "indica al menos un campo: --texto, --unidad, --agente, --seccion o --prioridad.")
    clean = _check_fields(given, known_units(), partial=True)
    changed = [f"{k}: {item[k]!r} → {v!r}" for k, v in clean.items() if item.get(k) != v]
    if changed:
        item.update(clean)
        item["historial"].append({"fecha": _now(), "accion": "editado", "detalle": "; ".join(changed)})
        _save(run, plan)
    return {"ok": True, "item": item}


def _quotes_module():
    spec = importlib.util.spec_from_file_location("citas_textuales", Path(__file__).resolve().parent / "citas_textuales.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _check_new_text(run: Path, item: dict, quotes: list[str]) -> list[str]:
    """The quotes, once each appears verbatim in a section of the item (or anywhere in the manuscript)."""
    red = run / "redaccion"
    wanted = set(item.get("secciones") or [])
    files = [red / rel for rel in manuscript_files(run) if not wanted or Path(rel).stem in wanted]
    source = "\n\n".join(p.read_text(encoding="utf-8", errors="replace") for p in files)
    problems = _quotes_module().check_quotes(quotes, source, latex=True)
    if problems:
        first = problems[0]
        raise Refused(first["codigo"], f"la cita {first['cita'][:120]!r} no aparece textual en "
                                       f"{', '.join(sorted(wanted)) or 'el manuscrito'}.")
    return [" ".join(q.split()) for q in quotes]


def _places(values: list[str]) -> list[dict]:
    """`--ver "4.2.3: what to see"` as {"seccion", "que"}; the letter resolves title and page later."""
    places = []
    for value in values:
        match = VER_RE.fullmatch(" ".join(value.split()))
        if not match:
            raise Refused("UBICACION_INVALIDA", f"--ver {value!r}: usa el número impreso de la sección y qué se ve "
                                                "ahí, por ejemplo \"4.2.3: la tabla de mecanismos\".")
        places.append({"seccion": match.group(1), "que": (match.group(2) or "").rstrip(" .")})
    return places


def resolve(run: Path, item_id: str, estado: str, respuesta: str, quotes: list[str] | None = None,
            places: list[str] | None = None) -> dict:
    plan = _load(run)
    item = _find(plan, item_id)
    if estado not in CERRADOS:
        raise Refused("ESTADO_INVALIDO", f"estado {estado!r}: usa {', '.join(CERRADOS)}.")
    respuesta = " ".join((respuesta or "").split())
    if not respuesta:
        raise Refused("RESPUESTA_REQUERIDA", f"cerrar {item_id} como {estado} exige una respuesta escrita; "
                                             "es el texto de la carta de respuesta.")
    if len(respuesta) > RESPUESTA:
        raise Refused("RESPUESTA_LARGA", f"la respuesta pasa de {RESPUESTA} caracteres.")
    if estado != "descartado" and plan["estado"] != "aprobado":
        raise Refused("PLAN_NO_APROBADO", f"{estado} se registra después de aprobar el plan (plan_mejora.py aprobar).")
    if quotes and estado != "aplicado":
        raise Refused("CITA_SIN_CAMBIO", "solo un ítem aplicado cita el texto nuevo del manuscrito.")
    if places and estado != "aplicado":
        raise Refused("UBICACION_SIN_CAMBIO", "solo un ítem aplicado indica dónde ver el cambio.")
    if estado == "aplicado":
        if places:
            item["ubicaciones"] = _places(places)
        if quotes:
            item["citas"] = _check_new_text(run, item, quotes)
        diff = changes(run, None, plan)
        touched = diff["modificados"] + diff["nuevos"]
        wanted = set(item.get("secciones") or [])
        item["cambios"] = [p for p in touched if not wanted or Path(p).stem in wanted]
    previous = item["estado"]
    item.update(estado=estado, respuesta=respuesta)
    item["historial"].append({"fecha": _now(), "accion": estado, "detalle": f"{previous} → {estado}"})
    _save(run, plan)
    return {"ok": True, "item": item}


def batches(run: Path) -> dict:
    """Open items of the approved plan grouped by unit, in pipeline order; unassigned items go last."""
    plan = _load(run)
    if plan["estado"] != "aprobado":
        raise Refused("PLAN_NO_APROBADO", "se aplica un plan aprobado (plan_mejora.py aprobar).")
    order = unit_order() or []
    rank = {unit: i for i, unit in enumerate(order)}
    groups: dict = {}
    for item in plan["items"]:
        if item["estado"] == "abierto":
            groups.setdefault(item.get("unidad"), []).append(item)
    keys = sorted(groups, key=lambda u: (u is None, rank.get(u, len(rank)), u or ""))
    lotes = []
    for unit in keys:
        items = groups[unit]
        lotes.append({"unidad": unit,
                      "agentes": list(dict.fromkeys(i["agente"] for i in items if i.get("agente"))),
                      "secciones": list(dict.fromkeys(s for i in items for s in i.get("secciones") or [])),
                      "items": [{k: i.get(k) for k in ("id", "fuente", "texto", "agente", "secciones", "prioridad")}
                                for i in items]})
    return {"ok": True, "ronda": plan["ronda"], "abiertos": sum(len(g) for g in groups.values()), "lotes": lotes}


def approve(run: Path) -> dict:
    plan = _load(run)
    _require_draft(plan)
    if not any(i["estado"] == "abierto" for i in plan["items"]):
        raise Refused("PLAN_VACIO", "el plan no tiene ítems abiertos; agrega al menos uno antes de aprobarlo.")
    manifest = _snapshot(run, plan)
    plan["estado"] = "aprobado"
    plan["aprobado"] = {"fecha": manifest["fecha"], "iteracion": manifest["iteracion"]}
    _save(run, plan)
    return {"ok": True, "ronda": plan["ronda"], "iteracion": manifest["iteracion"],
            "archivos": len(manifest["archivos"])}


def new_round(run: Path) -> dict:
    plan = _load(run)
    if plan["estado"] != "aprobado":
        raise Refused("PLAN_NO_APROBADO", "una ronda nueva parte de un plan aprobado.")
    _write_json(_paths(run)["planes"] / f"ronda-{plan['ronda']:02d}.json", plan)
    carried = []
    for item in plan["items"]:
        if item["estado"] in ("abierto", "aplazado"):
            item = json.loads(json.dumps(item))
            if item["estado"] == "aplazado":
                item["historial"].append({"fecha": _now(), "accion": "trasladado", "detalle": "aplazado → abierto"})
                item.update(estado="abierto", respuesta=None)
            carried.append(item)
    fresh = _empty_plan()
    fresh.update(ronda=plan["ronda"] + 1, siguiente=plan["siguiente"], items=carried)
    _save(run, fresh)
    return {"ok": True, "ronda": fresh["ronda"], "trasladados": [i["id"] for i in carried]}


def status(run: Path) -> dict:
    plan = _load(run)
    by_state: dict[str, int] = {}
    by_source: dict[str, int] = {}
    for item in plan["items"]:
        by_state[item["estado"]] = by_state.get(item["estado"], 0) + 1
        kind = item["fuente"].split(":", 1)[0]
        by_source[kind] = by_source.get(kind, 0) + 1
    return {"ok": True, "ronda": plan["ronda"], "estado": plan["estado"], "aprobado": plan["aprobado"],
            "por_estado": by_state, "por_fuente": by_source,
            "iteraciones": [{k: m[k] for k in ("iteracion", "ronda", "fecha")} | {"archivos": len(m["archivos"])}
                            for m in _iterations(run)],
            "items": plan["items"]}


# --- CLI ---------------------------------------------------------------------------

def _active_run() -> Path:
    pointer = Path("proposals/.current-run")
    if not pointer.is_file():
        raise Refused("CORRIDA_AUSENTE", "falta RUN_ROOT y no existe proposals/.current-run.", 2)
    return Path("proposals", pointer.read_text(encoding="utf-8").strip())


def _item_fields(args: argparse.Namespace) -> dict:
    return {"fuente": getattr(args, "fuente", None), "texto": args.texto, "unidad": args.unidad,
            "agente": args.agente, "secciones": args.seccion or None, "prioridad": args.prioridad}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    verbs = parser.add_subparsers(dest="verb", required=True)
    for name in ("agregar", "importar", "editar", "resolver", "aprobar", "nueva-ronda", "estado", "cambios", "lote"):
        sub = verbs.add_parser(name)
        sub.add_argument("run_root", nargs="?", metavar="RUN_ROOT")
        if name in ("editar", "resolver"):
            sub.add_argument("item_id", metavar="ID")
        if name in ("agregar", "editar"):
            if name == "agregar":
                sub.add_argument("--fuente", required=True)
            sub.add_argument("--texto", required=name == "agregar")
            sub.add_argument("--unidad")
            sub.add_argument("--agente")
            sub.add_argument("--seccion", action="append")
            sub.add_argument("--prioridad")
        if name == "importar":
            sub.add_argument("--archivo", required=True, type=Path)
        if name == "resolver":
            sub.add_argument("--estado", required=True)
            sub.add_argument("--respuesta", required=True)
            sub.add_argument("--cita", action="append")
            sub.add_argument("--ver", action="append")
        if name == "cambios":
            sub.add_argument("--iteracion", type=int)
    args = parser.parse_args(argv)
    try:
        run = Path(args.run_root) if args.run_root else _active_run()
        if not run.is_dir():
            raise Refused("CORRIDA_AUSENTE", f"no existe la corrida {run}.", 2)
        if args.verb == "agregar":
            result = add(run, _item_fields(args))
        elif args.verb == "importar":
            result = import_items(run, args.archivo)
        elif args.verb == "editar":
            fields = _item_fields(args)
            fields.pop("fuente")
            result = edit(run, args.item_id, fields)
        elif args.verb == "resolver":
            result = resolve(run, args.item_id, args.estado, args.respuesta, args.cita, args.ver)
        elif args.verb == "aprobar":
            result = approve(run)
        elif args.verb == "nueva-ronda":
            result = new_round(run)
        elif args.verb == "cambios":
            result = changes(run, args.iteracion)
        elif args.verb == "lote":
            result = batches(run)
        else:
            result = status(run)
    except Refused as refusal:
        print(json.dumps({"ok": False, "code": refusal.code, "message": refusal.message}, ensure_ascii=False))
        return refusal.exit_code
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

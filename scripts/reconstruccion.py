#!/usr/bin/env python3
"""Deterministic half of rebuilding a proposal from a base draft: text, type and a verified reconstruction.

The base draft (a file of `insumos/draft/`) is read once into plain text. A
lexical score over `scripts/tipos_propuesta.json` suggests the kind of
proposal, one per Morfeo flow: investigación aplicada en IA (`base`), regalías
(`sgr`) or tesis de posgrado (`tesis`). The operator agrees the type; when it
differs from the flow of the project the script says which project to create
and never changes the flow by itself. The investigador agent then writes the
reconstruction (problem tree, objectives, hypotheses and a map of the draft to
the sections of the type) from `paquete.json`, and this script accepts it only
when every element quotes the draft verbatim or its area is named as unclear,
and every section of the type is classified as present, partial or absent.
Nothing is invented on the way. Once juez-avance has judged the draft (stage
`borrador`), `plan` seeds the improvement plan of `scripts/plan_mejora.py`:
one item per absent or partial section, per unclear area and per weakness of
the judge, each with its source, its unit, its agent and its section. Standard library only; a PDF goes through
`pdftotext` (poppler) and a DOCX is read from its XML.

Usage:
  python3 scripts/reconstruccion.py extraer   [RUN_ROOT] [--archivo PATH]
  python3 scripts/reconstruccion.py tipo      [RUN_ROOT]
  python3 scripts/reconstruccion.py acordar   [RUN_ROOT] --tipo base|sgr|tesis
  python3 scripts/reconstruccion.py paquete   [RUN_ROOT]
  python3 scripts/reconstruccion.py verificar [RUN_ROOT] [--archivo PATH]
  python3 scripts/reconstruccion.py registrar [RUN_ROOT]
  python3 scripts/reconstruccion.py plan      [RUN_ROOT]
  python3 scripts/reconstruccion.py estado    [RUN_ROOT]

Files, under RUN_ROOT/artefactos/reconstruccion/:
  borrador.txt, borrador.json   the draft as text and its metadata (morfeo.borrador/v1)
  tipo.json                     scores, signals, suggestion and the agreed type
  paquete.json                  what the agent reads (morfeo.paquete-reconstruccion/v1)
  reconstruccion_borrador.json  written by the agent; removed once recorded
  reconstruccion.json           the verified reconstruction (morfeo.reconstruccion/v1)

Output is JSON on stdout. Exit codes: 0 done; 1 refused by a rule or an
invalid reconstruction ({"ok": false, "code", "message"} or the list of
"problemas"); 2 missing input or a missing tool, printed the same way.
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
import subprocess
import sys
import tempfile
import unicodedata
import zipfile
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
CATALOGUE = HERE / "tipos_propuesta.json"
OUT_DIR = Path("artefactos") / "reconstruccion"
DRAFT_DIR = Path("insumos") / "draft"
FORMATS = {".pdf": "pdf", ".docx": "docx", ".tex": "tex", ".md": "md", ".txt": "txt"}
FLUJOS = ("base", "sgr", "tesis")
TEXT_CAP = 200_000
SIGNAL_CAP = 5
HEADINGS_CAP = 200

AREAS_SINGLE = ("problema_central", "objetivo_general")
AREAS_LIST = ("causas", "efectos", "objetivos_especificos", "hipotesis")
AREAS = AREAS_SINGLE[:1] + AREAS_LIST[:2] + AREAS_SINGLE[1:] + AREAS_LIST[2:]
LINKED = ("objetivos_especificos", "hipotesis")
SECTION_STATES = ("presente", "parcial", "ausente")
TOP_KEYS = ("schema", "tipo", "borrador_sha256", *AREAS, "secciones", "no_claro", "fecha")
TEXTO = (10, 1000)
LIST_MAX = 8

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MD_HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
TEX_HEADING_RE = re.compile(r"\\(?:chapter|section|subsection)\*?(?:\[[^\]]*\])?\{([^{}]+)\}")
NUMBERED_HEADING_RE = re.compile(r"^\s*((?:\d+\.)*\d+\.?\s+[A-ZÁÉÍÓÚÑ][^\n]{2,90})$")


class Refused(Exception):
    def __init__(self, code: str, message: str, exit_code: int = 1) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message
        self.exit_code = exit_code


def _now() -> str:
    return datetime.datetime.now().isoformat(timespec="seconds")


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _fold(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()


def _load_script(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _quotes_module():
    return _load_script("citas_textuales")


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


def _read_json(path: Path, code: str, label: str) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Refused(code, f"falta {label} ({path}).", 2) from None
    except (OSError, ValueError) as exc:
        raise Refused(code, f"{path} no es un JSON legible: {exc}", 2) from None


def catalogue() -> dict:
    return _read_json(CATALOGUE, "CATALOGO_AUSENTE", "el catálogo de tipos")


def current_type(run: Path) -> dict:
    """The type agreed for the current draft or, without one, the type of the project flow."""
    try:
        meta, _ = _draft(run)
        return _agreed_type(run, meta)
    except Refused:
        flow = project_flow(run)
        return next(t for t in catalogue()["tipos"] if t["flujo"] == flow)


def project_flow(run: Path) -> str:
    """Flow of the project that holds the run: the first .morfeo/ or .marco/ config.json upwards."""
    for folder in (run.resolve(), *run.resolve().parents):
        for name in (".morfeo", ".marco"):
            config = folder / name / "config.json"
            if config.is_file():
                try:
                    value = json.loads(config.read_text(encoding="utf-8")).get("flujo")
                except (OSError, ValueError, AttributeError):
                    return "base"
                return value if value in FLUJOS else "base"
    return "base"


def thesis_modality(run: Path) -> str:
    try:
        value = json.loads((run / "artefactos" / "tesis" / "estructura.json").read_text(encoding="utf-8")).get("modalidad")
    except (OSError, ValueError, AttributeError):
        value = None
    return value if value in ("propuesta", "final") else "propuesta"


def expected_sections(run: Path, tipo: dict) -> list[dict]:
    sections = list(tipo["secciones"])
    if tipo.get("modalidades"):
        sections += tipo["modalidades"][thesis_modality(run)]
    return sections


# --- Extraction ----------------------------------------------------------------------

def _draft_candidates(run: Path) -> list[Path]:
    folder = run / DRAFT_DIR
    if not folder.is_dir():
        return []
    return sorted(p for p in folder.rglob("*") if p.is_file() and not p.name.startswith("."))


def _docx_text(path: Path) -> tuple[str, list[str]]:
    try:
        with zipfile.ZipFile(path) as archive:
            root = ElementTree.fromstring(archive.read("word/document.xml"))
    except (zipfile.BadZipFile, KeyError, ElementTree.ParseError) as exc:
        raise Refused("EXTRACCION_FALLIDA", f"{path.name} no es un DOCX legible: {exc}") from None
    lines, headings = [], []
    for paragraph in root.iter(f"{W_NS}p"):
        text = "".join(node.text or "" for node in paragraph.iter(f"{W_NS}t"))
        style = paragraph.find(f"{W_NS}pPr/{W_NS}pStyle")
        value = _fold(style.get(f"{W_NS}val", "")) if style is not None else ""
        if text.strip() and value.startswith(("heading", "titulo", "ttulo", "title")):
            headings.append(text.strip())
        lines.append(text)
    return "\n".join(lines).strip() + "\n", headings


def _pdf_text(path: Path) -> str:
    tool = shutil.which("pdftotext")
    if not tool:
        raise Refused("HERRAMIENTA_AUSENTE", "falta pdftotext (poppler-utils) para leer el PDF; instálalo o "
                                             "deja el borrador en DOCX, TEX, MD o TXT.", 2)
    result = subprocess.run([tool, "-layout", "-enc", "UTF-8", str(path), "-"], capture_output=True, text=True)
    if result.returncode != 0:
        raise Refused("EXTRACCION_FALLIDA", f"pdftotext falló con {path.name}: {result.stderr.strip()[:300]}")
    return result.stdout


def read_document(path: Path, kind: str = "el borrador") -> tuple[str, str, list[str]]:
    """Plain text, format and headings of a PDF, DOCX, TEX, MD or TXT file."""
    formato = FORMATS.get(path.suffix.lower())
    if formato is None:
        raise Refused("FORMATO_NO_SOPORTADO", f"{path.name}: {kind} va en PDF, DOCX, TEX, MD o TXT.")
    headings: list[str] | None = None
    if formato == "pdf":
        text = _pdf_text(path)
    elif formato == "docx":
        text, headings = _docx_text(path)
    else:
        text = path.read_text(encoding="utf-8", errors="replace")
    if not text.strip():
        raise Refused("EXTRACCION_VACIA", f"{path.name} no tiene texto extraíble (¿es un PDF escaneado?).")
    return text, formato, headings if headings is not None else _headings(text, formato)


def _headings(text: str, formato: str) -> list[str]:
    found = []
    if formato == "tex":
        found = [m.group(1).strip() for m in TEX_HEADING_RE.finditer(text)]
    else:
        for line in text.splitlines():
            match = MD_HEADING_RE.match(line) if formato == "md" else None
            if match:
                found.append(match.group(1))
            elif NUMBERED_HEADING_RE.match(line) and not line.rstrip().endswith((".", ",", ";", ":")):
                found.append(line.strip())
    return list(dict.fromkeys(found))[:HEADINGS_CAP]


def extract(run: Path, chosen: Path | None) -> dict:
    if chosen is None:
        candidates = _draft_candidates(run)
        if not candidates:
            raise Refused("BORRADOR_AUSENTE", f"no hay ningún archivo en {DRAFT_DIR}/; deja ahí el borrador base.", 2)
        if len(candidates) > 1:
            names = ", ".join(p.relative_to(run).as_posix() for p in candidates)
            raise Refused("BORRADOR_AMBIGUO", f"hay varios archivos en {DRAFT_DIR}/ ({names}); indica uno con --archivo.")
        chosen = candidates[0]
    if not chosen.is_file():
        raise Refused("BORRADOR_AUSENTE", f"no existe {chosen}.", 2)
    text, formato, headings = read_document(chosen)
    try:
        shown = chosen.resolve().relative_to(run.resolve()).as_posix()
    except ValueError:
        shown = str(chosen.resolve())
    meta = {"schema": "morfeo.borrador/v1", "archivo": shown, "formato": formato, "sha256": _sha256_text(text),
            "sha256_archivo": hashlib.sha256(chosen.read_bytes()).hexdigest(), "palabras": len(text.split()),
            "encabezados": headings, "fecha": _now()}
    out = run / OUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    (out / "borrador.txt").write_text(text, encoding="utf-8")
    _write_json(out / "borrador.json", meta)
    return {"ok": True, **{k: meta[k] for k in ("archivo", "formato", "palabras", "sha256")},
            "encabezados": len(meta["encabezados"])}


def _draft(run: Path) -> tuple[dict, str]:
    meta = _read_json(run / OUT_DIR / "borrador.json", "BORRADOR_SIN_EXTRAER",
                      "el borrador extraído (corre reconstruccion.py extraer)")
    try:
        text = (run / OUT_DIR / "borrador.txt").read_text(encoding="utf-8")
    except OSError:
        raise Refused("BORRADOR_SIN_EXTRAER", "falta borrador.txt (corre reconstruccion.py extraer).", 2) from None
    return meta, text


# --- Type --------------------------------------------------------------------------------

def score(text: str, types: list[dict]) -> tuple[dict[str, int], dict[str, dict[str, int]]]:
    """Raw score per type and the signals behind it; a longer signal consumes the shorter ones it contains."""
    folded = _fold(text)
    scores, signals = {}, {}
    for tipo in types:
        remaining = folded
        found: dict[str, int] = {}
        for signal in sorted(tipo["senales"], key=len, reverse=True):
            pattern = re.compile(r"(?<![a-z0-9])" + re.escape(_fold(signal)))
            count = len(pattern.findall(remaining))
            if count:
                found[signal] = min(count, SIGNAL_CAP)
                remaining = pattern.sub(" ", remaining)
        scores[tipo["id"]] = sum(found.values())
        signals[tipo["id"]] = found
    return scores, signals


def suggest(scores: dict[str, int]) -> tuple[str | None, str]:
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    (leader, top), runner = ranked[0], (ranked[1][1] if len(ranked) > 1 else 0)
    if top == 0 or top == runner:
        return None, "baja"
    if top >= 3 and top >= 1.5 * runner:
        return leader, "alta"
    return leader, "media" if top >= 2 else "baja"


def estimate_type(run: Path) -> dict:
    meta, text = _draft(run)
    types = catalogue()["tipos"]
    scores, signals = score(text, types)
    suggested, confidence = suggest(scores)
    flow = project_flow(run)
    path = run / OUT_DIR / "tipo.json"
    previous = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    agreed = previous.get("acordado") if previous.get("borrador_sha256") == meta["sha256"] else None
    record = {"schema": "morfeo.tipo-propuesta/v1", "borrador_sha256": meta["sha256"], "sugerido": suggested,
              "confianza": confidence, "puntajes": scores, "senales": signals, "flujo_proyecto": flow,
              "coincide": suggested == flow, "acordado": agreed, "fecha": _now()}
    _write_json(path, record)
    return {"ok": True, **{k: record[k] for k in ("sugerido", "confianza", "puntajes", "flujo_proyecto",
                                                    "coincide", "acordado")}}


def agree(run: Path, tipo_id: str) -> dict:
    types = {t["id"]: t for t in catalogue()["tipos"]}
    if tipo_id not in types:
        raise Refused("TIPO_DESCONOCIDO", f"tipo {tipo_id!r}: usa {', '.join(types)}.")
    meta, _ = _draft(run)
    path = run / OUT_DIR / "tipo.json"
    record = _read_json(path, "TIPO_SIN_ESTIMAR", "la estimación del tipo (corre reconstruccion.py tipo)")
    if record.get("borrador_sha256") != meta["sha256"]:
        raise Refused("TIPO_DESACTUALIZADO", "el borrador cambió desde la estimación; corre reconstruccion.py tipo.")
    flow = project_flow(run)
    record["acordado"] = {"tipo": tipo_id, "fecha": _now()}
    _write_json(path, record)
    warning = None
    if tipo_id != flow:
        warning = (f"El proyecto usa el flujo {flow} y el tipo acordado es {tipo_id} ({types[tipo_id]['nombre']}). "
                   f"Morfeo no cambia el flujo de un proyecto: para seguir con ese tipo, crea un proyecto nuevo con "
                   f"`{types[tipo_id]['init']}` y copia ahí el borrador.")
    return {"ok": True, "acordado": record["acordado"], "flujo_proyecto": flow, "advertencia": warning}


def _agreed_type(run: Path, meta: dict) -> dict:
    record = _read_json(run / OUT_DIR / "tipo.json", "TIPO_SIN_ESTIMAR",
                        "la estimación del tipo (corre reconstruccion.py tipo)")
    agreed = record.get("acordado")
    if not agreed or record.get("borrador_sha256") != meta["sha256"]:
        raise Refused("TIPO_SIN_ACORDAR", "acuerda el tipo del borrador vigente con reconstruccion.py acordar --tipo.")
    return {t["id"]: t for t in catalogue()["tipos"]}[agreed["tipo"]]


# --- Package and reconstruction --------------------------------------------------------------

def package(run: Path) -> dict:
    meta, text = _draft(run)
    tipo = _agreed_type(run, meta)
    data = {"schema": "morfeo.paquete-reconstruccion/v1", "tipo": tipo["id"], "nombre_tipo": tipo["nombre"],
            "modalidad": thesis_modality(run) if tipo.get("modalidades") else None,
            "borrador_sha256": meta["sha256"], "formato": meta["formato"], "encabezados": meta["encabezados"],
            "texto": text[:TEXT_CAP], "truncado": len(text) > TEXT_CAP,
            "secciones_esperadas": expected_sections(run, tipo), "areas": list(AREAS),
            "salida": (OUT_DIR / "reconstruccion_borrador.json").as_posix()}
    _write_json(run / OUT_DIR / "paquete.json", data)
    return {"ok": True, "tipo": tipo["id"], "secciones": len(data["secciones_esperadas"]), "truncado": data["truncado"]}


def _problem(problems: list, code: str, where: str, message: str) -> None:
    problems.append({"codigo": code, "donde": where, "mensaje": message})


def validate(run: Path, data) -> list[dict]:
    """Problems of a reconstruction; an empty list means it can be recorded."""
    meta, text = _draft(run)
    tipo = _agreed_type(run, meta)
    problems: list[dict] = []
    if not isinstance(data, dict):
        _problem(problems, "ESQUEMA_INVALIDO", "raíz", "la reconstrucción es un objeto JSON.")
        return problems
    for key in data:
        if key not in TOP_KEYS:
            _problem(problems, "CAMPO_DESCONOCIDO", key, "campo desconocido.")
    if data.get("schema") != "morfeo.reconstruccion/v1":
        _problem(problems, "ESQUEMA_INVALIDO", "schema", "debe ser morfeo.reconstruccion/v1.")
    if data.get("tipo") != tipo["id"]:
        _problem(problems, "TIPO_DISTINTO", "tipo", f"el tipo acordado es {tipo['id']}.")
    if data.get("borrador_sha256") != meta["sha256"]:
        _problem(problems, "RECONSTRUCCION_DESACTUALIZADA", "borrador_sha256",
                 "la reconstrucción es de otra versión del borrador; rehazla sobre el paquete vigente.")

    quotes: list[tuple[str, str]] = []

    def element(where: str, value, linked: bool, causes: int) -> None:
        if not isinstance(value, dict):
            _problem(problems, "ELEMENTO_INVALIDO", where, "cada elemento es un objeto con texto y cita.")
            return
        allowed = {"texto", "cita", "causa"} if linked else {"texto", "cita"}
        for key in set(value) - allowed:
            _problem(problems, "CAMPO_DESCONOCIDO", f"{where}.{key}", "campo desconocido.")
        texto = value.get("texto")
        if not isinstance(texto, str) or not TEXTO[0] <= len(texto.strip()) <= TEXTO[1]:
            _problem(problems, "TEXTO_INVALIDO", where, f"el texto lleva entre {TEXTO[0]} y {TEXTO[1]} caracteres.")
        if isinstance(value.get("cita"), str) and value["cita"].strip():
            quotes.append((where, value["cita"]))
        else:
            _problem(problems, "CITA_REQUERIDA", where, "todo elemento cita el borrador textualmente.")
        if linked and value.get("causa") is not None and (not isinstance(value["causa"], int)
                                                          or not 0 <= value["causa"] < causes):
            _problem(problems, "CAUSA_INVALIDA", f"{where}.causa", f"índice de causa entre 0 y {causes - 1} o null.")

    unclear = data.get("no_claro") if isinstance(data.get("no_claro"), list) else []
    sections = expected_sections(run, tipo)
    names = [s["seccion"] for s in sections]
    unclear_areas = set()
    for index, entry in enumerate(unclear):
        where = f"no_claro[{index}]"
        if not isinstance(entry, dict) or entry.get("area") not in (*AREAS, *names):
            _problem(problems, "AREA_DESCONOCIDA", where, f"el área es una de {', '.join(AREAS)} o una sección del tipo.")
            continue
        if not isinstance(entry.get("razon"), str) or len(entry["razon"].strip()) < 10:
            _problem(problems, "RAZON_INVALIDA", where, "explica en una frase por qué no está claro.")
        unclear_areas.add(entry["area"])

    causes = data.get("causas") if isinstance(data.get("causas"), list) else []
    for area in AREAS:
        value = data.get(area)
        if area in AREAS_SINGLE:
            if value is None:
                if area not in unclear_areas:
                    _problem(problems, "AREA_SIN_EXPLICAR", area, "vacía y sin entrada en no_claro.")
            else:
                element(area, value, False, len(causes))
            continue
        if not isinstance(value, list) or len(value) > LIST_MAX:
            _problem(problems, "AREA_INVALIDA", area, f"una lista de hasta {LIST_MAX} elementos.")
            continue
        if not value and area not in unclear_areas:
            _problem(problems, "AREA_SIN_EXPLICAR", area, "vacía y sin entrada en no_claro.")
        for index, item in enumerate(value):
            element(f"{area}[{index}]", item, area in LINKED, len(causes))

    seen: set[str] = set()
    raw_sections = data.get("secciones") if isinstance(data.get("secciones"), list) else []
    for index, entry in enumerate(raw_sections):
        where = f"secciones[{index}]"
        name = entry.get("seccion") if isinstance(entry, dict) else None
        if name not in names:
            _problem(problems, "SECCION_DESCONOCIDA", where, f"{name!r} no es una sección del tipo {tipo['id']}.")
            continue
        if name in seen:
            _problem(problems, "SECCION_DUPLICADA", where, f"{name} aparece dos veces.")
        seen.add(name)
        if entry.get("estado") not in SECTION_STATES:
            _problem(problems, "ESTADO_INVALIDO", where, f"estado entre {', '.join(SECTION_STATES)}.")
        elif entry["estado"] != "ausente":
            if isinstance(entry.get("cita"), str) and entry["cita"].strip():
                quotes.append((where, entry["cita"]))
            else:
                _problem(problems, "CITA_REQUERIDA", where, "una sección presente o parcial cita el borrador.")
    for name in names:
        if name not in seen:
            _problem(problems, "SECCION_SIN_CLASIFICAR", name, "clasifícala como presente, parcial o ausente.")

    if quotes:
        found = _quotes_module().check_quotes([q for _, q in quotes], text, latex=meta["formato"] == "tex")
        for problem in found:
            _problem(problems, problem["codigo"], quotes[problem["indice"]][0],
                     f"la cita no aparece textual en el borrador: {problem['cita'][:120]!r}.")
    return problems


def _load_candidate(run: Path, chosen: Path | None) -> tuple[Path, object]:
    out = run / OUT_DIR
    path = chosen or next((p for p in (out / "reconstruccion_borrador.json", out / "reconstruccion.json")
                           if p.is_file()), None)
    if path is None or not path.is_file():
        raise Refused("RECONSTRUCCION_AUSENTE", "no hay reconstrucción que verificar; el agente la escribe en "
                                                f"{OUT_DIR / 'reconstruccion_borrador.json'}.", 2)
    try:
        return path, json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return path, exc


def verify(run: Path, chosen: Path | None) -> dict:
    path, data = _load_candidate(run, chosen)
    if isinstance(data, Exception):
        problems = [{"codigo": "JSON_INVALIDO", "donde": path.name, "mensaje": str(data)}]
    else:
        problems = validate(run, data)
    return {"ok": not problems, "archivo": path.name, "problemas": problems}


def record(run: Path) -> dict:
    draft = run / OUT_DIR / "reconstruccion_borrador.json"
    if not draft.is_file():
        raise Refused("RECONSTRUCCION_AUSENTE", f"el agente no escribió {OUT_DIR / draft.name}.", 2)
    result = verify(run, draft)
    if not result["ok"]:
        return result
    data = json.loads(draft.read_text(encoding="utf-8"))
    data["fecha"] = _now()
    _write_json(run / OUT_DIR / "reconstruccion.json", data)
    draft.unlink()
    return {"ok": True, "archivo": "reconstruccion.json", "problemas": [],
            "no_claro": [e["area"] for e in data.get("no_claro", [])],
            "secciones": {s: sum(1 for e in data["secciones"] if e["estado"] == s) for s in SECTION_STATES}}


# --- Improvement plan --------------------------------------------------------------------

JUDGE_RECORD = Path("artefactos") / "juez" / "avance_borrador.json"
PRIORITY = {"ausente": "alta", "parcial": "media"}


def _section_item(source: str, text: str, section: dict, priority: str) -> dict:
    return {"fuente": source, "texto": text, "unidad": section["unidad"], "agente": section["agente"],
            "secciones": [section["seccion"]], "prioridad": priority}


def plan_items(run: Path) -> list[dict]:
    """Plan items from the current reconstruction and the draft judge, in a stable order."""
    meta, _ = _draft(run)
    tipo = _agreed_type(run, meta)
    data = _read_json(run / OUT_DIR / "reconstruccion.json", "RECONSTRUCCION_AUSENTE",
                      "la reconstrucción registrada (corre /propuesta-reconstruir)")
    if data.get("borrador_sha256") != meta["sha256"]:
        raise Refused("RECONSTRUCCION_DESACTUALIZADA", "la reconstrucción es de otra versión del borrador.")
    judge = _read_json(run / JUDGE_RECORD, "JUEZ_AUSENTE",
                       "el juez del borrador (corre juez_avance.py registrar --etapa borrador)")
    sections = {s["seccion"]: s for s in expected_sections(run, tipo)}
    items = []
    for entry in data["secciones"]:
        estado = entry["estado"]
        if estado == "ausente":
            text = f"Escribir la sección {entry['seccion']}: el borrador no la tiene."
        elif estado == "parcial":
            text = f"Completar la sección {entry['seccion']}: el borrador la cubre en parte."
            if entry.get("nota"):
                text += f" {entry['nota']}"
        else:
            continue
        items.append(_section_item(f"borrador:{entry['seccion']}", text, sections[entry["seccion"]], PRIORITY[estado]))
    for entry in data.get("no_claro", []):
        section = sections.get(tipo["areas"].get(entry["area"], entry["area"]))
        if section is None:
            continue
        items.append(_section_item(f"borrador:{entry['area']}", f"Aclarar {entry['area']}: {entry['razon']}",
                                   section, "alta"))
    for weakness in judge.get("debilidades", []):
        section = sections.get(weakness.get("seccion"))
        if section is not None:
            items.append(_section_item("juez:borrador", weakness["accion"], section, "media"))
    return items


def seed_plan(run: Path) -> dict:
    items = plan_items(run)
    if not items:
        return {"ok": True, "agregados": 0, "duplicados": 0, "por_fuente": {}}
    batch = run / OUT_DIR / "plan_semilla.json"
    batch.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    plan = _load_script("plan_mejora")
    try:
        result = plan.import_items(run, batch)
    except plan.Refused as refusal:
        raise Refused(refusal.code, refusal.message, refusal.exit_code) from None
    finally:
        batch.unlink(missing_ok=True)
    counts: dict[str, int] = {}
    for item in items:
        prefix = item["fuente"].split(":", 1)[0]
        counts[prefix] = counts.get(prefix, 0) + 1
    return {"ok": True, "agregados": len(result["agregados"]), "duplicados": len(result["duplicados"]),
            "por_fuente": counts, "plan": (Path("artefactos") / "mejora" / "plan.json").as_posix()}


def status(run: Path) -> dict:
    out = run / OUT_DIR
    result: dict = {"ok": True, "borrador": None, "tipo": None, "reconstruccion": None}
    if (out / "borrador.json").is_file():
        meta = json.loads((out / "borrador.json").read_text(encoding="utf-8"))
        result["borrador"] = {k: meta.get(k) for k in ("archivo", "formato", "palabras", "sha256")}
        if (out / "tipo.json").is_file():
            tipo = json.loads((out / "tipo.json").read_text(encoding="utf-8"))
            result["tipo"] = {k: tipo.get(k) for k in ("sugerido", "confianza", "flujo_proyecto", "acordado")}
        if (out / "reconstruccion.json").is_file():
            data = json.loads((out / "reconstruccion.json").read_text(encoding="utf-8"))
            result["reconstruccion"] = {
                "vigente": data.get("borrador_sha256") == meta.get("sha256"), "fecha": data.get("fecha"),
                "no_claro": [e.get("area") for e in data.get("no_claro", [])],
                "secciones": {s: sum(1 for e in data.get("secciones", []) if e.get("estado") == s)
                              for s in SECTION_STATES}}
    return result


# --- CLI ---------------------------------------------------------------------------------------

def _active_run() -> Path:
    pointer = Path("proposals/.current-run")
    if not pointer.is_file():
        raise Refused("CORRIDA_AUSENTE", "falta RUN_ROOT y no existe proposals/.current-run.", 2)
    return Path("proposals", pointer.read_text(encoding="utf-8").strip())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    verbs = parser.add_subparsers(dest="verb", required=True)
    for name in ("extraer", "tipo", "acordar", "paquete", "verificar", "registrar", "plan", "estado"):
        sub = verbs.add_parser(name)
        sub.add_argument("run_root", nargs="?", metavar="RUN_ROOT")
        if name in ("extraer", "verificar"):
            sub.add_argument("--archivo", type=Path)
        if name == "acordar":
            sub.add_argument("--tipo", required=True)
    args = parser.parse_args(argv)
    try:
        run = Path(args.run_root) if args.run_root else _active_run()
        if not run.is_dir():
            raise Refused("CORRIDA_AUSENTE", f"no existe la corrida {run}.", 2)
        if args.verb == "extraer":
            result = extract(run, args.archivo)
        elif args.verb == "tipo":
            result = estimate_type(run)
        elif args.verb == "acordar":
            result = agree(run, args.tipo)
        elif args.verb == "paquete":
            result = package(run)
        elif args.verb == "verificar":
            result = verify(run, args.archivo)
        elif args.verb == "registrar":
            result = record(run)
        elif args.verb == "plan":
            result = seed_plan(run)
        else:
            result = status(run)
    except Refused as refusal:
        print(json.dumps({"ok": False, "code": refusal.code, "message": refusal.message}, ensure_ascii=False))
        return refusal.exit_code
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())

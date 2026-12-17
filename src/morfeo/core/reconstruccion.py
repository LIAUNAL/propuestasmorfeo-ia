"""Reconstrucción de un borrador en el tablero: tipo, árbol, plan, jurados y carta.

Lee lo que escriben `scripts/reconstruccion.py` (`artefactos/reconstruccion/`),
`scripts/plan_mejora.py` (`artefactos/mejora/plan.json`),
`scripts/evaluaciones.py` (`artefactos/evaluaciones/ronda-N/observaciones.json`)
y `scripts/carta_respuesta.py` (`redaccion/respuesta/ronda-N/carta.tex` y
`artefactos/evaluaciones/ronda-N/carta_textos.json`). El puntaje no pasa por
aquí: el panel monta el juez de avance con la etapa `borrador`. Solo lee, y
nunca lanza una excepción hacia la capa HTTP por un archivo ausente o dañado:
eso se informa en `errores` y esa parte queda en `None`.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

RECONSTRUIR_COMMAND = "/propuesta-reconstruir"
RECON_DIR = Path("artefactos") / "reconstruccion"
PLAN_FILE = Path("artefactos") / "mejora" / "plan.json"
EVAL_DIR = Path("artefactos") / "evaluaciones"
LETTER_DIR = Path("redaccion") / "respuesta"
MARKED_MAIN = Path("redaccion") / "main_cambios.tex"
ROUND_RE = re.compile(r"^ronda-(\d+)$")
ITEM_STATES = ("abierto", "aplicado", "aplazado", "descartado")
SCHEMAS = {
    "borrador": "morfeo.borrador/v1",
    "tipo": "morfeo.tipo-propuesta/v1",
    "arbol": "morfeo.reconstruccion/v1",
    "plan": "morfeo.plan-mejora/v1",
    "observaciones": "morfeo.evaluaciones/v1",
    "carta": "morfeo.carta-textos/v1",
}


def _read(run: Path, rel: Path, schema: str, errors: list[str]) -> dict[str, Any] | None:
    """El objeto JSON de `rel` con su esquema; `None` si falta o está dañado."""
    path = run / rel
    if not path.is_file():
        return None
    name = rel.as_posix()
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError) as err:
        errors.append(f"{name} no es un JSON válido: {err}")
        return None
    if not isinstance(data, dict):
        errors.append(f"{name} debe ser un objeto JSON.")
        return None
    if data.get("schema") != schema:
        errors.append(f"{name} no declara el esquema {schema} (declara {data.get('schema')!r}).")
        return None
    return data


def _pick(data: dict[str, Any] | None, keys: tuple[str, ...]) -> dict[str, Any] | None:
    return None if data is None else {key: data.get(key) for key in keys}


def _latest_round(run: Path) -> int | None:
    numbers = [int(m.group(1)) for p in (run / EVAL_DIR).glob("ronda-*")
               if (m := ROUND_RE.match(p.name)) and (p / "observaciones.json").is_file()]
    return max(numbers) if numbers else None


def _plan(data: dict[str, Any] | None) -> dict[str, Any] | None:
    if data is None:
        return None
    items = [i for i in data.get("items") or [] if isinstance(i, dict)]
    return {"ronda": data.get("ronda"), "estado": data.get("estado"), "aprobado": data.get("aprobado"),
            "conteo": {s: sum(1 for i in items if i.get("estado") == s) for s in ITEM_STATES},
            "items": items}


def _jurors(data: dict[str, Any] | None, items: list[dict[str, Any]]) -> dict[str, Any] | None:
    if data is None:
        return None
    by_source = {i.get("fuente"): i for i in items}
    jurors = []
    for juror in data.get("jurados") or []:
        if not isinstance(juror, dict):
            continue
        points = []
        for obs in juror.get("observaciones") or []:
            if not isinstance(obs, dict):
                continue
            item = by_source.get(f"jurado:{obs.get('id')}")
            points.append({**obs, "item": None if item is None else
                           {k: item.get(k) for k in ("id", "estado", "respuesta")}})
        jurors.append({**juror, "observaciones": points})
    return {"ronda": data.get("ronda"), "fecha": data.get("fecha"), "jurados": jurors}


def _letter(run: Path, ronda: int, errors: list[str]) -> dict[str, Any] | None:
    folder = LETTER_DIR / f"ronda-{ronda}"
    if not (run / folder / "carta.tex").is_file():
        return None
    texts = _read(run, EVAL_DIR / f"ronda-{ronda}" / "carta_textos.json", SCHEMAS["carta"], errors)
    pdf = folder / "carta.pdf"
    return {"ronda": ronda, "tex": (folder / "carta.tex").as_posix(),
            "pdf": pdf.as_posix() if (run / pdf).is_file() else None,
            "manuscrito_cambios": MARKED_MAIN.as_posix() if (run / MARKED_MAIN).is_file() else None,
            "textos": _pick(texts, ("titulo", "agradecimiento", "aclaracion_general", "jurados"))}


def load_reconstruccion(run_dir: Path | str) -> dict[str, Any]:
    """Estado de la reconstrucción de la corrida; estado vacío si no hay nada."""
    run = Path(run_dir)
    errors: list[str] = []
    draft = _read(run, RECON_DIR / "borrador.json", SCHEMAS["borrador"], errors)
    kind = _read(run, RECON_DIR / "tipo.json", SCHEMAS["tipo"], errors)
    tree = _read(run, RECON_DIR / "reconstruccion.json", SCHEMAS["arbol"], errors)
    plan = _plan(_read(run, PLAN_FILE, SCHEMAS["plan"], errors))
    ronda = _latest_round(run)
    observations = None if ronda is None else _read(
        run, EVAL_DIR / f"ronda-{ronda}" / "observaciones.json", SCHEMAS["observaciones"], errors)
    jurors = _jurors(observations, plan["items"] if plan else [])
    letter = None if ronda is None else _letter(run, ronda, errors)
    current = None if tree is None or draft is None else tree.get("borrador_sha256") == draft.get("sha256")
    return {
        "disponible": any(part is not None for part in (draft, tree, plan, jurors)),
        "borrador": _pick(draft, ("archivo", "formato", "palabras", "sha256")),
        "tipo": _pick(kind, ("sugerido", "confianza", "flujo_proyecto", "coincide", "acordado")),
        "arbol": tree,
        "vigente": current,
        "plan": plan,
        "evaluaciones": jurors,
        "carta": letter,
        "comando": RECONSTRUIR_COMMAND,
        "errores": errors,
    }

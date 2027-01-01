"""Juez final del tablero (flujos base y tesis): lectura de la última ronda.

`scripts/juez_final.py registrar` escribe `artefactos/juez/final.json`
(esquema `morfeo.juez-final/v1`). Este módulo solo lo lee para el pliegue
«Juez final» de la previsualización PDF y marca la ronda como desactualizada
cuando las secciones cambiaron desde que se juzgó. Un archivo ausente o dañado
nunca lanza una excepción: se informa en `errores` como un código que el
tablero traduce. El juez del flujo SGR está en `judge.py`.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .judge import _detect_flujo

SCHEMA = "morfeo.juez-final/v1"
JUDGE_FINAL_COMMAND = "/propuesta-juez-final"
RECORD_FILE = Path("artefactos") / "juez" / "final.json"
SECTIONS_DIR = Path("redaccion") / "sections"


def fingerprint(run_dir: Path | str) -> str:
    """Same digest as `fingerprint` of scripts/juez_final.py (a test keeps both in step)."""
    digest = hashlib.sha256()
    for path in sorted((Path(run_dir) / SECTIONS_DIR).glob("*.tex")):
        digest.update(path.name.encode("utf-8") + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()


def load_judge_final(run_dir: Path | str) -> dict[str, Any]:
    """Flujo, última ronda, rondas anteriores resumidas y si la ronda sigue vigente."""
    run_dir = Path(run_dir)
    result: dict[str, Any] = {"flujo": _detect_flujo(run_dir), "disponible": False, "evaluacion": None,
                              "vigente": None, "historial": [], "archivo": RECORD_FILE.as_posix(), "errores": []}
    path = run_dir / RECORD_FILE
    if result["flujo"] == "sgr" or not path.is_file():
        return result

    def failed(code: str) -> dict[str, Any]:
        result["errores"].append({"codigo": code, "archivo": RECORD_FILE.as_posix()})
        return result

    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return failed("json")
    rounds = data.get("rondas") if isinstance(data, dict) and data.get("schema") == SCHEMA else None
    if not rounds or not isinstance(rounds, list) or not all(isinstance(r, dict) for r in rounds):
        return failed("esquema")
    last = rounds[-1]
    result.update(
        disponible=True, evaluacion=last, vigente=last.get("huella") == fingerprint(run_dir),
        historial=[{key: r.get(key) for key in ("ronda", "fecha", "puntaje", "veredicto")} for r in rounds[:-1]])
    return result

"""Presentación tipo tesis de posgrado para el tablero.

El contenido, la validación y el HTML son de `scripts/presentacion.py`, que se
carga desde el kit como los demás scripts; aquí solo se traduce su resultado a
algo que la capa HTTP pueda responder.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .value_chain import load_kit_script

SCRIPT = "presentacion.py"
_REQUIRED = ("page", "build")


class ThesisDeckError(Exception):
    """La presentación no se puede armar; el texto es el motivo para el usuario."""


def _run(action: str, run_dir: Path) -> Any:
    module = load_kit_script(SCRIPT, _REQUIRED)
    if module is None:
        raise ThesisDeckError(f"No se encontró scripts/{SCRIPT} en el kit")
    try:
        return getattr(module, action)(run_dir)
    except (module.DeckError, OSError) as err:
        raise ThesisDeckError(str(err)) from err


def render_page(run_dir: Path) -> str:
    """HTML de la presentación al día, sin escribir en la corrida."""
    return _run("page", run_dir)


def build(run_dir: Path) -> dict[str, Any]:
    """Escribe redaccion/presentacion/presentacion.html y devuelve su estado."""
    return _run("build", run_dir)

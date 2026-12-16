"""Estado de la tesis para el tablero (flujo `tesis`), de solo lectura.

`scripts/tesis.py` del kit es la única fuente de las reglas: este módulo lo carga
y devuelve lo que calcula `state`. Un archivo ausente o dañado se informa en
`errores`; nunca lanza una excepción hacia la capa HTTP.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .status import read_flujo
from .value_chain import load_kit_script

TESIS_SCRIPT = "tesis.py"


def load_tesis(run_dir: Path | str) -> dict[str, Any]:
    """Estructura, hallazgos, papers y contadores del estado del arte de la corrida."""
    run = Path(run_dir)
    flujo = read_flujo(run.parent.parent)
    result: dict[str, Any] = {"flujo": flujo, "disponible": False, "errores": []}
    if flujo != "tesis":
        return result
    module = load_kit_script(TESIS_SCRIPT, ("state",))
    if module is None or not callable(getattr(module, "state", None)):
        result["errores"].append(f"No se encontró scripts/{TESIS_SCRIPT} en el kit.")
        return result
    try:
        result.update(module.state(run), disponible=True)
    except Exception as err:  # the dashboard never falls over on a malformed structure
        result["errores"].append(str(err))
    return result

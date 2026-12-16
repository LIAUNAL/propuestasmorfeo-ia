"""Writing flows of a Morfeo project: the single list every other copy follows.

`base` is the applied-research proposal, `sgr` the Sistema General de Regalías
proposal (MGA) and `tesis` the graduate thesis. The kit scripts run without the
package, so `scripts/check_run.py`, `scripts/language.py` and
`scripts/init-run.sh` carry their own copy; `tests/test_flujo_tesis_init.py`
fails when one of them drifts from this module.
"""

from __future__ import annotations

FLUJO_LABELS = {
    "base": "base",
    "sgr": "SGR (Sistema General de Regalías, MGA)",
    "tesis": "tesis de posgrado",
}
FLUJOS = tuple(FLUJO_LABELS)

# Flows with a fixed writing language: the MGA methodology is Spanish and the
# thesis is written in English, like the papers its chapters come from.
FORCED_LANG = {"sgr": "es", "tesis": "en"}
FORCED_LANG_REASON = {
    "sgr": "El flujo SGR se redacta solo en español (metodología MGA del DNP): usa --lang es o quita --sgr.",
    "tesis": "El flujo tesis se redacta solo en inglés: quita --lang o usa --lang en.",
}

# A thesis is a proposal (methodology, expected results, schedule) or a final
# document (one chapter per linked paper, products, conclusions).
MODALIDADES = ("propuesta", "final")

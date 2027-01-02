"""Unit inventory of the thesis flow (`tesis`).

The thesis does not extend the proposal pipeline: it drops budget, team,
communities and TRL, and it branches by modality. So it has its own inventory
instead of filtering `PIPELINE_UNITS`. `.claude/commands/_tesis-steps.md` holds
the same table for the dispatcher and `tests/test_tesis_units.py` ties the two.

`modalidad`: only in the units of one modality (`propuesta` or `final`); the
others run in both. `units_for_modalidad` filters them and relinks `next`.
`optional_sections`: sections the student may leave out; the unit does not wait
for them.
"""

from __future__ import annotations

from typing import Any

from .flujos import MODALIDADES

STRUCTURE = "artefactos/tesis/estructura.json"

GATE_INFO: dict[str, dict[str, str]] = {
    "GT1": {
        "name": "Problema de la tesis",
        "phase": "Fase T1",
        "reviewer": "Revisor & Usuario",
        "criteria": "Tres subproblemas mutuamente excluyentes, o cuatro si el estudiante lo aprueba, cada uno con su fenómeno, la falla de los métodos actuales, la evidencia y la consecuencia, y una pregunta de investigación.",
    },
    "GT2": {
        "name": "Estado del arte de la tesis",
        "phase": "Fase T2",
        "reviewer": "Revisor",
        "criteria": "Cerca de 6000 palabras por familias de métodos, al menos una tabla por subproblema y al menos 40 referencias distintas, sin hallazgos de error en tesis.py check.",
    },
    "GT3": {
        "name": "Hipótesis, objetivos y aportes",
        "phase": "Fase T3",
        "reviewer": "Revisor & Usuario",
        "criteria": "Un objetivo específico por subproblema, cada uno con su hipótesis, que dice qué mide, contra qué compara y cómo se decide sin describir los datos, y cada aporte ligado a sus objetivos en la matriz de trazabilidad. El plan de papers, si lo hay, aprobado por el estudiante.",
    },
    "GT4": {
        "name": "Motivación",
        "phase": "Fase T4",
        "reviewer": "Revisor",
        "criteria": "Del problema global al caso local, hasta la brecha que la tesis atiende, con cifras y figuras que citan fuente y fecha, cada término definido antes de usarse y sin repetir el planteamiento del problema.",
    },
    "GT5": {
        "name": "Materiales y fundamentos",
        "phase": "Fase T5",
        "reviewer": "Revisor",
        "criteria": "Ficha de cada conjunto de datos con licencia y ética, ejemplos y lugares a la vista, fundamentos que algún capítulo usa con sus costos, medidas y pruebas, y cómputo con código, versiones y semillas.",
    },
    "GT6": {
        "name": "Metodología por objetivo",
        "phase": "Fase T6",
        "reviewer": "Revisor",
        "criteria": "Una sección por objetivo específico con enfoque, datos, actividades, validación y riesgos.",
    },
    "GT7": {
        "name": "Resultados esperados y cronograma",
        "phase": "Fase T7",
        "reviewer": "Revisor & Usuario",
        "criteria": "Cada objetivo con su resultado y entregable, y cada actividad de la metodología con sus meses en el cronograma.",
    },
    "GT8": {
        "name": "Conexión con los papers",
        "phase": "Fase T6 final",
        "reviewer": "Usuario",
        "criteria": "Cada objetivo cubierto por al menos un proyecto papersmith, ningún paper con más de dos objetivos y la correspondencia de secciones confirmada.",
    },
    "GT9": {
        "name": "Capítulos por objetivo",
        "phase": "Fase T7 final",
        "reviewer": "Revisor",
        "criteria": "Un capítulo por paper vinculado, sin cifras ajenas a su paper, cerrado con un Summary que sale de sus conclusiones.",
    },
    "GT10": {
        "name": "Productos y conclusiones",
        "phase": "Fase T8 final",
        "reviewer": "Revisor & Usuario",
        "criteria": "Productos académicos con su estado, veredicto de cada hipótesis con su evidencia, conclusiones por objetivo y trabajo futuro.",
    },
    "GT11": {
        "name": "Preliminares de la tesis",
        "phase": "Fase T9",
        "reviewer": "Revisor",
        "criteria": "Portadas UNAL completas, Resumen en español y Abstract coherentes con el cuerpo y siglas definidas una sola vez.",
    },
    "GT12": {
        "name": "Auditoría final de la tesis",
        "phase": "Fase T10",
        "reviewer": "Revisor & Usuario",
        "criteria": "tesis.py check --final sin errores, trazabilidad completa y PDF compilado.",
    },
}

UNITS: list[dict[str, Any]] = [
    {
        "id": "fase0", "kind": "pre", "name": "Intake de la tesis",
        "desc": "Inventario de los insumos del estudiante (proyecto aprobado, papers, datos, reglamento del programa) y de la estructura inicial de la tesis en `artefactos/tesis/estructura.json`. Aquí se vinculan los papers que ya están escritos.",
        "gate": None, "sections": [], "artifacts": ["artefactos/insumos.md", STRUCTURE],
        "agents": ["insumos-observador"], "skills": [], "next": "fase_t1",
    },
    {
        "id": "fase_t1", "kind": "step", "name": "Problema y pregunta",
        "desc": "Corpus de encuadre, tres subproblemas mutuamente excluyentes (un cuarto, de transferencia, es opcional), árbol de problemas y pregunta de investigación (sección 1.2).",
        "gate": "GT1", "sections": ["52"], "artifacts": ["artefactos/scoping/papers/*"],
        "agents": ["bibliografo-propuesta", "investigador", "disenador-tikz", "revisor-figuras", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-en"], "next": "fase_t2",
    },
    {
        "id": "fase_t2", "kind": "step", "name": "Estado del arte por familias",
        "desc": "Corpus ampliado y estado del arte (sección 1.3) organizado por familias de métodos dentro de cada subproblema, con una tabla comparativa por subproblema. Parte del related work de los papers ya vinculados.",
        "gate": "GT2", "sections": ["53"], "artifacts": ["redaccion/refs.bib"],
        "agents": ["bibliografo-propuesta", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-en", "constelacion-sota"], "next": "fase_t3",
    },
    {
        "id": "fase_t3", "kind": "step", "name": "Hipótesis, objetivos y aportes",
        "desc": "Hipótesis comprobables, objetivo general, un objetivo específico por subproblema y aportes de la tesis (capítulos 2 y 3), con la matriz de trazabilidad generada desde los datos. Al cerrar, un plan de papers para los objetivos que aún no tienen uno, con el comando de papersmith para crearlos.",
        "gate": "GT3", "sections": ["54", "55", "56"], "artifacts": [STRUCTURE],
        "agents": ["investigador", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-en"], "next": "fase_t4",
    },
    {
        "id": "fase_t4", "kind": "step", "name": "Motivación de la tesis",
        "desc": "Motivación (sección 1.1): del problema global al caso local y a la brecha, con el corpus ya consolidado.",
        "gate": "GT4", "sections": ["51"], "artifacts": [],
        "agents": ["redactor", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-en", "depuracion-redundancias-en"], "next": "fase_t5",
    },
    {
        "id": "fase_t5", "kind": "step", "name": "Datos, fundamentos y cómputo",
        "desc": "Materiales y métodos (capítulo 4): ficha de cada conjunto de datos, fundamentos con una notación común y una ficha por método, y cómputo con su reproducibilidad. Una propuesta puede traer ya los capítulos de sus papers terminados.",
        "gate": "GT5", "sections": ["57", "58", "59"], "artifacts": [],
        "agents": ["investigador", "redactor", "revisor-figuras", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-en", "fundamentos-tesis"], "next": "fase_t6_propuesta",
    },
    {
        "id": "fase_t6_propuesta", "kind": "step", "modalidad": "propuesta", "name": "Metodología por objetivo",
        "desc": "Solo modalidad propuesta: metodología que se espera llevar a cabo para cada objetivo específico (capítulo 5), con sus actividades como datos.",
        "gate": "GT6", "sections": ["60"], "artifacts": [],
        "agents": ["investigador", "redactor", "disenador-tikz", "revisor-figuras", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-en"], "next": "fase_t7_propuesta",
    },
    {
        "id": "fase_t7_propuesta", "kind": "step", "modalidad": "propuesta", "name": "Resultados esperados y cronograma",
        "desc": "Solo modalidad propuesta: resultados esperados por objetivo (capítulo 6) y cronograma (capítulo 7), generado desde las actividades.",
        "gate": "GT7", "sections": ["61", "62"], "artifacts": [],
        "agents": ["redactor", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-en"], "next": "fase_t6_final",
    },
    {
        "id": "fase_t6_final", "kind": "step", "modalidad": "final", "name": "Conexión con papersmith",
        "desc": "Solo modalidad final: comprueba que cada objetivo tenga su proyecto papersmith (un paper cubre máximo dos), vincula con `scripts/tesis.py vincular` los del plan que ya están escritos y confirma la correspondencia de secciones.",
        "gate": "GT8", "sections": [], "artifacts": ["artefactos/tesis/papers/*"],
        "agents": [], "skills": [], "next": "fase_t7_final",
    },
    {
        "id": "fase_t7_final", "kind": "step", "modalidad": "final", "name": "Capítulos por objetivo",
        "desc": "Solo modalidad final: `scripts/tesis.py importar` arma un capítulo por paper vinculado y los agentes lo integran a la tesis, sin cifras nuevas y con un Summary tomado de las conclusiones del paper.",
        "gate": "GT9", "sections": ["70"], "artifacts": [],
        "agents": ["redactor", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-en", "depuracion-redundancias-en", "fundamentos-tesis", "lectura-tesis"],
        "next": "fase_t8_final",
    },
    {
        "id": "fase_t8_final", "kind": "step", "modalidad": "final", "name": "Productos, conclusiones y trabajo futuro",
        "desc": "Solo modalidad final: productos académicos obtenidos, generados desde los datos, y conclusiones con el veredicto de cada hipótesis y el trabajo futuro.",
        "gate": "GT10", "sections": ["63", "64"], "artifacts": [],
        "agents": ["redactor", "investigador", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-en", "lectura-tesis"], "next": "fase_t9",
    },
    {
        "id": "fase_t9", "kind": "step", "name": "Preliminares",
        "desc": "Portadas y declaración UNAL, Resumen en español, Abstract, agradecimientos, lista de siglas y símbolos y declaración de uso de IA, escritos con el cuerpo ya cerrado.",
        "gate": "GT11", "sections": ["46", "47", "48", "50", "65"], "optional_sections": ["46", "47"], "artifacts": ["redaccion/datos_proyecto.tex"],
        "agents": ["redactor", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-en", "estilo-natural-es"], "next": "fase_t10",
    },
    {
        "id": "fase_t10", "kind": "step", "name": "Auditoría final",
        "desc": "Trazabilidad entre problema, objetivos, capítulos y conclusiones, citas, cifras, redundancia entre secciones y compilación del PDF.",
        "gate": "GT12", "sections": [], "artifacts": ["redaccion/main.pdf"],
        "agents": ["revisor-redundancia", "redactor", "grant-flow-auditor", "revisor"],
        "skills": ["depuracion-redundancias-en", "lectura-tesis"], "next": "done",
    },
]


def units_for_modalidad(modalidad: str | None) -> list[dict[str, Any]]:
    """The units of one modality in pipeline order; an unknown value is `propuesta`."""
    modalidad = modalidad if modalidad in MODALIDADES else MODALIDADES[0]
    by_id = {u["id"]: u for u in UNITS}
    kept = [dict(u) for u in UNITS if u.get("modalidad", modalidad) == modalidad]
    ids = {u["id"] for u in kept}
    for unit in kept:
        nxt = unit["next"]
        while nxt not in ids and nxt in by_id:
            nxt = by_id[nxt]["next"]
        unit["next"] = nxt
    return kept

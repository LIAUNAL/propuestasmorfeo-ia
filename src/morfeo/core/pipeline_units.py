"""Inventario canónico de las unidades del pipeline y sus compuertas.

Fuente única de los ids de unidad, de la compuerta de cada una y de los alias con
los que los artefactos las nombran. La tabla de
`.claude/commands/_propuesta-steps.md` se declara SSOT y esta lista la transcribe;
`tests/test_pipeline_units.py` ata las dos, de modo que una divergencia falle ahí
y no en el tablero.

Antes de este módulo el mismo modelo estaba escrito tres veces y las tres se
contradecían: la lista canónica de `status.py` no tenía `G1a` ni `G1b`, que la
corrida de referencia sí pasó (hoy `G1b` es la compuerta de los árboles y
`G1c` la del corpus SOTA), y en su lugar llevaba `G6` y `G6.45`, que la tabla
declara sin compuerta. El `13/13` que reportaba la corrida era la coincidencia de
dos treces distintos.
"""

from __future__ import annotations

from typing import Any

from . import tesis_units

# --- Compuertas canónicas -------------------------------------------------
# El id numérico es el que usan los artefactos de una corrida. Los nombres en
# prosa de la tabla de pasos y las variantes que aparecen en los artefactos son
# alias que resuelven a él.

GATE_INFO: dict[str, dict[str, str]] = {
    "G0.5": {
        "name": "Ajuste de Guía al TDR",
        "phase": "Fase 0",
        "reviewer": "Usuario",
        "criteria": "Tabla de secciones del TDR aprobada y ajustada.",
    },
    "G1a": {
        "name": "Scoping Temprano y Subproblemas",
        "phase": "Fase 1a",
        "reviewer": "Revisor",
        "criteria": "Bibliografía de encuadre, scoping en codebase-memory y subproblemas tempranos mutuamente excluyentes.",
    },
    "G1b": {
        "name": "Árbol de Problemas y Árbol de Objetivos",
        "phase": "Fase 1b",
        "reviewer": "Revisor",
        "criteria": "Árbol de problemas y árbol de objetivos con las reglas MGA, sin hallazgos de error en check_run.",
    },
    "GTerritorio": {
        "name": "Alianza y territorio (flujo SGR)",
        "phase": "Fase 1b SGR",
        "reviewer": "Revisor & Usuario",
        "criteria": "Entidades de la alianza con tipo, rol, departamento y aportes, y demandas territoriales copiadas textuales del TdR con su fuente y ligadas a causas y objetivos específicos, sin hallazgos de error en alianza_territorio_sgr.py check; el usuario las aprueba en la pestaña Alianza y territorio.",
    },
    "G1c": {
        "name": "Corpus SOTA y Semilla Bibliográfica",
        "phase": "Fase 1c",
        "reviewer": "Revisor",
        "criteria": "Corpus Q1/Q2 expandido, WRITE-REFS y los índices del vault construidos una sola vez.",
    },
    "G1": {
        "name": "MGA Resumido y Descripción del Problema",
        "phase": "Fase 1",
        "reviewer": "Revisor",
        "criteria": "MGA resumido con problema central, contexto, causas, magnitud y tabla de indicadores; §3 derivada de él.",
    },
    "G2": {
        "name": "Estado del Arte e Hipótesis",
        "phase": "Fase 2",
        "reviewer": "Revisor",
        "criteria": "≥30 referencias Q1/Q2 recientes e hipótesis falsable.",
    },
    "G3": {
        "name": "Justificación y Pertinencia",
        "phase": "Fase 3",
        "reviewer": "Revisor",
        "criteria": "Alineación ODS, PND y pertinencia tecnológica con TRL 6 o 7.",
    },
    "G4": {
        "name": "Objetivos General y Específicos",
        "phase": "Fase 4",
        "reviewer": "Revisor",
        "criteria": "Correspondencia biyectiva 1:1 entre subproblemas y objetivos.",
    },
    "G4.cv": {
        "name": "Cadena de valor (flujo SGR)",
        "phase": "Fase 4 SGR",
        "reviewer": "Revisor & Usuario",
        "criteria": "Productos del catálogo DNP con indicador y meta, dos o más actividades técnicas por producto con código, ruta crítica y meses, sin hallazgos de error en cadena_valor_sgr.py check; el usuario la aprueba en la pestaña Cadena de valor.",
    },
    "G5": {
        "name": "Marco Conceptual y Equipo",
        "phase": "Fase 5",
        "reviewer": "Revisor",
        "criteria": "Teoría fundamental y roles de equipo derivados de objetivos.",
    },
    "GProductos": {
        "name": "Productos, talento e indicadores (flujo SGR)",
        "phase": "Fase 5 SGR",
        "reviewer": "Revisor & Usuario",
        "criteria": "Productos CTeI con el mínimo de la convocatoria cumplido y los adicionales marcados con su categoría y ligados a los productos de la cadena de valor, estrategia de divulgación con públicos, medios, productos, responsable, cronograma y costo, talento humano con los mínimos de la convocatoria e indicadores de gestión con supervisión e informes técnico-financieros y su periodicidad, sin hallazgos de error en productos_sgr.py check; el usuario los aprueba en la pestaña Productos e indicadores.",
    },
    "G5.5": {
        "name": "Metodología y Diagrama TikZ",
        "phase": "Fase 5.5",
        "reviewer": "Revisor",
        "criteria": "Cadena de valor por fase, causalidad y esquema metodológico.",
    },
    "G6.3": {
        "name": "Anexos que costea el presupuesto (flujo SGR)",
        "phase": "Fase 6.3",
        "reviewer": "Revisor",
        "criteria": "Participantes, población, alternativas y riesgos según la MGA, listos para que §13 costee su manejo y su mitigación.",
    },
    "GComponentes": {
        "name": "TRL y componentes transversales (flujo SGR)",
        "phase": "Fase 5.5 SGR",
        "reviewer": "Revisor & Usuario",
        "criteria": "Ruta del TRL con tipología, nivel de entrada respaldado por evidencia, hitos de maduración ligados a actividades de la cadena de valor y plan de verificación del nivel de salida; transferencia, apropiación social con sus siete elementos, sostenibilidad, uso posterior y medidas diferenciales, sin hallazgos de error en componentes_sgr.py check; el usuario los aprueba en la pestaña TRL y componentes.",
    },
    "G6.4": {
        "name": "Presupuesto Financiero",
        "phase": "Fase 6.4",
        "reviewer": "Revisor",
        "criteria": "Aritmética exacta de rubros, topes y cofinanciación institucional.",
    },
    "G6.46": {
        "name": "Articulación Territorial y Comunitaria",
        "phase": "Fase 6.46",
        "reviewer": "Revisor",
        "criteria": "Estrategia de anclaje territorial y apropiación social del conocimiento.",
    },
    "GCausas": {
        "name": "Causas directas (flujo SGR)",
        "phase": "Fase 1a SGR",
        "reviewer": "Usuario",
        "criteria": "Los 3 subproblemas se acomodan a las 3 causas plantilla de IA aplicada (levantamiento de datos, plataforma y modelos, apropiación) o se reemplazan por 3 causas raíz propuestas en modo exploratorio, en lenguaje MGA.",
    },
    "G6.47": {
        "name": "Anexos MGA (flujo SGR)",
        "phase": "Fase 6.47",
        "reviewer": "Revisor",
        "criteria": "Alineación con planes, cadena de valor con su evaluación y marco lógico según la MGA; identificación, demandas territoriales, matriz de responsabilidades, idoneidad de las entidades y fuentes de financiación coherentes con la alianza y el presupuesto.",
    },
    "G6.5": {
        "name": "Front-Matter y Síntesis",
        "phase": "Fase 6.5",
        "reviewer": "Revisor",
        "criteria": "Resumen ejecutivo, palabras clave y unicidad del título.",
    },
    "GRequisitos": {
        "name": "Requisitos y anexos (flujo SGR)",
        "phase": "Fase 6.9 SGR",
        "reviewer": "Revisor & Usuario",
        "criteria": "Requisitos habilitantes de la convocatoria con su estado, entidad responsable y documento adjunto, o la justificación de un no_aplica en un requisito condicionado; cifras declaradas del SIGP, el Anexo 1, el Anexo 3 y la MGA Web coherentes con el presupuesto y la alianza; licencias y permisos con norma, responsable y momento del trámite, o la justificación de que no aplican, sin hallazgos de error en requisitos_sgr.py check; el usuario los aprueba en la pestaña Requisitos y anexos.",
    },
    "G7": {
        "name": "Auditoría Final y Ensamble",
        "phase": "Fase 7",
        "reviewer": "Revisor & Coordinador",
        "criteria": "Auditoría cruzada integral, 0 errores en LaTeX y compilación PDF.",
    },
}

# Nombres en prosa que usa la tabla de pasos. La prueba de deriva exige que
# sigan apareciendo en ella.
GATE_ALIASES: dict[str, str] = {
    "G budget": "G6.4",
    "G comunidades": "G6.46",
    "G anexos": "G6.47",
    "G causas": "GCausas",
    "G territorio": "GTerritorio",
    "G cadena": "G4.cv",
    "G productos": "GProductos",
    "G componentes": "GComponentes",
    "G front": "G6.5",
    "G requisitos": "GRequisitos",
    "G final": "G7",
}

# Variantes que aparecen en artefactos de corridas, no en la tabla.
ARTIFACT_ALIASES: dict[str, str] = {
    "G-Presupuesto": "G6.4",
}

# Etiquetas que nombran a una unidad **sin** compuerta. `G6` y `G6.45` las usó la
# corrida de referencia porque la lista canónica vieja las inventaba para `fase6`
# y `fase6_45`. Resuelven a None: no son compuertas.
LEGACY_GATELESS_LABELS = frozenset({"G6", "G6.45", "none", "n/a", "—", "-", ""})


def normalise_gate(raw: Any) -> str | None:
    """Resuelve el nombre de una compuerta a su id canónico, o a None si es una
    etiqueta sin compuerta. Un valor desconocido también cae a None: inventar una
    compuerta es justo el defecto que este módulo existe para evitar."""
    if raw is None:
        return None
    value = str(raw).strip()
    if value in LEGACY_GATELESS_LABELS:
        return None
    if value in GATE_ALIASES:
        return GATE_ALIASES[value]
    if value in ARTIFACT_ALIASES:
        return ARTIFACT_ALIASES[value]
    return value if value in GATE_INFO or value in tesis_units.GATE_INFO else None


# --- Unidades -------------------------------------------------------------
# `kind`: "pre" para el intake (no aparece como `next_step` después del intake),
# "step" para las unidades que la tabla de pasos encadena.
# `sections`: secciones del manuscrito que produce, por número, tal como aparecen
# en `redaccion/sections/NN_*.tex`.
# `artifacts`: otros archivos que la unidad deja dentro de la corrida, relativos a
# RUN_ROOT; un `*` final acepta cualquier archivo de esa carpeta. Con las
# secciones, son lo que el tablero comprueba para dar la unidad por cumplida.
# `skills`: skills del marco que la unidad levanta.
# `flujo`: solo en las unidades exclusivas de un flujo (hoy, las causas directas,
# la alianza, la cadena de valor, los productos, los componentes, los requisitos y
# los anexos MGA del flujo SGR). Las demás corren en todos los flujos; ver `units_for_flujo`.
# `agents_flujo`: agentes que una unidad común suma solo en un flujo (hoy, el
# juez SGR asesor al final de la Fase 7). `units_for_flujo` los agrega a
# `agents` del flujo que corresponde y quita la clave de la copia.
# `artifacts_flujo`: archivos que una unidad común deja solo en un flujo (hoy, los
# datos del presupuesto y de los hitos del flujo SGR). `units_for_flujo` los suma
# a `artifacts` del flujo que corresponde y quita la clave de la copia.
# `AGENT_REPLACEMENTS_FLUJO` (abajo): agentes que un flujo despacha en lugar de
# otro en todas sus unidades. En el flujo SGR el revisor de estilo SGR corre
# donde el flujo base corre `grant-flow-auditor`; el inventario no cambia.

PIPELINE_UNITS: list[dict[str, Any]] = [
    {
        "id": "fase0",
        "kind": "pre",
        "name": "Intake y enrutamiento de insumos",
        "desc": "Ingesta, clasificación y extracción de los insumos del usuario (documentos base, TDR, papers y enlaces) para estructurar el contexto compartido de la propuesta.",
        "gate": "G0.5",
        "sections": [],
        "artifacts": ["artefactos/insumos.md"],
        "agents": ["insumos-observador"],
        "skills": [],
        "next": "fase1a",
    },
    {
        "id": "g0_5",
        "kind": "pre",
        "name": "Guía ajustada al TDR (opcional)",
        "desc": "Cotejo preliminar de las secciones de la guía frente a los términos de referencia de la convocatoria, fijando requisitos específicos y restricciones formales.",
        "gate": None,
        "sections": [],
        "artifacts": ["artefactos/guia_ajustada_TDR.md"],
        "agents": [],
        "skills": [],
        "next": "fase1a",
    },
    {
        "id": "fase1a",
        "kind": "step",
        "name": "Scoping temprano y subproblemas",
        "desc": "Búsqueda bibliográfica de encuadre en el grafo de conocimiento para delimitar el alcance temático y postular los tres subproblemas preliminares mutuamente excluyentes.",
        "gate": "G1a",
        "sections": [],
        "artifacts": ["artefactos/scoping/papers/*"],
        "agents": ["bibliografo-propuesta", "investigador"],
        "skills": [],
        "next": "fase1a_sgr",
    },
    {
        "id": "fase1a_sgr",
        "kind": "step",
        "flujo": "sgr",
        "name": "Causas directas SGR",
        "desc": "Solo flujo SGR: compuerta que acomoda los tres subproblemas a las tres causas plantilla de un proyecto de IA aplicada (levantamiento de datos, plataforma y modelos, apropiación) o, en modo exploratorio, propone tres causas raíz desde la idea y el estado del arte.",
        "gate": "GCausas",
        "sections": [],
        "artifacts": ["artefactos/arboles/causas_directas.md"],
        "agents": ["investigador"],
        "skills": [],
        "next": "fase1b",
    },
    {
        "id": "fase1b",
        "kind": "step",
        "name": "Árbol de problemas y árbol de objetivos",
        "desc": "Construcción del árbol de problemas a partir de los subproblemas y de su espejo positivo, el árbol de objetivos, con las reglas de la MGA en ambos flujos; la figura TikZ del árbol se valida en el bucle de figuras.",
        "gate": "G1b",
        "sections": [],
        "artifacts": ["artefactos/arboles/arbol_problemas.md", "artefactos/arboles/arbol_objetivos.json"],
        "agents": ["investigador", "disenador-tikz", "revisor-figuras", "revisor"],
        "skills": [],
        "next": "fase1b_sgr",
    },
    {
        "id": "fase1b_sgr",
        "kind": "step",
        "flujo": "sgr",
        "name": "Alianza y territorio",
        "desc": "Solo flujo SGR: estructura la alianza (entidades, tipo, rol, departamento, aportes, grupos y trayectoria) y las demandas territoriales copiadas textuales del TdR, ligadas a las causas y objetivos del árbol; las valida `scripts/alianza_territorio_sgr.py check` y el usuario las aprueba en la pestaña Alianza y territorio.",
        "gate": "GTerritorio",
        "sections": [],
        "artifacts": ["artefactos/sgr/alianza.json", "artefactos/sgr/territorio.json"],
        "agents": ["insumos-observador", "investigador", "revisor"],
        "skills": [],
        "next": "fase1c",
    },
    {
        "id": "fase1c",
        "kind": "step",
        "name": "Corpus SOTA y semilla bibliográfica",
        "desc": "Consolidación del corpus de literatura Q1/Q2 reciente, extrayendo las referencias semilla e indexando el grafo de papers y el vault de conocimiento.",
        "gate": "G1c",
        "sections": [],
        "artifacts": ["redaccion/refs.bib"],
        "agents": ["bibliografo-propuesta"],
        "skills": [],
        "next": "fase1",
    },
    {
        "id": "fase1",
        "kind": "step",
        "name": "MGA resumido y descripción del problema",
        "desc": "Redacción del MGA resumido (problema central del árbol, contexto, expansión de las tres causas directas y magnitud con tabla de indicadores de línea base) y, a partir de él, de la descripción del problema (§3) con la pregunta central.",
        "gate": "G1",
        "sections": ["03"],
        "artifacts": ["artefactos/mga_resumido.md"],
        "agents": ["investigador", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-es"],
        "next": "fase2",
    },
    {
        "id": "fase2",
        "kind": "step",
        "name": "Estado del arte e hipótesis",
        "desc": "Construcción del estado del arte con referencias Q1/Q2 (§4), formulación de la hipótesis falsable (§5) y elaboración del mapa visual del estado del arte.",
        "gate": "G2",
        "sections": ["04", "05"],
        "artifacts": [],
        "agents": ["bibliografo-propuesta", "investigador", "grant-flow-auditor", "disenador-tikz", "revisor"],
        "skills": ["estilo-natural-es"],
        "next": "fase3",
    },
    {
        "id": "fase3",
        "kind": "step",
        "name": "Justificación y pertinencia",
        "desc": "Elaboración de la justificación y pertinencia (§2), articulando la solución con los ODS, el PND y el nivel de madurez tecnológica TRL 6 o 7.",
        "gate": "G3",
        "sections": ["02"],
        "artifacts": [],
        "agents": ["redactor", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-es", "depuracion-redundancias-es"],
        "next": "fase4",
    },
    {
        "id": "fase4",
        "kind": "step",
        "name": "Objetivo general y objetivos específicos",
        "desc": "Formulación del objetivo general (§6) y los tres objetivos específicos (§7), garantizando una correspondencia biyectiva estricta con los subproblemas.",
        "gate": "G4",
        "sections": ["06", "07"],
        "artifacts": [],
        "agents": ["investigador", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-es"],
        "next": "fase4_sgr",
    },
    {
        "id": "fase4_sgr",
        "kind": "step",
        "flujo": "sgr",
        "name": "Cadena de valor",
        "desc": "Solo flujo SGR: siembra la cadena de valor desde el árbol de objetivos aprobado (`scripts/cadena_valor_sgr.py init`), con productos del catálogo DNP, indicador y meta por objetivo específico y actividades técnicas con código, ruta crítica y meses; la valida con `check` y el usuario la aprueba en la pestaña Cadena de valor.",
        "gate": "G4.cv",
        "sections": [],
        "artifacts": ["artefactos/sgr/cadena_valor.json"],
        "agents": ["investigador", "revisor"],
        "skills": [],
        "next": "fase5",
    },
    {
        "id": "fase5",
        "kind": "step",
        "name": "Marco conceptual y equipo de trabajo",
        "desc": "Desarrollo de los fundamentos teóricos (§8) y conformación del equipo de trabajo (§9), derivando roles operativos directamente de los objetivos específicos.",
        "gate": "G5",
        "sections": ["08", "09"],
        "artifacts": [],
        "agents": ["investigador", "redactor", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-es"],
        "next": "fase5_sgr",
    },
    {
        "id": "fase5_sgr",
        "kind": "step",
        "flujo": "sgr",
        "name": "Productos, talento e indicadores",
        "desc": "Solo flujo SGR: productos CTeI por encima del mínimo de la convocatoria, estrategia de divulgación pública de la ciencia, talento humano a vincular con los mínimos de la convocatoria e indicadores de gestión como datos en `artefactos/sgr/productos.json`, ligados a los productos de la cadena de valor; los valida `scripts/productos_sgr.py check`, `render` genera §36 y §37 (y §15 en la Fase 6.45) y el usuario los aprueba en la pestaña Productos e indicadores.",
        "gate": "GProductos",
        "sections": ["36", "37"],
        "artifacts": ["artefactos/sgr/productos.json"],
        "agents": ["investigador", "redactor", "revisor-estilo-sgr", "revisor"],
        "skills": [],
        "next": "fase5_5",
    },
    {
        "id": "fase5_5",
        "kind": "step",
        "name": "Metodología y diagrama metodológico",
        "desc": "Estructuración de la metodología (§10) por fases y cadena de valor, junto con la especificación y verificación determinista del diagrama en TikZ.",
        "gate": "G5.5",
        "sections": ["10"],
        "artifacts": [],
        "agents": ["redactor", "grant-flow-auditor", "disenador-tikz", "revisor-figuras", "revisor"],
        "skills": ["estilo-natural-es"],
        "next": "fase5_5_sgr",
    },
    {
        "id": "fase5_5_sgr",
        "kind": "step",
        "flujo": "sgr",
        "name": "TRL y componentes transversales",
        "desc": "Solo flujo SGR: ruta y verificación del TRL, transferencia, apropiación social del conocimiento con sus siete elementos, sostenibilidad, uso posterior y medidas diferenciales como datos en `artefactos/sgr/componentes.json`, ligados a las actividades de la cadena de valor; los valida `scripts/componentes_sgr.py check`, `render` genera §31 a §35 y el usuario los aprueba en la pestaña TRL y componentes.",
        "gate": "GComponentes",
        "sections": ["31", "32", "33", "34", "35"],
        "artifacts": ["artefactos/sgr/componentes.json"],
        "agents": ["investigador", "redactor", "revisor-estilo-sgr", "revisor"],
        "skills": [],
        "next": "fase6",
    },
    {
        "id": "fase6",
        "kind": "step",
        "name": "Resultados esperados y consideraciones éticas",
        "desc": "Definición de los resultados e impactos esperados (§11) y fundamentación de las consideraciones éticas y de gestión de datos (§12).",
        "gate": None,
        "sections": ["11", "12"],
        "artifacts": [],
        "agents": ["redactor", "grant-flow-auditor"],
        "skills": ["estilo-natural-es"],
        "next": "fase6_3",
    },
    {
        "id": "fase6_3",
        "kind": "step",
        "flujo": "sgr",
        "name": "Anexos previos al presupuesto",
        "desc": "Solo flujo SGR: participantes, población, alternativas y riesgos, en el orden de la MGA, porque el presupuesto (§13) costea el manejo de los participantes y la mitigación de los riesgos.",
        "gate": "G6.3",
        "sections": ["20", "21", "22", "24"],
        "artifacts": [],
        "agents": ["redactor", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-es"],
        "next": "fase6_4",
    },
    {
        "id": "fase6_4",
        "kind": "step",
        "name": "Presupuesto",
        "desc": "Construcción del presupuesto (§13) detallando rubros, contrapartidas y cofinanciación con balance aritmético verificable conforme al TDR.",
        "gate": "G6.4",
        "sections": ["13"],
        "artifacts": [],
        "artifacts_flujo": {"sgr": ["artefactos/sgr/presupuesto.json"]},
        "agents": ["presupuestador", "revisor"],
        "skills": ["estilo-natural-es"],
        "next": "fase6_45",
    },
    {
        "id": "fase6_45",
        "kind": "step",
        "name": "Cronograma, productos y bibliografía",
        "desc": "Planificación del cronograma de actividades (§14, Gantt), consolidación de la tabla de productos entregables (§15) y bibliografía en BibTeX APA (§16).",
        "gate": None,
        "sections": ["14", "15", "16"],
        "artifacts": [],
        "artifacts_flujo": {"sgr": ["artefactos/sgr/hitos.json"]},
        "agents": ["redactor", "bibliografo-propuesta", "grant-flow-auditor"],
        "skills": ["estilo-natural-es"],
        "next": "fase6_46",
    },
    {
        "id": "fase6_46",
        "kind": "step",
        "name": "Articulación comunitaria y apropiación social",
        "desc": "Diseño de la articulación comunitaria territorial (§17) y el plan de apropiación social del conocimiento (§18) con las comunidades de interés.",
        "gate": "G6.46",
        "sections": ["17", "18"],
        "artifacts": [],
        "agents": ["redactor", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-es", "depuracion-redundancias-es"],
        "next": "fase6_47",
    },
    {
        "id": "fase6_47",
        "kind": "step",
        "flujo": "sgr",
        "name": "Anexos MGA",
        "desc": "Solo flujo SGR: alineación con los planes de desarrollo, cadena de valor con su evaluación y matriz de marco lógico, más identificación, demandas territoriales y matriz de responsabilidades (renderizadas desde los datos de la alianza), idoneidad y trayectoria de las entidades y resumen de fuentes de financiación (renderizado desde el presupuesto).",
        "gate": "G6.47",
        "sections": ["19", "23", "25", "26", "27", "28", "29", "30"],
        "artifacts": [],
        "agents": ["redactor", "presupuestador", "revisor-redundancia", "revisor"],
        "skills": ["estilo-natural-es"],
        "next": "fase6_5",
    },
    {
        "id": "fase6_5",
        "kind": "step",
        "name": "Front-matter y síntesis",
        "desc": "Redacción del resumen técnico, resumen ejecutivo institucional, palabras clave y verificación final del título definitivo en el encabezado.",
        "gate": "G6.5",
        "sections": ["00"],
        "artifacts": [],
        "agents": ["redactor", "grant-flow-auditor", "revisor"],
        "skills": ["estilo-natural-es"],
        "next": "fase6_9_sgr",
    },
    {
        "id": "fase6_9_sgr",
        "kind": "step",
        "flujo": "sgr",
        "name": "Requisitos y anexos",
        "desc": "Solo flujo SGR: lista de los requisitos habilitantes de la convocatoria y del aval institucional, con estado, entidad responsable y documento adjunto, cifras declaradas de los anexos (SIGP, Anexo 1, Anexo 3 y MGA Web) y licencias y permisos como datos en `artefactos/sgr/requisitos.json`; `scripts/requisitos_sgr.py init` lo siembra desde la rúbrica, `scripts/requisitos_sgr.py check` lo valida, `render` genera §38 y §39 y el usuario marca los requisitos y los aprueba en la pestaña Requisitos y anexos.",
        "gate": "GRequisitos",
        "sections": ["38", "39"],
        "artifacts": ["artefactos/sgr/requisitos.json"],
        "agents": ["investigador", "redactor", "revisor-estilo-sgr", "revisor"],
        "skills": [],
        "next": "fase7",
    },
    {
        "id": "fase7",
        "kind": "step",
        "name": "Auditoría final y ensamble",
        "desc": "Auditoría cruzada integral de dependencias, verificación de consistencia entre secciones, ensamble del documento y compilación del PDF final.",
        "gate": "G7",
        "sections": [],
        "artifacts": ["redaccion/main.tex"],
        "agents": ["revisor-redundancia", "revisor", "coordinador-propuesta"],
        "agents_flujo": {"sgr": ["juez-sgr"]},
        "skills": ["estilo-natural-es", "depuracion-redundancias-es"],
        "next": "done",
    },
]


AGENT_REPLACEMENTS_FLUJO: dict[str, dict[str, str]] = {
    "sgr": {"grant-flow-auditor": "revisor-estilo-sgr"},
}


def units_for_flujo(flujo: str | None, modalidad: str | None = None) -> list[dict[str, Any]]:
    """Inventario de unidades de un flujo (`base` o `sgr`), en orden de pipeline.

    Un flujo desconocido es el base. Las unidades exclusivas de otro flujo se
    omiten y el `next` de la unidad previa salta sobre ellas, de modo que el
    flujo base nunca espera una compuerta que no le corresponde. Devuelve copias:
    el inventario canónico no se toca. Una unidad común suma los agentes que
    declara en `agents_flujo` y los archivos de `artifacts_flujo` para este
    flujo, y cada agente que el flujo
    reemplaza (`AGENT_REPLACEMENTS_FLUJO`) se lista con su reemplazo.
    El flujo `tesis` tiene su propio inventario (`tesis_units`), según la modalidad.
    """
    if flujo == "tesis":
        return tesis_units.units_for_modalidad(modalidad)
    flujo = flujo if flujo in ("base", "sgr") else "base"
    kept = [dict(u) for u in PIPELINE_UNITS if u.get("flujo", flujo) == flujo]
    ids = {u["id"] for u in kept}
    by_id = {u["id"]: u for u in PIPELINE_UNITS}
    replacements = AGENT_REPLACEMENTS_FLUJO.get(flujo, {})
    for unit in kept:
        extra = unit.pop("agents_flujo", {}).get(flujo, [])
        if extra:
            unit["agents"] = [*unit["agents"], *extra]
        extra_files = unit.pop("artifacts_flujo", {}).get(flujo, [])
        if extra_files:
            unit["artifacts"] = [*unit["artifacts"], *extra_files]
        if replacements:
            unit["agents"] = [replacements.get(a, a) for a in unit["agents"]]
        nxt = unit.get("next")
        while nxt and nxt not in ids and nxt in by_id:
            nxt = by_id[nxt].get("next")
        if "next" in unit:
            unit["next"] = nxt
    return kept


def canonical_gates(flujo: str | None = None, modalidad: str | None = None) -> list[dict[str, Any]]:
    """Compuertas en orden de pipeline, una por unidad que declare una.

    El orden es el del pipeline y no el alfabético: la lista alimenta el
    flujograma del tablero y su numeración visible. Con `flujo`, solo las
    compuertas de ese flujo; sin él, todas.
    """
    gates: list[dict[str, Any]] = []
    seen: set[str] = set()
    for unit in (PIPELINE_UNITS if flujo is None else units_for_flujo(flujo, modalidad)):
        gate = unit.get("gate")
        if not gate or gate in seen:
            continue
        seen.add(gate)
        info = GATE_INFO.get(gate) or tesis_units.GATE_INFO.get(gate)
        if info is None:
            raise KeyError(
                f"la unidad {unit['id']} declara la compuerta {gate}, que no está en GATE_INFO"
            )
        gates.append({"id": gate, **info})
    return gates


def unit_by_id(unit_id: str) -> dict[str, Any] | None:
    for unit in PIPELINE_UNITS:
        if unit["id"] == unit_id:
            return unit
    return None


def unit_for_gate(gate_id: str) -> dict[str, Any] | None:
    canonical = normalise_gate(gate_id)
    if canonical is None:
        return None
    for unit in PIPELINE_UNITS:
        if unit.get("gate") == canonical:
            return unit
    return None

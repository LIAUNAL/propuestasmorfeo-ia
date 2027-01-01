/**
 * Source of `docs/diagrams/morfeo-tesis-flow.html`, the general flow the
 * dashboard shows in a `tesis` project: phases T0 to T10, gates GT1 to GT12 and
 * both modalities. Its phases come from `.claude/commands/_tesis-steps.md`; a
 * test compares the gates with `src/morfeo/core/tesis_units.py`.
 *
 *   node docs/diagrams/tesis-flow.build.mjs
 */
import { A, K, S, at, buildFlow, e, flowDocument, gate, main, n } from './flow-kit.mjs';

const STEPS = '.claude/commands/_tesis-steps.md';
const TESIS = 'scripts/tesis.py';
const recipe = (heading) => at(STEPS, new RegExp(`^### Fase ${heading}`), 10);

export const NODE_PURPOSES = {};
/** A node with the two lines of purpose the dashboard shows when it is clicked. */
const p = (id, lane, col, type, label, sublabel, sources, line1, line2) => {
  NODE_PURPOSES[id] = { title: label, line1, line2 };
  return n(id, lane, col, type, label, sublabel, sources);
};

const lanes = [
  ['cli', '0 · Proyecto de tesis'],
  ['t0', 'T0 · Intake'],
  ['t1', 'T1 · Problema y pregunta'],
  ['t2', 'T2 · Estado del arte por familias'],
  ['t3', 'T3 · Hipótesis, objetivos y aportes'],
  ['t45', 'T4 y T5 · Motivación, materiales y métodos'],
  ['prop', 'Solo propuesta · T6 Metodología y T7 Resultados y cronograma'],
  ['fin6', 'Solo final · T6 Conexión con papersmith'],
  ['fin7', 'Solo final · T7 Capítulos y T8 Conclusiones'],
  ['t9', 'T9 y T10 · Preliminares y auditoría final'],
  ['ases', 'Comandos asesores y tablero'],
  ['cal', 'Transversal · Guía, estilo y telemetría'],
];

const nodes = [
  p('init', 'cli', 0, 'frontend', 'morfeo init', '--flujo tesis --modalidad', at('src/morfeo/cli.py', /Solo con --flujo tesis/),
    'Crea el proyecto con el flujo tesis y su modalidad: propuesta o final.',
    'El manuscrito de una tesis va siempre en inglés; el proyecto no admite otro idioma.'),
  p('plantilla', 'cli', 1, 'database', 'plantilla-tesis/', 'plantilla UNAL', S('plantilla-tesis/main.tex', 1, 40),
    'Aporta las portadas, la clase y el orden de capítulos de la plantilla UNAL de tesis.',
    'Cada sección se imprime solo si su archivo existe, así que main.tex no se reescribe.'),
  p('estructura', 'cli', 2, 'database', 'estructura.json', 'datos que deben coincidir', at(TESIS, /^def empty_structure/, 22),
    'Guarda subproblemas, objetivos, hipótesis, aportes, datos, actividades y papers.',
    'Lo que se repite entre capítulos se escribe aquí primero y luego en la prosa.'),
  p('tesispy', 'cli', 3, 'messagebus', 'tesis.py', 'render, check y papers', at(TESIS, /^def build_parser/, 30),
    'Genera las tablas de trazabilidad, datos, resultados, cronograma y productos.',
    'Con check verifica extensión, referencias, mapeo 1:1 y cifras antes de cada compuerta.'),
  p('analizar', 't0', 0, 'frontend', '/propuesta-analizar', 'intake de la tesis', recipe('0 '),
    'Confirma con el estudiante el tema, el programa y la modalidad.',
    'No hay Fase 0.5: el reglamento del programa entra como insumo y no ajusta la guía.'),
  p('insumosObs', 't0', 1, 'backend', 'insumos-observador', 'proyecto, papers y normas', A('insumos-observador'),
    'Lee el proyecto aprobado, los papers propios y el reglamento del programa.',
    'Estructura ese material para que lo compartan los demás agentes.'),
  p('insumosMd', 't0', 2, 'database', 'insumos.md', 'contexto compartido', recipe('0 '),
    'Reúne el inventario y los extractos de los insumos del estudiante.',
    'Es el contexto que recibe cada fase, junto con el bloque de la guía que le toca.'),
  p('papersT0', 't0', 3, 'messagebus', 'tesis.py vincular', 'papers ya escritos', at('scripts/tesis_papers.py', /^def link/, 30),
    'Vincula los papers de papersmith que el estudiante ya terminó, en cualquier modalidad.',
    'Su related work queda listo para el estado del arte; el objetivo se asigna en T3.'),

  p('bibT1', 't1', 0, 'backend', 'bibliografo-propuesta', 'cinco papers de encuadre', A('bibliografo-propuesta'),
    'Reúne cinco papers para delimitar el tema antes de fijar el problema.',
    'Quedan en artefactos/scoping/papers/ y abren el corpus de la tesis.'),
  p('invT1', 't1', 1, 'backend', 'investigador', 'tres subproblemas y §1.2', A('investigador'),
    'Propone tres subproblemas (un cuarto es opcional), sus familias de métodos y la pregunta.',
    'El estudiante los aprueba antes de que se redacte el planteamiento (§1.2).'),
  p('tikzT1', 't1', 2, 'backend', 'disenador-tikz', 'árbol de problemas', A('disenador-tikz'),
    'Escribe la especificación del árbol de problemas; figura.py la dibuja y la audita.',
    'El revisor de figuras juzga la escala, el centrado y la legibilidad.'),
  p('gt1', 't1', 3, 'security', 'GATE GT1', 'problema y pregunta', recipe('T1 '),
    'Revisa que los subproblemas sean excluyentes y que la pregunta los recoja.',
    'Antes corren el auditor de prosa y tesis.py check; con errores no se despacha el revisor.'),

  p('bibT2', 't2', 0, 'backend', 'bibliografo-propuesta', 'corpus por familia', A('bibliografo-propuesta'),
    'Amplía el corpus con cinco a diez trabajos por familia de métodos y escribe refs.bib.',
    'Parte del related work de los papers ya vinculados, si los hay.'),
  p('atlas', 't2', 1, 'external', 'constelacion-sota', 'constelación de papers', K('constelacion-sota'),
    'Dibuja la constelación del corpus con citas textuales de cada abstract.',
    'Sirve para ver qué familia está poco cubierta antes de redactar.'),
  p('soaT2', 't2', 2, 'backend', 'estado del arte', '§1.3, una tabla por bloque', at('guiaTesis_Agente.md', /^### Tesis §1\.3/, 30),
    'Redacta un bloque por subproblema, con sus familias y una tabla descrita en el texto.',
    'Pide al menos 40 referencias y cierra con un frente abierto por subproblema.'),
  p('gt2', 't2', 3, 'security', 'GATE GT2', 'extensión, tablas y citas', recipe('T2 '),
    'Comprueba extensión, referencias, familias y tablas del estado del arte.',
    'Conviene repetirla al pasar a la modalidad final si la literatura envejeció.'),

  p('invT3', 't3', 0, 'backend', 'investigador', 'objetivos e hipótesis', A('investigador'),
    'Formula el objetivo general, un específico y una hipótesis por subproblema, y los aportes.',
    'Los escribe en estructura.json y el estudiante los aprueba.'),
  p('renderT3', 't3', 1, 'messagebus', 'tesis.py render', 'tabla de trazabilidad', at(TESIS, /^def render_traceability/, 22),
    'Genera la tabla que liga subproblemas, objetivos, hipótesis y aportes.',
    'Las tablas tab_*.tex salen de los datos y nunca se editan a mano.'),
  p('escT3', 't3', 2, 'backend', 'investigador', '§2.1, §2.2 y §3', A('investigador'),
    'Redacta hipótesis, objetivos y aportes con el texto literal de la estructura.',
    'Cada objetivo específico atiende un subproblema, en correspondencia 1:1.'),
  p('planT3', 't3', 3, 'messagebus', 'tesis.py plan', 'papers por escribir', at('scripts/tesis_papers.py', /^def plan_state/, 26),
    'Propone un paper de papersmith para cada objetivo que no tiene uno; el estudiante lo aprueba.',
    'Entrega el comando smith init y sigue el estado de cada paper leyendo su carpeta.'),
  p('gt3', 't3', 4, 'security', 'GATE GT3', 'trazabilidad y plan', recipe('T3 '),
    'Revisa que ningún objetivo quede sin hipótesis ni aporte.',
    'Comprueba también que cada hipótesis diga cómo se pone a prueba y que los papers no se solapen.'),

  p('redT4', 't45', 0, 'backend', 'redactor', '§1.1 motivación', A('redactor'),
    'Escribe la motivación cuando el problema y el estado del arte ya están cerrados.',
    'La sostiene en el corpus consolidado, sin repetir el planteamiento.'),
  p('gt4', 't45', 1, 'security', 'GATE GT4', 'motivación sin repetir', recipe('T4 '),
    'El revisor recibe también §1.2 para detectar ideas repetidas.',
    'Al aprobarse, la tesis pasa a materiales y métodos.'),
  p('redT5', 't45', 2, 'backend', 'redactor', '§4.1 datos y §4.3 cómputo', A('redactor'),
    'Describe los conjuntos de datos y el entorno de cómputo con lo que informa el estudiante.',
    'Origen, tamaño, licencia y estado ético se preguntan; no se suponen.'),
  p('invT5', 't45', 3, 'backend', 'investigador', '§4.2 fundamentos', A('investigador'),
    'Expone los fundamentos teóricos que usan los objetivos, con una notación única.',
    'Los capítulos remiten a esta sección en lugar de repetir los conceptos.'),
  p('gt5', 't45', 4, 'security', 'GATE GT5', 'datos y fundamentos', recipe('T5 '),
    'Cierra los capítulos comunes a las dos modalidades.',
    'Desde aquí el flujo sigue por la propuesta o por la tesis final.'),

  p('redT6', 'prop', 0, 'backend', 'redactor', '§5P metodología', A('redactor'),
    'Redacta una sección de metodología por objetivo desde las actividades de la estructura.',
    'El estudiante confirma la duración en meses; el diagrama pasa por el bucle de figuras.'),
  p('gt6', 'prop', 1, 'security', 'GATE GT6', 'metodología por objetivo', recipe('T6 propuesta'),
    'Revisa que cada objetivo tenga actividades, datos y forma de validación.',
    'Las fechas deben caber en la duración declarada.'),
  p('redT7', 'prop', 2, 'backend', 'redactor', '§6P resultados y §7P', A('redactor'),
    'Escribe los resultados esperados con su entregable y su verificación, y el cronograma.',
    'Las dos tablas se generan desde estructura.json.'),
  p('gt7', 'prop', 3, 'security', 'GATE GT7', 'visto bueno del estudiante', recipe('T7 propuesta'),
    'Aprueba los resultados esperados y el cronograma de la propuesta.',
    'Ya aprobada, tesis.py modalidad la pasa a tesis final y conserva los capítulos 1 a 4.'),

  p('vincular', 'fin6', 4, 'messagebus', 'tesis.py vincular', 'un paper por objetivo', recipe('T6 final'),
    'Vincula los papers del plan que ya están escritos; los de T0 llegan listos.',
    'Morfeo solo lee cada proyecto y muestra la correspondencia que detectó entre secciones.'),
  p('confirmar', 'fin6', 3, 'messagebus', 'tesis.py confirmar', 'correspondencia revisada', at(TESIS, /"confirmar"/, 4),
    'Registra que el estudiante revisó la correspondencia de secciones del paper.',
    'También se piden la referencia y el permiso editorial para reutilizarlo.'),
  p('gt8', 'fin6', 2, 'security', 'GATE GT8', 'cada objetivo con paper', recipe('T6 final'),
    'Pasa cuando todos los objetivos tienen paper y todas las correspondencias están confirmadas.',
    'Si falta un paper, se planea y se escribe en papersmith o se vuelve a la propuesta.'),

  p('importar', 'fin7', 0, 'messagebus', 'tesis.py importar', 'capítulos desde papers', at(TESIS, /"importar"/, 4),
    'Arma un capítulo por paper con sus figuras, tablas y referencias.',
    'Avisa de citas faltantes y de figuras que no encontró.'),
  p('redT7f', 'fin7', 1, 'backend', 'redactor', '§5F capítulos', A('redactor'),
    'Escribe la apertura, el empalme con el capítulo anterior y el Summary.',
    'Remite a §4 en lo común y no cambia ninguna cifra del paper.'),
  p('gt9', 'fin7', 2, 'security', 'GATE GT9', 'capítulos sin cifras ajenas', recipe('T7 final'),
    'Revisa capítulo por capítulo que las cifras coincidan con las del paper.',
    'Detecta además estado del arte repetido y Summary incompletos.'),
  p('concl', 'fin7', 3, 'backend', 'investigador y redactor', '§6F y §7F', A('investigador'),
    'Propone el veredicto de cada hipótesis con la tabla o figura que lo respalda.',
    'Con la aprobación del estudiante se redactan productos, conclusiones y trabajo futuro.'),
  p('gt10', 'fin7', 4, 'security', 'GATE GT10', 'veredictos con evidencia', recipe('T8 final'),
    'Comprueba que la pregunta quede respondida y cada hipótesis tenga veredicto.',
    'El estudiante aprueba las conclusiones antes de los preliminares.'),

  p('redT9', 't9', 0, 'backend', 'redactor', 'abstract y preliminares', A('redactor'),
    'Escribe el abstract, el resumen en español, los símbolos y las portadas.',
    'Van al final porque toman sus cifras del cuerpo ya cerrado.'),
  p('gt11', 't9', 1, 'security', 'GATE GT11', 'preliminares', recipe('T9 '),
    'Verifica extensión, palabras clave y fidelidad entre abstract y resumen.',
    'Los datos de la portada los da el estudiante.'),
  p('consist', 't9', 2, 'messagebus', 'estilo_en.py', 'estilo y consistencia', at('scripts/estilo_en.py', /^def consistency/, 14),
    'Audita la prosa y busca siglas fuera de lugar, ortografía mezclada y términos duplicados.',
    'El auditor corrige los hallazgos y verify confirma que no se movió ningún dato.'),
  p('checkrun', 't9', 3, 'messagebus', 'check_run.py y build.sh', 'verificación y PDF', S('scripts/check_run.py', 1, 40),
    'Comprueba la tesis completa y compila el PDF.',
    'Se revisan referencias sin resolver, tablas desbordadas y figuras ilegibles.'),
  p('gt12', 't9', 4, 'security', 'GATE GT12', 'aprobación final', recipe('T10 '),
    'El revisor compara la tesis con la guía completa y el estudiante la aprueba.',
    'Con esta aprobación la corrida queda terminada.'),

  p('ui', 'ases', 0, 'frontend', 'morfeo ui', 'tablero y pestaña Tesis', S('src/morfeo/dashboard/static/tesis-panel.js', 1, 30),
    'Muestra las fases, la trazabilidad, el plan de papers y los hallazgos de tesis.py check.',
    'La columna Estructura abre el bloque de la guía de cada sección.'),
  p('reconstruir', 'ases', 1, 'frontend', '/propuesta-reconstruir', 'parte de un borrador', S('.claude/commands/propuesta-reconstruir.md', 1, 40),
    'Reconstruye la tesis desde un borrador y propone un plan de mejora.',
    'También prepara la carta de respuesta a los jurados.'),
  p('juez', 'ases', 2, 'backend', 'juez-avance', 'etapa borrador', A('juez-avance'),
    'Puntúa el borrador reconstruido antes y después del plan de mejora.',
    'Es un asesor: no cambia el veredicto del revisor.'),
  p('presentacion', 'ases', 3, 'frontend', '/propuesta-presentacion', 'sustentación en HTML', S('.claude/commands/propuesta-presentacion.md', 1, 40),
    'Construye la presentación de sustentación desde el manuscrito, en un solo HTML.',
    'Rechaza citas, ecuaciones y cifras que no estén en la tesis.'),

  p('guia', 'cal', 0, 'database', 'guiaTesis_Agente.md', 'estructura por sección', S('guiaTesis_Agente.md', 1, 45),
    'Fija qué lleva cada sección, su extensión y las dos modalidades.',
    'Cada agente recibe el bloque de su sección y las directrices generales.'),
  p('estiloEn', 'cal', 1, 'external', 'estilo-natural-en', 'prosa académica', K('estilo-natural-en'),
    'Corrige patrones mecánicos del inglés sin tocar cifras, citas ni ecuaciones.',
    'La aplica grant-flow-auditor antes de cada revisor; el resumen usa estilo-natural-es.'),
  p('depurEn', 'cal', 2, 'external', 'depuracion-redundancias', 'versión en inglés', K('depuracion-redundancias-en'),
    'Quita ideas, palabras y estructuras repetidas dentro de una sección.',
    'Cada párrafo debe aportar un avance al argumento.'),
  p('telemetria', 'cal', 3, 'database', 'telemetria_tokens', 'costo y duración por fase', at('.claude/commands/propuesta.md', /^## Telemetría de uso por fase/, 20),
    'Registra tokens, llamadas a herramientas y duración de cada fase.',
    'El tablero lo muestra por fase para seguir el costo de la tesis.'),
];

const edges = [
  e('init', 'plantilla'), e('plantilla', 'estructura'), e('estructura', 'tesispy'),
  e('init', 'analizar', 'insumos/', main), e('analizar', 'insumosObs'), e('insumosObs', 'insumosMd'),
  e('insumosMd', 'papersT0'), e('papersT0', 'bibT1', 'Fase T1', main),
  e('bibT1', 'invT1'), e('invT1', 'tikzT1'), e('tikzT1', 'gt1', null, gate),
  e('gt1', 'bibT2', 'Fase T2', main),
  e('bibT2', 'atlas'), e('atlas', 'soaT2'), e('soaT2', 'gt2', null, gate),
  e('gt2', 'invT3', 'Fase T3', main),
  e('invT3', 'renderT3'), e('renderT3', 'escT3'), e('escT3', 'planT3'), e('planT3', 'gt3', null, gate),
  e('gt3', 'redT4', 'Fase T4', main),
  e('redT4', 'gt4', null, gate), e('gt4', 'redT5', null, main), e('redT5', 'invT5'), e('invT5', 'gt5', null, gate),
  e('gt5', 'redT6', 'propuesta', main),
  e('redT6', 'gt6', null, gate), e('gt6', 'redT7', null, main), e('redT7', 'gt7', null, gate),
  // The branches of the modality: a thesis created as final leaves GT5 for the
  // papers, a proposal goes from GT7 to the preliminaries, and once approved it
  // becomes a final thesis (`tesis.py modalidad`).
  e('gt5', 'vincular', 'final', main),
  e('gt7', 'redT9', 'cierre de la propuesta', main),
  e('gt7', 'vincular', 'aprobada', { variant: 'dashed' }),
  e('vincular', 'confirmar'), e('confirmar', 'gt8', null, gate),
  e('gt8', 'importar', 'Fase T7', main),
  e('importar', 'redT7f'), e('redT7f', 'gt9', null, gate), e('gt9', 'concl', null, main), e('concl', 'gt10', null, gate),
  e('gt10', 'redT9', 'Fase T9', main),
  e('redT9', 'gt11', null, gate), e('gt11', 'consist', null, main), e('consist', 'checkrun'), e('checkrun', 'gt12', null, gate),
  e('ui', 'reconstruir'), e('reconstruir', 'juez'), e('juez', 'presentacion'),
  e('guia', 'estiloEn'), e('estiloEn', 'depurEn'), e('depurEn', 'telemetria'),
];

const cards = [
  {
    dot: 'cyan',
    title: 'Capítulos comunes a las dos modalidades (T0 a T5)',
    items: [
      'T0: insumos del estudiante y vínculo con los papers de papersmith que ya terminó.',
      'T1: tres subproblemas mutuamente excluyentes, árbol de problemas y pregunta de investigación (§1.2).',
      'T2: estado del arte por familias de métodos, con una tabla por subproblema y al menos 40 referencias (§1.3).',
      'T3: hipótesis, un objetivo por subproblema y aportes, unidos en una tabla de trazabilidad (§2 y §3), y plan de los papers que faltan.',
      'T4: motivación, escrita cuando el problema y el estado del arte ya están cerrados (§1.1).',
      'T5: datos, fundamentos teóricos y cómputo (§4).',
    ],
  },
  {
    dot: 'emerald',
    title: 'Modalidad propuesta (T6 y T7)',
    items: [
      'T6: metodología con una sección por objetivo y diagrama metodológico (§5P).',
      'T7: resultados esperados con su entregable y cronograma generado desde las actividades (§6P y §7P).',
      'De GT7 pasa a los preliminares (T9) y a la auditoría final (T10).',
      'Al aprobarse el proyecto, tesis.py modalidad la convierte en tesis final y conserva los capítulos 1 a 4.',
    ],
  },
  {
    dot: 'violet',
    title: 'Modalidad final (T6 a T8)',
    items: [
      'T6: cada objetivo queda con su paper de papersmith, de T0 o del plan de T3; Morfeo solo los lee.',
      'T7: un capítulo por paper, con apertura, empalme y Summary, sin cambiar cifras (§5F).',
      'T8: productos académicos, veredicto de cada hipótesis con su evidencia y trabajo futuro (§6F y §7F).',
      'Una tesis creada con --modalidad final pasa de GT5 a T6 final.',
    ],
  },
  {
    dot: 'amber',
    title: 'Cierre, calidad y tablero',
    items: [
      'T9 y T10: preliminares, consistencia del libro completo, compilación y aprobación.',
      'Antes de cada compuerta: autor, grant-flow-auditor, tesis.py check y revisor, en ese orden.',
      'El tablero agrega la pestaña Tesis y muestra en cada sección el bloque de guiaTesis_Agente.md.',
      '/propuesta-presentacion arma la sustentación desde el manuscrito.',
    ],
  },
];

export const doc = flowDocument({
  title: 'Morfeo IA — Thesis Flow, Phases T0 to T10 and Review Gates',
  output: 'docs/diagrams/morfeo-tesis-flow.html',
  lanes, nodes, edges, cards,
});

buildFlow({ doc, purposes: NODE_PURPOSES, candidate: 'tesis-candidate.json', html: 'morfeo-tesis-flow.html' });

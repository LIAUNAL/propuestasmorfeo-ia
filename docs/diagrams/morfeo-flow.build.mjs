/**
 * Source of `docs/diagrams/morfeo-pipeline-flow.html`, the general flow the
 * dashboard shows in the `base` and `sgr` flows (a thesis shows the one of
 * `tesis-flow.build.mjs`). A test compares its gates with
 * `src/morfeo/core/pipeline_units.py`.
 *
 *   node docs/diagrams/morfeo-flow.build.mjs
 */
import { A, AGENT_COUNT, K, S, at, buildFlow, e, flowDocument, gate, main, n } from './flow-kit.mjs';

const F0 = '.claude/commands/_propuesta-fases-0.md';
const F1 = '.claude/commands/_propuesta-fases-1.md';
const F25 = '.claude/commands/_propuesta-fases-2-5.md';
const F67 = '.claude/commands/_propuesta-fases-6-7.md';
const phase = (file, heading) => at(file, new RegExp(`^${heading}`), 14);
const command = (name) => S(`.claude/commands/${name}.md`, 1, 40);

export const NODE_PURPOSES = {
  // 0 · Morfeo CLI & Workspace
  cliInit: {
    title: 'morfeo init',
    line1: 'Inicializa un espacio de trabajo reproducible y aislado para la corrida activa bajo proposals/<run-id>/.',
    line2: 'Despliega la estructura de cuatro subcarpetas e instala los activos base del marco de redacción.'
  },
  kitBundle: {
    title: 'morfeo._kit',
    line1: 'Empaqueta y distribuye plantillas LaTeX, bibliografía base y configuraciones de agentes.',
    line2: 'Garantiza reproducibilidad determinista e independencia total de dependencias externas.'
  },
  runRoot: {
    title: 'proposals/<run-id>/',
    line1: 'Directorio raíz autocontenido con carpetas insumos/, artefactos/, grafos/ y redaccion/.',
    line2: 'Aísla la ejecución de la propuesta evitando cualquier dispersión de archivos en el repositorio.'
  },
  cliStat: {
    title: 'morfeo status',
    line1: 'Audita el estado de avance, conteo de palabras y cumplimiento de compuertas de revisión.',
    line2: 'Genera el sobre estructurado de estado para inspección y control de calidad del pipeline.'
  },
  cliComp: {
    title: 'morfeo compile',
    line1: 'Ejecuta la compilación determinista del documento LaTeX a formato PDF y exportación Word.',
    line2: 'Valida referencias cruzadas, sintaxis BibTeX y renderizado de figuras vectoriales TikZ.'
  },

  // 1 · Ingesta & TDR (Fase 0)
  cmdAnalizar: {
    title: '/propuesta-analizar',
    line1: 'Inicia el protocolo de intake examinando la idea del usuario y documentos aportados.',
    line2: 'Estructura el checklist inicial de requerimientos antes de avanzar al scoping formal.'
  },
  insumosObs: {
    title: 'insumos-observador',
    line1: 'Extrae y clasifica recursivamente PDFs, papers y notas depositadas en la carpeta insumos/.',
    line2: 'Consolida la base documental estructurada compartida por los demás agentes del pipeline.'
  },
  insumosMd: {
    title: 'insumos.md',
    line1: 'Registro Markdown normalizado con el inventario, extractos y alcance de insumos.',
    line2: 'Opera como memoria documental de verdad para delimitar los alcances del proyecto.'
  },
  gate05: {
    title: 'GATE G0.5 (TDR)',
    line1: 'Compuerta formal de revisión de términos de referencia y alineación temática.',
    line2: 'Requiere visto bueno explícito del usuario para autorizar la transición a redacción.'
  },

  // 2 · Árboles y MGA resumido (Fases 1b y 1)
  invProb: {
    title: 'investigador (Fase 1b)',
    line1: 'Construye el árbol de problemas desde los tres subproblemas, con las reglas MGA en ambos flujos.',
    line2: 'Escribe después el árbol de objetivos como espejo positivo que conserva la variable.'
  },
  tikzTree: {
    title: 'disenador-tikz (Árbol)',
    line1: 'Diseña la especificación JSON estructurada del árbol de problemas sin tocar LaTeX manual.',
    line2: 'Modela causas raíces, problema central y efectos para su compilación visual.'
  },
  figEngine: {
    title: 'figura.py',
    line1: 'Motor determinista de cálculo geométrico, renderizado y compilación de figuras TikZ.',
    line2: 'Audita criterios mecánicos de overflow, espaciado y tipografía de manera inmediata.'
  },
  revFig: {
    title: 'revisor-figuras',
    line1: 'Evalúa criterios visuales sobre el PNG generado: escala, legibilidad, centrado y balance.',
    line2: 'Emite dictamen PASS o transfiere incidencias al optimizador de especificaciones.'
  },
  gate1b: {
    title: 'GATE G1b (Árboles)',
    line1: 'Compuerta de los dos árboles: el operador los revisa y aprueba en la pestaña de árboles.',
    line2: 'Exige check_run.py sin hallazgos arbol-* de error sobre los dos árboles.'
  },
  mgaRes: {
    title: 'investigador (Fase 1)',
    line1: 'Redacta el MGA resumido: problema central, contexto, una causa directa por párrafo y magnitud.',
    line2: 'Deriva de él la descripción del problema (§3) y la pregunta central de investigación.'
  },
  gate1: {
    title: 'GATE G1 (MGA resumido)',
    line1: 'Compuerta del MGA resumido y de §3: problema central textual del árbol y línea base resaltada.',
    line2: 'Verifica que §3 conserve la variable, las causas y la magnitud del MGA resumido.'
  },

  // 3 · SOTA & Hipótesis (Fase 2)
  bibSota: {
    title: 'bibliografo-propuesta (SOTA)',
    line1: 'Construye el estado del arte (§4) respaldado con al menos 39 referencias Q1/Q2 recientes.',
    line2: 'Estructura la discusión comparativa en torno a los tres subproblemas del proyecto.'
  },
  invHip: {
    title: 'investigador (Hipótesis)',
    line1: 'Formula la hipótesis de investigación (§5) como una proposición técnica falsable.',
    line2: 'Conecta la solución metodológica propuesta con la pregunta central del proyecto.'
  },
  tikzSota: {
    title: 'disenador-tikz (SOTA)',
    line1: 'Diseña la especificación JSON del mapa conceptual o taxonómico del estado del arte.',
    line2: 'Visualiza clusters temáticos, brechas y frontera del conocimiento en formato vectorial.'
  },
  gate2: {
    title: 'GATE G2 (SOTA & Hipótesis)',
    line1: 'Compuerta formal que audita calidad bibliográfica Q1/Q2 y falsabilidad de la hipótesis.',
    line2: 'Exige aprobación antes de avanzar a la justificación técnica y territorial del proyecto.'
  },

  // 4 · Justificación & Objetivos (Fases 3 y 4)
  redJust: {
    title: 'redactor (Justificación)',
    line1: 'Redacta la justificación y pertinencia (§2) en seis párrafos rigurosos según la guía.',
    line2: 'Articula madurez tecnológica TRL 6 o 7, impacto socioeconómico y alineación con ODS.'
  },
  audJust: {
    title: 'grant-flow-auditor (Justificación)',
    line1: 'Audita micro-estilística, cadencia oracional, voz activa y transiciones narrativas.',
    line2: 'Erradica patrones mecánicos de IA aplicando la norma académica estilo-natural-es.'
  },
  gate3: {
    title: 'GATE G3 (Justificación)',
    line1: 'Compuerta formal que revisa la pertinencia territorial y solidez de la justificación.',
    line2: 'Valida el cumplimiento del estándar de seis párrafos y referencias de impacto.'
  },
  invObj: {
    title: 'investigador (Objetivos)',
    line1: 'Define el objetivo general (§6) y los tres objetivos específicos (§7) del proyecto.',
    line2: 'Establece un mapeo biyectivo 1:1 inalterable entre subproblemas y objetivos específicos.'
  },
  gate4: {
    title: 'GATE G4 (Objetivos)',
    line1: 'Compuerta crítica que audita la consistencia lógica entre subproblemas y objetivos.',
    line2: 'Verifica que ningún objetivo mencione explícitamente TRL y autoriza el marco conceptual.'
  },

  // 5 · Marco Conceptual & Equipo (Fase 5)
  invMarco: {
    title: 'investigador (Marco Conceptual)',
    line1: 'Elabora el marco conceptual (§8) definiendo constructos teóricos y matemáticos clave.',
    line2: 'Fundamenta los algoritmos y técnicas de IA que sustentan la metodología posterior.'
  },
  redEquipo: {
    title: 'redactor (Equipo de Trabajo)',
    line1: 'Estructura la sección de equipo de trabajo (§9) justificando cada perfil profesional.',
    line2: 'Deriva los roles exclusivamente de los objetivos específicos y nunca de la metodología.'
  },
  gate5: {
    title: 'GATE G5 (Marco & Equipo)',
    line1: 'Compuerta formal que valida suficiencia teórica y coherencia de perfiles del equipo.',
    line2: 'Garantiza que no existan roles huérfanos ni desacoplados de los objetivos del proyecto.'
  },

  // 6 · Metodología & Diagrama (Fase 5.5)
  redMet: {
    title: 'redactor (Metodología)',
    line1: 'Redacta la metodología (§10) detallando fases operativas, técnicas y validación experimental.',
    line2: 'Articula la cadena de valor con razonamiento causa-efecto ligado al marco conceptual.'
  },
  tikzMet: {
    title: 'disenador-tikz (Metodología)',
    line1: 'Elabora la especificación JSON del diagrama metodológico integral del proyecto.',
    line2: 'Ilustra flujo de datos, etapas de procesamiento y mecanismos de validación experimental.'
  },
  audMet: {
    title: 'grant-flow-auditor (Metodología)',
    line1: 'Pule la prosa metodológica asegurando precisión procedimental y cadencia natural.',
    line2: 'Verifica terminología técnica en español sin anglicismos espurios ni redundancias.'
  },
  gate55: {
    title: 'GATE G5.5 (Metodología)',
    line1: 'Compuerta mayor que certifica factibilidad técnica y claridad del flujo metodológico.',
    line2: 'Autoriza el avance hacia resultados, cronograma y estimación presupuestal.'
  },

  // 7 · Resultados, Presupuesto & Gantt (Fase 6)
  redRes: {
    title: 'redactor (Resultados & Ética)',
    line1: 'Redacta resultados esperados (§11) con métricas TRL y consideraciones éticas (§12).',
    line2: 'Detalla gobernanza de datos, consentimiento informado y gestión de riesgos éticos.'
  },
  presup: {
    title: 'presupuestador (Presupuesto)',
    line1: 'Modela la tabla de presupuesto (§13) con desglose de rubros y fuentes de financiación.',
    line2: 'Garantiza balance aritmético estricto y justificación atada a la metodología.'
  },
  gate64: {
    title: 'GATE G6.4 (Presupuesto)',
    line1: 'Compuerta formal interactiva que revisa topes, cofinanciación y costos unitarios.',
    line2: 'Exige verificación matemática exacta antes de redactar cronograma y entregables.'
  },
  redGantt: {
    title: 'redactor (Gantt & Entregables)',
    line1: 'Diseña el cronograma Gantt (§14) e inventario de productos esperados (§15).',
    line2: 'Mapea hitos temporales con fases metodológicas y entregables en tabla xltabular.'
  },
  bibBib: {
    title: 'bibliografo-propuesta (Bibliografía)',
    line1: 'Consolida la bibliografía general (§16) con al menos 65 referencias en formato APA autor-año.',
    line2: 'Verifica consistencia de claves BibTeX, suprime encabezados duplicados y limpia citas.'
  },

  // 8 · Front-Matter & Ensamble (Fases 6.5 y 7)
  redFront: {
    title: 'redactor (Front-Matter)',
    line1: 'Redacta resumen técnico, resumen ejecutivo, palabras clave e impacto estratégico.',
    line2: 'Ajusta el título en el encabezado de portada suprimiendo secciones de cuerpo §1.'
  },
  gate65: {
    title: 'GATE G6.5 (Front-Matter)',
    line1: 'Compuerta formal que revisa síntesis ejecutiva, fidelidad de palabras clave y portada.',
    line2: 'Autoriza la transición a la auditoría integral previa a la compilación final.'
  },
  revFinal: {
    title: 'revisor (Auditoría Integral)',
    line1: 'Ejecuta la auditoría global cruzada de dependencias, consistencia lógica y estilo.',
    line2: 'Evalúa cumplimiento estricto de las 18 secciones y directrices institucionales.'
  },
  gate7: {
    title: 'GATE G7 Final (Aprobación)',
    line1: 'Compuerta definitiva de aprobación formal de la propuesta completa de investigación.',
    line2: 'Requiere visto bueno final del usuario para emitir el documento final consolidado.'
  },
  coordEns: {
    title: 'coordinador-propuesta (Ensamble)',
    line1: 'Ensambla el documento maestro main.tex, compila PDF final y genera espejos Markdown.',
    line2: 'Sella la corrida registrando métricas de telemetría y entregables exportables.'
  },

  // 9 · Command Center & Grafos
  uiServer: {
    title: 'morfeo ui',
    line1: 'Servidor web del Command Center que orquesta seguimiento, telemetría y edición.',
    line2: 'Expone APIs REST para visualización de estado, grafos interactivos y control de corrida.'
  },
  cbmMcp: {
    title: 'codebase-memory MCP',
    line1: 'Servidor MCP que indexa corpus de literatura y notas del proyecto.',
    line2: 'Habilita navegación asociativa y generación de reportes estructurados de conocimiento.'
  },
  graphPapers: {
    title: 'papers-graph',
    line1: 'Grafo 3D interactivo celestial de artículos y estado del arte indexados.',
    line2: 'Mapea clusters de investigación, co-citaciones y relevancia metodológica de papers.'
  },
  graphVault: {
    title: 'vault-graph',
    line1: 'Visualizador 3D interactivo del espejo Markdown compatible con Obsidian.',
    line2: 'Inspecciona vínculos bidireccionales entre insumos, secciones y requerimientos TDR.'
  },
  pdfViewer: {
    title: 'PDF Previewer',
    line1: 'Visor PDF interactivo integrado con herramientas editoriales en tiempo real.',
    line2: 'Permite comentarios, tachado y humanización con recompilación eficiente y resaltado.'
  },

  // Fases y compuertas intermedias
  bibScope: {
    title: 'bibliografo-propuesta (F1a)',
    line1: 'Reúne cinco papers de encuadre para delimitar el alcance antes de fijar el problema.',
    line2: 'Con ellos el investigador propone tres subproblemas que aprueba el usuario.'
  },
  invScope: {
    title: 'investigador (F1a)',
    line1: 'Propone el alcance y tres subproblemas con apoyo en los papers de encuadre.',
    line2: 'El usuario los revisa antes de construir los árboles.'
  },
  gate1a: {
    title: 'GATE G1a (Scoping)',
    line1: 'Compuerta que fija los tres subproblemas y el alcance de la propuesta.',
    line2: 'En el flujo SGR sigue GCausas, que los convierte en causas directas del árbol.'
  },
  bibCorpus: {
    title: 'bibliografo-propuesta (F1c)',
    line1: 'Amplía el corpus con literatura Q1/Q2 reciente e indexa el grafo de papers.',
    line2: 'Construye la constelación del estado del arte con citas textuales de los abstracts.'
  },
  gate1c: {
    title: 'GATE G1c (Corpus)',
    line1: 'Compuerta que revisa la cobertura y la calidad del corpus consolidado.',
    line2: 'Da paso al MGA resumido y a la descripción del problema (§3).'
  },
  redCom: {
    title: 'redactor (F6.46)',
    line1: 'Redacta la articulación con comunidades (§17) y la apropiación social (§18).',
    line2: 'Ata cada mecanismo a la comunidad de interés y a los productos de la propuesta.'
  },
  gate646: {
    title: 'GATE G6.46 (Comunidades)',
    line1: 'Valida §17 y §18 contra la guía y contra la metodología.',
    line2: 'Autoriza la redacción de las secciones preliminares.'
  },

  // Solo SGR
  gCausas: {
    title: 'GCausas (solo SGR)',
    line1: 'Convierte los tres subproblemas en causas directas redactadas en lenguaje MGA.',
    line2: 'El operador elige la plantilla de IA aplicada o el modo exploratorio.'
  },
  gTerritorio: {
    title: 'GTerritorio (solo SGR)',
    line1: 'Registra como datos la alianza, los municipios y las demandas territoriales.',
    line2: 'Conserva el texto literal de cada demanda de la convocatoria.'
  },
  gCadena: {
    title: 'G4.cv (solo SGR)',
    line1: 'Arma la cadena de valor: objetivos específicos, productos y actividades.',
    line2: 'Cada producto debe responder a su objetivo antes de seguir.'
  },
  gProductos: {
    title: 'GProductos (solo SGR)',
    line1: 'Fija productos CTeI, talento humano e indicadores como datos verificables.',
    line2: 'Comprueba que cumplan el mínimo que pide la convocatoria.'
  },
  gComponentes: {
    title: 'GComponentes (solo SGR)',
    line1: 'Declara la ruta del TRL y los componentes transversales del proyecto.',
    line2: 'La ruta parte de un nivel sustentado y llega al que exige la convocatoria.'
  },
  gate63: {
    title: 'G6.3 (solo SGR)',
    line1: 'Revisa participantes, población, alternativas y riesgos en formato MGA.',
    line2: 'Cada anexo se contrasta con su bloque de la guía SGR.'
  },
  gate647: {
    title: 'G6.47 (solo SGR)',
    line1: 'Revisa los anexos MGA de cierre contra la guía SGR.',
    line2: 'Se ejecuta cuando ya existen presupuesto, cronograma y productos.'
  },
  gRequisitos: {
    title: 'GRequisitos (solo SGR)',
    line1: 'Verifica requisitos habilitantes, licencias y permisos del proyecto.',
    line2: 'Señala lo que falta antes de la revisión final.'
  },
  estiloSgr: {
    title: 'revisor-estilo-sgr',
    line1: 'Reemplaza a grant-flow-auditor en el flujo SGR.',
    line2: 'Cuida la tercera persona, el léxico por sección y las redundancias de la MGA.'
  },
  juezSgr: {
    title: 'juez-sgr',
    line1: 'Estima el puntaje de la evaluación por pares con la rúbrica de la convocatoria.',
    line2: 'Es un asesor: entrega alertas y acciones, y no cambia el veredicto del revisor.'
  },

  // Comandos asesores
  cmdReconstruir: {
    title: '/propuesta-reconstruir',
    line1: 'Reconstruye la propuesta desde un borrador, la juzga y propone un plan de mejora.',
    line2: 'También redacta la carta de respuesta a los jurados.'
  },
  cmdConvocatorias: {
    title: '/propuesta-convocatorias',
    line1: 'Busca convocatorias afines en Colombia, América Latina y otros países.',
    line2: 'Las deja en el tablero con el cierre, el monto y el rol de Colombia.'
  },
  cmdNovedad: {
    title: '/propuesta-novedad',
    line1: 'Propone pilares de novedad e hipótesis con sus experimentos.',
    line2: 'Los liga a los árboles de problemas y de objetivos para verlos en el tablero.'
  },
  juezAvance: {
    title: 'juez-avance',
    line1: 'Puntúa la corrida por etapa: árbol, novedad, final o borrador.',
    line2: 'Resume fortalezas, debilidades y acciones sin cambiar el veredicto del revisor.'
  },
  cmdTraducir: {
    title: '/propuesta-traducir',
    line1: 'Traduce el manuscrito al otro idioma bloque por bloque y compila esa versión.',
    line2: 'Verifica que no cambien cifras, citas ni ecuaciones; el original no se edita.'
  },
  cmdPresentacion: {
    title: '/propuesta-presentacion',
    line1: 'Construye la presentación de sustentación en un solo HTML.',
    line2: 'Rechaza citas, ecuaciones y cifras que no estén en el manuscrito.'
  },
  cmdExportar: {
    title: '/propuesta-exportar',
    line1: 'Empaqueta la corrida completa en un archivo .tar.gz o .zip.',
    line2: 'Permite continuarla en otro computador.'
  },

  // Transversal · Calidad & Telemetría
  skEstilo: {
    title: 'estilo-natural-es',
    line1: 'Metodología obligatoria para erradicar 35 patrones mecánicos de redacción de IA.',
    line2: 'Imprime cadencia humana, voz activa y fluidez según la norma culta colombiana.'
  },
  skDepur: {
    title: 'depuracion-redundancias',
    line1: 'Audita y elimina duplicidades conceptuales, léxicas y estructurales en cada sección.',
    line2: 'Garantiza avance argumentativo progresivo sin reiteraciones entre párrafos.'
  },
  guiaDoc: {
    title: 'guiaProyectosIA',
    line1: 'Directriz canónica rectora que estipula la estructura de 18 secciones del proyecto.',
    line2: 'Define reglas de dependencias cruzadas, formatos de tablas y estándares de calidad.'
  },
  telemetria: {
    title: 'telemetria_tokens',
    line1: 'Monitor de consumo de recursos que registra tokens, llamadas a herramientas y duración.',
    line2: 'Proporciona transparencia presupuestal y control de costos por fase del pipeline.'
  }
};

const nodes = [
  // Lane cli: 0 · CLI & Workspace
  n('cliInit', 'cli', 0, 'frontend', 'morfeo init', 'workspace por corrida', S('src/morfeo/cli.py', 1, 40)),
  n('kitBundle', 'cli', 1, 'database', 'morfeo._kit', 'agentes, skills y guías', S('src/morfeo/kit.py', 1, 35)),
  n('runRoot', 'cli', 2, 'database', 'proposals/<run-id>/', '4 carpetas estructuradas', at('AGENTS.md', /^7\. \*\*Carpeta de proyecto/, 30)),
  n('cliStat', 'cli', 3, 'messagebus', 'morfeo status', 'auditoría y estado', S('src/morfeo/core/status.py', 1, 45)),
  n('cliComp', 'cli', 4, 'messagebus', 'morfeo compile', 'compilador build.sh', S('src/morfeo/core/compile.py', 1, 35)),

  // Lane f0: 1 · Ingesta & TDR
  n('cmdAnalizar', 'f0', 0, 'frontend', '/propuesta-analizar', 'intake y checklist', command('propuesta-analizar')),
  n('insumosObs', 'f0', 1, 'backend', 'insumos-observador', 'ingesta de documentos', A('insumos-observador')),
  n('insumosMd', 'f0', 2, 'database', 'insumos.md', 'corpus estructurado', at('AGENTS.md', /^2\. \*\*Insumos/, 12)),
  n('gate05', 'f0', 3, 'security', 'GATE G0.5 (TDR)', 'tabla TDR aprobada', phase(F0, 'Fase 0\\.5')),

  // Lane f1: 2 · Problema & TikZ
  n('bibScope', 'f1a', 0, 'backend', 'bibliografo-propuesta', 'cinco papers de encuadre', A('bibliografo-propuesta')),
  n('invScope', 'f1a', 1, 'backend', 'investigador (F1a)', 'tres subproblemas', A('investigador')),
  n('gate1a', 'f1a', 2, 'security', 'GATE G1a', 'alcance y subproblemas', phase(F1, 'Fase 1a ')),
  n('invProb', 'f1', 0, 'backend', 'investigador (F1b)', 'árboles MGA', A('investigador')),
  n('tikzTree', 'f1', 1, 'backend', 'disenador-tikz', 'spec arbol_problemas', A('disenador-tikz')),
  n('figEngine', 'f1', 2, 'messagebus', 'figura.py', 'render y auditoría', S('plantilla/scripts/figura.py', 1, 50)),
  n('revFig', 'f1', 3, 'backend', 'revisor-figuras', 'criterios visuales PNG', A('revisor-figuras')),
  n('gate1b', 'f1', 4, 'security', 'GATE G1b', 'aprobación árboles', phase(F1, 'Fase 1b')),
  n('bibCorpus', 'f1m', 0, 'backend', 'bibliografo-propuesta', 'corpus y constelación', A('bibliografo-propuesta')),
  n('gate1c', 'f1m', 1, 'security', 'GATE G1c', 'cobertura del corpus', phase(F1, 'Fase 1c')),
  n('mgaRes', 'f1m', 2, 'backend', 'investigador (F1)', 'MGA resumido y §3', A('investigador')),
  n('gate1', 'f1m', 3, 'security', 'GATE G1', 'aprobación MGA y §3', phase(F1, 'Fase 1  ')),

  // Lane f2: 3 · SOTA & Hipótesis
  n('bibSota', 'f2', 0, 'backend', 'bibliografo-propuesta', '§4 SOTA (≥39 refs Q1/Q2)', A('bibliografo-propuesta')),
  n('invHip', 'f2', 1, 'backend', 'investigador (F2)', '§5 hipótesis', A('investigador')),
  n('tikzSota', 'f2', 2, 'backend', 'disenador-tikz (F2)', 'spec estado_arte', A('disenador-tikz')),
  n('gate2', 'f2', 3, 'security', 'GATE G2', 'aprobación SOTA', phase(F25, 'Fase 2 ')),

  // Lane f34: 4 · Justificación & Objetivos
  n('redJust', 'f34', 0, 'backend', 'redactor (F3)', '§2 pertinencia TRL 6/7', A('redactor')),
  n('audJust', 'f34', 1, 'backend', 'grant-flow-auditor', 'cadencia y voz activa', A('grant-flow-auditor')),
  n('gate3', 'f34', 2, 'security', 'GATE G3', 'aprobación justificación', phase(F25, 'Fase 3 ')),
  n('invObj', 'f34', 3, 'backend', 'investigador (F4)', '§6 gral y §7 específicos', A('investigador')),
  n('gate4', 'f34', 4, 'security', 'GATE G4', 'mapeo 1:1 subproblemas', phase(F25, 'Fase 4 ')),

  // Lane f5: 5 · Marco Conceptual & Equipo
  n('invMarco', 'f5', 0, 'backend', 'investigador (F5)', '§8 marco conceptual', A('investigador')),
  n('redEquipo', 'f5', 1, 'backend', 'redactor (F5)', 'roles derivados de §7', A('redactor')),
  n('gate5', 'f5', 2, 'security', 'GATE G5', 'aprobación marco y equipo', phase(F25, 'Fase 5 ')),

  // Lane f55: 6 · Metodología & Diagrama
  n('redMet', 'f55', 0, 'backend', 'redactor (F5.5)', '§10 metodología', A('redactor')),
  n('tikzMet', 'f55', 1, 'backend', 'disenador-tikz (F5.5)', 'spec metodológico', A('disenador-tikz')),
  n('audMet', 'f55', 2, 'backend', 'grant-flow-auditor (F5.5)', 'prosa natural', A('grant-flow-auditor')),
  n('gate55', 'f55', 3, 'security', 'GATE G5.5', 'aprobación metodología', phase(F25, 'Fase 5\\.5')),

  // Lane f6: 7 · Presupuesto & Entregables
  n('redRes', 'f6', 0, 'backend', 'redactor (F6)', '§11 resultados y §12 ética', A('redactor')),
  n('presup', 'f6', 1, 'backend', 'presupuestador (F6.4)', '§13 presupuesto', A('presupuestador')),
  n('gate64', 'f6', 2, 'security', 'GATE G6.4', 'aritmética verificada', phase(F67, 'Fase 6\\.4 ')),
  n('redGantt', 'f6', 3, 'backend', 'redactor (F6.45)', '§14 cronograma y §15 entregables', A('redactor')),
  n('bibBib', 'f6', 4, 'backend', 'bibliografo-propuesta (F6.45)', '§16 bibliografía APA', A('bibliografo-propuesta')),

  // Lane f646: comunidades y apropiación social
  n('redCom', 'f646', 0, 'backend', 'redactor (F6.46)', '§17 comunidades y §18', A('redactor')),
  n('gate646', 'f646', 1, 'security', 'GATE G6.46', 'apropiación social', phase(F67, 'Fase 6\\.46')),

  // Lane f657: 8 · Front-Matter & Compilación
  n('redFront', 'f657', 0, 'backend', 'redactor (F6.5)', 'resumen ejecutivo', A('redactor')),
  n('gate65', 'f657', 1, 'security', 'GATE G6.5', 'aprobación front-matter', phase(F67, 'Fase 6\\.5 ')),
  n('revFinal', 'f657', 2, 'backend', 'revisor (Fase 7)', 'auditoría integral', A('revisor')),
  n('gate7', 'f657', 3, 'security', 'GATE G7 Final', 'aprobación formal', phase(F67, 'Fase 7')),
  n('coordEns', 'f657', 4, 'backend', 'coordinador-propuesta', 'ensambla y compila', A('coordinador-propuesta')),

  // Lane dash: 9 · Command Center & Grafos
  n('uiServer', 'dash', 0, 'frontend', 'morfeo ui', 'tablero de seguimiento', S('src/morfeo/core/ui.py', 1, 40)),
  n('cbmMcp', 'dash', 1, 'external', 'codebase-memory MCP', 'grafo de papers y vault', at('AGENTS.md', /^10\. \*\*Grafo de conocimiento/, 26)),
  n('graphPapers', 'dash', 2, 'database', 'papers-graph', 'grafo interactivo SOTA', S('scripts/graph_html.py', 1, 40)),
  n('graphVault', 'dash', 3, 'database', 'vault-graph', 'grafo espejo obsidian', S('scripts/graph_html.py', 1, 40)),
  n('pdfViewer', 'dash', 4, 'database', 'PDF Previewer', 'visor PDF en tiempo real', S('src/morfeo/dashboard/static/index.html', 1, 60)),

  // Lanes sgr1 y sgr2: compuertas que suma el flujo SGR
  n('gCausas', 'sgr1', 0, 'security', 'GCausas', 'tras G1a: causas MGA', phase(F1, 'Fase 1a SGR')),
  n('gTerritorio', 'sgr1', 1, 'security', 'GTerritorio', 'tras G1b: territorio', phase(F1, 'Fase 1b SGR')),
  n('gCadena', 'sgr1', 2, 'security', 'G4.cv', 'tras G4: cadena de valor', phase(F25, 'Fase 4 SGR')),
  n('gProductos', 'sgr1', 3, 'security', 'GProductos', 'tras G5: productos CTeI', phase(F25, 'Fase 5 SGR')),
  n('gComponentes', 'sgr1', 4, 'security', 'GComponentes', 'tras G5.5: ruta TRL', phase(F25, 'Fase 5\\.5 SGR')),
  n('gate63', 'sgr2', 0, 'security', 'G6.3', 'participantes y riesgos', phase(F67, 'Fase 6\\.3 ')),
  n('gate647', 'sgr2', 1, 'security', 'G6.47', 'anexos MGA de cierre', phase(F67, 'Fase 6\\.47')),
  n('gRequisitos', 'sgr2', 2, 'security', 'GRequisitos', 'licencias y permisos', phase(F67, 'Fase 6\\.9 SGR')),
  n('estiloSgr', 'sgr2', 3, 'backend', 'revisor-estilo-sgr', 'voz y léxico MGA', A('revisor-estilo-sgr')),
  n('juezSgr', 'sgr2', 4, 'backend', 'juez-sgr', 'puntaje estimado', A('juez-sgr')),

  // Lanes ases1 y ases2: comandos asesores
  n('cmdReconstruir', 'ases1', 0, 'frontend', '/propuesta-reconstruir', 'parte de un borrador', command('propuesta-reconstruir')),
  n('cmdConvocatorias', 'ases1', 1, 'frontend', '/propuesta-convocatorias', 'financiación afín', command('propuesta-convocatorias')),
  n('cmdNovedad', 'ases1', 2, 'frontend', '/propuesta-novedad', 'pilares e hipótesis', command('propuesta-novedad')),
  n('juezAvance', 'ases1', 3, 'backend', 'juez-avance', 'puntaje por etapa', A('juez-avance')),
  n('cmdTraducir', 'ases2', 0, 'frontend', '/propuesta-traducir', 'versión es o en', command('propuesta-traducir')),
  n('cmdPresentacion', 'ases2', 1, 'frontend', '/propuesta-presentacion', 'sustentación en HTML', command('propuesta-presentacion')),
  n('cmdExportar', 'ases2', 2, 'frontend', '/propuesta-exportar', 'corrida en .zip o .tar.gz', command('propuesta-exportar')),

  // Lane quality: Transversal · Calidad & Prosa
  n('skEstilo', 'quality', 0, 'external', 'estilo-natural-es', 'cadencia y naturalidad', K('estilo-natural-es')),
  n('skDepur', 'quality', 1, 'external', 'depuracion-redundancias', 'sin ideas repetidas', K('depuracion-redundancias-es')),
  n('guiaDoc', 'quality', 2, 'database', 'guiaProyectosIA', 'norma 18 secciones', S('guiaProyectosIA_Agente.md', 1, 50)),
  n('telemetria', 'quality', 3, 'database', 'telemetria_tokens', 'costo y duración por fase', at('.claude/commands/propuesta.md', /^## Telemetría de uso por fase/, 20)),
];

const edges = [
  // CLI & Setup
  e('cliInit', 'kitBundle'),
  e('kitBundle', 'runRoot'),
  e('runRoot', 'cliStat'),
  e('cliStat', 'cliComp'),
  e('runRoot', 'cmdAnalizar', 'insumos/', main),

  // Fase 0 Ingesta
  e('cmdAnalizar', 'insumosObs'),
  e('insumosObs', 'insumosMd'),
  e('insumosMd', 'gate05', null, gate),
  e('gate05', 'bibScope', 'Fase 1a', main),
  e('bibScope', 'invScope'),
  e('invScope', 'gate1a', null, gate),
  e('gate1a', 'invProb', 'Fase 1b', main),

  // Fase 1 Problema
  e('invProb', 'tikzTree'),
  e('tikzTree', 'figEngine'),
  e('figEngine', 'revFig'),
  e('revFig', 'gate1b', null, gate),
  e('gate1b', 'bibCorpus', 'Fase 1c', main),
  e('bibCorpus', 'gate1c', null, gate),
  e('gate1c', 'mgaRes', null, main),
  e('mgaRes', 'gate1', null, gate),
  e('gate1', 'bibSota', 'Fase 2', main),

  // Fase 2 SOTA
  e('bibSota', 'invHip'),
  e('invHip', 'tikzSota'),
  e('tikzSota', 'gate2', null, gate),
  e('gate2', 'redJust', 'Fase 3', main),

  // Fases 3 & 4 Justificación & Objetivos
  e('redJust', 'audJust'),
  e('audJust', 'gate3', null, gate),
  e('gate3', 'invObj', null, main),
  e('invObj', 'gate4', null, gate),
  e('gate4', 'invMarco', 'Fase 5', main),

  // Fase 5 Marco & Equipo
  e('invMarco', 'redEquipo'),
  e('redEquipo', 'gate5', null, gate),
  e('gate5', 'redMet', 'Fase 5.5', main),

  // Fase 5.5 Metodología
  e('redMet', 'tikzMet'),
  e('tikzMet', 'audMet'),
  e('audMet', 'gate55', null, gate),
  e('gate55', 'redRes', 'Fase 6', main),

  // Fase 6 Presupuesto & Entregables
  e('redRes', 'presup'),
  e('presup', 'gate64', null, gate),
  e('gate64', 'redGantt', null, main),
  e('redGantt', 'bibBib'),
  e('bibBib', 'redCom', 'Fase 6.46', main),
  e('redCom', 'gate646', null, gate),
  e('gate646', 'redFront', 'Fase 6.5', main),

  // Fases 6.5 & 7 Ensamble
  e('redFront', 'gate65', null, gate),
  e('gate65', 'revFinal', null, main),
  e('revFinal', 'gate7', null, gate),
  e('gate7', 'coordEns'),

  // Command Center
  e('uiServer', 'cbmMcp'),
  e('cbmMcp', 'graphPapers'),
  e('graphPapers', 'graphVault'),
  e('graphVault', 'pdfViewer'),

  // Solo SGR
  e('gCausas', 'gTerritorio'),
  e('gTerritorio', 'gCadena'),
  e('gCadena', 'gProductos'),
  e('gProductos', 'gComponentes'),
  e('gate63', 'gate647'),
  e('gate647', 'gRequisitos'),
  e('gRequisitos', 'estiloSgr'),
  e('estiloSgr', 'juezSgr'),

  // Comandos asesores
  e('cmdReconstruir', 'cmdConvocatorias'),
  e('cmdConvocatorias', 'cmdNovedad'),
  e('cmdNovedad', 'juezAvance'),
  e('cmdTraducir', 'cmdPresentacion'),
  e('cmdPresentacion', 'cmdExportar'),

  // Calidad Transversal
  e('skEstilo', 'skDepur'),
  e('skDepur', 'guiaDoc'),
  e('guiaDoc', 'telemetria'),
];

const lanes = [
  ['cli', '0 · Morfeo CLI & Workspace'],
  ['f0', '1 · Ingesta & TDR (Fase 0)'],
  ['f1a', '2 · Scoping (Fase 1a)'],
  ['f1', '3 · Árboles MGA (Fase 1b)'],
  ['f1m', '4 · Corpus, MGA resumido & Problema (Fases 1c y 1)'],
  ['f2', '5 · SOTA & Hipótesis (Fase 2)'],
  ['f34', '6 · Justificación & Objetivos (Fases 3 y 4)'],
  ['f5', '7 · Marco & Equipo (Fase 5)'],
  ['f55', '8 · Metodología & Diagrama (Fase 5.5)'],
  ['f6', '9 · Resultados, Presupuesto & Gantt (Fase 6)'],
  ['f646', '10 · Comunidades & Apropiación (Fase 6.46)'],
  ['f657', '11 · Front-Matter & Ensamble (Fases 6.5 y 7)'],
  ['sgr1', 'Solo SGR · Compuertas de formulación'],
  ['sgr2', 'Solo SGR · Anexos MGA, estilo y juez'],
  ['ases1', 'Comandos asesores · Arranque y evaluación'],
  ['ases2', 'Comandos asesores · Entrega'],
  ['dash', 'Command Center & Grafos'],
  ['quality', 'Transversal · Calidad & Telemetría'],
];

const cards = [
  {
    dot: 'cyan',
    title: 'Fases Metodológicas: Ingesta, Scoping y Problema',
    items: [
      'Fase 0: Ingesta, clasificación y extracción de insumos del usuario para estructurar el contexto compartido.',
      'Fase 1a: Búsqueda bibliográfica de encuadre en el grafo para delimitar alcance y postular tres subproblemas.',
      'Fase 1b: Árbol de problemas y árbol de objetivos con las reglas MGA, en ambos flujos, y figura TikZ del árbol.',
      'Fase 1c: Consolidación del corpus de literatura Q1/Q2 reciente, extrayendo referencias semilla e indexando.',
      'Fase 1: MGA resumido (problema central, contexto, causas y magnitud con línea base) y §3 derivada de él.',
    ],
  },
  {
    dot: 'emerald',
    title: 'Fases Metodológicas: Fundamentación, Justificación y Objetivos',
    items: [
      'Fase 2: Construcción del estado del arte Q1/Q2 (§4), hipótesis falsable (§5) y mapa visual conceptual.',
      'Fase 3: Elaboración de justificación y pertinencia (§2), articulando con ODS, PND y madurez TRL 6 o 7.',
      'Fase 4: Formulación del objetivo general (§6) y los tres objetivos específicos (§7), con mapeo biyectivo 1:1.',
      'Fase 5: Fundamentos teóricos (§8) y conformación del equipo (§9), con roles derivados de los objetivos.',
    ],
  },
  {
    dot: 'violet',
    title: 'Fases Metodológicas: Metodología, Presupuesto y Ensamble',
    items: [
      'Fase 5.5: Metodología (§10) por fases y cadena de valor, con diseño y verificación de diagrama TikZ.',
      'Fase 6: Resultados esperados (§11) y fundamentación de consideraciones éticas y datos (§12).',
      'Fase 6.4: Presupuesto (§13) detallando rubros, contrapartidas y cofinanciación con balance exacto.',
      'Fase 6.45: Cronograma de actividades (§14, Gantt), tabla de productos (§15) y bibliografía APA (§16).',
      'Fase 6.46: Articulación territorial (§17) y plan de apropiación social del conocimiento (§18).',
      'Fase 6.5: Resumen técnico, resumen ejecutivo institucional, palabras clave y verificación del título.',
      'Fase 7: Auditoría cruzada integral de dependencias, verificación de consistencia y compilación final.',
    ],
  },
  {
    dot: 'amber',
    title: 'Ecosistema de Agentes, Calidad y CLI',
    items: [
      `${AGENT_COUNT} agentes especializados que despacha el asistente primario, sin agentes anidados.`,
      'Bucle determinista de figuras TikZ: Diseñador-TikZ (spec JSON) + figura.py + Revisor-Figuras.',
      'Skills de estilo y redundancia en español e inglés; el flujo SGR usa estilo-sgr.',
      'morfeo ui: Command Center con visor PDF en tiempo real, grafos interactivos y telemetría.',
      'Una tesis tiene su propio flujo (T0 a T10), que el tablero muestra en esos proyectos.',
    ],
  },
];

export const doc = flowDocument({
  title: 'Morfeo IA — Architecture, Pipeline Stages and Review Gates',
  output: 'docs/diagrams/morfeo-pipeline-flow.html',
  lanes, nodes, edges, cards,
});

buildFlow({ doc, purposes: NODE_PURPOSES, candidate: 'candidate.json', html: 'morfeo-pipeline-flow.html' });

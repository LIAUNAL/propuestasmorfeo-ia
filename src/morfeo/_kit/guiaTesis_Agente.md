# Guía de la tesis de posgrado (flujo `tesis`)

Esta guía rige las corridas de un proyecto creado con `morfeo init --flujo tesis`.
Reemplaza a `guiaProyectosIA_Agente.md`, que es para propuestas de financiación:
una tesis no lleva presupuesto, equipo, comunidades ni nivel TRL. La estructura
sale de tesis doctorales de IA aplicada y el estado del arte sigue el esquema de
related work de papersmith, ampliado para una tesis.

**Cómo la usa el dispatcher.** La lee completa una vez por corrida. En cada
despacho inyecta, bajo `## FRAGMENTO DE GUÍA`, las «Directrices generales de la
tesis» y el bloque `### Tesis §N` de cada sección que el agente escribe o audita.
Las recetas de cada fase están en `.claude/commands/_tesis-steps.md`.

**Precedencia.** El reglamento del programa de posgrado (si el estudiante lo dejó
en `insumos/tdr/`) manda sobre esta guía en formato, extensión y partes exigidas.

---

**Directrices generales de la tesis:**

1. **Inglés siempre.** El manuscrito se escribe en inglés, en las dos
   modalidades. Rigen `estilo-natural-en`, `depuracion-redundancias-en` y
   `scripts/estilo_en.py`. También van en inglés los textos de
   `artefactos/tesis/estructura.json`, porque llegan a las tablas. Hay dos
   excepciones, ambas de la plantilla UNAL: el Resumen (`48_resumen.tex`), que
   se escribe en español con `estilo-natural-es`, y la Declaración, que
   `main.tex` imprime con el texto fijo de la universidad.
2. **Dos modalidades.** `propuesta` es el proyecto de tesis que se presenta al
   comité; `final` es la tesis terminada. Los capítulos 1 a 4 son los mismos, y la
   propuesta puede traer también los capítulos de los papers ya terminados. Se
   cambia con `python3 scripts/tesis.py modalidad <RUN_ROOT> propuesta|final`.
3. **Una sola fuente para lo que debe coincidir.** Subproblemas, objetivos,
   hipótesis, aportes, conjuntos de datos, actividades, papers y productos viven
   en `artefactos/tesis/estructura.json`. Las tablas `sections/tab_*.tex` se
   generan con `scripts/tesis.py render` y nadie las edita.
4. **Mapeo uno a uno.** Tres subproblemas, tres objetivos específicos. Si el
   estudiante lo aprueba, se admite un cuarto par (P4 y OE4), exploratorio, para
   llevar los resultados a sus posibles usuarios. Cada objetivo, también el cuarto,
   tiene al menos una hipótesis y un aporte. En la modalidad final, cada objetivo
   se desarrolla en al menos un capítulo.
5. **Evidencia.** Toda afirmación sobre el campo lleva su cita y toda cifra
   propia sale de un capítulo de resultados. Ningún agente inventa una cifra, una
   referencia, un conjunto de datos, un permiso ni un producto: lo que falta se
   pregunta al estudiante.
6. **Citas.** Autor-año con `\citep{}` y `\citet{}` (natbib y apalike). La misma
   obra puede citarse en varios capítulos. Sin `\cite{}`.
7. **Sin repetición entre capítulos.** Un concepto se define una vez, antes de
   usarlo por primera vez en el orden del libro. La motivación se escribe después
   del problema, pero se lee antes: las siglas, los términos y las unidades que usa
   se definen allí. La
   motivación no repite el planteamiento del problema, los fundamentos no repiten
   el estado del arte y los capítulos remiten a ambos con `\cref{}`.
8. **Tablas y figuras.** Se presentan en el texto antes de aparecer y el texto
   dice qué se aprende de ellas. El caption enuncia el contenido; si es largo,
   lleva título corto: `\caption[Short title]{...}`.
9. **Archivos de sección.** Cada archivo empieza con su `\section{}` (los
   capítulos 1 a 4 y los de la modalidad los abre `main.tex` con `\chapter{}`).
   Los capítulos de papers son la excepción: `70_chapter.tex` a `79_chapter.tex`
   traen su propio `\chapter{}`.
10. **Aportes sin concesiones.** El abstract, los objetivos (§2.2), los aportes
    (§3) y los resultados esperados (§6P) dicen lo que la tesis logra o logrará,
    sin una concesión que lo rebaje (*but*, *although*, *though*, *however*,
    *yet*, *despite*). El límite de un aporte se dice una sola vez: en la
    propuesta, como el riesgo principal de su objetivo en la metodología (§5P);
    en la tesis final, en `\section{Limitations}` de las conclusiones. El
    abstract puede darle una oración a un límite, junto al resultado que acota.
    Una frase de alcance (*on two cohorts*) no es concesión, y un aporte nunca se
    enuncia más débil de lo que su evidencia permite. `scripts/estilo_en.py`
    marca estas concesiones como `concesion_contribucion`, sin cambiar el índice.
11. **Texto corrido.** Desde la metodología o el primer capítulo de un paper hasta las
    conclusiones, ningún párrafo abre con un título (`\paragraph{}`, `\textbf{Scope.}`)
    ni una lista `description` reemplaza un argumento. Un apartado de menos de unas 90
    palabras, sin tabla, figura ni ecuación, se une con su vecino, y entre dos
    encabezados seguidos va la oración que los reúne. Los encabezados que esta guía pide
    se conservan. El contrato está en la skill `lectura-tesis`; `tesis.py check` avisa.
12. **Extensión acordada.** Si el programa o el estudiante fijan un rango, se escribe en
    `limites` de `estructura.json` (`{"paginas": [150, 170], "referencias": [null, 200]}`).
    Cuentan las páginas numeradas del cuerpo, desde el capítulo 1 hasta la última
    referencia, sin portadas ni índices. `tesis.py check` lo mide en la última compilación.

---

## Capítulos comunes

### Tesis §1.1 Motivation (`51_motivation.tex`)

Se escribe después del problema y del estado del arte, con el corpus ya
consolidado. Entre 900 y 1500 palabras, en cinco pasos:

1. El problema en el mundo, con cifras y su fuente.
2. Cómo se atiende hoy y dónde falla ese modo de atenderlo.
3. Qué cambió con la IA en ese campo y qué queda sin resolver.
4. El caso local: país, región o institución donde la tesis tiene efecto, con
   datos propios del lugar.
5. La brecha que la tesis atiende y por qué un posgrado es el espacio para
   hacerlo, sin enunciar todavía los objetivos. Aquí se nombran el grupo o el
   laboratorio donde se hace y su trabajo previo en el tema.

Las cifras bajan de escala en ese orden: el mundo, la región, el país y el lugar. Se
apoyan en una a tres figuras (gráficos de datos o un esquema), cada una con su
fuente citada y la fecha de los datos. Antes de comparar dos fechas o dos lugares,
se comprueba en la fuente que la definición y la muestra no cambiaron entre ellos;
si cambiaron, se elige otro periodo. Los gráficos van en `redaccion/figuras/` y el
script que los dibuja, en `artefactos/motivacion/`, sin copiar datos cuya licencia
no permita redistribuirlos.

La sección es `\section{Motivation}\label{sec:motivation}`. No adelanta resultados.

### Tesis §1.2 Problem Statement (`52_problem_statement.tex`)

Entre 900 y 1800 palabras. Abre con un párrafo que delimita el problema general, define
en otro los términos que la tesis usará con un solo sentido y sigue con
tres subproblemas mutuamente excluyentes, cada uno en una
`\subsection{}` con la etiqueta `\label{sec:problem-P1}` (P2, P3 y, si existe, P4).
Cada subproblema responde, en este orden:

- el fenómeno: qué ocurre en los datos, en el modelo o en el uso;
- la falla: por qué los métodos actuales no lo resuelven;
- la evidencia: al menos tres trabajos que lo muestran;
- la consecuencia: qué decisión o resultado se pierde mientras siga así.

Un subproblema no se redacta como la ausencia de la solución («falta un modelo
de…»): describe una falla que existe. El cuarto, si existe, describe qué separa a
los posibles usuarios de los resultados. La figura del árbol de problemas los
resume. La sección cierra con la pregunta de investigación en
`\subsection{Research Question}\label{sec:research-question}`: una sola, que cubre
todos los subproblemas y nombra lo que se medirá.

### Tesis §1.3 State of the Art (`53_state_of_the_art.tex`)

Cerca de 6000 palabras (mínimo 5000) y **al menos 40 referencias distintas**. Es
el esquema de related work de papersmith, por familias de métodos, con más
desarrollo:

- Abre en `\section{State of the Art}\label{sec:state-of-the-art}` con un párrafo
  que dice qué se buscó, en qué años y cómo se organizan las familias.
- Un bloque por subproblema: `\subsection{...}\label{sec:soa-P1}` (P2, P3 y, si
  existe, P4), que abre con la oración que reúne sus familias. Todos pesan parecido; ninguno supera el doble de otro.
- Dentro del bloque, una `\subsubsection{}` por familia de métodos de las que
  declara `subproblemas[].familias`. Una familia es un mecanismo común («late
  fusion», «evidential learning»), no un autor ni un año.
- Cada familia lleva dos o más párrafos de 130 a 300 palabras. El primero explica
  la idea que comparten los métodos y cómo funcionan; los siguientes comparan los
  trabajos representativos (entre cinco y diez) por lo que cambian, dónde se
  probaron y qué resultado dieron. El último párrafo cierra con la limitación que
  deja abierta la familia frente al subproblema.
- **Al menos una tabla por subproblema** que resume los métodos de ese bloque:
  familia, trabajo, idea central, datos, métrica y limitación. Entre siete y doce
  filas, agrupadas por familia. Las columnas son los ejes en que la tesis hará su
  aporte, para que la brecha se vea en la tabla.
- Cada tabla se **describe en el texto**: qué comparan sus columnas, qué patrón se
  lee entre familias y qué casilla queda vacía. Una tabla sin ese párrafo no
  cumple.
- Cierra con `\subsection{Open Issues}\label{sec:open-issues}`: un párrafo por
  subproblema con el frente abierto que la tesis toma.

Sin ecuaciones: la formulación va en los fundamentos (§4.2) o en el capítulo. En
las dos modalidades se aprovecha el related work de cada paper vinculado
(`artefactos/tesis/papers/pN_related_work.tex`), que no se repite en su capítulo.

### Tesis §2.1 Hypotheses (`54_hypotheses.tex`)

`\section{Hypotheses}\label{sec:hypotheses}`. Una hipótesis por objetivo, o una que
cubra varios. Cada una afirma una relación que puede resultar falsa y dice:

- la medida: qué se mide;
- la comparación: contra qué, en las mismas condiciones;
- la decisión: qué resultado la apoya, cuál la refuta y cuándo queda sin decidir. Un
  intervalo que incluye el cero no refuta; y la regla es la misma en la metodología y
  en la discusión del capítulo. La comparación nombra al método que la decide.

**No describe los datos.** Los conjuntos se presentan en §4.1, así que la sección no
usa sus identificadores ni sus nombres, ni detalla variables o particiones; remite
con `\cref{sec:data}`. El dato de cada prueba queda en `comprobacion`, en
`estructura.json`. `tesis.py check` avisa si la sección nombra un conjunto.

Si los resultados que motivaron una hipótesis ya se conocen, la sección lo dice y
reserva la prueba confirmatoria para datos nuevos: los que se publican después de
escribir la regla, con fecha de inicio compatible con el cronograma. El cuarto objetivo lleva la suya,
medida con sus posibles usuarios (por ejemplo, respuestas correctas con la
herramienta y sin ella). Puede declarar además, en su campo `aceptacion`, las
condiciones que el prototipo cumple antes de esa prueba; no reemplazan la hipótesis.
En la modalidad final, las conclusiones dan el veredicto de cada una.

### Tesis §2.2 Objectives (`55_objectives.tex`)

`\section{Objectives}\label{sec:objectives}`. Un objetivo general que responde la
pregunta de investigación y los específicos, uno por subproblema. Verbo en
infinitivo («To develop…»), un solo resultado por objetivo, sin medios ni metas
numéricas. El texto se copia literalmente de `estructura.json`; el verificador
compara los dos.

### Tesis §3 Outline and Contributions (`56_contributions.tex`)

Capítulo de 500 a 1000 palabras. Un párrafo por aporte: qué se entrega, qué hace
posible que antes no lo era y en qué capítulo está. Incluye la tabla generada con
`\input{sections/tab_traceability}`, presentada en el texto. Cierra con el mapa de
la tesis, un renglón por capítulo. En la modalidad propuesta los aportes se
escriben como esperados («This thesis is expected to…»).

### Tesis §3P Plan de papers (`plan_papers[]`)

No es una sección del manuscrito: son datos de `estructura.json`, para cada
objetivo que no tiene un paper vinculado. Lo propone `investigador` cuando los
objetivos ya están aprobados y el estudiante lo aprueba. Cada paper lleva:

- `id`: `pp1`, `pp2`, `pp3` (y `pp4` con un cuarto objetivo).
- `objetivos`: uno o dos. Dos solo si comparten datos y método, y el resultado del
  primero alimenta al segundo.
- `titulo`: en inglés, con el método o hallazgo esperado y el problema que ataca.
- `idea`: dos oraciones en inglés. La primera dice la falla que describe el
  subproblema; la segunda, qué se propone y con qué se compara. Es el texto con que
  papersmith comprueba si la idea es viable.
- `hipotesis`: los ids de las hipótesis que pone a prueba.
- `datos`: los conjuntos de datos que usaría y los que faltan por levantar.
- `tipo`: la línea de papersmith. `experimental` (un método comparado con el estado
  del arte), `review` (revisión sistemática), `observational-measurement` (estudio
  con datos propios), `hardware` (dispositivo o sensor), `lab-simulation`
  (simulación o laboratorio), `data-resource` (conjunto de datos o benchmark),
  `experiment-intervention` (ensayo o intervención), `qualitative-participatory`
  (estudio cualitativo) o `restructure` (parte de un borrador existente).
- `carpeta`: solo si el proyecto papersmith ya existe. Al aprobar el plan se
  sugiere una.

Los papers no se solapan: cada uno tiene una pregunta propia y, juntos, cubren los
objetivos. El título y la idea no prometen cifras ni aceptación. El estado de
cada paper lo calcula `scripts/tesis.py plan` leyendo su carpeta; nadie lo escribe.

### Tesis §4.1 Data (`57_data.tex`)

`\section{Data}\label{sec:data}`. Una `\subsection{}` por conjunto de datos:
origen, quién lo levantó, variables, tamaño, partición, desbalance, limitaciones.
**La licencia y la ética van aquí**, en la ficha de cada conjunto: permiso de uso,
consentimiento, aval del comité y anonimización cuando hay personas. Incluye
`\input{sections/tab_datasets}`. Para que el lector vea los datos antes de los resultados:

- **Ejemplos.** Una figura con casos reales de cada conjunto: series, imágenes o
  registros. En una serie se marcan los hechos que el lector reconocerá (una crisis, una
  pandemia, un cambio de encuesta o de ley), con su fecha y su fuente, y el texto dice qué
  se ve en cada uno.
- **Lugares.** Si los datos vienen de países, ciudades o sitios, un mapa los resalta y el
  texto dice por qué esos y no otros: cobertura, calidad, licencia o interés. Los que se
  descartaron se nombran con su motivo.
- **Documentos.** Informes, normas o noticias que la tesis usa para contrastar son un
  conjunto más. Una tabla dice institución, tipo, periodo, idioma, cuántos hay y para qué se
  usan, separando los que leyó un modelo de los que se citan.
- **Calidad.** Antes de describir un conjunto se buscan en él valores repetidos, tramos en
  línea recta exacta, saltos de definición y ausencias. Lo que aparezca se escribe como
  límite del conjunto, con lo que la tesis deja de concluir por eso.

Las figuras salen de un script en `artefactos/datos/`, que no guarda datos sin permiso de
redistribución. No hay sección de protocolo experimental: cada
capítulo describe el suyo.

### Tesis §4.2 Theoretical Foundations (`58_foundations.tex`)

La etiqueta `\label{sec:foundations}` abre los fundamentos. Traen los conceptos que usan
al menos dos capítulos, o uno solo si sin él no se entiende, y cada método que la tesis
prueba o usa de referencia. No compara métodos contra la literatura: eso es §1.3.

- **Notación primero.** Una tabla de símbolos (símbolo, significado, unidad) y una de
  definiciones. Una letra tiene un solo significado en toda la tesis; los papers que
  entran como capítulos se adaptan a ella.
- **Dominio.** Las teorías y medidas del campo que la pregunta necesita, cada una con
  la restricción o el signo que aporta al modelo. Los conceptos que se pueden ver se
  ilustran con los datos de la tesis (tendencia, estación y parte irregular de una serie
  real, por ejemplo), con los mismos símbolos de sus ecuaciones.
- **Ficha de cada método.** Idea en palabras llanas, función de representación o mapeo,
  problema de optimización con su función de costo, qué se estima, fortaleza y límite
  para estos datos, y un diagrama que enseñe el mecanismo.
- **Teoría abstracta con ejemplo.** Primero un caso pequeño y conocido, después el de
  la tesis: qué se mide, qué se calcula y qué no se puede concluir.
- **Costos, medidas y pruebas.** Cada función de costo, medida de desempeño y prueba
  estadística que usa un capítulo: su ecuación, qué favorece, cuándo conviene, qué supone
  y para qué se usa en la tesis.
- **Uso.** Una tabla dice qué objetivo usa cada método.

Si pasan de unas diez páginas se escriben por partes en `artefactos/fundamentos/` y
`scripts/tesis_fundamentos.py` arma la sección, que entonces no se edita a mano. El
método está en la skill `fundamentos-tesis`.

### Tesis §4.3 Computing and Reproducibility (`59_computing.tex`)

`\section{Computing and Reproducibility}\label{sec:computing}`. Equipo de cómputo,
versiones de los paquetes, semillas, repositorio de código y de datos con su
licencia, y qué se necesita para repetir un resultado. En la modalidad propuesta
describe los recursos disponibles. Las herramientas de IA que son parte del método van
aquí; las que ayudaron a escribir se declaran en §8.

---

## Capítulos de papers

### Tesis §5F Chapters (`70_chapter.tex` a `79_chapter.tex`)

Un capítulo por paper vinculado, después del capítulo 4. En la modalidad final son
obligatorios; en la propuesta son opcionales y solo entran los papers terminados que el
estudiante quiera mostrar. Cada objetivo tiene su proyecto papersmith, que el
usuario pudo vincular desde el intake o escribir según el plan (§3P); un paper puede cubrir **uno o dos objetivos** y, si cubre dos, da un
solo capítulo. `scripts/tesis.py importar` arma la base y los agentes la integran:

- **Apertura.** Qué objetivo desarrolla el capítulo, en qué paper se basa y cómo
  se conecta con el capítulo anterior.
- **Introduction.** Sale de la introducción del paper, sin repetir la motivación
  de la tesis. La mención de aportes se conserva.
- **Cuerpo.** Métodos, montaje experimental, resultados y discusión del paper, con
  la notación de la tesis (§4.2) y su prosa reescrita para ella: un capítulo no es el
  artículo pegado. Lo que ya está en §4.1 o §4.2 se reemplaza por una
  remisión.
- **Discusión y limitaciones.** Texto corrido, sin títulos por párrafo (directriz 11). La
  discusión va de lo que el resultado dice de la hipótesis a la comparación con otros
  trabajos, lo inesperado y su uso. Las limitaciones siguen un solo hilo, de la que más
  cambia la conclusión a la que menos.
- **Summary.** Última sección, siempre. Recoge las conclusiones del paper: qué se
  propuso, un hallazgo por aporte con su cifra, qué significa para el objetivo de
  la tesis y qué queda para el capítulo siguiente. En la propuesta, lo pendiente se
  cuenta en la metodología (§5P) y el cierre remite allí.

Reglas duras: ninguna cifra que no esté en el paper; no se recalcula ni se
redondea; el capítulo no trae estado del arte (va en §1.3); no se escribe en el
proyecto papersmith. Si el paper tiene un error, se corrige allá y se vuelve a
importar.

---

## Modalidad propuesta

### Tesis §5P Methodology (`60_methodology.tex`)

La metodología que se espera llevar a cabo, **una sección por objetivo
específico**, con la etiqueta `\label{sec:method-OE1}` (OE2, OE3 y, si existe, OE4). Entre 600 y
1000 palabras por objetivo:

- el enfoque y por qué ataca la causa descrita en el subproblema;
- los datos de §4.1 que usa y los que faltan por levantar;
- las actividades, las mismas de `estructura.json`, en orden;
- la validación: métrica, línea base, partición y prueba estadística;
- el riesgo principal y la alternativa si ocurre.

Abre con un párrafo que muestra cómo se encadenan los objetivos, apoyado en
la figura metodológica. Se escribe en futuro o en voz de plan: nada se da por
hecho. Si un objetivo ya tiene su capítulo (§5F), su sección resume en una oración lo
terminado y desarrolla solo los pasos que faltan.

### Tesis §6P Expected Results (`61_expected_results.tex`)

Un párrafo por objetivo: el resultado que se espera, el entregable y cómo se
verifica. Incluye `\input{sections/tab_expected_results}`. Menciona los productos
académicos previstos (artículos, software, datos) sin prometer aceptación; los
artículos son los del plan de papers (§3P) y los ya vinculados.

### Tesis §7P Schedule (`62_schedule.tex`)

Un párrafo que explica la secuencia, las dependencias y los hitos del programa
(candidatura, pasantía, sustentación), y `\input{sections/tab_schedule}`. El
cronograma se genera desde `actividades[]`; para mover una barra se cambian
`inicio` y `fin` en la estructura.

---

## Modalidad final

### Tesis §6F Academic Products (`63_academic_products.tex`)

Los productos académicos obtenidos: artículos, ponencias, software, conjuntos de
datos, registros y estancias. Un párrafo corto que los liga a los objetivos e
`\input{sections/tab_products}`. Cada uno con su estado real: published, accepted,
under review, in preparation o released.

### Tesis §7F Conclusions and Future Work (`64_conclusions.tex`)

- `\section{Conclusions}\label{sec:conclusions}`: una respuesta directa a la
  pregunta de investigación, un párrafo por objetivo con su evidencia (remite al
  capítulo) y el veredicto de cada hipótesis, el mismo de `estructura.json`:
  `supported`, `partially supported`, `not supported` o `undecided`. Un intervalo
  que incluye el cero deja la hipótesis `undecided`; no la refuta.
- `\section{Limitations}\label{sec:limitations}`: las que cambian el alcance de
  las conclusiones, en texto corrido: de dónde viene cada una, hacia dónde puede mover el
  resultado y qué la resolvería.
- `\section{Future Work}\label{sec:future-work}`: de tres a cinco líneas, cada una
  con la limitación de la que sale y el primer experimento.

No trae resultados nuevos ni copia los Summary: los integra. En la modalidad propuesta es
opcional: si el archivo existe, `main.tex` lo pone después del cronograma, y sus
conclusiones son las de los capítulos ya terminados.

### Tesis §8 Use of Artificial Intelligence (`65_ai_declaration.tex`)

`\section*{Use of Artificial Intelligence}\label{sec:ai-declaration}`, el último texto antes
de las referencias, en las dos modalidades. Uno o dos párrafos que dicen:

- qué herramientas ayudaron, con su versión, su repositorio y, si existe, su artículo
  (Morfeo, papersmith y los modelos usados);
- en qué ayudaron: búsqueda, redacción, figuras, código o comprobaciones;
- qué no hicieron y quién responde: la autoría, las decisiones, los resultados y su
  revisión son de las personas.

Lo que se afirma de las personas lo confirma el estudiante con sus directores antes de la
entrega; ningún agente lo da por hecho. Si la universidad tiene un texto propio, manda ese.

---

## Preliminares

### Tesis §0 Preliminares UNAL: portadas, declaración, resumen, abstract y símbolos

El formato es el de la plantilla de tesis de la Dirección Nacional de
Bibliotecas («Plantilla Tesis Trabajo Final UNAL 2022», en
repositorio.unal.edu.co, licencia CC BY-NC 4.0). `main.tex` ya trae su orden:
primera portada con el escudo, segunda portada, dedicatoria, Declaración,
agradecimientos, símbolos, Resumen, Abstract, listas de figuras y de tablas y
contenido. Los agentes escriben solo los archivos de esta lista; el resto lo arma
`main.tex`.

- Portadas: `redaccion/datos_proyecto.tex`. Los datos los da el estudiante y
  nadie los inventa: título en inglés y en español (el aprobado por la
  Facultad), autor, título académico, director y codirector con su cargo,
  línea y grupo de investigación, facultad, departamento, sede, año y fecha de
  entrega. El codirector y el segundo grupo son opcionales y quedan vacíos si no
  aplican. El escudo es `redaccion/logos/escudo_unal.jpg`. Las dos portadas ocupan
  el frente y el respaldo de una hoja. Con un título largo, `\TituloPortada` fija
  sus cortes de línea y `\TituloCorto`, el encabezado; ambos son opcionales. También
  lo es `\NotaPortada`, una línea bajo el título para una versión que no es la definitiva
  (*(Version for Qualifying Examination)*).
- Declaración: solo en la modalidad final. Es el texto literal de la plantilla
  UNAL, con la sede, la fecha y el nombre del autor. No se edita ni se traduce.
- `46_dedication.tex` (opcional, solo en la final): una o dos citas o una
  dedicatoria breve que da el estudiante. Sin `\chapter{}` ni `\section{}`.
- `47_acknowledgements.tex` (opcional): los agradecimientos que da el
  estudiante, incluidas las fuentes de financiación. Sin `\chapter{}`.
- `48_resumen.tex`: en español, la versión fiel de `50_abstract.tex`, con las
  mismas cifras y en el mismo orden. Cierra con `\textbf{Palabras clave:}` y
  los mismos términos traducidos. Sin citas ni `\section{}`. Se redacta y se
  pule con `estilo-natural-es`; `scripts/estilo_en.py` no lo audita.
- `50_abstract.tex`: entre 250 y 400 palabras: problema, brecha, qué se propone,
  resultados con cifras (en la final) o resultados esperados (en la propuesta) e
  implicación. Cierra con `\textbf{Keywords:}` y de cinco a siete términos. Sin
  citas. Se escribe al final, con el cuerpo cerrado. Sin `\section{}`.
- `65_symbols.tex`: siglas y símbolos en orden alfabético, cada uno una sola vez.
  Estar en la lista no reemplaza la definición de la sigla en su primer uso.
- `90_appendices.tex` (opcional): un `\chapter{}` por anexo. `main.tex` lo pone
  después del último capítulo, con `\appendix`.

// The Spanish text of the guide. index.html holds the English one and the scenes;
// this file only replaces words, by the same ids and in the same order of steps.
window.GUIDE_ES = {
 "ui": {
  "title": "Guía interactiva de Morfeo: de la idea a la propuesta",
  "description": "Instala Morfeo, crea un proyecto y recorre las fases de una propuesta de investigación en IA, paso a paso y con pantallas reales.",
  "idea": "Los estudiantes de ingeniería adoptan la IA generativa con rapidez, pero su aprendizaje profundo no aumenta en la misma medida. Proponemos un ecosistema de agentes autónomos de IA que caracterice la motivación, retroalimente la argumentación técnica y dé continuidad a la tutoría durante el curso.",
  "project": "ecosistema-agentes",
  "folder": "mi-propuesta",
  "me": "tú",
  "copy": "Copiar",
  "copied": "Copiado",
  "copyFailed": "No se pudo",
  "copyLabel": "Copiar {text}",
  "dark": "Tema oscuro",
  "light": "Tema claro",
  "idle": "libre",
  "working": "trabajando",
  "blocked": "espera tu respuesta",
  "You": "Tú",
  "Agent": "Agente",
  "Morfeo": "Morfeo",
  "Gate": "Compuerta",
  "Overview": "Resumen",
  "Both": "Ambos",
  "drawnScreen": "Pantalla de GitHub, recreada",
  "githubScreen": "Pantalla de GitHub",
  "boardScreen": "Tablero de Morfeo",
  "clickHere": "Hacer clic aquí y seguir",
  "goOn": "Seguir",
  "drawn": "Recreación",
  "real": "Captura real",
  "then": " luego ",
  "count": "Capítulo {c} de {cs}, paso {s} de {ss}",
  "again": "Volver al inicio",
  "next": "Siguiente",
  "stepTime": "Paso {a} de {b}",
  "allTime": "Guía {a} de {b}",
  "play": "Reproducir",
  "pause": "Pausar",
  "enlarge": "Ampliar",
  "phase": "Fase {n}",
  "seePhase": "Ver la fase {n} en el recorrido",
  "panel": "Panel {name} de morfeo ui",
  "use": "Úsalo: ",
  "goalInstall": "Instala Morfeo con pipx",
  "goalVersion": "Comprueba la versión",
  "goalDocs": "Entra a Documentos",
  "goalMkdir": "Crea la carpeta mi-propuesta",
  "goalCd": "Entra a la carpeta nueva",
  "goalInit": "Prepara el proyecto",
  "titleThesis": "Guía interactiva de Morfeo: del problema a la tesis",
  "descriptionThesis": "Instala Morfeo, crea un proyecto de tesis y recorre el camino del problema a los capítulos finales, paso a paso y con pantallas reales.",
  "ideaThesis": "Los pronósticos de desempleo ayudan poco a decidir en economías heterogéneas. La tesis pronostica la tasa, explica cada pronóstico, estudia las ciudades de Colombia y explora cómo llevar esa evidencia a sus posibles usuarios.",
  "projectThesis": "tesis-desempleo",
  "folderThesis": "mi-tesis",
  "goalMkdirThesis": "Crea la carpeta mi-tesis",
  "simulated": "Ejemplo simulado",
  "wrongFlow": "En este camino de la guía, el comando es: {cmd}",
  "drawnPage": "Página pública, recreada",
  "realPage": "Página pública del ejemplo",
  "goalLs": "Mira lo que se creó",
  "goalUi": "Abre el tablero",
  "simHelp": "Aquí funcionan: pipx, morfeo, cd, mkdir, ls, pwd y clear.",
  "cdMissing": "cd: no existe la carpeta: {name}",
  "cdHint": "Revisa el nombre con ls, o créala con mkdir.",
  "mkdirName": "mkdir: falta el nombre de la carpeta",
  "mkdirExists": "mkdir: la carpeta ya existe: {name}",
  "mkdirParent": "mkdir: no existe la carpeta que la contiene: {name}",
  "empty": "(carpeta vacía)",
  "tryPipx": "Prueba con: pipx install propuestasmorfeo-ia",
  "notFound": "{cmd}: orden no encontrada",
  "installFirst": "Primero instálalo: pipx install propuestasmorfeo-ia",
  "folderFirst": "En esta práctica, crea antes una carpeta para la propuesta y entra en ella.",
  "notProject": "Esta carpeta no es un proyecto de Morfeo. Ejecuta antes morfeo init.",
  "browser": "En tu computador, aquí se abriría el tablero en el navegador.",
  "morfeoHelp": "En esta práctica funcionan: morfeo --version, morfeo init y morfeo ui.",
  "typeHelp": "Escribe help para ver lo que funciona en esta práctica.",
  "simDone": "Práctica completa. Repite estos pasos en tu terminal para crear el proyecto."
 },
 "page": {
  "nav": "Secciones",
  "navPractice": "Práctica",
  "navGates": "Compuertas",
  "navPanels": "Paneles",
  "navCommands": "Comandos",
  "logo": "Logo de Morfeo",
  "h1": "Tu primera propuesta con Morfeo, desde la terminal",
  "h1Thesis": "Tu tesis con Morfeo, desde la terminal",
  "leadThesis": "De la instalación a los capítulos finales, con una tesis real: pronósticos explicables del desempleo, de 28 economías a las ciudades de Colombia. No se necesita experiencia previa con la terminal.",
  "pathsLabel": "¿Qué vas a escribir?",
  "pathsTitle": "¿Qué vas a escribir?",
  "pathIa": "Proyecto de investigación en IA aplicada",
  "pathIaText": "Una propuesta para una convocatoria, con equipo, presupuesto y cronograma.",
  "pathThesis": "Tesis de posgrado",
  "pathThesisText": "Primero el anteproyecto y después la tesis, con un capítulo por paper.",
  "panelsTextThesis": "Cada pestaña de <code>morfeo ui</code> en un proyecto de tesis, casi todas con el ejemplo cargado.",
  "footAThesis": "Los tableros son capturas de Morfeo 0.18.0 sobre copias de la tesis, con los nombres de las personas ocultos. Las escenas rotuladas «Ejemplo simulado» actúan como si el proyecto de papersmith del cuarto objetivo ya existiera: su paper no se ha escrito y no muestran ningún resultado suyo. Las escenas de terminal y algunas pantallas de GitHub son recreaciones: el texto de tu agente será distinto y GitHub puede cambiar sus páginas.",
  "footBThesis": "Los artículos de una tesis se escriben con <a href=\"https://liaunal.github.io/papersmith-ai/\">papersmith</a>, que tiene su propia guía interactiva. La página del ejemplo está <a href=\"https://amalvarezme.github.io/pagina-tesis-desempleo/\">aquí</a>.",
  "lead": "De la instalación al PDF, con una propuesta real: un ecosistema de agentes de IA para la enseñanza de la ingeniería. No se necesita experiencia previa con la terminal.",
  "chapters": "Capítulos",
  "zoom": "Ampliar",
  "prev": "Anterior",
  "speed": "Velocidad",
  "practiceTitle": "Practica los primeros comandos",
  "practiceText": "Esta terminal es simulada y no modifica nada en tu computador. Completa los ocho pasos y luego repítelos en la tuya.",
  "hint": "Escribirlo por mí",
  "reset": "Empezar de nuevo",
  "gatesTitle": "¿Qué abre cada compuerta?",
  "gatesText": "Mientras una compuerta siga cerrada, la fase siguiente no empieza. Donde dice «Ambos», el agente revisor da su veredicto y después apruebas tú.",
  "thGate": "Compuerta",
  "thPhase": "Fase",
  "thBy": "Decide",
  "thAsk": "Pregunta",
  "thPass": "Pasa cuando",
  "panelsTitle": "Los paneles del tablero",
  "panelsText": "Cada pestaña de <code>morfeo ui</code>, casi todas con la propuesta del ejemplo cargada.",
  "tablist": "Paneles de morfeo ui",
  "commandsTitle": "Comandos para copiar",
  "commandsText": "Están en el orden del recorrido. Los que empiezan por <code>/</code> se escriben dentro del agente; los demás, en la terminal.",
  "lab": "Laboratorio de Inteligencia Artificial, Universidad Nacional de Colombia",
  "close": "Cerrar",
  "footA": "Los tableros son capturas de Morfeo 0.14.1 sobre una copia del proyecto, con los nombres y los montos ocultos. Las evaluaciones del juez y el panel de novedad se generaron para esta guía. Las escenas de terminal y algunas pantallas de GitHub son recreaciones, y así están rotuladas: el texto de tu agente será distinto y GitHub puede cambiar sus páginas.",
  "footB": "¿Buscas el detalle de cada comando? Está en la <a href=\"https://github.com/LIAUNAL/propuestasmorfeo-ia/blob/main/docs/marco-cli.md\">referencia de la línea de comandos</a> y en el <a href=\"https://github.com/LIAUNAL/propuestasmorfeo-ia\">repositorio</a>. Los tokens limitados a un solo repositorio se explican en <a href=\"https://github.com/LIAUNAL/propuestasmorfeo-ia/blob/main/docs/github-token.md\">Configurar el acceso a GitHub</a>."
 },
 "chapters": {
  "que-es": {"group": "Preparar", "title": "¿Qué vas a construir?", "sub": "De una idea a la propuesta", "steps": [
   {"cap": "Esta guía te lleva a formular una propuesta de investigación con Morfeo, paso a paso. El ejemplo es real: un ecosistema de agentes de IA que apoya el aprendizaje profundo en estudiantes de ingeniería. En pantalla está su tablero, ya terminado; el próximo capítulo empieza desde cero."},
   {"cap": "El trabajo se divide en **17 unidades**, de la fase 0 a la 7. Cada una se ilumina cuando sus archivos existen y su revisión quedó aprobada."},
   {"cap": "Hay **14 compuertas**, o gates, repartidas por el camino. En cada una revisa primero un agente y después decides tú."},
   {"cap": "El resultado es un documento en LaTeX compilado a PDF, de 57 páginas en este caso, con su copia en Word."}
  ]},
  "tesis-que-es": {"group": "Preparar", "title": "¿Qué vas a escribir?", "sub": "De un problema a la tesis", "steps": [
   {"cap": "Este es el camino de una **tesis de posgrado**, que Morfeo redacta en inglés. El ejemplo es real: una tesis doctoral sobre el pronóstico del desempleo, de la Universidad Nacional de Colombia. La pantalla muestra su tablero con el anteproyecto ya escrito; los capítulos que siguen empiezan de cero."},
   {"cap": "El anteproyecto se divide en **10 unidades**, de la fase 0 a la fase T10. Cada una se enciende cuando existen sus archivos y su revisión está aprobada."},
   {"cap": "En el camino hay **9 compuertas**. En todas revisa un agente y, en las que deciden el rumbo de la tesis, apruebas también tú."},
   {"cap": "Una tesis tiene dos modalidades. `propuesta` es el anteproyecto que se sustenta primero y `final` es el documento completo, con un capítulo por paper. El recorrido escribe el anteproyecto y después pasa a la tesis final."}
  ]},
  "terminal": {"group": "Preparar", "title": "Terminal y herdr", "sub": "Tu mesa de trabajo", "steps": [
   {"cap": "Abre la terminal y revisa dos requisitos: **Python 3.11 o superior** y **Node.js**, que usan los grafos de literatura. Si falta alguno, instálalo antes de seguir."},
   {"cap": "Para compilar el PDF hace falta una distribución de **LaTeX**, como TeX Live. La copia en Word necesita además `pandoc`."},
   {"cap": "Morfeo trabaja con Claude Code, OpenCode, Pi o Antigravity. Este recorrido usa Claude Code, que se abre con `claude` y pide iniciar sesión la primera vez.", "term": [[0, "$", "curl -fsSL https://claude.ai/install.sh | bash", "~"], [0, "d", "… instalación de Claude Code"]]},
   {"cap": "Instala **herdr**, que reúne varias terminales y agentes en una sola ventana. Con Homebrew también funciona `brew install herdr`."},
   {"cap": "Al escribir `herdr` aparecen, a la izquierda, los espacios de trabajo y el estado de cada agente. El resto de la ventana es para las terminales."},
   {"cap": "Divide la pantalla: pulsa **Ctrl+B**, suelta y pulsa **V**. En un panel trabajará el agente; el otro queda para el tablero."},
   {"cap": "La ayuda se abre con **Ctrl+B** y luego **?**. Para salir sin cerrar nada, usa **Ctrl+B** y **Q**; cuando vuelvas a escribir `herdr`, todo seguirá en su sitio.", "term": [[1, "a", "prefix+v   dividir el panel"], [1, "a", "prefix+c   pestaña nueva"], [1, "a", "prefix+h/l cambiar de panel"], [1, "a", "prefix+q   salir sin cerrar"]]}
  ]},
  "instalar": {"group": "Preparar", "title": "Instalar Morfeo", "sub": "Con pipx, un solo comando", "steps": [
   {"cap": "**pipx** instala cada programa de Python en su propio entorno, separado de los demás. Este es el comando para Ubuntu y Debian; en macOS se usa `brew install pipx`."},
   {"cap": "Con este paso, la terminal reconoce los programas que instala pipx. Ciérrala y vuelve a abrirla para que el cambio tenga efecto."},
   {"cap": "Instala el paquete **propuestasmorfeo-ia**. Trae los agentes, las guías de redacción y la plantilla de LaTeX."},
   {"cap": "El comando es `morfeo`; `marco` es su nombre anterior y todavía funciona. Si responde con la versión, la instalación quedó bien."},
   {"cap": "Cuando salga una versión nueva, actualiza primero el programa y después cada proyecto. `morfeo upgrade` renueva las plantillas y conserva tus propuestas.", "term": [[0, "$", "pipx upgrade propuestasmorfeo-ia", "~"], [0, "$", "morfeo upgrade ~/Documents/mi-propuesta", "~"]]}
  ]},
  "github": {"group": "Preparar", "title": "Conectar GitHub", "sub": "Token, permisos y terminal", "steps": [
   {"cap": "Morfeo funciona sin GitHub. Conéctalo si quieres guardar tu trabajo en un repositorio o proponer cambios al marco. Instala **git** y **gh**, la herramienta oficial de GitHub; en macOS se usa `brew install git gh`."},
   {"cap": "La terminal y los agentes se conectan con un **token**, una clave que reemplaza a tu contraseña. Entra a `github.com` con tu cuenta, abre el menú de tu foto y elige **Settings**."},
   {"cap": "Baja hasta el final del menú izquierdo y entra a **Developer settings**."},
   {"cap": "Abre **Personal access tokens** y elige **Tokens (classic)**. También puedes ir directo a `github.com/settings/tokens`."},
   {"cap": "Pulsa **Generate new token** y luego **Generate new token (classic)**. Este es el token clásico, cuyos permisos se marcan con casillas."},
   {"cap": "GitHub confirma que eres tú antes de mostrar el formulario. Usa tu passkey, tu aplicación de autenticación o tu contraseña, y hazlo tú: nunca le des esos datos al agente."},
   {"cap": "En **Note** escribe para qué lo usarás. Ese nombre te servirá después para reconocerlo y borrarlo."},
   {"cap": "En **Expiration** ponle una fecha de vencimiento; 90 días es un plazo razonable. Cuando venza, generas otro y repites la conexión."},
   {"cap": "Ahora, los permisos para trabajar con agentes. Marca `repo`: con él, el agente puede clonar, subir cambios y abrir pull requests. Alcanza **todos** los repositorios de tu cuenta, también los privados."},
   {"cap": "Marca `workflow`. Sin este permiso, GitHub rechaza los cambios del agente en las automatizaciones del repositorio, que viven en `.github/workflows`."},
   {"cap": "Marca `read:org`, que `gh` exige para iniciar sesión y solo lee a qué organizaciones perteneces. Si quieres compartir fragmentos de código, agrega `gist`; es opcional."},
   {"cap": "Deja lo demás sin marcar, sobre todo `delete_repo` y `admin:org`: el agente podrá hacer en GitHub todo lo que el token permita, y Morfeo no los necesita. Pulsa **Generate token**."},
   {"cap": "Copia el token, que empieza por `ghp_`. GitHub lo muestra **una sola vez**. No lo pegues en un archivo, en un chat ni en la conversación con el agente."},
   {"cap": "Vuelve a la terminal y ejecuta `gh auth login`. Muévete con las flechas, confirma con Enter y, cuando pregunte cómo autenticarte, elige **Paste an authentication token**."},
   {"cap": "Pega el token y pulsa Enter; en pantalla solo se ven asteriscos. Desde ahora `git`, `gh` y los agentes que abras en esta terminal usan esa sesión, sin que les pases el token. La cuenta de ejemplo es `amalvarezme`."},
   {"cap": "Comprueba la conexión. Deben aparecer tu usuario y los permisos que marcaste; el token sale oculto."},
   {"cap": "Si el token se filtra, vuelve a esta página, pulsa **Delete** y genera otro. Si una organización responde con el error 403, es posible que no admita tokens clásicos: pregúntale a quien la administra."}
  ]},
  "proyecto": {"group": "Preparar", "title": "Crear el proyecto", "sub": "cd, mkdir y morfeo init", "steps": [
   {"cap": "`cd` cambia de carpeta. Entra a Documentos, el lugar sugerido; en un sistema en español puede llamarse `~/Documentos`."},
   {"cap": "`mkdir` crea una carpeta. Usa un nombre corto y sin espacios.", "cmd": "mkdir ecosistema-agentes", "term": [[0, "$", "mkdir ecosistema-agentes", "~/Documents"]]},
   {"cap": "Entra a la carpeta nueva. Todos los comandos que siguen se ejecutan desde aquí.", "cmd": "cd ecosistema-agentes", "term": [[0, "$", "cd ecosistema-agentes", "~/Documents"]]},
   {"cap": "`morfeo init` prepara la carpeta para el **flujo base**, el de una propuesta de investigación en IA. Los proyectos de regalías y las tesis tienen su propio flujo, que aparece al final del recorrido.", "term": [[0, "$", "morfeo init", "~/Documents/ecosistema-agentes"], [0, "g", "[OK] Espacio de trabajo Morfeo creado exitosamente."], [0, "o", "Flujo: base"], [0, "o", "Idioma de redacción: es"]]},
   {"cap": "`ls` muestra el contenido. Tus propuestas quedarán en `proposals`; lo demás son guías, plantillas y programas de Morfeo.", "term": [[0, "$", "ls", "~/Documents/ecosistema-agentes"], [0, "a", "AGENTS.md   docs        guiaProyectosIA_Agente.md"], [0, "a", "idea.md     plantilla   proposals"], [0, "a", "referencias scripts     requirements.txt"]]},
   {"cap": "`morfeo audit` compara los archivos del marco con los originales y avisa si alguno cambió.", "term": [[0, "$", "morfeo audit", "~/Documents/ecosistema-agentes"], [0, "o", "Archivos auditados: 171"], [0, "g", "[OK] El kit se encuentra 100% íntegro (0 drift)."]]}
  ]},
  "tablero": {"group": "Preparar", "title": "Abrir el tablero", "sub": "morfeo ui junto al agente", "steps": [
   {"cap": "Ejecuta `morfeo ui` en el panel derecho y el tablero se abrirá en el navegador. Mantén ese panel abierto, pues el tablero se apaga al cerrarlo.", "term": [[1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"], [1, "d", "Presiona Ctrl+C para detener el servidor."]]},
   {"cap": "En el panel izquierdo, abre el agente con `claude`. Como arranca dentro del proyecto, ya reconoce los comandos de Morfeo.", "term": [[0, "$", "claude", "~/Documents/ecosistema-agentes"], [0, "a", "✻ Claude Code"], [0, "d", "  ~/Documents/ecosistema-agentes"]]},
   {"cap": "Así se ve un proyecto recién creado. La etiqueta **LIVE** indica que el tablero lee la carpeta en vivo y refleja lo que hace el agente."},
   {"cap": "Cada pestaña es un panel. Más abajo, en esta misma página, hay un explorador con todos."},
   {"cap": "El recuadro de estado dice qué falta y ofrece el comando que sigue. Aquí propone crear la primera propuesta."},
   {"cap": "Las tarjetas explican qué hace cada fase y qué agentes participan. Por ahora solo se puede ejecutar la primera; las demás se habilitan en orden."},
   {"cap": "El botón **CLI** abre una terminal dentro del tablero. Desde cualquiera de los dos lados se trabaja sobre los mismos archivos."}
  ]},
  "convocatoria": {"group": "Arrancar", "title": "Buscar convocatoria", "sub": "¿A quién se le presenta?", "steps": [
   {"cap": "Si todavía no tienes convocatoria, empieza por esta pestaña. El agente consulta fuentes de Colombia, América Latina y otros países, en español y en inglés."},
   {"cap": "La búsqueda parte de tu proyecto o del **Banco LIA**, el archivo de artículos y proyectos del laboratorio."},
   {"cap": "Minciencias, regalías y la UNAL están entre las fuentes obligatorias. El panel señala las que faltan por consultar, para que una lista corta no pase por completa."},
   {"cap": "El ejemplo ya tenía la suya: la convocatoria de alianzas estratégicas entre actores del SIUN, el Sistema de Investigación de la Universidad Nacional. Por eso siguió directo al proyecto."}
  ]},
  "insumos": {"group": "Arrancar", "title": "Idea e insumos", "sub": "Fase 0: lo que ya tienes", "steps": [
   {"cap": "Crea la **corrida**, que es la carpeta de una propuesta. Cada una guarda por separado sus insumos, artefactos, grafos y redacción.", "term": [[0, ">", "/propuesta-init Ecosistema de agentes de IA para el aprendizaje profundo en ingeniería"], [0, "g", "proposals/2026-11-hermes-agentes-ia/"], [0, "a", "  insumos/     lo que aportas tú"], [0, "a", "  artefactos/  lo que producen los agentes"], [0, "a", "  grafos/      los mapas de literatura"], [0, "a", "  redaccion/   el documento en LaTeX"], [1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "Pide las zonas de depósito y copia allí tus archivos. Los términos de referencia (TDR) van en `tdr`, un borrador previo en `draft` y los papers en `background`.", "term": [[0, ">", "/propuesta-insumos"], [0, "a", "insumos/tdr/          términos de referencia"], [0, "a", "insumos/draft/        borrador previo"], [0, "a", "insumos/background/   papers y contexto"], [0, "a", "insumos/ideas/        notas sueltas"], [1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "**Fase 0.** Escribe la idea en pocas oraciones: qué problema ves y qué propones. También puedes dejarla en `idea.md`."},
   {"cap": "Elige el agente. Con **Herdr**, la sesión se abre en tu terminal y desde allí le respondes."},
   {"cap": "Pulsa **Ejecutar en terminal**, o escribe el comando en el panel del agente."},
   {"cap": "El agente clasifica cada archivo y resume lo que encontró en `insumos.md`. Léelo con calma: un dato mal entendido aquí llega hasta el presupuesto."}
  ]},
  "guia": {"group": "Arrancar", "title": "Guía ajustada al TDR", "sub": "Las reglas de tu convocatoria", "steps": [
   {"cap": "**Fase 0.5.** Es opcional y aparece cuando hay un TDR en los insumos. Adapta la guía de redacción a lo que pide la convocatoria."},
   {"cap": "La guía ajustada dice qué capítulos van, en qué orden y con qué límites. Cuando contradice a la guía general, prevalece el TDR."},
   {"cap": "**G0.5.** Aprueba la tabla de secciones antes de seguir. En el ejemplo, la lista de capítulos salió del formulario del Sistema Hermes, al que remite el TDR.", "term": [[0, "o", "Tabla de secciones según el TDR lista."], [0, "a", "¿Usamos los campos del formulario Hermes como capítulos?"], [0, ">", "Sí, en ese orden y con sus títulos."], [0, "g", "G0.5 aprobada"], [1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]}
  ]},
  "subproblemas": {"group": "Plantear", "title": "Tres subproblemas", "sub": "Fase 1a: acotar el tema", "steps": [
   {"cap": "Con `/propuesta-continuar` avanza una sola unidad y se detiene. Es el comando que más vas a repetir.", "term": [[0, ">", "/propuesta-continuar"], [0, "a", "● bibliografo-propuesta: busca los papers de encuadre"], [0, "a", "● investigador: propone tres subproblemas"], [1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "Si prefieres hacerlo en una sola sesión, `/propuesta` encadena todas las unidades. Igual se detiene en cada compuerta.", "term": [[0, ">", "/propuesta"], [0, "a", "● Pipeline completo, con pausa en cada compuerta"], [1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "**G1a.** El agente presenta cinco papers y tres subproblemas que no se traslapan. En el ejemplo, la persona a cargo aprobó y pidió cambiar uno de los papers.", "term": [[0, "o", "SP1  La IA educativa no sigue la motivación de forma continua"], [0, "o", "SP2  La retroalimentación no diagnostica el argumento técnico"], [0, "o", "SP3  La tutoría se fragmenta a lo largo del curso"], [0, "a", "¿Apruebas el alcance?"], [0, ">", "Sí, pero reemplaza el paper 4 por Fan et al. (2025)."], [0, "g", "G1a aprobada"], [1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]}
  ]},
  "arboles": {"group": "Plantear", "title": "Árboles", "sub": "Fase 1b: problema y objetivos", "steps": [
   {"cap": "El **árbol de problemas** se lee de abajo hacia arriba: las causas sostienen el problema central y este produce los efectos."},
   {"cap": "Cada subproblema es una causa directa, con sus causas indirectas debajo. El primero trata de la motivación, que la IA educativa apenas registra."},
   {"cap": "¿Algo no convence? Haz clic en el nodo, escribe el cambio y envíalo al agente. Los comentarios quedan guardados por iteración."},
   {"cap": "El **árbol de objetivos** es el mismo árbol en positivo. Lo que era «bajo aprendizaje» pasa a ser «aumentar el aprendizaje»."},
   {"cap": "La vista de relaciones pone cada causa frente a su objetivo. Esa correspondencia uno a uno se conserva hasta el presupuesto."},
   {"cap": "El **juez de avance** puntúa la propuesta hasta este punto. Aquí dio 70 de 100 y señaló que falta un dato local que mida el problema."},
   {"cap": "**G1b.** Se aprueba primero el árbol de problemas y luego el de objetivos. Con ambos en verde, sigue la búsqueda amplia de literatura."}
  ]},
  "corpus": {"group": "Plantear", "title": "Corpus de papers", "sub": "Fase 1c: la literatura en 3D", "steps": [
   {"cap": "Esta es la **constelación** del estado del arte: 45 papers agrupados en 4 familias. Cada sistema es un artículo y cada planeta, una idea citada de su resumen."},
   {"cap": "En **Grafos Proyecto** puedes girarla, acercarte y abrir cualquier paper. Las otras vistas conectan las notas y las secciones del documento."},
   {"cap": "**G1c.** Aquí decides con qué literatura se escribe. En el ejemplo se excluyó un paper antes de aprobar el corpus.", "term": [[0, "o", "45 papers, 4 familias, publicados entre 2024 y 2026"], [0, "a", "¿Apruebas el corpus o retiras alguno?"], [0, ">", "Apruebo. Excluye Kestin (2025)."], [0, "g", "G1c aprobada"], [1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]}
  ]},
  "problema": {"group": "Plantear", "title": "Descripción del problema", "sub": "Fase 1: situación y magnitud", "steps": [
   {"cap": "El **Proyecto Resumido** cuenta el problema en pocas páginas: qué ocurre, por qué y qué tan grande es."},
   {"cap": "De ese resumen sale el capítulo del problema, que cierra con la pregunta de investigación. El árbol se dibuja como figura, sin que tengas que editar LaTeX."},
   {"cap": "**G1.** El revisor comprueba que el capítulo diga lo mismo que el árbol. Con su PASS, la decisión pasa a ti."}
  ]},
  "estado-arte": {"group": "Plantear", "title": "Estado del arte", "sub": "Fase 2: brecha e hipótesis", "steps": [
   {"cap": "**Fase 2.** El capítulo discute los trabajos por familia y termina cada una con lo que falta resolver. La figura resume ese recorrido."},
   {"cap": "La guía exige al menos 39 referencias recientes de revistas Q1 o Q2 en este capítulo, y 65 en todo el documento. El ejemplo reúne 96."},
   {"cap": "**G2.** La hipótesis debe poder fallar: si el experimento no muestra la mejora prevista, queda refutada."}
  ]},
  "novedad": {"group": "Plantear", "title": "Novedad e hipótesis", "sub": "¿Qué aporta tu propuesta?", "steps": [
   {"cap": "Este panel es de apoyo y no bloquea el avance. Pídelo cuando tengas el estado del arte."},
   {"cap": "Los **pilares** nombran lo nuevo. El primero estima la motivación durante la clase, a partir de la interacción del estudiante con la IA."},
   {"cap": "Cada pilar sostiene una hipótesis, y debajo están los experimentos o acciones que la pondrán a prueba."},
   {"cap": "La **matriz** lo reúne en una fila por objetivo, de la causa al impacto. Sirve para explicar el proyecto en una reunión."}
  ]},
  "objetivos": {"group": "Escribir", "title": "Justificación y objetivos", "sub": "Fases 3 y 4", "steps": [
   {"cap": "En **Secciones** está cada capítulo con sus palabras, citas y figuras. El botón «Ver» abre las instrucciones de escritura."},
   {"cap": "La **justificación** responde por qué financiar el proyecto ahora. La ficha muestra también de qué capítulos depende."},
   {"cap": "**G3.** Se revisa que la pertinencia esté conectada con los planes de desarrollo y los ODS, y que declare el nivel de madurez tecnológica (**TRL**) que se quiere alcanzar."},
   {"cap": "**G4.** Un objetivo general y tres específicos, uno por subproblema. Aquí no se menciona el TRL; ese dato vive en otros capítulos."}
  ]},
  "metodologia": {"group": "Escribir", "title": "Equipo y metodología", "sub": "Fases 5 y 5.5", "steps": [
   {"cap": "**G5.** El marco conceptual define los términos y el equipo reparte las responsabilidades. Cada rol nace de un objetivo específico."},
   {"cap": "**Fase 5.5.** La metodología organiza el trabajo en tres fases, una por objetivo, y muestra cómo sube el TRL de una a otra."},
   {"cap": "**G5.5.** La figura pasa por una revisión automática y otra visual antes de entrar al documento. El revisor comprueba luego que coincida con el texto."}
  ]},
  "presupuesto": {"group": "Escribir", "title": "Resultados y presupuesto", "sub": "Fases 6 y 6.4", "steps": [
   {"cap": "**Fase 6.** Los resultados esperados y las consideraciones éticas se redactan juntos. No tienen compuerta propia, pero la auditoría final vuelve sobre ellos."},
   {"cap": "**Fase 6.4.** Cada rubro se justifica con una actividad de la metodología. En esta guía, los montos aparecen difuminados."},
   {"cap": "**G6.4.** Las sumas deben cuadrar y respetar el tope de la convocatoria. Los valores sin cotización quedan marcados como supuestos, y te toca confirmarlos."}
  ]},
  "cronograma": {"group": "Escribir", "title": "Cronograma y comunidades", "sub": "Fases 6.45 a 6.5", "steps": [
   {"cap": "**Fase 6.45.** El cronograma reparte las actividades en 18 meses y ubica los entregables. De paso se completan los productos y la bibliografía."},
   {"cap": "**G6.46.** La articulación con comunidades quedó en FAIL la primera vez, porque un compromiso del equipo no estaba confirmado. Se corrigió y pasó.", "term": [[0, "a", "● revisor: compara el capítulo con el equipo de trabajo"], [0, "w", "FAIL  1 hallazgo que bloquea"], [0, "a", "● redactor: corrige el párrafo señalado"], [0, "g", "PASS  G6.46"], [0, "a", "¿Apruebas la compuerta?"], [0, ">", "Sí."], [1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "**G6.5.** El resumen, las palabras clave y el título se escriben al final, cuando ya se sabe qué dice el documento."}
  ]},
  "auditoria": {"group": "Cerrar", "title": "Auditoría final", "sub": "Fase 7: todo debe coincidir", "steps": [
   {"cap": "El revisor lee la propuesta completa y cruza capítulos. En el ejemplo encontró 4 diferencias entre el cronograma, los productos y el equipo.", "term": [[0, "a", "● revisor-redundancia: busca ideas repetidas"], [0, "a", "● revisor: cruza cronograma, productos y equipo"], [0, "w", "FAIL  4 hallazgos que bloquean"], [0, "a", "● redactor: corrige cada uno"], [0, "g", "PASS  G7"], [1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "**Estilo y redundancia** señala oraciones largas, comodines e ideas repetidas. Con esa revisión, el documento pasó de 25.141 a 23.759 palabras."},
   {"cap": "El grafo del manuscrito muestra qué capítulos se apoyan entre sí. Un capítulo suelto suele indicar una conexión que falta."},
   {"cap": "**G7.** Es la última compuerta. Con ella el documento queda ensamblado y compilado."}
  ]},
  "juez": {"group": "Cerrar", "title": "El juez final", "sub": "¿Está lista para enviar?", "steps": [
   {"cap": "Aprobar todas las compuertas no garantiza un buen puntaje. Pide al **juez final** que lea la propuesta como evaluador."},
   {"cap": "El ejemplo obtuvo 72 de 100, por debajo de la marca de 75 que trae la barra. Tenía las 14 compuertas en verde y, aun así, el juez no la consideró lista para radicar."},
   {"cap": "Cada debilidad indica dónde está la evidencia y qué hacer. La primera es estadística: el tamaño de la muestra no alcanza para la prueba principal."},
   {"cap": "El juez aconseja y tú decides. Lleva sus acciones al agente, corrige y vuelve a pedir la evaluación.", "term": [[0, ">", "Aplica la acción 1 del juez: recalcula la muestra con el efecto de diseño por curso."], [0, "a", "● investigador: revisa el cálculo en la metodología"], [0, "a", "● revisor: comprueba los capítulos que lo citan"], [1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]}
  ]},
  "pdf": {"group": "Cerrar", "title": "Revisar el PDF", "sub": "Comentar sobre el texto", "steps": [
   {"cap": "El visor muestra el documento compilado. Si algo cambió, **Recompilar** lo actualiza."},
   {"cap": "Selecciona un fragmento con el ratón y elige qué hacer con él: comentarlo, tacharlo, reemplazarlo o pedir una redacción más natural."},
   {"cap": "Escribe la instrucción como se la darías a un colega. Queda anclada a esa frase hasta que la ejecutes."},
   {"cap": "Al ejecutar los cambios, el agente edita el LaTeX y recompila. Revisa el resultado antes de dar por cerrado el comentario.", "term": [[0, ">", "Ejecuta los cambios marcados en el PDF."], [0, "a", "● redactor: edita el párrafo señalado"], [0, "a", "● grant-flow-auditor: revisa el estilo"], [0, "g", "PDF recompilado"], [1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]}
  ]},
  "entregar": {"group": "Cerrar", "title": "Word, diapositivas e inglés", "sub": "Las versiones que te piden", "steps": [
   {"cap": "Exporta a **Word** cuando la convocatoria o tus coautores lo pidan. El original sigue siendo el LaTeX, así que haz allí los cambios.", "term": [[0, "$", "morfeo compile --docx", "~/Documents/ecosistema-agentes"], [0, "g", "redaccion/main.docx"]]},
   {"cap": "**Presentación** arma pocas diapositivas para contar la propuesta en una reunión."},
   {"cap": "**Presentación tesis** prepara una sustentación completa. El ejemplo usa el modo automático, que copia oraciones del documento."},
   {"cap": "Cada diapositiva cita la sección de donde salió. Sin la palabra `automatica`, el redactor las escribe y un programa rechaza las cifras que no estén en el documento."},
   {"cap": "El objetivo general aparece textual. Avanza con las flechas del teclado; el archivo abre sin conexión."},
   {"cap": "La **traducción** crea una copia en inglés y deja intacto el original. El ejemplo no la usó, por eso el panel está vacío."}
  ]},
  "compartir": {"group": "Cerrar", "title": "Compartir y archivar", "sub": "Llevar la propuesta a otro equipo", "steps": [
   {"cap": "Tus propuestas no se suben a GitHub. Para enviarlas a alguien, empaquétalas con sus insumos, grafos y PDF.", "cmd": "morfeo export -o ecosistema.zip", "term": [[0, "$", "morfeo export -o ecosistema.zip", "~/Documents/ecosistema-agentes"], [0, "g", "ecosistema.zip"]]},
   {"cap": "La otra persona lo abre con `morfeo import` y continúa donde quedaste. También puede descomprimirlo y leer el PDF, aunque no tenga Morfeo.", "cmd": "morfeo import ecosistema.zip ~/Documents/ecosistema", "term": [[0, "$", "morfeo import ecosistema.zip ~/Documents/ecosistema", "~"], [0, "$", "cd ~/Documents/ecosistema", "~"], [0, "$", "morfeo status", "~/Documents/ecosistema"], [0, "g", "Compuertas:     14/14 aprobadas (PASS)"]]},
   {"cap": "Al terminar, archiva la corrida para empezar otra en el mismo proyecto. El comando no borra nada.", "term": [[0, ">", "/propuesta-limpiar"], [0, "g", "Corrida archivada: 2026-11-hermes-agentes-ia"], [1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]}
  ]},
  "publicar": {"group": "Cerrar", "title": "Publicar su página", "sub": "GitHub Pages, paso a paso", "steps": [
   {"cap": "Un proyecto puede tener una **página pública**: un enlace para aliados, comunidades o quien pregunte de qué trata. GitHub Pages la publica gratis. Antes de seguir, confirma que la convocatoria y tus aliados permiten divulgar la propuesta."},
   {"cap": "Pide la página al agente en una carpeta **fuera** del proyecto y dile qué queda por fuera: el presupuesto, los datos de las personas, las evaluaciones y los insumos. Todo lo que esté en esa carpeta será público.", "term": [[0, ">", "Escribe una página pública de esta propuesta: problema, objetivos y metodología."], [0, ">", "Guárdala en ~/Documents/pagina-ecosistema. Deja por fuera presupuesto, personas, evaluaciones e insumos."], [0, "g", "~/Documents/pagina-ecosistema/index.html"], [1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "La página de inicio debe llamarse `index.html`. Puedes copiar otros archivos HTML a su lado, como las diapositivas, que son un solo archivo. Ábrelos todos en el navegador y léelos antes de publicar.", "term": [[0, "$", "cp proposals/2026-11-hermes-agentes-ia/redaccion/presentacion/presentacion.html ~/Documents/pagina-ecosistema/diapositivas.html", "~/Documents/ecosistema-agentes"], [0, "$", "ls ~/Documents/pagina-ecosistema", "~/Documents/ecosistema-agentes"], [0, "a", "diapositivas.html   index.html"]]},
   {"cap": "Convierte esa carpeta en un repositorio y guarda su primera versión. `git init -b main` llama `main` a la rama, que es la que se va a publicar.", "term": [[0, "$", "cd ~/Documents/pagina-ecosistema && git init -b main", "~/Documents/ecosistema-agentes"], [0, "$", "git add . && git commit -m \"docs: project page\"", "~/Documents/pagina-ecosistema"], [0, "d", " 2 files changed"]], "cmd": "cd ~/Documents/pagina-ecosistema && git init -b main && git add . && git commit -m \"docs: project page\""},
   {"cap": "`gh` crea el repositorio en GitHub y sube la carpeta con un solo comando. Es **público** porque una cuenta gratuita solo publica páginas desde repositorios públicos.", "term": [[0, "$", "gh repo create pagina-ecosistema --public --source . --push", "~/Documents/pagina-ecosistema"], [0, "g", "✓ Created repository amalvarezme/pagina-ecosistema on github.com"], [0, "g", "✓ Pushed commits to github.com"]], "cmd": "gh repo create pagina-ecosistema --public --source . --push"},
   {"cap": "Abre el repositorio en GitHub y entra a **Settings**, **Pages**. En **Source**, elige **Deploy from a branch**."},
   {"cap": "En **Branch**, elige `main` y la carpeta `/ (root)`, donde está `index.html`. Después presiona **Save**."},
   {"cap": "Si prefieres la terminal, este comando hace la misma elección. `gh` completa el dueño y el repositorio según la carpeta en la que estás.", "term": [[0, "$", "gh api -X POST 'repos/{owner}/{repo}/pages' -f 'source[branch]=main' -f 'source[path]=/'", "~/Documents/pagina-ecosistema"], [0, "$", "gh api 'repos/{owner}/{repo}/pages' --jq .html_url,.status", "~/Documents/pagina-ecosistema"], [0, "o", "https://amalvarezme.github.io/pagina-ecosistema/"], [0, "g", "built"]]},
   {"cap": "La dirección aparece arriba, y la página puede tardar hasta 10 minutos en estar lista. Ábrela en una ventana privada, donde ves lo mismo que los demás, y comparte el enlace."},
   {"cap": "Cuando el proyecto avance, cambia la página y súbela de nuevo: el enlace sigue siendo el mismo.", "term": [[0, "$", "git add . && git commit -m \"docs: update the page\" && git push", "~/Documents/pagina-ecosistema"]]},
   {"cap": "Para retirarla, abre el menú de los tres puntos y elige **Unpublish site**. Cualquiera pudo guardar una copia, así que la página se revisa antes de subirla, no después."}
  ]},
  "otros": {"group": "Cerrar", "title": "Otros caminos", "sub": "Borradores, regalías y tesis", "steps": [
   {"cap": "¿Ya tienes un borrador? Déjalo en `insumos/draft` y **Reconstrucción** lo convierte en una propuesta con árbol, objetivos y plan de mejora."},
   {"cap": "Si vuelve con comentarios de los jurados, la opción `carta` prepara la respuesta punto por punto y resalta los cambios en el documento.", "term": [[0, ">", "/propuesta-reconstruir carta"], [0, "a", "● Un apartado por jurado, con sus palabras textuales"], [0, "a", "● Copia del documento con los cambios resaltados"], [1, "$", "morfeo ui", "~/Documents/ecosistema-agentes"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "Para el **Sistema General de Regalías**, crea el proyecto con `--sgr`. Suma los anexos de la metodología MGA, la cadena de valor y un juez con la rúbrica de la convocatoria.", "cmd": "morfeo init ~/Documents/mi-proyecto --sgr", "term": [[0, "$", "morfeo init ~/Documents/mi-proyecto --sgr", "~"], [0, "o", "Flujo: sgr"]]},
   {"cap": "Una **tesis** de posgrado tiene su propio camino y se escribe en inglés. Elígelo arriba, en esta página, y el recorrido cambia. La modalidad `propuesta` sirve para el anteproyecto; `final` arma los capítulos desde tus papers.", "cmd": "morfeo init ~/Documents/mi-tesis --flujo tesis --modalidad propuesta", "term": [[0, "$", "morfeo init ~/Documents/mi-tesis --flujo tesis --modalidad propuesta", "~"], [0, "o", "Flujo: tesis de posgrado"]]}
  ]},
  "apoyo": {"group": "Cerrar", "title": "Paneles de apoyo", "sub": "Para no perderte", "steps": [
   {"cap": "**Flujo general** es el mapa de fases, agentes y compuertas. Consúltalo cuando no sepas qué sigue."},
   {"cap": "Al final de «Pipeline y Avance» está el historial de compuertas, con lo que exige cada una."},
   {"cap": "Un clic en cualquier tarjeta abre su verificación. Si una fase no avanza, aquí se ve qué archivo o aprobación falta."},
   {"cap": "En la terminal, `morfeo status` da el mismo resumen y nombra la unidad que sigue.", "term": [[0, "$", "morfeo status", "~/Documents/ecosistema-agentes"], [0, "g", "Compuertas:     14/14 aprobadas (PASS)"], [0, "o", "Secciones:      24 redactadas (29,253 palabras)"], [0, "o", "Bibliografía:   96 entradas (220 citas en texto)"], [0, "o", "Unidad actual:  ninguna (todas las unidades aprobadas)"]]},
   {"cap": "**Telemetría y Costos** muestra el consumo por fase. La propuesta completa usó 9,2 millones de tokens."},
   {"cap": "Hasta aquí el recorrido. En la terminal de práctica, más abajo, puedes ensayar los primeros comandos antes de empezar tu propuesta."}
  ]},
  "tesis-proyecto": {"group": "Preparar", "title": "Crear el proyecto de tesis", "sub": "mkdir y morfeo init --flujo tesis", "steps": [
   {"cap": "`cd` cambia de carpeta. Entra a Documentos, el lugar sugerido; en un sistema en español puede llamarse `~/Documentos`."},
   {"cap": "`mkdir` crea una carpeta y `cd` entra en ella. Usa un nombre corto y sin espacios.", "term": [[0, "$", "mkdir tesis-desempleo && cd tesis-desempleo", "~/Documents"]], "cmd": "mkdir tesis-desempleo && cd tesis-desempleo"},
   {"cap": "Aquí se separa el camino: `--flujo tesis` elige la tesis y `--modalidad propuesta`, el anteproyecto. La última línea confirma que la tesis se redacta en inglés.", "term": [[0, "$", "morfeo init --flujo tesis --modalidad propuesta", "~/Documents/tesis-desempleo"], [0, "g", "[OK] Espacio de trabajo Morfeo creado exitosamente."], [0, "o", "Flujo: tesis de posgrado"], [0, "o", "Modalidad: propuesta"], [0, "o", "Idioma de redacción: en"]]},
   {"cap": "`ls` muestra el contenido. `guiaTesis_Agente.md` es la guía de escritura de una tesis y `plantilla-tesis`, su plantilla de LaTeX. Tu documento quedará en `proposals`.", "term": [[0, "$", "ls", "~/Documents/tesis-desempleo"], [0, "a", "AGENTS.md   docs        guiaTesis_Agente.md"], [0, "a", "idea.md     plantilla-tesis   proposals"], [0, "a", "referencias scripts     requirements.txt"]]},
   {"cap": "`morfeo audit` compara los archivos del marco con los originales y avisa si alguno cambió. Aquí todos están intactos.", "term": [[0, "$", "morfeo audit", "~/Documents/tesis-desempleo"], [0, "o", "Archivos auditados: 171"], [0, "g", "[OK] El kit se encuentra 100% íntegro (0 drift)."]]}
  ]},
  "tesis-tablero": {"group": "Preparar", "title": "Abrir el tablero", "sub": "La pestaña Tesis", "steps": [
   {"cap": "Ejecuta `morfeo ui` en el panel derecho y el tablero se abrirá en el navegador. Mantén ese panel abierto, pues el tablero se apaga al cerrarlo.", "term": [[1, "$", "morfeo ui", "~/Documents/tesis-desempleo"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"], [1, "d", "Presiona Ctrl+C para detener el servidor."]]},
   {"cap": "En el panel izquierdo, abre el agente con `claude`. Como arranca dentro del proyecto, ya reconoce los comandos de Morfeo.", "term": [[0, "$", "claude", "~/Documents/tesis-desempleo"], [0, "a", "✻ Claude Code"], [0, "d", "  ~/Documents/tesis-desempleo"]]},
   {"cap": "Así se ve una tesis recién creada. La etiqueta **FLUJO TESIS** confirma el camino y **LIVE** indica que el tablero lee la carpeta en vivo."},
   {"cap": "Los paneles son los de una tesis. La pestaña **Tesis** reúne pregunta, objetivos, hipótesis, actividades y papers; las convocatorias, los árboles y el panel de novedad de una propuesta no aparecen."},
   {"cap": "El recuadro de estado dice qué falta y ofrece el comando que sigue. Aquí propone crear la corrida."},
   {"cap": "Las tarjetas explican qué hace cada fase y qué agentes participan. Por ahora solo se puede ejecutar el intake; las demás se habilitan en orden."}
  ]},
  "tesis-insumos": {"group": "Arrancar", "title": "Idea, insumos y papers", "sub": "Fase 0: lo que ya tienes", "steps": [
   {"cap": "Crea la **corrida**, la carpeta que contiene la tesis. Separa los insumos, los artefactos, los grafos y el manuscrito.", "term": [[0, ">", "/propuesta-init Aprendizaje automático explicable para el desempleo"], [0, "g", "proposals/2026-12-tesis-desempleo/"], [0, "a", "  insumos/     lo que tú aportas"], [0, "a", "  artefactos/  lo que producen los agentes"], [0, "a", "  grafos/      los mapas"], [0, "a", "  redaccion/   el documento en LaTeX"], [1, "$", "morfeo ui", "~/Documents/tesis-desempleo"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "Pide las zonas de depósito y copia allí tus archivos: las normas del programa en `tdr`, el proyecto aprobado o un borrador en `draft`, y los papers y notas sobre los datos en `background`.", "term": [[0, ">", "/propuesta-insumos"], [0, "a", "insumos/tdr/          normas del programa"], [0, "a", "insumos/draft/        proyecto aprobado o borrador"], [0, "a", "insumos/background/   papers y notas de datos"], [1, "$", "morfeo ui", "~/Documents/tesis-desempleo"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "**Fase 0.** Escribe la idea en pocas frases: el problema, lo que quieres lograr y dónde."},
   {"cap": "Presiona **Ejecutar en la terminal** o escribe el comando en el panel del agente. El agente clasifica tus archivos y prepara los datos de la tesis."},
   {"cap": "¿Ya escribiste papers con **papersmith**, la herramienta del laboratorio para artículos? El agente vincula cada proyecto con su objetivo y solo lo lee. El ejemplo vinculó tres, uno por cada uno de los primeros tres objetivos.", "term": [[0, "a", "● tesis.py vincular: hamiltonianEconomia"], [0, "o", "p1: Explainable Pooled Hybrid Forecasting of Unemployment…"], [0, "o", "  objetivos: OE1 · capítulo: 70_chapter.tex"], [0, "g", "Correspondencia confirmada."], [1, "$", "morfeo ui", "~/Documents/tesis-desempleo"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]}
  ]},
  "tesis-t1": {"group": "Plantear", "title": "Problema y pregunta", "sub": "Fase T1: qué falla hoy", "steps": [
   {"cap": "`/propuesta-continuar` avanza una sola unidad y se detiene. Es el comando que más vas a repetir.", "term": [[0, ">", "/propuesta-continuar"], [0, "a", "● bibliografo-propuesta: busca los papers de encuadre"], [0, "a", "● investigador: propone los subproblemas"], [0, "a", "● disenador-tikz: dibuja el árbol de problemas"], [1, "$", "morfeo ui", "~/Documents/tesis-desempleo"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "Cada subproblema dice qué ocurre, por qué fallan los métodos actuales, con qué evidencia y con qué consecuencia. El árbol los resume: aquí, cuatro causas que terminan en una política de empleo tardía o mal dirigida."},
   {"cap": "**GT1.** Debe haber tres subproblemas que no se traslapen. Se admite un cuarto, de transferencia, si lo apruebas, como en el ejemplo. Todos responden a una sola pregunta de investigación."}
  ]},
  "tesis-t2": {"group": "Plantear", "title": "Estado del arte", "sub": "Fase T2: familias de métodos", "steps": [
   {"cap": "**Fase T2.** Dentro de cada subproblema, el capítulo se organiza por **familias de métodos** y cierra con una tabla: quién hizo qué, con cuáles datos y qué queda sin resolver."},
   {"cap": "La pestaña **Tesis** cuenta lo que pide la guía: cerca de 6.000 palabras, al menos 40 referencias distintas y una tabla por subproblema. El ejemplo tiene 99 referencias y 4 tablas."},
   {"cap": "**GT2.** Esta la decide el agente revisor: familias, tablas y referencias, sin errores en la verificación automática."}
  ]},
  "tesis-t3": {"group": "Plantear", "title": "Hipótesis y objetivos", "sub": "Fase T3: matriz y plan de papers", "steps": [
   {"cap": "**Fase T3.** La matriz lleva una fila por objetivo, con su subproblema, su hipótesis, su aporte y sus actividades. Morfeo la arma desde los datos de la tesis, los mismos que alimentan las tablas del documento."},
   {"cap": "**GT3.** Cada hipótesis dice qué mide, contra qué se compara y cómo se decide. No describe las bases de datos, porque el lector todavía no las conoce. En esta compuerta apruebas tú."},
   {"cap": "¿Algún objetivo no tiene paper todavía? El agente lo planea. En el ejemplo, el cuarto objetivo es una plataforma para consultar los resultados, y el plan trae su título, idea, datos y tipo de estudio."},
   {"cap": "Cuando apruebas el plan, **Copiar** se lleva el comando `smith init` que crea ese proyecto en papersmith. Lo ejecutas tú: Morfeo nunca escribe en la carpeta de un paper."}
  ]},
  "tesis-t4": {"group": "Escribir", "title": "Motivación", "sub": "Fase T4: del mundo al caso", "steps": [
   {"cap": "**Fase T4.** La motivación abre la tesis, pero se escribe cuando la literatura ya está consolidada. Va del problema global al caso local, y cada cifra lleva su fuente y su fecha."},
   {"cap": "**GT4.** El revisor comprueba que cada término se defina antes de usarse y que la motivación no repita el planteamiento del problema."}
  ]},
  "tesis-t5": {"group": "Escribir", "title": "Datos y fundamentos", "sub": "Fase T5: lo que el lector necesita", "steps": [
   {"cap": "**Fase T5.** Cada base de datos tiene una ficha con fuente, licencia, ética y cobertura, además de ejemplos para mirar. Estos mapas muestran las 28 economías y las 23 áreas urbanas de la tesis."},
   {"cap": "Los fundamentos explican cada método con una sola notación para toda la tesis y una figura. Esta reparte un pronóstico entre las tres entradas que lo produjeron."},
   {"cap": "Si ya tienes papers terminados, el anteproyecto puede incluir sus capítulos. El ejemplo trae tres: la notación y los títulos se adaptan a la tesis, y las cifras quedan como están en el paper."},
   {"cap": "**GT5.** Todo método, costo, medida y prueba que use un capítulo debe estar explicado aquí. También se declaran el código, las versiones y las semillas aleatorias."}
  ]},
  "tesis-t6": {"group": "Escribir", "title": "Metodología", "sub": "Fase T6: una parte por objetivo", "steps": [
   {"cap": "**Fase T6.** La metodología tiene una parte por objetivo, con su enfoque, datos, actividades, validación y riesgos. Para el cuarto, que está por construirse, la tesis muestra la arquitectura de la plataforma."},
   {"cap": "**GT6.** El revisor compara cada parte con su objetivo y su hipótesis."}
  ]},
  "tesis-t7": {"group": "Escribir", "title": "Resultados y cronograma", "sub": "Fase T7: lo que vas a entregar", "steps": [
   {"cap": "**Fase T7.** Cada objetivo recibe su resultado esperado y su entregable. El cronograma reparte las actividades en 42 meses, y Morfeo lo dibuja con los mismos datos de la matriz."},
   {"cap": "**GT7.** Toda actividad necesita sus meses y todo objetivo, su entregable. Apruebas tú, porque esas fechas te comprometen."}
  ]},
  "tesis-t9": {"group": "Cerrar", "title": "Portadas y resumen", "sub": "Fase T9: los preliminares", "steps": [
   {"cap": "**Fase T9.** El agente pide los datos que solo tú conoces: el título en dos idiomas, el grado, los directores, la línea y el grupo de investigación. Sin respuesta, deja el campo vacío.", "term": [[0, "a", "● redactor: necesito los datos de la portada"], [0, "a", "  título, grado, directores, línea, grupo, fechas"], [0, ">", "La línea es series de tiempo e inteligencia artificial."], [0, "g", "datos_proyecto.tex actualizado"], [1, "$", "morfeo ui", "~/Documents/tesis-desempleo"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "El abstract en inglés, el Resumen en español, la lista de símbolos y la declaración de uso de IA se escriben al final, con el cuerpo ya cerrado."},
   {"cap": "**GT11.** En el ejemplo la compuerta está aprobada y, aun así, la tarjeta sigue en ámbar: faltan las páginas de dedicatoria y agradecimientos. Una fase cierra con su revisión **y** sus archivos."}
  ]},
  "tesis-t10": {"group": "Cerrar", "title": "Auditoría final", "sub": "Fase T10: todo debe coincidir", "steps": [
   {"cap": "**Fase T10.** Los agentes cruzan problema, objetivos, capítulos y conclusiones. También buscan apartados muy cortos, títulos dentro de los párrafos y saltos bruscos entre textos unidos.", "term": [[0, "a", "● revisor-redundancia: busca ideas repetidas"], [0, "a", "● redactor: une apartados cortos"], [0, "a", "● tesis.py comparar: cifras, citas y etiquetas intactas"], [0, "a", "● revisor: cruza la tesis completa"], [0, "g", "PASS  GT12"], [1, "$", "morfeo ui", "~/Documents/tesis-desempleo"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "**Estilo y redundancia** señala frases repetidas, oraciones largas y muletillas. El ejemplo obtiene 96 sobre 100, y cada hallazgo tiene un botón para ubicarlo."},
   {"cap": "El grafo del manuscrito une secciones, tablas, figuras y referencias. Un capítulo suelto suele indicar que falta una conexión."},
   {"cap": "**GT12.** Se abre con una verificación final sin errores, la trazabilidad completa y el PDF compilado. Con tu aprobación, el anteproyecto queda listo para el examen."}
  ]},
  "tesis-juez": {"group": "Cerrar", "title": "El juez final", "sub": "¿Qué diría un jurado?", "steps": [
   {"cap": "El **juez final** lee la tesis completa con una rúbrica: cada criterio recibe un nivel de 1 a 4, respaldado con citas textuales. El ejemplo llegó a 88 sobre 100 en su sexta ronda."},
   {"cap": "El juez asesora y tú decides. Lleva sus pedidos al agente, corrige y pide otra ronda: la nueva dice cuáles quedaron resueltos.", "term": [[0, ">", "Aplica los dos primeros pedidos del juez."], [0, "a", "● investigador: define el término antes de usarlo"], [0, "a", "● redactor: ajusta el texto"], [0, ">", "/propuesta-juez-final"], [1, "$", "morfeo ui", "~/Documents/tesis-desempleo"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]}
  ]},
  "tesis-pdf": {"group": "Cerrar", "title": "PDF, diapositivas y copias", "sub": "Lo que entregas", "steps": [
   {"cap": "El visor muestra la tesis compilada. Si algo cambió, **Recompilar** la actualiza; para pedir un ajuste, selecciona la frase y coméntala."},
   {"cap": "**Presentación tesis** prepara la sustentación desde el propio documento, y un programa rechaza las cifras que no estén en él."},
   {"cap": "¿Tu director prefiere Word o necesitas una copia en otro equipo? Ambas salen de la terminal. Haz las correcciones en el LaTeX, que sigue siendo el original.", "term": [[0, "$", "morfeo compile --docx", "~/Documents/tesis-desempleo"], [0, "$", "morfeo export -o tesis.zip", "~/Documents/tesis-desempleo"], [0, "g", "tesis.zip"]], "cmd": "morfeo export -o tesis.zip"}
  ]},
  "tesis-publicar": {"group": "Cerrar", "title": "Publicar su página", "sub": "GitHub Pages, paso a paso", "steps": [
   {"cap": "Una tesis puede tener su propia **página pública**: un enlace para el jurado, el grupo o quien pregunte de qué trata. GitHub Pages la publica gratis. Esta es la página real del ejemplo."},
   {"cap": "Pide la página al agente en una carpeta **fuera** del proyecto y dile qué queda por fuera: los comentarios del jurado, los datos personales, los resultados sin publicar y los datos que no puedes compartir. Todo lo que esté en esa carpeta será público.", "term": [[0, ">", "Escribe una página pública de esta tesis: objetivos, estado y resultados publicados."], [0, ">", "Guárdala en ~/Documents/pagina-tesis-desempleo. Deja por fuera evaluaciones, datos personales y resultados sin publicar."], [0, "g", "~/Documents/pagina-tesis-desempleo/index.html"], [1, "$", "morfeo ui", "~/Documents/tesis-desempleo"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "La página de inicio debe llamarse `index.html`. Puedes agregar otros archivos HTML a su lado: el ejemplo enlaza `mapa.html`, un mapa interactivo de problemas, objetivos y estudios."},
   {"cap": "Convierte esa carpeta en un repositorio y guarda su primera versión. `git init -b main` llama `main` a la rama, que es la que se va a publicar.", "term": [[0, "$", "cd ~/Documents/pagina-tesis-desempleo && git init -b main", "~/Documents/tesis-desempleo"], [0, "$", "git add . && git commit -m \"docs: project page\"", "~/Documents/pagina-tesis-desempleo"], [0, "d", " 2 files changed"]]},
   {"cap": "`gh` crea el repositorio en GitHub y sube la carpeta con un solo comando. Es **público** porque una cuenta gratuita solo publica páginas desde repositorios públicos."},
   {"cap": "Abre el repositorio en GitHub y entra a **Settings**, **Pages**. En **Source**, elige **Deploy from a branch**."},
   {"cap": "En **Branch**, elige `main` y la carpeta `/ (root)`, donde está `index.html`. Después presiona **Save**."},
   {"cap": "Si prefieres la terminal, este comando hace la misma elección. `gh` completa el dueño y el repositorio según la carpeta en la que estás."},
   {"cap": "La dirección aparece arriba, y la página puede tardar hasta 10 minutos en estar lista. Ábrela en una ventana privada, donde ves lo mismo que los demás, y comparte el enlace."},
   {"cap": "Cuando el proyecto avance, cambia la página y súbela de nuevo: el enlace sigue siendo el mismo."},
   {"cap": "Para retirarla, abre el menú de los tres puntos y elige **Unpublish site**. Cualquiera pudo guardar una copia, así que la página se revisa antes de subirla, no después."}
  ]},
  "tesis-final": {"group": "Tesis final", "title": "Del anteproyecto a la tesis", "sub": "Fase T6 final: conectar los papers", "steps": [
   {"cap": "Después del examen, la misma corrida pasa a la modalidad `final`. Desde aquí el recorrido es una **simulación**: el cuarto paper del ejemplo no se ha escrito, y estas pantallas muestran lo que ocurre cuando exista su proyecto de papersmith.", "term": [[0, "$", "python3 scripts/tesis.py modalidad proposals/2026-12-tesis-desempleo final", "~/Documents/tesis-desempleo"], [0, "g", "Modalidad: final"]]},
   {"cap": "Crea el proyecto que falta con el comando que copiaste del plan, aquí sin su tema, que es largo. Ese paper lo escribes en papersmith, que tiene su propia guía y sus propias revisiones.", "term": [[0, "$", "smith init ~/Documents/labor-evidence-platform --kind observational-measurement --title \"Traceable Answers about Unemployment\"", "~/Documents/tesis-desempleo"]]},
   {"cap": "Cuando el paper tenga introducción y conclusiones, vincúlalo con su objetivo. Morfeo reconoce sus secciones y propone un capítulo.", "term": [[0, "$", "python3 scripts/tesis.py vincular proposals/2026-12-tesis-desempleo ~/Documents/labor-evidence-platform --objetivos OE4", "~/Documents/tesis-desempleo"], [0, "o", "p4: Traceable Answers about Unemployment…"], [0, "o", "  objetivos: OE4 · capítulo: 79_chapter.tex"], [0, "o", "  introduction: Introduction"], [0, "o", "  related_work: Related Work"], [0, "o", "  conclusions: Conclusions"]]},
   {"cap": "Revisa que la correspondencia sea correcta y confírmala. Si una sección tiene otro nombre, dile al agente cuál es.", "term": [[0, "$", "python3 scripts/tesis.py confirmar proposals/2026-12-tesis-desempleo p4", "~/Documents/tesis-desempleo"], [0, "g", "Correspondencia confirmada."]]},
   {"cap": "La pestaña **Tesis** muestra ahora cuatro papers, uno por objetivo, todos confirmados y todavía sin importar."},
   {"cap": "**GT8.** Esta compuerta es solo tuya: cada objetivo tiene al menos un proyecto de papersmith, y ningún paper cubre más de dos."}
  ]},
  "tesis-capitulos": {"group": "Tesis final", "title": "Capítulos desde los papers", "sub": "Fase T7 final: importar y adaptar", "steps": [
   {"cap": "**Fase T7 final.** `importar` convierte el paper en capítulo. Su sección de trabajos relacionados queda por fuera, porque la tesis ya tiene un estado del arte.", "term": [[0, "$", "python3 scripts/tesis.py importar proposals/2026-12-tesis-desempleo p4", "~/Documents/tesis-desempleo"], [0, "o", "p4: 79_chapter.tex con 0 figuras y 0 referencias nuevas."], [0, "o", "p4: quedaron fuera del capítulo: Related Work."]]},
   {"cap": "El paper aparece como importado, con su fecha. Si después cambia, la verificación te avisa; al importarlo de nuevo se guarda una copia de lo que habías editado."},
   {"cap": "**GT9.** El revisor compara cada capítulo con su paper: ninguna cifra ajena, una sola notación y un resumen final que sale de las conclusiones del paper."}
  ]},
  "tesis-cierre": {"group": "Tesis final", "title": "Veredictos y sustentación", "sub": "Fase T8 final: productos y conclusiones", "steps": [
   {"cap": "**Fase T8 final.** Cada hipótesis cierra con un veredicto y el lugar de su evidencia. En la simulación, H4 queda **sin decidir** (`undecided`), porque su prueba no se ha hecho: un veredicto nunca se llena por adelantado."},
   {"cap": "**GT10.** Apruebas la lista de productos académicos con su estado real, las conclusiones por objetivo y el trabajo futuro."},
   {"cap": "Los preliminares y la auditoría final se repiten sobre la tesis completa, y el tablero cierra con sus 10 compuertas. Pide una ronda más al juez final y actualiza la página pública antes de la sustentación."}
  ]},
  "tesis-otros": {"group": "Ayuda", "title": "Otros caminos", "sub": "Borradores, jurados y propuestas", "steps": [
   {"cap": "¿Ya tienes un borrador? Déjalo en `insumos/draft` y **Reconstrucción** lo califica, rehace su estructura y propone un plan de mejora que tú apruebas. La tesis del ejemplo empezó así."},
   {"cap": "Cuando lleguen los conceptos de los jurados, guárdalos en `insumos/evaluaciones`. La opción `carta` prepara la respuesta punto por punto y resalta los cambios en el documento.", "term": [[0, ">", "/propuesta-reconstruir carta"], [0, "a", "● Un apartado por jurado, con sus palabras exactas"], [0, "a", "● Copia del documento con los cambios resaltados"], [1, "$", "morfeo ui", "~/Documents/tesis-desempleo"], [1, "g", "Morfeo Command Center UI activo."], [1, "o", "http://127.0.0.1:8080/"]]},
   {"cap": "¿Necesitas financiación para el mismo tema? Ese es el otro camino: una propuesta de investigación con presupuesto, equipo y cronograma. Elígelo arriba, en esta página, y el recorrido cambia.", "term": [[0, "$", "morfeo init ~/Documents/mi-propuesta", "~"], [0, "o", "Flujo: base"]]}
  ]},
  "tesis-apoyo": {"group": "Ayuda", "title": "Paneles de apoyo", "sub": "Para no perderte", "steps": [
   {"cap": "**Secciones** lista cada capítulo con sus palabras, citas y figuras, y el botón «Ver» abre sus instrucciones de escritura."},
   {"cap": "En la terminal, `morfeo status` nombra la unidad abierta y lo que le falta. Aquí pide las dos páginas que quedan de los preliminares.", "term": [[0, "$", "morfeo status", "~/Documents/tesis-desempleo"], [0, "g", "Compuertas:     9/9 aprobadas (PASS)"], [0, "o", "Secciones:      22 redactadas (79,680 palabras)"], [0, "o", "Unidad actual:  fase_t9 · Preliminares"]]},
   {"cap": "**Telemetría y Costos** muestra el consumo por fase. El ejemplo midió 11,9 millones de tokens."},
   {"cap": "Hasta aquí el recorrido. En la terminal de práctica, más abajo, puedes ensayar los primeros comandos antes de empezar tu tesis."}
  ]}
 },
 "gates": {
  "G0.5": {"ask": "¿La estructura sigue los términos de la convocatoria?", "pass": "Apruebas la tabla de secciones. Sin TDR, se trabaja con la guía general."},
  "G1a": {"ask": "¿El tema está bien acotado?", "pass": "Hay tres subproblemas que no se traslapan, con sus papers de encuadre."},
  "G1b": {"ask": "¿El problema y los objetivos se corresponden?", "pass": "Los dos árboles cumplen las reglas de la MGA y la revisión automática no encuentra errores."},
  "G1c": {"ask": "¿La literatura alcanza para sustentar la propuesta?", "pass": "El corpus tiene revistas Q1 o Q2 y sus referencias quedaron registradas."},
  "G1": {"ask": "¿El problema está descrito y medido?", "pass": "El resumen trae causas, magnitud e indicadores, y el capítulo sale de él."},
  "G2": {"ask": "¿Hay una brecha clara y una hipótesis que pueda fallar?", "pass": "Se cumple el mínimo de referencias recientes y la hipótesis es refutable."},
  "G3": {"ask": "¿Por qué financiar esto ahora?", "pass": "La justificación conecta con los ODS y los planes de desarrollo, y declara el TRL."},
  "G4": {"ask": "¿Cada objetivo resuelve un subproblema?", "pass": "Hay tres objetivos específicos para tres subproblemas, sin mencionar el TRL."},
  "G5": {"ask": "¿El equipo puede cumplir los objetivos?", "pass": "Los roles salen de los objetivos específicos y el marco define los conceptos."},
  "G5.5": {"ask": "¿La metodología lleva de los objetivos a los resultados?", "pass": "Hay una fase por objetivo, y la figura coincide con el texto."},
  "G6.4": {"ask": "¿El presupuesto cuadra?", "pass": "Las sumas son correctas, respetan el TDR y cada rubro responde a una actividad."},
  "G6.46": {"ask": "¿La comunidad participa de verdad?", "pass": "La articulación y la apropiación social coinciden con el equipo y las actividades."},
  "G6.5": {"ask": "¿El resumen dice lo mismo que el documento?", "pass": "Resumen, palabras clave y título corresponden al contenido final."},
  "G7": {"ask": "¿Todo el documento es coherente?", "pass": "La auditoría cruza los capítulos, y el PDF compila."},
  "GT1": {"ask": "¿Hay una sola pregunta detrás del problema?", "pass": "Tres subproblemas que no se traslapan, o cuatro si lo apruebas, cada uno con su evidencia."},
  "GT2": {"ask": "¿La literatura muestra la brecha?", "pass": "Familias de métodos, una tabla por subproblema y al menos 40 referencias distintas."},
  "GT3": {"ask": "¿Cada hipótesis se puede comprobar?", "pass": "Un objetivo por subproblema, hipótesis que dicen cómo se deciden y un plan de papers aprobado si falta alguno."},
  "GT4": {"ask": "¿Por qué importa esta tesis?", "pass": "Va del problema global al caso local, con cifras que citan su fuente y su fecha."},
  "GT5": {"ask": "¿El lector puede seguir los capítulos?", "pass": "Fichas de los datos, una sola notación y todos los métodos que usa algún capítulo."},
  "GT6": {"ask": "¿El método responde a cada objetivo?", "pass": "Una parte por objetivo, con enfoque, datos, actividades, validación y riesgos."},
  "GT7": {"ask": "¿Se puede hacer a tiempo?", "pass": "Cada objetivo tiene su entregable y cada actividad, sus meses."},
  "GT8": {"ask": "¿Cada objetivo tiene su paper?", "pass": "Al menos un proyecto de papersmith por objetivo, con sus secciones confirmadas."},
  "GT9": {"ask": "¿Cada capítulo dice lo mismo que su paper?", "pass": "Ninguna cifra ajena al paper y un resumen final que sale de sus conclusiones."},
  "GT10": {"ask": "¿Qué se demostró?", "pass": "Cada hipótesis tiene su veredicto y su evidencia, y cada producto, su estado real."},
  "GT11": {"ask": "¿El resumen dice lo mismo que el cuerpo?", "pass": "Portadas completas, resumen en dos idiomas y siglas definidas una sola vez."},
  "GT12": {"ask": "¿Toda la tesis es coherente?", "pass": "La verificación final no tiene errores, la trazabilidad está completa y el PDF compila."}
 },
 "tabs": {
  "flow": {"name": "Flujo general", "what": "El mapa de fases, agentes y compuertas.", "when": "Cuando no sepas qué sigue."},
  "convocatorias": {"name": "Convocatorias", "what": "Las convocatorias afines a tu idea, con su cierre, su monto y el papel que puede tener Colombia.", "when": "Antes de empezar, si aún no tienes a quién presentarla."},
  "pipeline": {"name": "Pipeline y Avance", "what": "Las 17 unidades con sus compuertas y los botones para ejecutarlas.", "when": "Al comenzar cada sesión de trabajo."},
  "trees": {"name": "Árbol de problemas y objetivos", "what": "Los dos árboles, el Proyecto Resumido y el juez de avance.", "when": "Durante las fases 1b y 1."},
  "novedad": {"name": "Novedad e hipótesis", "what": "La cadena que une causas, objetivos, pilares e hipótesis.", "when": "Después del estado del arte, para afinar el aporte."},
  "sections": {"name": "Secciones", "what": "Los capítulos con su avance y sus instrucciones de escritura.", "when": "Desde la fase 1, cada vez que se redacta un capítulo."},
  "reconstruccion": {"name": "Reconstrucción", "what": "El plan de mejora de un borrador previo y la respuesta a los jurados.", "when": "Si partes de un documento ya escrito."},
  "atlas": {"name": "Grafos Proyecto", "what": "La literatura, las notas y el manuscrito, como redes en 3D.", "when": "En la fase 1c y al buscar una cita."},
  "preview": {"name": "Previsualización PDF", "what": "El documento con tus comentarios, el juez final, las presentaciones y la traducción.", "when": "Desde que exista el primer capítulo compilado."},
  "artifacts": {"name": "Artefactos", "what": "Los documentos intermedios, como el resumen de insumos y la guía ajustada.", "when": "Cuando quieras leer el original."},
  "telemetria": {"name": "Telemetría y Costos", "what": "Tokens, duración y veredicto de cada fase.", "when": "Para vigilar el gasto."}
 },
 "tabsThesis": {
  "flow": {"name": "Flujo general", "what": "El mapa de fases, agentes y compuertas de la tesis.", "when": "Cuando no sepas qué sigue."},
  "pipeline": {"name": "Pipeline y Avance", "what": "Las unidades de la tesis con sus compuertas y los botones para ejecutarlas.", "when": "Al comenzar cada sesión de trabajo."},
  "tesis": {"name": "Tesis", "what": "La pregunta, la matriz de objetivos, el plan de papers, los papers conectados y los hallazgos de la verificación.", "when": "Desde la fase T1 hasta la sustentación."},
  "sections": {"name": "Secciones", "what": "Los capítulos con su avance y sus instrucciones de escritura.", "when": "Cada vez que se redacta un capítulo."},
  "reconstruccion": {"name": "Reconstrucción", "what": "El plan de mejora de un borrador previo y la respuesta a los jurados.", "when": "Si partes de un documento ya escrito."},
  "atlas": {"name": "Grafos Proyecto", "what": "La literatura, las notas y el manuscrito, como redes en 3D.", "when": "Cuando revises cómo se conectan los capítulos."},
  "preview": {"name": "Previsualización PDF", "what": "La tesis con tus comentarios, el juez final y las diapositivas de la sustentación.", "when": "Desde que exista el primer capítulo compilado."},
  "artifacts": {"name": "Artefactos", "what": "Los documentos intermedios, como el resumen de insumos y el estado de cada fase.", "when": "Cuando quieras leer el original."},
  "telemetria": {"name": "Telemetría y Costos", "what": "Tokens, duración y veredicto de cada fase.", "when": "Para vigilar el gasto."}
 }
};

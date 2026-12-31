# Morfeo IA — Marco Multi-Agente de Formulación de Propuestas de Investigación

<p align="center">
  <img src="docs/assets/morfeo-anime.jpg" alt="Morfeo en estilo anime con propuesta holográfica y subagentes de IA orbitando" width="560">
  <br>
  <strong>Laboratorio de Inteligencia Artificial · Universidad Nacional de Colombia Sede Manizales</strong>
  <br>
  <em>Orquestación agéntica, formulación metodológica rigurosa y generación de propuestas científicas en LaTeX y Word</em>
</p>

<p align="center">
  <a href="https://pypi.org/project/propuestasmorfeo-ia/"><img src="https://img.shields.io/pypi/v/propuestasmorfeo-ia.svg?color=blue" alt="PyPI version"></a>
  <a href="https://pypi.org/project/propuestasmorfeo-ia/"><img src="https://img.shields.io/pypi/pyversions/propuestasmorfeo-ia.svg" alt="Python versions"></a>
  <a href="https://liaunal.github.io/propuestasmorfeo-ia/"><img src="https://img.shields.io/badge/Gu%C3%ADa-interactiva-38bdf8.svg" alt="Guía interactiva"></a>
  <a href="https://github.com/LIAUNAL/propuestasmorfeo-ia/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-green.svg" alt="License: Apache 2.0"></a>
  <a href="https://github.com/LIAUNAL/propuestasmorfeo-ia"><img src="https://img.shields.io/badge/LIA-UNAL_Manizales-black.svg" alt="LIA UNAL"></a>
</p>

---

**Morfeo IA** (`propuestasmorfeo-ia`) es un entorno de trabajo agéntico y determinista diseñado para investigar, redactar, estructurar y auditar propuestas completas de investigación científica y desarrollo tecnológico en Inteligencia Artificial. Produce documentos formales en **español o inglés**, en LaTeX y con exportación a Word. Una propuesta tiene 18 secciones articuladas entre sí y declara un nivel TRL 6 o 7.

Trabaja con tres flujos: **base** (investigación aplicada en IA), **SGR** (proyectos del Sistema General de Regalías, con la metodología MGA) y **tesis** (posgrado, en inglés, como propuesta o como documento final).

El sistema coordina un equipo de **18 agentes especializados** guiados por compuertas de revisión (*gates*), auditoría cruzada de coherencia, generación determinista de diagramas TikZ, un **tablero de control interactivo en tiempo real con visor PDF y herramientas de anotación editorial**, y una capa de grafos de conocimiento dual conectada mediante el servidor MCP `codebase-memory`.

---

> **¿Primera vez con Morfeo?** Abre la [guía interactiva](https://liaunal.github.io/propuestasmorfeo-ia/): recorre una propuesta real, de la instalación al PDF, con una terminal para practicar. Funciona en el computador y en el celular; su fuente está en [`docs/guia/index.html`](docs/guia/index.html).

## Índice

1. [Guía Interactiva](#guía-interactiva)
2. [Instalación](#instalación)
3. [Inicio Rápido](#inicio-rápido)
4. [Comandos del CLI (`morfeo`)](#comandos-del-cli-morfeo)
5. [Slash Commands del Marco](#slash-commands-del-marco)
6. [Tablero de Control Web y Visor PDF (`morfeo ui`)](#tablero-de-control-web-y-visor-pdf-morfeo-ui)
7. [Ecosistema de Agentes Especializados](#ecosistema-de-agentes-especializados)
8. [Skills de Redacción Científica y Humanización](#skills-de-redacción-científica-y-humanización)
9. [Invariantes de Formato y Estilo Editorial](#invariantes-de-formato-y-estilo-editorial)
10. [Flujo del Pipeline y Compuertas de Revisión](#flujo-del-pipeline-y-compuertas-de-revisión)
11. [Capa de Grafos de Conocimiento (Codebase-Memory)](#capa-de-grafos-de-conocimiento-codebase-memory)
12. [Bucle Determinista de Diagramas TikZ](#bucle-determinista-de-diagramas-tikz)
13. [Estructura de la Corrida y Privacidad de Datos](#estructura-de-la-corrida-y-privacidad-de-datos)
14. [Exportar, Compartir y Continuar en Otro Computador](#exportar-compartir-y-continuar-en-otro-computador)
15. [Proyecto Guía Descargable](#proyecto-guía-descargable)
16. [Runtimes Soportados](#runtimes-soportados)
17. [Pruebas Automatizadas](#pruebas-automatizadas)
18. [Licencia](#licencia)

---

## Guía Interactiva

La página **[liaunal.github.io/propuestasmorfeo-ia](https://liaunal.github.io/propuestasmorfeo-ia/)** explica Morfeo paso a paso con una propuesta real. Este README es la referencia de comandos y opciones; la guía muestra cómo se usan, en orden y con la pantalla a la vista. Cada parte se puede abrir directamente:

| Parte de la guía | Qué explica | Sección de este README |
|---|---|---|
| [Preparar](https://liaunal.github.io/propuestasmorfeo-ia/#que-es-1) | Terminal, [instalación](https://liaunal.github.io/propuestasmorfeo-ia/#instalar-1), [acceso a GitHub](https://liaunal.github.io/propuestasmorfeo-ia/#github-1), [proyecto nuevo](https://liaunal.github.io/propuestasmorfeo-ia/#proyecto-1) y [tablero](https://liaunal.github.io/propuestasmorfeo-ia/#tablero-1) | [Instalación](#instalación), [Inicio Rápido](#inicio-rápido) |
| [Arrancar](https://liaunal.github.io/propuestasmorfeo-ia/#convocatoria-1) | Convocatoria, idea, insumos y guía ajustada al TDR | [Slash Commands del Marco](#slash-commands-del-marco) |
| [Plantear](https://liaunal.github.io/propuestasmorfeo-ia/#subproblemas-1) | Subproblemas, árboles, corpus de papers, estado del arte e hipótesis | [Flujo del Pipeline](#flujo-del-pipeline-y-compuertas-de-revisión) |
| [Escribir](https://liaunal.github.io/propuestasmorfeo-ia/#objetivos-1) | Objetivos, metodología, presupuesto y cronograma | [Flujo del Pipeline](#flujo-del-pipeline-y-compuertas-de-revisión) |
| [Cerrar](https://liaunal.github.io/propuestasmorfeo-ia/#auditoria-1) | Auditoría, juez final, revisión del PDF, entrega y archivo | [Tablero y Visor PDF](#tablero-de-control-web-y-visor-pdf-morfeo-ui) |
| [Práctica](https://liaunal.github.io/propuestasmorfeo-ia/#practica) | Una terminal simulada para ensayar los comandos | [Comandos del CLI](#comandos-del-cli-morfeo) |
| [Compuertas](https://liaunal.github.io/propuestasmorfeo-ia/#gates), [paneles](https://liaunal.github.io/propuestasmorfeo-ia/#paneles) y [comandos](https://liaunal.github.io/propuestasmorfeo-ia/#chuleta) | Consulta rápida | [Flujo del Pipeline](#flujo-del-pipeline-y-compuertas-de-revisión) |

La página se publica con GitHub Pages desde [`docs/guia/`](docs/guia/) cada vez que esa carpeta cambia en `main`.

Papersmith, el proyecto del laboratorio para escribir artículos científicos, tiene [su propia guía](https://liaunal.github.io/papersmith-ai/).

---

## Instalación

Morfeo se distribuye como paquete de Python instalable vía `pip` o `pipx`. El CLI base no impone dependencias externas obligatorias para mantener una huella ligera (~2 MB).

```bash
# Instalación recomendada en entorno aislado
pipx install propuestasmorfeo-ia

# O instalación directa con pip
pip install propuestasmorfeo-ia
```

Requiere Python 3.11 o posterior. El tablero (`morfeo ui`) corre sobre la biblioteca estándar, así que no necesita paquetes adicionales. Para compilar el PDF hace falta LaTeX, y Pandoc para exportar a Word; la lista completa está en [`REQUIREMENTS.md`](REQUIREMENTS.md).

Para actualizar Morfeo y un proyecto existente:

```bash
pipx upgrade propuestasmorfeo-ia
morfeo upgrade ~/propuestas/mi-propuesta
```

Para usar Morfeo no hace falta una cuenta de GitHub. Si vas a subir cambios al marco o a clonar repositorios privados, sigue [Configurar el acceso a GitHub](docs/github-token.md): muestra dónde se genera el token y cómo usarlo sin exponerlo.

---

## Inicio Rápido

Para iniciar un nuevo proyecto de propuesta en una carpeta independiente:

```bash
# 1. Crear el espacio de trabajo de la propuesta
morfeo init ~/propuestas/salud-mental-ia --title "Sistema de Alertas Tempranas en Salud Mental"

# 2. Entrar al proyecto creado
cd ~/propuestas/salud-mental-ia

# Alternativa: crear el proyecto en la carpeta actual (vacía), sin indicar ruta
# mkdir ~/propuestas/salud-mental-ia && cd ~/propuestas/salud-mental-ia && morfeo init

# 3. Lanzar el panel de seguimiento visual en el navegador
morfeo ui

# 4. Inspeccionar el estado del proyecto desde la terminal
morfeo status
```

Si la propuesta va al Sistema General de Regalías, agrega la bandera `--sgr`:

```bash
morfeo init ~/propuestas/regalias-ia --title "Plataforma de IA para el agro" --sgr
```

La bandera guarda `"flujo": "sgr"` en `.morfeo/config.json` y `.marco/config.json`, y el pipeline suma lo que pide la metodología MGA sin reemplazar el flujo base. Sin ella el proyecto queda en `"flujo": "base"`. `morfeo upgrade` conserva el valor, y cada corrida lo registra en su `_run.md`.

En el flujo SGR, después de los árboles (Fase 1b), la unidad `fase1b_sgr` «Alianza y territorio» (compuerta `GTerritorio`) guarda las entidades de la alianza y las demandas territoriales copiadas del TdR en `artefactos/sgr/alianza.json` y `artefactos/sgr/territorio.json`; el operador las revisa y aprueba en la pestaña del tablero del mismo nombre.

El presupuesto SGR también es un dato: `artefactos/sgr/presupuesto.json` (rubros de Minciencias e insumos MGA por entidad y fuente) genera §13 y el anexo de fuentes de financiación con `scripts/presupuesto_sgr.py`, y `scripts/cronograma_sgr.py` genera el Gantt de §14 desde la cadena de valor y `artefactos/sgr/hitos.json`; el operador los revisa y aprueba en la pestaña «Presupuesto y cronograma».

Tras el marco y el equipo (Fase 5), la unidad SGR `fase5_sgr` «Productos, talento e indicadores» (compuerta `GProductos`) guarda en `artefactos/sgr/productos.json` los productos CTeI por encima del mínimo de la convocatoria, la estrategia de divulgación, el talento humano con los mínimos de la convocatoria y los indicadores de gestión; `scripts/productos_sgr.py` genera §15, §36 y §37, y el operador los aprueba en la pestaña «Productos e indicadores».

Tras la metodología (Fase 5.5), la unidad SGR `fase5_5_sgr` «TRL y componentes transversales» (compuerta `GComponentes`) guarda en `artefactos/sgr/componentes.json` la ruta y la verificación del TRL, la transferencia, los siete elementos de la apropiación social, la sostenibilidad, el uso posterior y las medidas diferenciales; `scripts/componentes_sgr.py` genera §31 a §35 y §18, y el operador los aprueba en la pestaña «TRL y componentes».

Antes de la auditoría final (Fase 7), la unidad SGR `fase6_9_sgr` «Requisitos y anexos» (compuerta `GRequisitos`) guarda en `artefactos/sgr/requisitos.json` el estado de cada requisito habilitante de la convocatoria (copiados del TdR en la rúbrica), los documentos del aval institucional, las cifras declaradas en el SIGP, el Anexo 1, el Anexo 3 y la MGA Web y las licencias y permisos; `scripts/requisitos_sgr.py` verifica la coherencia de esas cifras con el presupuesto y la alianza y genera §38 (licencias y permisos) y §39 (anexos), y el operador marca los requisitos y los aprueba en la pestaña «Requisitos y anexos».

Para una tesis de posgrado (maestría o doctorado) usa `--flujo tesis` y elige la modalidad:

```bash
morfeo init ~/tesis/mi-tesis --title "Mi tesis" --flujo tesis --modalidad propuesta
```

El manuscrito de la tesis va siempre en inglés y las dos modalidades comparten los capítulos 1 a 4: preliminares (motivación, problema con tres subproblemas y estado del arte), hipótesis y objetivos, aportes, y materiales y métodos. La modalidad `propuesta` sigue con la metodología de cada objetivo, los resultados esperados y el cronograma. En las dos se vinculan desde el inicio los papers que ya escribiste en papersmith y, al aprobar los objetivos, Morfeo propone qué papers escribir para los que faltan. La modalidad `final` pide un proyecto papersmith por objetivo (un paper puede cubrir dos), arma un capítulo desde cada paper, lo cierra con un Summary y termina con los productos académicos y las conclusiones. La estructura vive en `artefactos/tesis/estructura.json`, `scripts/tesis.py` la verifica y genera sus tablas, y la pestaña «Tesis» del tablero la muestra en solo lectura. Detalle en [`docs/operacion-pipeline.md`](docs/operacion-pipeline.md), sección «Flujo tesis».

Dentro del proyecto, abre tu asistente (`claude`, por ejemplo) y sigue `/propuesta-init`, `/propuesta-insumos`, `/propuesta-analizar` y `/propuesta-continuar`. Los modos de uso, los insumos y cómo partir de un borrador están en [`docs/usage-modes.md`](docs/usage-modes.md).

---

## Comandos del CLI (`morfeo`)

| Comando | Descripción |
|---|---|
| `morfeo init [dir] [--title] [--tools] [--preset] [--lang es\|en] [--sgr] [--flujo base\|sgr\|tesis] [--modalidad propuesta\|final] [--force]` | `--preset` elige los modelos de OpenCode. `--lang` fija el idioma de redacción (por defecto `es`). Sin `dir`, usa el directorio actual (debe estar vacío salvo con `--force`; si ya es un proyecto Morfeo, sugiere `morfeo upgrade`). Inicializa un workspace autocontenido con los 160 archivos del marco. |
| `morfeo config lang [es\|en] [--dir dir]` | Lee o cambia el idioma de redacción del proyecto (artefactos, fases y manuscrito). Las corridas nuevas lo toman al crearse y las existentes conservan el suyo; el flujo SGR solo admite `es` y el flujo tesis solo `en`. Ver `docs/marco-cli.md` §2.7. |
| `morfeo status [dir] [--json]` | Inspecciona la corrida activa, fases completadas, compuertas aprobadas y estado del PDF; imprime la unidad actual, lo que le falta y el siguiente comando. |
| `morfeo ui [dir] [--port 8080] [--no-open] [--no-refresh] [--no-terminal] [--allowed-host HOST]` | Despliega el Command Center web interactivo en `127.0.0.1` (puerto 8080 por defecto, o el siguiente libre), imprime la dirección del tablero y el enlace «Activa el CLI» y abre ese enlace en el navegador (en WSL y en Linux sin pantalla, ver `docs/marco-cli.md` §2.6). `--no-refresh` omite la actualización al iniciar, `--no-terminal` desactiva el CLI embebido y `--allowed-host` acepta otro encabezado `Host`. |
| `morfeo compile [dir] [--docx] [--run <id>]` | Compila el proyecto LaTeX a PDF (`build.sh`) o exporta a Word (`--docx`). |
| `morfeo export [dir] [-o <archivo>] [--run <id>] [--all-runs] [--format tar.gz\|zip]` | Empaqueta la corrida activa, otra corrida o todas, con sus artefactos. |
| `morfeo import <archivo> [dir] [--force]` | Importa y desempaca un proyecto o corrida compartida en una nueva carpeta o existente. |
| `morfeo upgrade [dir]` | Lleva los archivos del marco a la versión instalada. No toca `proposals/`, `DECISIONS.md`, `journal/` ni la configuración. |
| `morfeo audit [dir] [--json]` | Verifica la integridad criptográfica (SHA-256) de los archivos frente al manifiesto. |

Cada opción está explicada en [`docs/marco-cli.md`](docs/marco-cli.md). El comando `marco` es un alias de `morfeo`.

---

## Slash Commands del Marco

En entornos asistidos (Claude Code, OpenCode, Antigravity, Pi), el framework ofrece una suite de comandos interactivos para gestionar el ciclo de vida de la propuesta:

| Comando | Función y Momento de Uso |
|---|---|
| `/propuesta-init <idea>` | Crea y activa la carpeta de proyecto de la corrida (`proposals/<run-id>/`) con sus cuatro subdirectorios aislados. |
| `/propuesta-insumos` | Prepara y siembra las zonas de depósito estructuradas bajo `insumos/` (`tdr/`, `draft/`, `background/`, `doc-secciones/`, `ideas/`, `evaluaciones/`). |
| `/propuesta-analizar` | Ejecuta la Fase 0 de intake (clasificación TDR/borrador, checklist y compuerta G0.5 opcional) antes de iniciar el scoping de literatura. |
| `/propuesta-continuar` | Avanza exactamente una unidad metodológica del pipeline según el puntero `next_step` en `estado_propuesta.md`. |
| `/propuesta` | Ejecuta el pipeline completo de formulación de extremo a extremo, deteniéndose interactivamente en cada compuerta de revisión (*gate*). |
| `/propuesta-exportar` | Empaqueta y exporta la propuesta activa con todos sus artefactos, insumos y PDF listo para compartir con un colaborador. |
| `/propuesta-limpiar` | Cierra y archiva la corrida activa en `_run.md` y `registry.md`, dejando el entorno listo para una nueva formulación sin borrar datos. |
| `/propuesta-juez` | Juez final (flujo SGR): estima el puntaje de la evaluación por pares con la rúbrica de la convocatoria, señala inconsistencias y propone acciones para cada agente. Aparece en el desplegable «Juez final» de «Previsualización PDF». Es asesor y se puede correr en cualquier momento. |
| `/propuesta-juez-avance <arbol\|novedad\|final\|borrador>` | Juez de avance, en ambos flujos: puntúa de 0 a 100 la propuesta hasta esa etapa (`final` es la propuesta completa y hace de juez final del flujo base; `borrador` juzga un borrador base reconstruido, con cita textual de cada fortaleza) y registra el resumen de la idea, los puntos fuertes, los puntos débiles y las alertas en `artefactos/juez/avance_<etapa>.json`. Se lanza desde las pestañas «Árbol de problemas y objetivos» y «Novedad e hipótesis» y, con `final` en el flujo base, desde el desplegable «Juez final» de «Previsualización PDF». Es asesor. |
| `/propuesta-traducir <en\|es> [plan\|status]` | Traduce el manuscrito al otro idioma (español a inglés o inglés a español) como versión derivada en `redaccion/traducciones/<lang>/`. `scripts/traducir.py` lo parte en bloques (párrafos, tablas, listas) y fragmentos (títulos, captions, portada), guarda cada traducción atada al digest de su texto fuente y la rechaza si cambia una cita, una etiqueta, una fórmula, un número o el número de párrafos. El `traductor` escribe con las skills de estilo y redundancia del idioma de destino, el `revisor-traduccion` revisa la auditoría de estilo y el comando compila `main.pdf` de la traducción. Nunca edita el manuscrito canónico. |
| `/propuesta-novedad` | El `investigador` propone los pilares de novedad y las hipótesis, cada una con sus experimentos, acciones, implementaciones, intervenciones o transferencias, ligados a las causas y objetivos de los árboles. `scripts/novedad.py` los valida y los registra en `artefactos/novedad/novedad.json`. Es asesor y no reescribe secciones. |
| `/propuesta-presentacion [automatica] [indicaciones]` | Presentación de sustentación con la estructura de una tesis de posgrado, en los tres flujos. El `redactor` escribe las diapositivas desde el manuscrito; `scripts/presentacion.py` rechaza citas, ecuaciones y cifras que no estén en él y construye `redaccion/presentacion/presentacion.html`, un solo archivo con figuras y MathJax que abre sin conexión. Con `automatica` arma un borrador con oraciones literales, sin agente. No edita secciones. |
| `/propuesta-reconstruir` | Rearma una propuesta desde un borrador base de `insumos/draft/`. Estima el tipo (investigación aplicada en IA, regalías o tesis de posgrado) y lo acuerda con el operador sin cambiar el flujo del proyecto; el `investigador` reconstruye árbol, objetivos, hipótesis y mapa de secciones con cita textual del borrador (`scripts/reconstruccion.py`); `juez-avance` lo puntúa en la etapa `borrador`, las evaluaciones de jurados externos (`insumos/evaluaciones/ronda-N/<jurado>/`) se parten en observaciones citadas (`scripts/evaluaciones.py`) y el plan de mejora junta todo con las secciones que faltan, para que el operador lo apruebe (compuerta GPlan). Con `aplicar`, ejecuta el plan unidad por unidad, con auditoría de estilo y `revisor` por lote, y vuelve a juzgar la propuesta. Con `carta`, arma la carta de respuesta a los jurados (`scripts/carta_respuesta.py`): por jurado, cada punto con sus palabras textuales, la respuesta y el texto nuevo en azul, más una copia del manuscrito con los cambios resaltados. |
| `/propuesta-convocatorias` | Busca convocatorias de Colombia, América Latina e internacionales, en español e inglés, afines a la idea y al banco LIA; marca el rol que un solicitante colombiano puede tener en cada una y las muestra en la pestaña «Convocatorias». En Colombia consulta siempre Minciencias, la Asignación para la CTeI del SGR, OCAD Paz, iNNpulsa, la Vicerrectoría de Investigación de la UNAL, MinEducación y la Agencia Atenea, y suma los retos empresariales y las fuentes regionales y locales de la sede del perfil; cada convocatoria lleva su nivel (nacional, regional, local o institucional), y `check` falla si falta una fuente obligatoria o si las búsquedas registradas no cubren cada categoría de las plantillas colombianas y la búsqueda local de cada sede del perfil. Con `iniciar <id>` baja el TdR a la corrida activa. Mientras busca, el agente marca cada fase en `convocatorias/progreso.json` y la pestaña muestra una barra con el porcentaje estimado y el tiempo que falta. La vista «Constelación de afinidad» dibuja las convocatorias, el perfil de búsqueda y las líneas del banco LIA con el mismo visor 3D de la constelación SOTA. Un clic sobre un nodo abre su ficha (financiador, ámbito, monto, cierre, rol de Colombia, elegibilidad, temas, evidencia y enlace) y, en una convocatoria, el botón «Iniciar propuesta con esta». |
| `/compilar-pdf` | Compila de forma determinista la propuesta activa a PDF ejecutando `build.sh` en `redaccion/`. |
| `/compilar-docx` | Exporta la propuesta activa a formato Word DOCX mediante `build.sh --docx` en `redaccion/` vía Pandoc y CSL APA. |

---

## Tablero de Control Web y Visor PDF (`morfeo ui`)

El comando `morfeo ui` despliega un Command Center web interactivo en `http://localhost:8080` (o el siguiente puerto libre) diseñado para supervisión visual y edición colaborativa:

<p align="center">
  <img src="docs/assets/morfeo-avatar.png" alt="Avatar anime de Morfeo" width="72">
  &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
  <img src="docs/assets/logo_labIA.png" alt="Logo LIA UNAL" width="72">
</p>

### Pestañas

| Pestaña | Contenido |
|---|---|
| Flujo general | Diagrama del pipeline, según el flujo del proyecto |
| Convocatorias | Convocatorias afines y su mapa de afinidad |
| Pipeline y Avance | Fases, compuertas y botón «Ejecutar» |
| Árbol de problemas y objetivos | Los dos árboles, su aprobación y el Proyecto Resumido |
| Novedad e hipótesis | Pilares, hipótesis y matriz del proyecto |
| Secciones | Estado de cada sección y lo que pide la guía |
| Reconstrucción | Borrador rearmado, plan de mejora y carta a jurados |
| Grafos Proyecto | Constelación de papers y mapa del vault |
| Previsualización PDF | Visor, anotaciones, estilo, juez final, traducción y presentaciones |
| Artefactos | Archivos que generó el pipeline |
| Telemetría y Costos | Tokens, llamadas y duración por fase |

Un proyecto SGR agrega las pestañas de alianza y territorio, cadena de valor, presupuesto y cronograma, productos e indicadores, TRL y componentes, requisitos y anexos, y Anexo 2. Uno de tesis agrega la pestaña «Tesis» y oculta las de convocatorias, árboles y novedad. El botón **CLI** abre una terminal del proyecto dentro del tablero, y la interfaz está en español e inglés.

### Características Principales:

1. **Flujograma de Fases con Iluminación Dinámica:**
   - Visualización gráfica de las 17 unidades del pipeline base (intake, guía ajustada al TDR y 15 unidades de redacción) y de sus 14 compuertas. El SGR tiene 25 unidades y 22 compuertas; la tesis, entre 10 y 11 unidades.
   - Las fases completadas y aprobadas se iluminan con borde activo, resplandor esmeralda/cian y badge de verificación.
   - Las fases pendientes permanecen en reposo visual sutil, evitando sobrecarga cognitiva.
   - Cada caja de fase trae un botón **«Ejecutar»**. Solo queda activo en la unidad que el flujo va a correr (`next_step` del control de ejecución) o en el intake mientras siga abierto, y envía `/propuesta-continuar` o `/propuesta-analizar` a la terminal del asistente. En cualquier otra fase explica qué etapas, compuertas y secciones faltan para habilitarla. La caja «Intake y enrutamiento de insumos» queda activa incluso antes de crear la corrida: abre un campo con la idea inicial, precargada desde `idea.md` (o `insumos/ideas/idea.md` de la corrida), y lanza `/propuesta-analizar <idea>`, que crea la corrida y hace el intake. Un clic en cualquier caja abre ese mismo recuadro: la unidad habilitada trae un campo con la guía de lo que se puede pedir en esa fase (términos de búsqueda, región y fuentes de cifras, equipo, tope del presupuesto…) y lo envía como `/propuesta-continuar <indicaciones>`; las fases con panel propio ofrecen ir a él (árboles en 1b y 4, Proyecto Resumido en 1, Secciones en las que redactan, Previsualización en la 7).

   - Botón **«⟳ Actualizar tablero»** (barra superior): regenera los grafos de la corrida activa y relee el estado (`POST /api/board/refresh`; solo generadores locales, sin llamadas a modelos; uno a la vez, 409 si ya hay otro en curso, 403 desde otro origen). El panel de estado sobre las pestañas dice dónde está el proyecto: la unidad actual, hasta seis «Pasos que aún faltan», las compuertas pendientes o fallidas, lo que no se pudo regenerar y un botón **«Siguiente: <comando>»** que envía el comando a la terminal integrada. `morfeo ui` corre la misma actualización al iniciar y el tablero la reporta una vez por arranque (`GET /api/board/summary`). Si se instala otra versión de Morfeo mientras el servidor corre, el pie de página avisa «El servidor corre una versión anterior: reinicia `morfeo ui`».

2. **Visor PDF Integrado de Alto Rendimiento:**
   - Motor de previsualización basado en PDF.js con renderizado asíncrono no bloqueante.
   - Cola de renderizado con cancelación de tareas obsoletas, prefetch de páginas contiguas y streaming HTTP por rangos.
   - Navegación fluida mediante teclado (`J`/`K`, flechas, `+`/`-`, `0`).
   - Botón **«⟳ Recompilar»**: corre `build.sh` de la corrida activa (`POST /api/pdf/compile`) y recarga la previsualización. Si la compilación falla, muestra la cola del registro de LaTeX. Solo corre una compilación a la vez.
   - Botón **«🎞 Presentación»**: abre `/presentacion` en otra pestaña. Es una presentación de la corrida activa con el estilo de [LIAUNAL/AgentPt](https://github.com/LIAUNAL/AgentPt), con cinco diapositivas:
     1. Convocatoria, título y línea temática.
     2. Entidad proponente y aliados, con los escudos de `redaccion/logos/` que la portada usa con `\LogoAliado{…}`.
     3. Árbol de problemas.
     4. Árbol de objetivos.
     5. Metodología: se arma con las fases de `10_metodologia.tex`; mientras ese archivo no exista, es preliminar y sale del árbol de objetivos.

     Los datos que faltan se muestran como pendientes. Las imágenes salen por `/api/presentation/asset`, que solo da acceso a `redaccion/logos` y `redaccion/sections/figuras`.
   - Botón **«🎓 Presentación tesis»**: construye `redaccion/presentacion/presentacion.html` (`POST /api/presentation/thesis/build`) y lo abre en `/presentacion/tesis`. Sigue la estructura de una sustentación de posgrado y el estilo de [LIAUNAL/presentacion-piml](https://github.com/LIAUNAL/presentacion-piml), con ecuaciones LaTeX compuestas por MathJax sin conexión. Sin redacción previa muestra un borrador con oraciones literales del manuscrito y lo avisa en el pie; `/propuesta-presentacion` escribe las diapositivas.
   - El desplegable **«Juez final»**, abierto por defecto sobre el visor, sirve a los dos flujos. En el SGR muestra el juez de rúbrica de la convocatoria (`/propuesta-juez`): puntaje por criterio, alertas, acciones de mejora e historial. En el base monta el juez de avance con la etapa `final` (`/propuesta-juez-avance final`), que lee la propuesta completa y deja el puntaje, el resumen de la idea, los puntos fuertes, los puntos débiles y las alertas; «Evaluar la propuesta» pide una ronda nueva. Se lee al abrir el desplegable y se actualiza cada 5 s solo mientras la previsualización y el desplegable están abiertos. Los enlaces viejos a `#judge` llegan aquí con el desplegable abierto.
   - El desplegable **«Versión del documento»**, debajo de «Juez final», muestra la traducción del manuscrito al otro idioma (`/propuesta-traducir`): bloques y fragmentos pendientes, al día o desactualizados, si la versión está construida y compilada y el índice de la última auditoría de estilo. «Traducir / actualizar» envía `/propuesta-traducir <lang>` a la terminal, «Compilar traducción» compila `redaccion/traducciones/<lang>/main.pdf` (`POST /api/traduccion/compilar?traduccion=<lang>`) y «Ver original / Ver traducción» cambia el visor entre `main.pdf` y `GET /api/pdf?traduccion=<lang>`. Mientras se ve la traducción, las herramientas de anotación se ocultan: los cambios se hacen siempre sobre el original.
   - Botón **«Estilo y redundancia»** (barra del visor): abre un cajón lateral con el índice de legibilidad, las secciones y todos los hallazgos de `scripts/estilo_es.py` (los primeros 12 a la vista y el resto tras «Ver los N hallazgos»), además de «Auditar el documento». «Ubicar» busca la oración del hallazgo en el visor principal, salta a su página y la resalta unos segundos; si el texto cambió desde la última compilación, lo avisa. El cajón no es modal: el visor sigue activo y el control de cambios vuelve a la vista al cerrarlo con ✕ o Esc. En pantallas angostas pasa a ser una hoja inferior que se aparta al ubicar un hallazgo. Con el visor nativo del navegador no se puede buscar, y el cajón lo dice. Los enlaces viejos a `#estilo` abren la previsualización con el cajón abierto.
   - Al volver a la pestaña, el visor consulta `GET /api/pdf/version` y recarga solo si `main.pdf` cambió en disco, por ejemplo cuando lo recompiló un agente o la terminal. El PDF se sirve con `Cache-Control: no-cache` y un ETag que distingue reescrituras dentro del mismo segundo.

3. **Herramientas de Anotación y Marcado Editorial sobre el PDF:**
   - Selección de texto en cualquier página del PDF con menú contextual emergente:
     - **Comentar:** Subrayado cian (`#38bdf8`) con realce suave para observaciones generales.
     - **Humanizar:** Subrayado verde esmeralda (`#10b981`) para marcar fragmentos que requieren mayor cadencia y naturalidad académica.
     - **Tachar:** Línea roja horizontal centrada (`#ef4444`) que cruza visiblemente el texto seleccionado para solicitar su eliminación.
   - Persistencia de coordenadas normalizadas en `anotaciones_pdf.json` asociadas a la corrida activa.

4. **Panel Lateral de Control de Cambios:**
   - Columna lateral derecha dedicada junto al documento PDF con tarjetas interactivas de anotaciones.
   - Sincronización bidireccional: al hacer clic en una tarjeta se navega a la página y se destaca el subrayado; al hacer clic en un subrayado del PDF se enfoca la tarjeta correspondiente.
   - Botón **"Ejecutar"** por anotación: aplica el cambio solicitado directamente sobre los archivos fuente LaTeX (`redaccion/sections/`), actualiza el estado de la anotación y recompila el PDF en caliente.

5. **Telemetría y Grafos de Conocimiento:**
   - Monitor de consumo acumulado de tokens, tool-uses y duración por fase.
   - Visores interactivos embebidos para explorar el grafo de literatura científica (`papers-graph`) y el mapa conceptual del vault Obsidian (`vault-graph`).
   - En la constelación SOTA, un clic sobre cualquier planeta de un paper abre el panel lateral de resumen: título, autores, año, revista, cuartil, DOI y clave BibTeX tomados de `artefactos/scoping/papers/paper-N.md`, el planeta seleccionado con su cita textual, las secciones tipadas del paper y los papers enlazados. Los demás sistemas se atenúan hasta cerrar el panel con ✕ o Esc.

6. **Árbol de problemas y objetivos:**
   - Pestaña propia, entre «Pipeline y Avance» y «Novedad e hipótesis». Los dos árboles se construyen en la Fase 1b. Dibuja el árbol de problemas a partir de `redaccion/specs/arbol_problemas.spec.json` (copa, efectos, problema central y causas agrupadas por subproblema).
   - Propone el árbol de objetivos como espejo del anterior: cada causa da un medio, cada subproblema su objetivo específico, el problema central el objetivo general y cada efecto un fin. Toma §6 y §7 cuando ya existen y deja en línea punteada lo que el agente aún debe redactar. Si el agente escribe `artefactos/arboles/arbol_objetivos.json`, esa versión reemplaza la derivada.
   - Se itera nodo por nodo: un clic selecciona el nodo, se escribe el comentario y **«Enviar ajuste al agente»** guarda la solicitud en `artefactos/arboles/ajuste_<árbol>_NN.md` y se la pasa a la terminal (`disenador-tikz` para el de problemas, `investigador` para el de objetivos). La pestaña se refresca sola y avisa cuando llega una versión nueva.
   - La aprobación queda en `artefactos/arboles/revision.json`, atada al contenido aprobado: si el árbol cambia después, la aprobación caduca. El de objetivos solo se itera y se aprueba con el de problemas aprobado y sin textos pendientes.
   - El tercer botón, **«Relaciones entre las causas y objetivos»**, muestra una tabla de dos columnas (causa relacionada y objetivos específicos): cada causa directa con su objetivo específico y cada causa indirecta con el medio que sale de ella. Es de solo lectura, se arma con los dos árboles y marca como «Pendiente» lo que el árbol de objetivos aún no redacta.

   - El desplegable **«Proyecto Resumido»** muestra `artefactos/mga_resumido.md`, que la Fase 1 escribe antes de §3: el problema central copiado del árbol, la descripción de la situación existente, un párrafo por cada causa directa, la magnitud del problema y la tabla de indicadores con la línea base del proyecto resaltada. §3 se deriva de este documento. Sus reglas de trabajo quedan en el desplegable interno. Los enlaces antiguos a `#mga` abren esta pestaña con el desplegable abierto.
   - El desplegable **«Juez de avance»** lanza `/propuesta-juez-avance arbol` con «Evaluar hasta aquí» y muestra el puntaje, el resumen de la idea, los puntos fuertes, los puntos débiles con su acción sugerida y las alertas por nivel; las rondas anteriores quedan plegadas. Los desplegables recuerdan si estaban abiertos.

7. **Novedad e hipótesis:**
   - Pestaña justo después del árbol. «Generar / actualizar» envía `/propuesta-novedad` y la pestaña espera `artefactos/novedad/novedad.json`.
   - El desplegable «Pilares e hipótesis» encadena cada causa directa con su objetivo específico y dibuja los pilares de novedad sobre las hipótesis, unidos por flechas; cada hipótesis lleva sus experimentos, acciones, implementaciones, intervenciones o transferencias. Al pasar el cursor sobre una caja se resaltan sus relaciones, y en pantallas angostas las flechas se cambian por líneas de texto.
   - El desplegable «Matriz del proyecto» resume la propuesta con la lógica de la cadena de valor: una fila por objetivo específico con su causa directa, pilares, hipótesis, experimentos o acciones, productos, resultado esperado con su indicador y los efectos del árbol de problemas. Trae buscador y filtro por tipo de acción.
   - El desplegable «Juez de avance» repite la evaluación del árbol en la etapa `novedad`.

8. **Reconstrucción:**
   - Pestaña de solo lectura, después de «Secciones», para lo que arma `/propuesta-reconstruir` desde un borrador de `insumos/draft/`. Sin reconstrucción, indica el comando.
   - Muestra el borrador con su tipo sugerido, su confianza y el tipo acordado; el puntaje del juez de avance en la etapa `borrador`; el árbol reconstruido con la cita del borrador en cada elemento, las áreas que no quedaron claras y el estado de cada sección; y el plan de mejora con la fuente, la prioridad, el estado y la respuesta de cada ítem.
   - Si hubo jurados externos, muestra las observaciones de la última ronda por jurado, cada una con el ítem del plan que la responde, y la carta de respuesta con su PDF, si ya se compiló, y el manuscrito con los cambios en azul.
   - Avisa cuando el borrador cambió después de la reconstrucción.

---

## Ecosistema de Agentes Especializados

El marco cuenta con **18 agentes especializados**. El asistente primario despacha 17; `coordinador-propuesta` es la referencia del pipeline y no se despacha:

| Agente | Modelo sugerido | Responsabilidad |
|---|---|---|
| `coordinador-propuesta` | Sonnet | Referencia canónica del pipeline, despacho y ensamble final de `main.tex`. |
| `investigador` | Opus | Subproblemas y pregunta de investigación (§3), hipótesis (§5), objetivos (§6, §7), marco conceptual (§8), árbol de objetivos y, en modo novedad, pilares e hipótesis. |
| `redactor` | Opus | Prosa narrativa (§2, §9 a §12, §14, §15, §17, §18 y front-matter). |
| `grant-flow-auditor` | Sonnet | Auditoría micro-estilística de cadencia, voz activa y eliminación de fricción léxica. |
| `insumos-observador` | Sonnet | Ingesta y estructuración de insumos del usuario (PDFs, papers, TDRs, convocatorias). |
| `bibliografo-propuesta` | Sonnet | Construcción del estado del arte (§4) y bibliografía en BibTeX (§16, ≥65 refs APA). |
| `revisor` | Sonnet | Validación formal en cada puerta de revisión (*gate* PASS/FAIL). |
| `presupuestador` | Sonnet | Desglose financiero (§13): tabla de rubros, cofinanciación y aritmética exacta. |
| `disenador-tikz` | Sonnet | Autoría de la especificación JSON de los diagramas (nunca escribe LaTeX directo). |
| `revisor-figuras` | Haiku | Juicio visual (escala, legibilidad, armonía) sobre el render PNG de las figuras. |
| `revisor-redundancia` | Sonnet | Redundancia entre secciones, de solo lectura, sobre el reporte de `scripts/estilo_es.py` (Fase 7 y, en SGR, cierre de la Fase 6.47). |
| `tikz-optimizer` | Haiku | Corrección asistida de especificaciones JSON cuando falla la compilación o la auditoría. |
| `juez-sgr` | Opus | Juez final del flujo SGR: puntaje estimado con la rúbrica oficial, alertas de inconsistencia y acciones de mejora (asesor, no cambia el veredicto del `revisor`). |
| `juez-avance` | Opus | Juez de avance en ambos flujos: puntúa la propuesta hasta el árbol, la novedad o completa (etapa `final`, el juez final del flujo base), o un borrador base reconstruido (etapa `borrador`), y registra resumen, puntos fuertes, puntos débiles y alertas (asesor). |
| `traductor` | Opus | Fuera del pipeline: traduce los bloques y fragmentos pendientes del manuscrito al otro idioma con las skills del idioma de destino y los guarda con `scripts/traducir.py store`, que juzga su fidelidad. |
| `revisor-traduccion` | Sonnet | Fuera del pipeline: lee la auditoría de estilo de la traducción (`auditoria.json`) y devuelve correcciones por bloque; solo lee y rechaza una auditoría más vieja que el último guardado. |
| `revisor-estilo-sgr` | Sonnet | Solo en el flujo SGR: audita y pule estilo, voz en tercera persona, léxico por sección y redundancia según la MGA del DNP (skill `estilo-sgr`); ocupa el lugar de `grant-flow-auditor` antes de cada `revisor`. |
| `explorador-convocatorias` | Sonnet | Fuera del pipeline: busca convocatorias afines (banco LIA, fuentes fijas y web), aplica las reglas de elegibilidad para Colombia y escribe `convocatorias/oportunidades.json`. |

---

## Skills de Redacción Científica y Humanización

La prosa que genera el marco pasa por las skills de `.claude/skills/`: dos para el español, dos para el inglés y una que ajusta las primeras en el flujo SGR. Otra skill construye la constelación de papers.

### 1. `estilo-natural-es` (Humanización y Prosa Académica Culta)
Catálogo de **35 patrones de prosa mecánica** (cotejado con *humanizer-mit* y contextualizado en la norma académica culta de Colombia):

- **Erradicación de Fórmulas Vacías:** Elimina aperturas cósmicas (*"En el vasto horizonte..."*), gerundios de cierre artificiales (*"garantizando así...", "logrando un impacto..."*), inflación de trascendencia (*"un hito fundamental", "un paso crucial"*), falsos rangos (*"desde X hasta Y pasando por Z"*) y la regla de tres adjetival sistemática.
- **Prohibición Estricta de Rayas Anglosajonas:** Queda terminantemente prohibido el uso de rayas em (` — `) o dobles guiones (`--`) en la prosa narrativa. Los incisos se resuelven de forma natural mediante comas, punto y coma o paréntesis.
- **Burstiness y Variación de Cadencia:** Combina oraciones breves y directas (10–15 palabras) con oraciones complejas bien articuladas (25–35 palabras), erradicando la monotonía métrica sintética.
- **Regla 70/30 de Léxico:** 70% vocabulario técnico preciso y directo; 30% términos analíticos con riqueza conceptual formal.
- **Fidelidad Factual Absoluta:** Preserva al 100% cifras numéricas, valores monetarios, porcentajes, fechas, presupuestos, comandos LaTeX y claves de citación BibTeX APA.

### 2. `depuracion-redundancias-es` (Coherencia Argumentativa Intra-Sección)
- Audita que cada párrafo introduzca un avance argumentativo genuino.
- Erradica la repetición de ideas con distinta vestidura verbal dentro de una misma sección.
- Garantiza que la articulación entre subproblemas, objetivos y metodología sea limpia y sin redundancias.

### 3. Puntaje de estilo y redundancia (`scripts/estilo_es.py`)
Da un índice de legibilidad de 0 a 100 por sección y por documento, visible en el cajón **Estilo y redundancia** de la previsualización PDF del tablero. Mide oraciones largas, variedad léxica, fórmulas repetidas y frases duplicadas entre secciones. Una lista de términos protegidos respeta el vocabulario MGA y las copias literales exigidas. El índice no reprueba una sección; lo que bloquea es `verificar`, si el pulido cambió una cifra, una cita o una etiqueta. El agente `revisor-redundancia` revisa, en modo de solo lectura, las repeticiones de idea entre secciones. El cajón se abre sobre el `main.pdf` compilado: «Ubicar» busca la oración del hallazgo en el visor principal, salta a su página y la resalta.

### 4. `estilo-natural-en` y `depuracion-redundancias-en` (corridas en inglés)
Un proyecto con `lang: en` (`morfeo init --lang en` o `morfeo config lang en`) redacta su prosa en inglés y la pule con estas dos contrapartes de las skills anteriores. Conservan las mismas líneas rojas: cifras, fechas, montos, claves de cita, etiquetas y número de párrafos intactos, sin rayas ni dobles guiones. Su catálogo cubre los patrones del inglés académico de propuestas: vocabulario gastado (*delve*, *tapestry*, *pivotal*, *leverage*), fórmulas de trascendencia, colas en gerundio, tríadas reflejas, paralelismos negativos, matizaciones apiladas y los calcos que un autor hispanohablante suele trasladar (*investigation group*, *realize a study*, *actual situation*). `scripts/estilo_en.py` da el puntaje con el mismo motor y el mismo esquema de reporte que `estilo_es.py`, y acepta también sus nombres de comando (`auditar`, `verificar`).

### 5. `estilo-sgr` (solo flujo SGR)
- Ajusta las dos skills anteriores a un proyecto de inversión del Sistema General de Regalías: tercera persona («El proyecto…», «Este proyecto busca…», «La presente propuesta se enmarca…»), sin primera persona, y la impersonal con «se».
- Patrones de redacción por capítulo del Anexo 2 y léxico prohibido, desaconsejado y favorecido por sección en `scripts/sgr/lexico_sgr.json`, verificado por `scripts/estilo_sgr.py`.
- Respeta los textos que deben repetirse literal (título, objetivos, productos, actividades) y aplica el veto de verbos de la MGA solo a los nombres de actividad. Evidencia en `docs/sgr/patrones_redaccion_sgr.md`.

### 6. `constelacion-sota` (grafo de papers)
Construye la constelación del estado del arte: un sistema por paper, con planetas que citan textualmente su resumen. `scripts/check_atlas.py` la valida y `scripts/render_atlas.py` la dibuja en `grafos/papers-graph.html`. La usa `bibliografo-propuesta` en las Fases 1a y 1c.

---

## Invariantes de Formato y Estilo Editorial

El documento LaTeX final cumple con especificaciones tipográficas e institucionales estrictas:

- **Tipografía y Jerarquía de Tamaños (-2 tamaños):**
  - Documento base compilado en `11pt` (`\documentclass[11pt,a4paper]{article}`), un tamaño menor que el estándar de 12pt.
  - Título principal del proyecto en portada/encabezado: `\Large\bfseries` (reducido dos tamaños frente a `\LARGE`).
  - Secciones de cuerpo (`\section`): `\large\bfseries` (12pt, dos tamaños menos frente a `\Large`) configurado con `\usepackage{sectsty}`.
  - Subsecciones (`\subsection`) y subsubsecciones (`\subsubsection`): `\normalsize\bfseries`.
- **Encabezado y Pie de Página Institucional:**
  - Configurado mediante `fancyhdr` con los logos institucionales oficiales del Laboratorio de Inteligencia Artificial (LabIA), la Universidad Nacional de Colombia (UNAL) y el Grupo de Control y Procesamiento Digital de Señales (GCPDS).
- **Regla de Front-Matter de §1:**
  - El título e identificación institucional se compilan exclusivamente en el bloque de encabezado de `main.tex`. No se incluye una sección numerada de cuerpo ni archivo `01_titulo_identificacion.tex`; el cuerpo numerado inicia en §2 Justificación y pertinencia (`\setcounter{section}{1}`).
- **Captions Concretos y Humanizados:**
  - Todo caption (`\caption{...}`) de tablas y figuras debe ser concreto, informativo y humanizado aplicando `estilo-natural-es`.
  - Se prohíben descripciones mecánicas vacías (*"las barras azules representan..."* o *"las raíces agrupan causas..."*); deben enunciar el contenido científico, metodológico o los grupos de estudio reales.
  - Prohibición estricta de rayas `--` o ` — ` en captions.
- **Independencia de Engram:**
  - El framework, sus flujos, scripts y agentes son **100% autónomos y portables en disco**. No dependen obligatoriamente de Engram. Si Engram está disponible, actúa como caché pasivo; si no está instalado, el marco opera con idéntica fidelidad en cualquier sistema operativo o agente CLI.

---

## Flujo del Pipeline y Compuertas de Revisión

Este es el recorrido del flujo base. El SGR le suma ocho unidades (causas directas, territorio, cadena de valor, productos, componentes, anexos y requisitos) y la tesis sigue sus propias fases; ambos se describen en [`docs/operacion-pipeline.md`](docs/operacion-pipeline.md).

```text
Fase 0    Ingesta de insumos y clasificación TDR / borrador
  │
  ├── [GATE G0.5] Aprobación de tabla de secciones ajustada al TDR
  │
Fase 1a   Scoping temprano y subproblemas preliminares
  └── [GATE G1a] Veredicto Revisor
  │
Fase 1b   Árbol de problemas y árbol de objetivos (reglas MGA, ambos flujos)
  ├── Bucle TikZ: figura arbol_problemas (render determinista)
  └── [GATE G1b] Veredicto Revisor y aprobación en la pestaña de árboles
  │
Fase 1c   Corpus SOTA Q1/Q2 y semilla bibliográfica
  └── [GATE G1c] Veredicto Revisor
  │
Fase 1    MGA resumido y descripción del problema (§3) con la pregunta
  └── [GATE G1] Veredicto Revisor
  │
Fase 2    Estado del arte (§4, ≥39 refs Q1/Q2) e hipótesis (§5)
  ├── Bucle TikZ: figura estado_arte
  └── [GATE G2] Veredicto Revisor
  │
Fase 3    Justificación y pertinencia (§2, TRL 6/7 explícito)
  └── [GATE G3] Veredicto Revisor
  │
Fase 4    Objetivo general (§6) y 3 específicos (§7), con mapeo 1:1 a los subproblemas
  └── [GATE G4] Veredicto Revisor
  │
Fase 5    Marco conceptual (§8) y equipo de trabajo (§9, roles derivados de §7)
  └── [GATE G5] Veredicto Revisor
  │
Fase 5.5  Metodología articulada (§10)
  ├── Bucle TikZ: figura metodologico
  └── [GATE G5.5] Veredicto Revisor
  │
Fase 6    Resultados esperados (§11) y consideraciones éticas (§12)
Fase 6.4  Presupuesto financiero (§13)
  └── [GATE G6.4] Veredicto Revisor
  │
Fase 6.45 Cronograma (§14, Gantt), productos esperados (§15, xltabular) y bibliografía (§16)
Fase 6.46 Articulación comunitaria (§17) y apropiación social del conocimiento (§18)
  └── [GATE G6.46] Veredicto Revisor
  │
Fase 6.5  Front-matter (Resumen, Resumen ejecutivo, Palabras clave)
  └── [GATE G6.5] Veredicto Revisor
  │
Fase 7    Auditoría cruzada final y ensamble de main.tex
  └── [GATE G7] Aprobación final y compilación PDF/DOCX
```

### El flujo completo, en diagrama

El diagrama muestra cada etapa en este orden con su comando, sus agentes especializados, sus compuertas de revisión (*gates*) humanas y lo que deja en disco. La versión interactiva, con enlaces al código fuente de cada nodo y navegación visual offline, se encuentra en:

👉 [`docs/diagrams/morfeo-pipeline-flow.html`](docs/diagrams/morfeo-pipeline-flow.html) *(abre en cualquier navegador web; generado con [Archify](https://github.com/tt-a1i/archify) y validado con `archify check`). Su fuente y especificación viven en [`docs/diagrams/`](docs/diagrams/README.md).*

Una tesis sigue otro recorrido, con fases T0 a T10 y dos modalidades: [`docs/diagrams/morfeo-tesis-flow.html`](docs/diagrams/morfeo-tesis-flow.html). La pestaña «Flujo general» del tablero muestra el diagrama que corresponde al flujo del proyecto.

[![Morfeo IA: arquitectura, pipeline y compuertas de revisión](docs/diagrams/morfeo-pipeline-flow.png)](docs/diagrams/morfeo-pipeline-flow.html)

- **Diagrama de Flujo (Mermaid/SVG):** Visualiza también la secuencia BPMN en [`docs/pipeline-flow.svg`](docs/pipeline-flow.svg) o revisa las notas de diseño en [`docs/pipeline-flow.md`](docs/pipeline-flow.md).

---

## Capa de Grafos de Conocimiento (Codebase-Memory)

Morfeo integra la capa de grafo mediante el servidor MCP `codebase-memory` (paquete npm `codebase-memory-mcp`, con versión fijada en `.mcp.json`), que indexa cada archivo Markdown como documento con un nodo por encabezado. Gestiona dos corpus por corrida:

1. **`<run-id>-papers`:** Indexa el repositorio de literatura científica recolectada en `artefactos/scoping/papers/`, extrayendo clusters conceptuales y relaciones temáticas en `grafos/papers-graph-report.md`.
2. **`<run-id>-vault`:** Indexa el espejo Markdown compatible con Obsidian en `artefactos/vault/`, evaluando la conectividad de ideas entre secciones e insumos en `grafos/vault-graph-report.md`.

El script `scripts/graph_html.py` genera un gemelo visual interactivo en HTML para cada grafo (`grafos/<corpus>-graph.html`), permitiendo inspeccionar la red conceptual tanto en local como desde el visor del panel de control web.

---

## Bucle Determinista de Diagramas TikZ

Los diagramas (árbol de problemas, mapa del estado del arte y diagrama metodológico) no se codifican a mano en LaTeX. La geometría se genera mediante un compilador determinista:

```bash
python3 scripts/figura.py <name> --spec specs/<name>.spec.json
```

1. **Diseñador-TikZ** redacta únicamente la especificación en formato JSON (`specs/<name>.spec.json`).
2. `render_tikz.py` calcula anchos óptimos, equiespaciado de columnas, anclas y aplica la paleta institucional (UNAL, LabIA, GCPDS).
3. `compile_tikz.py` compila la figura y ejecuta el autofix determinista ante advertencias de `Overfull \hbox`.
4. `audit_tikz.py` valida mecánicamente 17 criterios técnicos (incluyendo legibilidad y dimensiones físicas).
5. **Revisor-Figuras** emite juicio visual exclusivamente sobre escala, armonía y centrado a partir del render PNG pregenerado.
6. En caso de error, **Tikz-Optimizer** ajusta la especificación JSON (nunca el LaTeX).

---

## Estructura de la Corrida y Privacidad de Datos

Cada propuesta formulada vive en un directorio autocontenido bajo `proposals/<run-id>/` con exactamente cuatro subdirectorios:

| Subcarpeta | Propósito | Responsable |
|---|---|---|
| `insumos/` | Insumos del usuario: convocatorias, TDR, papers, propuestas base, notas de ideas. | El usuario |
| `artefactos/` | Productos intermedios: `estado_propuesta.md`, `insumos.md`, `pipeline/`, scoping y vault Obsidian. | El pipeline |
| `grafos/` | Reportes analíticos de grafo (`codebase-memory`) y gemelos interactivos HTML. | El dispatcher |
| `redaccion/` | Proyecto LaTeX compilable: `main.tex`, `sections/`, `refs.bib`, `main.pdf`, `main.docx`, scripts y logos. | Los agentes |

> [!IMPORTANT]
> **Privacidad y Protección Intelectual Garantizada:**
> La carpeta `proposals/` al completo (incluyendo corridas activas, archivadas, punteros y registros) está estrictamente excluida en `.gitignore`. **Ningún dato, borrador, cifra, archivo LaTeX o PDF de tus propuestas se sincroniza jamás a GitHub**. El repositorio aloja únicamente el marco de trabajo, los agentes, las plantillas y las herramientas de orquestación.

---

## Exportar, Compartir y Continuar en Otro Computador

Dado que la carpeta `proposals/` está protegida por `.gitignore` y nunca se sube a GitHub para salvaguardar la propiedad intelectual de las propuestas, Morfeo incluye comandos nativos para empaquetar, transferir e importar proyectos completos con todos sus artefactos.

### 1. En el computador de origen (Exportar)

Para empaquetar la propuesta activa junto con sus insumos, artefactos generados, grafos, marcas editoriales, fuentes LaTeX y PDF compilado:

```bash
# Exportar la corrida activa (genera <proyecto>-<corrida>.tar.gz)
morfeo export

# O especificar nombre de archivo o formato ZIP
morfeo export -o mi-propuesta.tar.gz
morfeo export -o mi-propuesta.zip --format zip

# Todas las corridas del proyecto
morfeo export --all-runs

# O desde el asistente IA
/propuesta-exportar
```

El empaquetado excluye automáticamente archivos temporales de compilación (`.aux`, `.log`, `.synctex.gz`, `__pycache__`) pero preserva intactos `main.pdf`, `main.docx` y todos los datos metodológicos.

---

### 2. En el computador de destino (Continuar o Revisar)

El archivo comprimido generado es **completamente autocontenido**. La persona que lo recibe tiene dos modalidades para continuar:

#### Modalidad A: Usando el CLI de Morfeo (Recomendado)

Si el destinatario tiene instalado Morfeo (`pip install propuestasmorfeo-ia`):

```bash
# 1. Importar y desempacar en la carpeta deseada
morfeo import mi-propuesta.tar.gz ~/propuestas/salud-mental

# 2. Entrar al proyecto y llevarlo a la versión instalada
cd ~/propuestas/salud-mental
morfeo upgrade

# 3. Lanzar el Command Center interactivo
morfeo ui

# 4. Inspeccionar el estado de avance y compuertas
morfeo status

# 5. O continuar redactando con el asistente de IA (Claude Code, OpenCode, Pi o Antigravity)
/propuesta-continuar
```

#### Modalidad B: Sin tener Morfeo instalado (Portabilidad pura)

Si el destinatario aún no tiene Morfeo instalado o solo desea auditar los entregables:

```bash
# Descomprimir con herramientas estándar del sistema operativo
tar -xzf mi-propuesta.tar.gz
# O si es ZIP: unzip mi-propuesta.zip

cd <carpeta-descomprimida>
```

Dentro encontrará:
- `proposals/<run-id>/redaccion/main.pdf`: el documento científico compilado listo para leer.
- `proposals/<run-id>/redaccion/sections/`: todas las secciones en LaTeX editables.
- `proposals/<run-id>/grafos/*.html`: los gemelos interactivos de los grafos de literatura y vault (se abren en cualquier navegador).
- `proposals/<run-id>/insumos/`: todos los TDR, papers y notas aportados por el autor original.
- Para compilar el PDF de forma local: `./scripts/compilar-pdf.sh` o `cd proposals/<run-id>/redaccion && ./build.sh`.

---

## Proyecto Guía Descargable

El repositorio publica una propuesta completa y terminada para que se pueda estudiar sin ejecutar el pipeline desde cero. Es la corrida `2026-09-tept-depresion-ia-portable`: un sistema de inteligencia artificial portable para identificar patrones de depresión asociados a estrés postraumático en estudiantes universitarios. Cada fase del marco dejó su rastro en disco, y ahí está lo que conviene mirar.

El paquete se descarga desde el [release v0.5.2](https://github.com/LIAUNAL/propuestasmorfeo-ia/releases/tag/v0.5.2). El activo se llama `RedaccionPropuestas-2026-09-tept-depresion-ia-portable.zip` (68 MB) y la variante `.tar.gz` trae el mismo contenido.

### Qué contiene

| Métrica | Valor |
|---|---|
| Secciones del documento | 19 |
| Palabras del cuerpo | 29.687 |
| Citas en el texto | 220 |
| Entradas BibTeX | 108 |
| Compuertas aprobadas | 13 de 13 |
| Páginas del PDF compilado | 59 |
| Archivos empaquetados, sin el manifiesto | 691 |

### Cómo abrirlo

```bash
# Con Morfeo instalado: importar y entrar
morfeo import RedaccionPropuestas-2026-09-tept-depresion-ia-portable.zip ~/propuestas/ejemplo-salud-mental
cd ~/propuestas/ejemplo-salud-mental

# Estado de la corrida y tablero interactivo
morfeo status
morfeo ui
```

Sin Morfeo instalado, basta descomprimir con la herramienta del sistema (`unzip` o `tar -xzf`) y abrir los archivos directamente. El PDF y los gemelos HTML de los grafos se leen en cualquier navegador.

### Recorrido sugerido

1. **El documento terminado.** `proposals/2026-09-tept-depresion-ia-portable/redaccion/main.pdf` es el entregable de 59 páginas. También hay versión Word en `main.docx`.
2. **Las fuentes LaTeX.** `redaccion/sections/` guarda las 19 secciones, una por archivo, y `redaccion/specs/` las especificaciones JSON de los tres diagramas TikZ (árbol de problemas, mapa de estado del arte y diagrama metodológico).
3. **La bibliografía.** `redaccion/refs.bib` reúne 108 entradas en formato APA autor-año; `redaccion/etiquetas.json` resuelve las referencias cruzadas.
4. **El tablero de la corrida.** `artefactos/estado_propuesta.md` registra el puntero `next_step`, las compuertas aprobadas y la telemetría acumulada.
5. **La bitácora por fase.** `artefactos/pipeline/` tiene un archivo por unidad del pipeline, de la Fase 0 al cierre de la Fase 7, con lo que decidió cada agente y qué evidencia dejó.
6. **El corpus de literatura.** `artefactos/scoping/` guarda las fichas de los papers y `artefactos/vault/` su espejo Markdown compatible con Obsidian.
7. **Los grafos de conocimiento.** `grafos/` trae los reportes de `codebase-memory` en Markdown y sus gemelos navegables `papers-graph.html` y `vault-graph.html`.
8. **Los insumos de entrada.** `insumos/` conserva el TDR de la convocatoria, los anexos oficiales y las notas de idea que alimentaron la corrida.
9. **El diligenciamiento administrativo.** `artefactos/kit/` reúne los campos del formulario listos para pegar y `artefactos/anexos/` las nueve cartas en Markdown, DOCX y PDF.

### El tablero sobre el ejemplo

`morfeo ui` levanta el Command Center sobre la corrida importada. El flujograma muestra las 13 compuertas aprobadas, el visor abre el PDF de 59 páginas con las herramientas de anotación editorial, y el panel de telemetría reporta los 55,1 millones de tokens y los 908 tool-uses que consumió la formulación.

### Antes de reutilizarlo

El paquete es una propuesta real, no un corpus sintético. Incluye los datos de identificación del equipo docente y estudiantil y los documentos de la convocatoria. Conviene tratarlo como material de referencia del Laboratorio y citar su origen cuando alguna parte se reutilice.

---

## Runtimes Soportados

El marco admite ejecución multi-runtime a partir de una única fuente de verdad:

- **Claude Code (Canónico):** Definición principal en `.claude/agents/` y `.claude/commands/`.
- **Google Antigravity:** Port generado en `.agent/workflows/` y `.agent/skills/`.
- **OpenCode:** Port generado en `.opencode/agents/` y `.opencode/commands/`.
- **Pi:** Port generado en `.pi/agents/` y `.pi/prompts/`.

Para sincronizar y validar los puertos secundarios ante cualquier modificación de los archivos base:

```bash
# Regenerar los puertos tras editar .claude/
python3 scripts/gen-opencode.py && python3 scripts/gen-pi.py && python3 scripts/gen-antigravity.py

# Verificar que no haya deriva (sale con código distinto de cero si la hay)
python3 scripts/gen-opencode.py --check
python3 scripts/gen-pi.py --check
python3 scripts/gen-antigravity.py --check
```

---

## Pruebas Automatizadas

El proyecto cuenta con una suite integral de pruebas unitarias y de integración que verifican la integridad del CLI, el servidor web del tablero, la compilación de diagramas y la coherencia del manifiesto:

```bash
python3 -m unittest discover -s tests -p "test_*.py"
```

El JavaScript del tablero (visor PDF, botón «Ejecutar», pestaña de árboles) se prueba ejecutando el archivo real bajo jsdom:

```bash
npm install
npm test
```

---

## Licencia

Distribuido bajo la licencia [Apache 2.0](LICENSE). Desarrollado por el **Laboratorio de Inteligencia Artificial de la Universidad Nacional de Colombia Sede Manizales**.

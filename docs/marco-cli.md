# Referencia de la línea de comandos `morfeo`

`morfeo` crea, actualiza, revisa, compila, muestra y comparte proyectos de
propuestas. `marco` es un alias: ejecuta el mismo programa con los mismos
comandos y opciones. La redacción no ocurre aquí, sino en los comandos
`/propuesta-*` del asistente (ver [`usage-modes.md`](usage-modes.md)).

La guía interactiva muestra estos comandos en uso: [instalar Morfeo](https://liaunal.github.io/propuestasmorfeo-ia/#instalar-1),
[crear el proyecto](https://liaunal.github.io/propuestasmorfeo-ia/#proyecto-1) y [practicar en una terminal simulada](https://liaunal.github.io/propuestasmorfeo-ia/#practica).

---

## 1. Instalación

Morfeo necesita Python 3.11 o posterior y no tiene dependencias obligatorias.

```bash
pipx install propuestasmorfeo-ia      # recomendado: entorno aislado
pip install propuestasmorfeo-ia       # alternativa

morfeo --version
```

Para actualizarlo, ejecuta `pipx upgrade propuestasmorfeo-ia` (o `pip install -U
propuestasmorfeo-ia`) y luego `morfeo upgrade` dentro de cada proyecto. Si la
terminal no encuentra `morfeo`, corre `pipx ensurepath` y ábrela de nuevo.

LaTeX, Pandoc y los servidores MCP se instalan aparte; la lista está en
[`REQUIREMENTS.md`](../REQUIREMENTS.md).

Quien desarrolla el marco instala el repositorio clonado en modo editable:

```bash
pipx install -e .
```

---

## 2. Comandos

| Comando | Para qué sirve |
|---|---|
| `init` | Crear un proyecto |
| `upgrade` | Llevar un proyecto a la versión instalada |
| `status` | Ver la corrida activa, lo que falta y el siguiente comando |
| `audit` | Comprobar que los archivos del marco no cambiaron |
| `compile` | Compilar la corrida a PDF o Word |
| `ui` | Abrir el tablero |
| `config` | Leer o cambiar el idioma de redacción |
| `export` | Empaquetar una corrida o el proyecto |
| `import` | Abrir un paquete en otro computador |

Salvo `import`, todos toman el directorio actual si no se indica otro.

**Códigos de salida:**

| Código | Significado |
|--------|-------------|
| 0 | Terminó bien |
| 1 | `audit` encontró diferencias, o la ejecución se interrumpió |
| 2 | Argumento inválido, o el directorio no es un proyecto Morfeo |
| 4 | No se encontró el kit del paquete |

`compile` devuelve el código de `build.sh`.

### 2.1 `morfeo init` — Crear un proyecto

```
morfeo init [dir] [--title TITLE] [--flujo base|sgr|tesis] [--sgr]
            [--modalidad propuesta|final] [--lang es|en] [--tools TOOLS]
            [--preset claude|gpt|opencode-go] [--force]
```

| Opción | Valor por defecto | Efecto |
|--------|-------------------|--------|
| `--title` | ninguno | Título inicial; aparece en el `README.md` del proyecto. |
| `--flujo` | `base` | `base` (investigación aplicada), `sgr` (Sistema General de Regalías) o `tesis` (posgrado, en inglés). |
| `--sgr` | apagado | Igual que `--flujo sgr`. Con otro valor de `--flujo`, termina con error. |
| `--modalidad` | `propuesta` | Solo con `--flujo tesis`: `propuesta` (metodología, resultados esperados y cronograma) o `final` (un capítulo por cada paper de papersmith). |
| `--lang` | `es` (`en` en tesis) | Idioma de redacción. El flujo SGR solo admite `es` y el flujo tesis solo `en`. |
| `--tools` | `claude,opencode,pi,antigravity` | Runtimes que se preparan (ver §5). |
| `--preset` | `claude` | Modelos de los agentes de OpenCode: `claude`, `gpt` u `opencode-go` (ver §9). |
| `--force` | apagado | Permite inicializar en un directorio con archivos o en un proyecto existente. |

**Qué hace:**

1. Exige un directorio vacío o nuevo. Si ya es un proyecto Morfeo, sugiere
   `morfeo upgrade`.
2. Copia los archivos del marco que enumera el manifiesto del kit.
3. Escribe `.morfeo/` y `.marco/` con la versión, el manifiesto de sumas SHA-256
   y la configuración. `.marco/` se conserva por compatibilidad.
4. Genera las carpetas de los runtimes elegidos.
5. Siembra `idea.md`, `DECISIONS.md` y `journal/README.md` si faltan, y crea
   `proposals/` vacía.

No crea ninguna corrida: eso lo hace `/propuesta-init`.

```bash
morfeo init ~/propuestas/salud --title "IA para salud global"
morfeo init ~/propuestas/regalias --title "IA para el agro" --sgr
morfeo init ~/tesis/mi-tesis --title "Mi tesis" --flujo tesis --modalidad propuesta
morfeo init ~/propuestas/en --lang en --tools claude
mkdir nueva && cd nueva && morfeo init
```

**Clave `flujo`:** vale `base` (pipeline de siempre), `sgr` (Sistema General
de Regalías, MGA) o `tesis` (tesis de posgrado). Un proyecto creado antes de esta clave se trata como `base`.
`scripts/init-run.sh` copia el valor a la fila `flujo` del `_run.md` de cada
corrida nueva, y `morfeo status` y el tablero lo muestran.

**Clave `modalidad`:** solo existe en proyectos de tesis, con `propuesta` o
`final`. Es el valor con el que nace cada corrida; después manda el de
`artefactos/tesis/estructura.json`, que cambia `python3 scripts/tesis.py
modalidad <RUN_ROOT> final`.

**Clave `lang`:** es el idioma de redacción del proyecto, `es` (por defecto) o
`en`, y decide en qué idioma se escriben los artefactos, las fases y el
manuscrito. `morfeo init --lang en` lo fija al crear el proyecto y
`morfeo config lang` lo cambia después (§2.7). El flujo SGR solo admite `es`,
porque la metodología MGA del DNP y sus plantillas están en español: `morfeo
init --sgr --lang en` termina con error. El flujo tesis solo admite `en`, así
que un proyecto de tesis queda en inglés sin pedirlo y `--lang es` termina con
error. Cada corrida conserva el idioma con el
que se creó: `scripts/init-run.sh` escribe la fila `| idioma | en |` en el
`_run.md` de una corrida en inglés y ninguna fila en una en español, de modo que
un cambio posterior del proyecto no mezcla dos idiomas en la misma corrida.
`python3 scripts/language.py run <RUN_ROOT>` imprime el idioma de una corrida.

### 2.2 `morfeo upgrade` — Actualizar un proyecto

```
morfeo upgrade [dir]
```

| Opción | Efecto |
|--------|--------|
| `--force` | Obsoleta. Se acepta para no romper scripts antiguos y solo muestra un aviso. |

Reemplaza los archivos del marco por los de la versión instalada, regenera los
runtimes de la clave `tools` y escribe el manifiesto nuevo. Un archivo del marco
que hayas editado a mano se sobrescribe; `morfeo audit` lo señala antes.

Nunca toca `proposals/`, `DECISIONS.md`, `journal/` ni la configuración
(`.morfeo/config.json` y `.marco/config.json`), y tampoco `idea.md` ni el
`README.md` del proyecto, porque no hacen parte del kit.

Para sumar o quitar un runtime, edita la lista `tools` de `.morfeo/config.json`
y corre `morfeo upgrade`. La carpeta de un runtime que quites no se borra.

### 2.3 `morfeo status` — Ver el estado

```
morfeo status [dir] [--json]
```

| Opción | Efecto |
|--------|--------|
| `--json` | Imprime el mismo reporte en JSON. |

Muestra la versión, el flujo, el idioma y la corrida activa. De la corrida da
los conteos, la unidad actual (la primera sin verificación aprobada), lo que le
falta (`Pendiente:`) y el siguiente comando (`Siguiente:`). El tablero muestra
el mismo reporte en su panel de estado.

### 2.4 `morfeo audit` — Verificar la integridad

```
morfeo audit [dir] [--json]
```

| Opción | Efecto |
|--------|--------|
| `--json` | Imprime el reporte en JSON, con el estado de cada archivo. |

Compara cada archivo del marco con la suma SHA-256 registrada al instalarlo y
enumera los modificados y los faltantes. No revisa el contenido de las corridas.

### 2.5 `morfeo compile` — Compilar la propuesta

```
morfeo compile [dir] [--docx] [--run RUN]
```

| Opción | Efecto |
|--------|--------|
| `--docx` | Exporta a Word en lugar de PDF. |
| `--run RUN` | Compila esa corrida en lugar de la activa. |

Ejecuta el `build.sh` de `proposals/<run-id>/redaccion/` y deja ahí `main.pdf` o
`main.docx`. `/compilar-pdf` y `/compilar-docx` hacen lo mismo desde el asistente.
Las demás opciones de `build.sh` están en §11.

### 2.6 `morfeo ui` — Abrir el tablero

```
morfeo ui [<dir>] [--port PUERTO] [--no-open] [--no-refresh] [--no-terminal]
          [--allowed-host HOST[:PUERTO]]...
```

| Opción | Efecto |
|--------|--------|
| `--port PUERTO` | Puerto HTTP (por defecto 8080 o el siguiente libre). |
| `--no-open` | No abre el navegador; las dos líneas de abajo se imprimen igual. |
| `--no-refresh` | No corre la actualización del tablero (grafos y estado) al iniciar. |
| `--no-terminal` | Desactiva el CLI embebido: no imprime enlace de activación y abre el tablero sin él. |
| `--allowed-host HOST[:PUERTO]` | Acepta también ese encabezado `Host` (repetible), p. ej. al reenviar el puerto por un túnel. Sin puerto se usa el del tablero. No cambia la dirección de escucha. |

Al arrancar, `morfeo ui` primero abre el puerto y después imprime:

```
==> Morfeo Command Center UI activo.
    Abre el tablero: http://127.0.0.1:8080/
    Activa el CLI: http://127.0.0.1:8080/api/terminal/login?token=…
    Presiona Ctrl+C para detener el servidor.
```

y abre en el navegador el enlace de activación (no la dirección pelada), así
la pestaña recibe la cookie del CLI y la terminal embebida funciona de
inmediato. Si el navegador no se abre, copia ese enlace.

**Cómo se abre el navegador.** En WSL usa `wslview` y, si falta,
`explorer.exe`, que abren el navegador de Windows. En Linux sin `DISPLAY` ni
`WAYLAND_DISPLAY` (por ejemplo dentro de `tmux` o Zellij iniciados fuera del
escritorio) busca las pantallas del propio usuario por su socket
(`$XDG_RUNTIME_DIR/wayland-N` o `/tmp/.X11-unix/X<N>`) y se la indica a
`xdg-open`; un archivo `.lock`, un archivo común o el socket de otro usuario
no cuentan. Si no encuentra ninguna, nunca arranca un navegador de texto: solo
imprime el enlace. macOS, Windows y Linux con escritorio usan el navegador
predeterminado.

El tablero (`morfeo ui`) escucha solo en `127.0.0.1` e incluye un CLI embebido
(una terminal real del workspace). Como esa terminal da una shell, el servidor
protege todas sus rutas:

- **Host permitido.** Solo responde a `127.0.0.1:PUERTO`, `localhost:PUERTO` y
  `[::1]:PUERTO`; cualquier otro `Host` recibe `421` (evita el *DNS rebinding*).
- **Mismo origen.** Un `POST` o `DELETE` de cualquier ruta cuyo `Origin` (o, si
  falta, su `Referer`) sea de otro sitio, o `null`, recibe `403`. Un navegador
  siempre envía `Origin` en esas peticiones; un cliente local sin ninguna de
  las dos cabeceras (`curl`, las pruebas) se atiende como antes, salvo en las
  rutas del CLI, que exigen `Origin`.
- **Cookie del CLI.** Las rutas `/api/terminal/*` y la conexión WebSocket
  `/ws/terminal` exigen una cookie de sesión (`HttpOnly`, `SameSite=Strict`,
  `Path=/`); la conexión WebSocket exige además un `Origin` del tablero. Sin la
  cookie responden `401`.

**De dónde sale el enlace de activación.** Cada arranque del servidor genera un
secreto de activación que solo vive en memoria. El enlace
`http://127.0.0.1:PUERTO/api/terminal/login?token=…` lo cambia una vez por la
cookie y redirige a `/`; el secreto nunca se guarda en el navegador ni aparece
en el registro de accesos (se imprime como `token=***`).

**Cómo activar.** Al abrir el tablero sin la cookie (una pestaña vieja, un
marcador o un servidor reiniciado) aparece un banner rojo:
**«El CLI del tablero no está activado»**. El botón **«Activar CLI»** pide al
servidor (`POST /api/terminal/activate`, como mucho una vez cada 10 s) que abra
el enlace de activación en el navegador del sistema; el secreto viaja solo a
ese navegador, nunca a la página. La pestaña consulta cada 0,7 s, hasta 45 s,
si ya quedó autorizada; entonces quita el banner y abre la sesión del CLI. La
activación ocurre solo con ese clic, nunca al cargar la página.

- Si el tablero se abrió como `localhost` y el servidor escucha en
  `127.0.0.1`, la cookie queda en `127.0.0.1`: el banner lo dice y enlaza la
  dirección correcta.
- Si pasan los 45 s sin activación, el banner pide abrir el enlace que imprimió
  `morfeo ui` o volver a intentar.

**Herramientas que faltan.** Si faltan Herdr o un emulador de terminal, el CLI
embebido sigue funcionando: solo se desactiva el botón del terminal externo
(su ayuda dice qué falta) y aparece un aviso que se puede cerrar. Los agentes
cuyo CLI no está instalado aparecen desactivados con «(no instalado)», y los
comandos rápidos del pie son los de `.claude/commands/*.md` del workspace
(hasta 24).

### 2.7 `morfeo config` — Idioma de redacción

```
morfeo config lang [es|en] [--dir <dir>]
```

Sin valor, imprime el idioma de redacción del proyecto (`es` o `en`). Con
valor, lo escribe en `.morfeo/config.json`, y también en `.marco/config.json`
si existe, sin tocar las demás claves. El cambio rige para las corridas que se
creen después: las existentes conservan el idioma registrado en su `_run.md`.

| Opción | Efecto |
|--------|--------|
| `--dir DIR` | Directorio del proyecto (por defecto, el actual). |

| Caso | Resultado |
|------|-----------|
| `morfeo config lang` | Imprime `es` o `en` |
| `morfeo config lang en` | Pasa el proyecto a inglés (código 0) |
| `morfeo config lang en` en un proyecto SGR | Error (código 2): el flujo SGR se redacta solo en español |
| `morfeo config lang es` en un proyecto de tesis | Error (código 2): el flujo tesis se redacta solo en inglés |
| `morfeo config lang fr` | Error (código 2): los idiomas válidos son `es` y `en` |
| Fuera de un proyecto Morfeo | Error (código 2) |

En inglés, los agentes redactan con la skill `estilo-natural-en` y
`depuracion-redundancias-en`, el puntaje de estilo lo da
`scripts/estilo_en.py`, la plantilla LaTeX carga `babel` en inglés y
`scripts/check_run.py` aplica sus reglas en ese idioma. El idioma del tablero
es otro ajuste, propio de cada persona que lo mira.

### 2.8 `morfeo export` — Empaquetar para compartir

```
morfeo export [dir] [-o OUTPUT] [--run RUN] [--all-runs] [--format tar.gz|zip]
```

| Opción | Efecto |
|--------|--------|
| `-o`, `--output` | Ruta del archivo de salida. |
| `--run RUN` | Exporta esa corrida en lugar de la activa. |
| `--all-runs` | Exporta todas las corridas de `proposals/`. |
| `--format` | `tar.gz` (por defecto) o `zip`. |

El paquete trae la corrida completa (insumos, artefactos, grafos, fuentes LaTeX
y PDF) y todos los archivos del marco, sin los temporales de compilación. Si
editaste `.mcp.json`, queda por fuera, porque puede contener claves, y el comando
lo avisa. Contiene los insumos originales, así que
revisa a quién se lo envías.

### 2.9 `morfeo import` — Abrir un paquete

```
morfeo import <archivo> [dir] [--force]
```

| Opción | Efecto |
|--------|--------|
| `--force` | Permite escribir en un directorio que ya existe. |

Acepta `.tar.gz` y `.zip`. Sin `dir`, usa el nombre del proyecto exportado.
Rechaza un archivo con rutas que salgan del directorio de destino. Si el
paquete viene de una versión anterior, corre `morfeo upgrade` después de importar.

---

## 3. Qué contiene un proyecto

```
<dir>/
├── .morfeo/                         # Versión, manifiesto SHA-256 y configuración
├── .marco/                          # Copia de lo anterior, por compatibilidad
├── .claude/                         # Agentes, comandos y skills (fuente de verdad)
├── .opencode/  .pi/  .agent/        # Runtimes generados, según --tools
├── .mcp.json                        # Servidores MCP
├── AGENTS.md                        # Playbook del marco
├── guiaProyectosIA_Agente.md        # Guía del flujo base
├── guiaProyectosIA_Agente_Regalias.md  # Complemento del flujo SGR
├── guiaTesis_Agente.md              # Guía del flujo tesis
├── plantilla/  plantilla-tesis/     # Esqueletos LaTeX
├── referencias/  scripts/  docs/    # Material y herramientas del marco
├── proposals/                       # Las corridas
│   ├── .current-run                 #   Puntero a la corrida activa
│   ├── registry.md                  #   Registro local
│   └── <run-id>/                    #   insumos/ artefactos/ grafos/ redaccion/
├── idea.md                          # Nota de la idea
├── DECISIONS.md                     # Decisiones del proyecto
├── journal/                         # Bitácora
├── README.md                        # README del proyecto
└── REQUIREMENTS.md  requirements.txt
```

El registro y el puntero aparecen con la primera corrida. Dentro de cada una hay
cuatro carpetas, y todas las rutas que usan los agentes se resuelven ahí:

| Carpeta | Contenido |
|---|---|
| `insumos/` | Lo que aportas: TDR, borradores, papers, ideas y evaluaciones |
| `artefactos/` | Lo que genera el pipeline y no es LaTeX |
| `grafos/` | Reportes y páginas de los grafos de conocimiento |
| `redaccion/` | El proyecto LaTeX, `main.pdf` y `main.docx` |

`proposals/` está en `.gitignore`: ninguna propuesta se versiona.

---

## 4. Manifiesto del kit

`scripts/kit-manifest.json` es la lista autoritativa de lo que se instala. Un
archivo que no esté en `kit_paths` no llega a ningún proyecto.

| Campo | Descripción |
|-------|-------------|
| `version` | Versión del marco, igual a la del paquete |
| `kit_paths` | Archivos que se instalan |
| `preserve_paths` | Rutas que `upgrade` nunca toca |
| `drop_zones` | Zonas de `insumos/`: `tdr`, `draft`, `background`, `doc-secciones`, `ideas`, `evaluaciones` |
| `vault_subdirs` | Carpetas de `artefactos/vault/`: `insumos`, `secciones` |

`init` y `upgrade` guardan la suma de cada archivo en `.morfeo/manifest.json`, y
`audit` la compara.

El paquete lleva su propia copia del kit en `src/morfeo/_kit/`. Quien modifica
el marco la regenera con `python3 scripts/build-kit.py`; con `--check`, el script
solo avisa si quedó desfasada.

---

## 5. Runtimes (`--tools`)

| Valor | Efecto |
|-------|--------|
| `claude` | Usa `.claude/`, que se copia siempre porque es la fuente de verdad |
| `opencode` | Genera `.opencode/` con `scripts/gen-opencode.py` |
| `pi` | Genera `.pi/` con `scripts/gen-pi.py` |
| `antigravity` | Genera `.agent/` con `scripts/gen-antigravity.py` |

```bash
morfeo init ~/propuestas/demo --tools claude            # solo Claude Code
morfeo init ~/propuestas/demo --tools claude,opencode   # Claude Code y OpenCode
```

---

## 6. Variables de entorno

| Variable | Uso |
|---|---|
| `MORFEO_KIT_ROOT` | Carpeta del kit cuando el paquete no trae la suya. `MARCO_KIT_ROOT` se acepta como nombre anterior |

Morfeo busca el kit primero dentro del paquete, luego en esa variable y por
último en el repositorio clonado. En una instalación normal no hace falta.

---

## 7. Recorrido completo

```bash
# 1. Crear el proyecto y abrir el tablero
morfeo init ~/propuestas/mi-propuesta --title "Título del proyecto"
cd ~/propuestas/mi-propuesta
morfeo ui

# 2. En otra terminal, abrir el asistente en la misma carpeta
claude          # también: opencode, pi o agy
```

Dentro del asistente:

```text
/propuesta-init <idea>     crea y activa proposals/<run-id>/
/propuesta-insumos         prepara las zonas de insumos/
/propuesta-analizar        clasifica los insumos y ajusta la guía al TDR
/propuesta-continuar       avanza una unidad; se repite hasta terminar
```

Y al final, desde la terminal:

```bash
morfeo compile             # PDF
morfeo compile --docx      # Word
morfeo export -o mi-propuesta.zip --format zip
```

La carpeta es portable: se puede copiar a otro computador y seguir desde el
mismo punto, sin reinstalar el kit ni corregir rutas.

---

## 8. Generadores de runtimes

`init` y `upgrade` los corren solos. A mano solo hacen falta después de editar
`.claude/`:

```bash
python3 scripts/gen-opencode.py       # escribe .opencode/
python3 scripts/gen-pi.py             # escribe .pi/
python3 scripts/gen-antigravity.py    # escribe .agent/
```

Con `--check` no escriben nada y avisan si la copia quedó desfasada; con
`--root <dir>` trabajan sobre otro proyecto.

| Código | Significado |
|--------|-------------|
| 0 | Sin novedades |
| 1 | Uso incorrecto |
| 2 | Falta la fuente o el archivo de reglas |
| 3 | La copia está desfasada (`--check`) |

---

## 9. Configuración y modelos

`.morfeo/config.json` guarda lo que se eligió al crear el proyecto:

```json
{
  "version": "x.y.z",
  "lang": "es",
  "preset": "claude",
  "tools": ["antigravity", "claude", "opencode", "pi"],
  "title": "Título del proyecto",
  "flujo": "base"
}
```

Un proyecto de tesis agrega `"modalidad"`. `version` es la versión con la que se
creó; la versión vigente está en `.morfeo/version`.

**Modelos.** Cada agente declara el suyo en la línea `model:` de
`.claude/agents/<agente>.md`, y la tabla está en el README. Claude Code usa esos
modelos y Pi usa los de `scripts/agent-models.json`. En OpenCode los elige
`--preset`, según el nivel que tenga el agente en Claude:

| Preset | Agentes `opus` | Agentes `sonnet` y `haiku` |
|---|---|---|
| `claude` | `openai/gpt-5.4` | `openai/gpt-5.4` |
| `gpt` | `openai/gpt-5.6-sol` | `openai/gpt-5.6-terra` |
| `opencode-go` | `opencode-go/glm-5.2` | `opencode-go/glm-5.2` |

`opencode models` muestra cuáles ofrece tu cuenta. Para cambiar de preset en un
proyecto creado, edita `preset` en `.morfeo/config.json` y corre `morfeo upgrade`.
Si editas `model:` a mano, corre el generador de tu runtime; `morfeo upgrade`
restaura el valor original.

---

## 10. Problemas frecuentes

| Mensaje o síntoma | Solución |
|---------|----------|
| `morfeo: command not found` | Instala el paquete con pipx, corre `pipx ensurepath` y abre otra terminal |
| `Directorio de destino no está vacío` | Usa una carpeta nueva, o `--force` si quieres conservar lo que hay |
| `ya es un proyecto Morfeo` | Usa `morfeo upgrade` |
| `El directorio no es un proyecto Morfeo válido` | Entra a la carpeta del proyecto o indica su ruta |
| `No hay una corrida activa para compilar` | Crea una con `/propuesta-init` o pasa `--run <id>` |
| `Se detectó drift respecto al manifiesto instalado` | Alguien editó archivos del marco; `morfeo upgrade` los restaura |
| «El CLI del tablero no está activado» | Pulsa «Activar CLI» o abre el enlace que imprimió `morfeo ui` (§2.6) |
| `DRIFT: ... unmapped pattern` en un generador | Agrega la regla que falta en `scripts/gen-<runtime>.rules.json` |

---

## 11. Herramientas de compilación

`redaccion/build.sh`, dentro de cada corrida:

```bash
cd proposals/<run-id>/redaccion
./build.sh              # PDF con latexmk
./build.sh --clean      # borra los auxiliares y recompila
./build.sh --clean-only # solo borra los auxiliares
./build.sh --manual     # pdflatex, bibtex y pdflatex dos veces
./build.sh --watch      # recompila con cada cambio
./build.sh --docx       # Word con Pandoc; acepta --csl <archivo>
```

| Script | Función |
|---|---|
| `redaccion/scripts/figura.py` | Dibuja, compila y audita un diagrama desde su spec JSON |
| `redaccion/scripts/prep_docx.py` | Prepara el LaTeX para Pandoc; lo llama `build.sh --docx` |
| `redaccion/scripts/anexos_a_pdf.sh` | Convierte a PDF los anexos administrativos |
| `scripts/convert_to_word.py` | Convierte la propuesta a DOCX fuera de una corrida |

`scripts/marco_cli.py` es la línea de comandos anterior a `morfeo`. Se conserva
para las pruebas del marco; los proyectos nuevos se crean con `morfeo init`.

---

## 12. Pruebas del marco

```bash
python3 -m unittest discover -s tests -p "test_*.py"   # Python
npm install && npm test                                # tablero
```

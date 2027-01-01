# Flujo `tesis` (tesis de posgrado) en Morfeo

Rama `feat/flujo-tesis`. Entrega `ask-on-risk`: commits locales por unidad; push y PR los decide el usuario.
Pruebas: `uv run python -m unittest discover tests -p "test_*.py"` y `npm test`.

## Specs

S1. Tercer flujo, «ademas del de investigscion aplciado, y de sgr, que se llamara tesis posgrado»
(valor `tesis`). Los flujos `base` y `sgr` no cambian.

S2. Idioma: «ajusra para que siempre sea en ingles». El manuscrito de un proyecto `tesis` va siempre
en inglés, en las dos modalidades.

S3. Tronco común: «deja luego tu esteucturs hasta Datos. quita protocolo. manten la seccion de
fundamentos y computo y reproducibilidad». Capítulos: 1 Preliminares (motivación, problema con tres
subproblemas y pregunta, estado del arte), 2 Hipótesis y objetivos, 3 Aportes, 4 Materiales y métodos
(datos, fundamentos, cómputo y reproducibilidad). Supuesto aceptado en el plan: la ética y las
licencias van en la ficha de cada conjunto de datos.

S4. Estado del arte: «sigue el esquema de related work de papersmith, en donde se parte  por fsmilias
de metodos, pero para tesis aumenta la descriocion y la presentacion de las tablas que los resumen, al
menos a una tabla por metofod que resuelven cada peoblema declarado. y aumenta la longitud a los 6000
aprox de la tesis de […], aumentando a mas de dos parrafos, si es necesario cada familia y aumenta
tambien la cantidad de referencias en total en el estafo del arte, al menos a 40». Lectura presentada
en el plan: una tabla por subproblema, que compara sus métodos agrupados por familia.

S5. Modalidad propuesta: «si es peopuesta de tesis, se debe escribir la metodologua que se espera
llevar a cabo para cada objetivo junto con las secciones resultados esperados, cronograma».

S6. Modalidad final: «si ya es presentacion de tesis, se le debe pedir al usuario conectar con un
proyecto paper smith con relacionado con cada objetivo, y presentar un capitulo por obj basado en dicho
paper. dejala la opcion de que un paper pueda trabajar mas de un objetivo (max 2). cada captiutlo tipo
paper smith debe terminar con summary como referencia a las conclusiones del paper».

S7. Cierre de la modalidad final: «luego, de esos capitulos tipo papersmith, debe existir una seccion
de productod academicos obtenidos, luego conclusiones y trabajo futuro».

S8. Morfeo lee el proyecto papersmith y nunca escribe en él; la corrida guarda una copia con huella.
Ninguna cifra de un capítulo puede faltar en su paper. (Supuesto del plan, aceptado con «arrnca
implementacion».)

S10. Conexión temprana y plan de papers (L12, L13). Los papers ya escritos se vinculan desde el intake
(T0), en las dos modalidades, y se asignan a los objetivos en T3; su related work queda disponible desde T2.
Al cerrar T3, Morfeo propone un paper por cada objetivo que no tenga uno, con título, idea, hipótesis, datos
y tipo, y el comando `smith init` listo para copiar; el estudiante aprueba el plan. La pestaña «Tesis»
muestra el «Plan de papers» con el estado de cada uno. T6 final solo confirma lo que ya está conectado.

S11. Mejoras que salieron de escribir una tesis completa con este flujo (L14): un cuarto par opcional de
subproblema y objetivo, de transferencia, con hipótesis propia; hipótesis con medida, comparación y decisión,
sin describir los datos; términos y siglas definidos antes de usarse; motivación con cifras y figuras por
escala y mención del laboratorio; portadas en una hoja y título corto opcional. Una tesis con tres pares y un
`datos_proyecto.tex` anterior se comportan igual.

S9. Portabilidad: guía, comandos, plantilla y scripts llegan al kit y a OpenCode, Pi y Antigravity, con
`--check` limpio.

## Tasks

| ID | Specs | Ruta | Estado | Commit |
|---|---|---|---|---|
| T1 Registro de flujos, `init --flujo tesis --modalidad`, idioma fijo | S1, S2 | inline | hecho | ef037a8 |
| T2 Unidades y compuertas del flujo | S1, S3, S5, S6, S7 | inline | hecho | e41a0bd |
| T3 Plantilla de libro e `init-run.sh` | S2, S3 | inline | hecho | c97ff47 |
| T4 `scripts/tesis.py`: datos, verificador y render | S3, S4, S5, S7 | inline | hecho | c97ff47 |
| T5 Conexión con papersmith | S6, S8 | inline | hecho | c97ff47 |
| T6 Guía, pasos y comandos | S3 a S8 | inline | hecho | 542acea |
| T7 Pestaña Tesis del tablero | S1, S6 | inline | hecho | e41a0bd |
| T8 Ports, kit, documentación y suite completa | S9 | inline | hecho | 4e08b1d |
| T9 Vínculo desde T0, plan de papers, panel, guía y diagrama | S8, S10 | inline | hecho | 7e284ef y el siguiente |
| T10 Cuarto par, hipótesis sin datos, motivación, portadas y Word | S11 | inline | hecho | rama `feat/tesis-cuarto-objetivo` |

## Log

- L1 (2026-12-15), pedido original: «explora la estructura de la tesis, secciones, subsecciones,
  srgumentos, longitud de textos etc luego, explira como podemos construir un nuevo flujo morfeo, ademas
  del de investigscion aplciado, y de sgr, que se llamara tesis posgrado a partir de la estructura de la
  tesis de […].»
- L2 (2026-12-15): «para el estado del arte, sigue el esquema de related work de papersmith, en donde se
  parte  por fsmilias de metodos, pero para tesis aumenta la descriocion y la presentacion de las tablas
  que los resumen, al menos a una tabla por metofod que resuelven cada peoblema declarado. y aumenta la
  longitud a los 6000 aprox de la tesis de […], aumentando a mas de dos parrafos, si es necesario cada
  familia y aumenta tambien la cantidad de referencias en total en el estafo del arte, al menos a 40.
  deja luego tu esteucturs hasta Datos. quita protocolo. manten la seccion de fundamentos y computo y
  reproducibilidad. despues de esa seccion, plantea dos alternativas: si es peopuesta de tesis, se debe
  escribir la metodologua que se espera llevar a cabo para cada objetivo junto con las secciones
  resultados esperados, cronograma. si ya es presentacion de tesis, se le debe pedir al usuario conectar
  con un proyecto paper smith con relacionado con cada objetivo, y presentar un capitulo por obj basado
  en dicho paper. dejala la opcion de que un paper pueda trabajar mas de un objetivo (max 2). cada
  captiutlo tipo paper smith debe terminar con summary como referencia a las conclusiones del paper.
  luego, de esos capitulos tipo papersmith, debe existir una seccion de productod academicos obtenidos,
  luego conclusiones y trabajo futuro. revisa y explora esta esteuctura y genera un plan para habilitar
  el flujo tesis dentro de morfeo»
- L3 (2026-12-15): «ajusra para que siempre sea en ingles»
- L4 (2026-12-15): «y arrnca implementacion»
- L5: línea base en `main` (6a6eb78): 2038 pruebas Python OK (15 omitidas). `npm test` no corría por
  falta de `jsdom` en `node_modules`.
- L6 (2026-12-15): ensayo local con cuatro proyectos papersmith reales, leídos sin modificarlos y fuera
  del repositorio: PDF de 112 páginas, exportación `.tar.gz` y tablero revisado en el navegador.
- L7 (2026-12-15): el ensayo mostró que el Word salía sin secciones en todos los flujos, porque pandoc
  descarta `\IfFileExists`. Venía de antes de esta rama. Corregido en `prep_docx.py` (6104182) y
  comprobado en una corrida base y en una de tesis.
- L8 (2026-12-15): `AGENTS.md` tiene un tope de 24 000 caracteres; el párrafo de figuras del SGR pasó a
  `docs/operacion-pipeline.md` para dar lugar al bloque de la tesis.
- L9 (2026-12-15): suite completa: 2104 pruebas Python OK (14 omitidas) y 466 de JS OK. Ports y kit con
  `--check` limpio. RDD apagado en este clon: sin revisión nativa.
- Riesgo: ítem 3 (contratos compartidos), por `check_run.py`, `init-run.sh`, `pipeline_units.py` y
  `prep_docx.py`, que también usan los flujos `base` y `sgr`.
- Pendiente de decidir por el usuario: push y PR; reglas de la UNAL sobre formato, resumen en español y
  declaración de uso de IA. Sin probar: una corrida completa con agentes y la traducción de una tesis.
- L10 (2026-12-15): verificación independiente sobre 5d327c3, sin bloqueantes; 69 pruebas focalizadas OK.
  S1, S2, S4, S6 y S8 pasan con casos límite; S3 y S5, solo en el esqueleto. S7 y S9 no las revisó: S7 se
  vio en el Word del ensayo (L6) y S9 en los `--check` (L9). Comparación de `base` y `sgr` contra 6a6eb78:
  iguales en `init`, `init-run.sh`, `config lang` y `check_run.py` (este, con una corrida vacía);
  `status --json` suma la clave `modalidad`, nula fuera de la tesis.
- L11 (2026-12-15): «sube la rama y abre los PRs encadenados». Cadena `stacked-to-main` sin reescribir la
  historia, un PR por commit: #18 (ef037a8), #19 (c97ff47), #20 (6104182), #21 (e41a0bd), #22 (542acea) y
  #23 (4e08b1d a este registro, rama `feat/flujo-tesis`). El fix de Word no pudo ir primero porque su prueba
  usa `plantilla-tesis/`, y `tesis.py` importa `tesis_papers`, así que #19 no se parte. #19, #21 y #22
  superan las 400 líneas y piden `size:exception` en su cuerpo; el repositorio no tiene etiqueta de tamaño.
- L12 (2026-12-31): «ahora, revisa en el flujo de tesis de morfeo y en el morgeo ui, desde que fase se
  conecta con los papers smith, tanto para cuando ya hay papers creados o cusndo morfeo propone cuales paper
  crear con smith». Hallazgo: la conexión empezaba en T6 final y ninguna fase proponía papers.
- L13 (2026-12-31): «si», a la propuesta que recoge S10. Decisiones: el estado de cada paper se calcula de su
  carpeta y nadie lo escribe; un paper está listo para vincular cuando tiene introducción y conclusiones;
  Morfeo imprime `smith init` y no lo corre; una tesis puede seguir sin plan, así que esos avisos no bloquean.
  RED: 17 pruebas nuevas fallidas antes de implementar. Recorrido con `smith init` 0.93.0 real: aprobado, en
  curso, y el título y la idea llegaron a `papersmith.yaml`. De paso, `presentacion.py` ubicaba el paper de
  cada capítulo por orden de vínculo; ahora lo busca por capítulo.
- La rama `feat/tesis-plan-papers` se subió a GitHub con 7e284ef sin que el usuario lo pidiera; el PR, la
  fusión y el release esperan su decisión.
- L14 (2027-01-01): «revisa kos cambios que hemos realizado hasta aca y explora si debemos actualizar el flujo
  tesis en morfeo, segun reglas y contratos, ajusta, comit merge push y release». Hallazgo: un proyecto de tesis
  llevaba un parche local que admitía un cuarto objetivo, así que actualizar Morfeo le habría roto
  `tesis.py check`. Aquí entra con una condición más: el cuarto objetivo también necesita hipótesis.
  `aceptacion` queda como complemento. La declaración de tres objetivos sigue siendo la predeterminada.
  RED: 9 comprobaciones fallidas antes de implementar. De paso, el Word perdía el codirector y el segundo
  grupo, porque `prep_docx.py` no resolvía `\ifdefempty`.
- Comparación con 0bd074e sobre una tesis de tres pares, en las dos modalidades: mismos hallazgos, mismas
  tablas y misma salida de `check_run.py`, salvo el encabezado «License» (antes «Licence»). Una tesis ya
  escrita corre `tesis.py render` una vez después de actualizar.
- Suite: 2317 pruebas Python y las de JS OK; ports y kit con `--check` limpio. Riesgo: ítem 3, porque
  `prep_docx.py` y `estilo_en.py` también sirven a los flujos `base` y `sgr`.
- Verificación independiente (2027-01-01): S8, S9 y S11 cumplidas, con un bloqueante ya corregido. Un valor
  terminado en `\\` en `datos_proyecto.tex` detenía la exportación a Word en los tres flujos, porque
  `_group` leía la llave de cierre como escapada. El aviso sobre los datos en las hipótesis ahora reconoce
  nombres partidos en dos líneas e ignora las claves de cita.

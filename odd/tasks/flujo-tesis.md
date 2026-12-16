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
aprox de la tesis de jenny, aumentando a mas de dos parrafos, si es necesario cada familia y aumenta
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

S9. Portabilidad: guía, comandos, plantilla y scripts llegan al kit y a OpenCode, Pi y Antigravity, con
`--check` limpio.

## Tasks

| ID | Specs | Ruta | Estado | Commit |
|---|---|---|---|---|
| T1 Registro de flujos, `init --flujo tesis --modalidad`, idioma fijo | S1, S2 | inline | pendiente | |
| T2 Unidades y compuertas del flujo | S1, S3, S5, S6, S7 | inline | pendiente | |
| T3 Plantilla de libro e `init-run.sh` | S2, S3 | inline | pendiente | |
| T4 `scripts/tesis.py`: datos, verificador y render | S3, S4, S5, S7 | inline | pendiente | |
| T5 Conexión con papersmith | S6, S8 | inline | pendiente | |
| T6 Guía, pasos y comandos | S3 a S8 | inline | pendiente | |
| T7 Pestaña Tesis del tablero | S1, S6 | inline | pendiente | |
| T8 Ports, kit, documentación y suite completa | S9 | inline | pendiente | |

## Log

- L1 (2026-12-15), pedido original: «explora la estructura de la tesis, secciones, subsecciones,
  srgumentos, longitud de textos etc luego, explira como podemos construir un nuevo flujo morfeo, ademas
  del de investigscion aplciado, y de sgr, que se llamara tesis posgrado a partir de la estructura de la
  tesis de jenny.»
- L2 (2026-12-15): «para el estado del arte, sigue el esquema de related work de papersmith, en donde se
  parte  por fsmilias de metodos, pero para tesis aumenta la descriocion y la presentacion de las tablas
  que los resumen, al menos a una tabla por metofod que resuelven cada peoblema declarado. y aumenta la
  longitud a los 6000 aprox de la tesis de jenny, aumentando a mas de dos parrafos, si es necesario cada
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

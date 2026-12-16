# Bucle de figuras (canónico)

Fragmento de la sección `## Bucle de figuras (canónico)` de
`.opencode/commands/propuesta.md`, con la misma autoridad.

**Un solo procedimiento**, referenciado por las Fases 1 (árbol de problemas),
2 (mapa de estado del arte) y 5.5 (diagrama metodológico). No lo reimplementes
en cada fase.

La geometría de las tres figuras es **determinista**: no la dibuja un modelo.
`scripts/render_tikz.py` construye `diag_<name>.tex` desde una spec JSON
compacta (anchos que caben el token más largo, columnas equiespaciadas, anclas
reales en cada extremo, paleta y tamaños canónicos), `compile_tikz.py` lo
compila a PNG + SVG + preview, y `audit_tikz.py` responde los criterios
mecánicos. Medido en la corrida `2026-09-tept-depresion-ia-portable`: el bucle
anterior costaba **~28,8 min por figura** (tres despachos y tres fallos de
`disenador-tikz` sin reporte) y este cuesta **menos de 1 s** en el caso limpio y
~2,5 s en el peor caso de autofix.

```
1. Task -> disenador-tikz
   escribe `redaccion/specs/<name>.spec.json` (NO escribe LaTeX).
   Inyecta inline el contenido autorizado: `artefactos/arboles/arbol_problemas.md`
   (Fase 1b) para el
   árbol, el bloque comentado al final de 04_estado_arte.tex para el mapa, y
   §10 para el metodológico.

2. DISPATCHER (inline, determinista -- nunca delegado):
   python3 scripts/figura.py <name> --spec specs/<name>.spec.json
   Salida: `FIGURA PASS: <name> (<t>s, <k> compilacion(es), presupuesto 180s OK)`
   o `FIGURA FAIL` + la lista de chequeos fallidos.

3. Segun la salida de figura.py:
   - `FIGURA PASS`                          -> continua al paso 4.
   - `spec invalida: ...`                   -> Task -> tikz-optimizer con el mensaje verbatim
   - `FIGURA FAIL` con fallo de auditoria   -> Task -> tikz-optimizer
   - `autofix no convergio` / `COMPILE FAILED` -> Task -> tikz-optimizer con el
     log `redaccion/sections/figuras/log_<name>.txt`
   Cualquier re-despacho a `tikz-optimizer` cuenta como un intento mas
   (paso 5) y vuelve al paso 2.

4. Contador de intentos: POR DIAGRAMA y POR CORRIDA (nunca global, nunca
   persiste entre corridas). Cuenta SOLO fallos deterministas (spec invalida,
   autofix que no converge, compile, auditoria): son los unicos que el
   dispatcher puede resolver sin criterio humano. El despacho inicial de
   `disenador-tikz` es el intento 1; cada re-despacho a `tikz-optimizer` suma
   uno mas. Tope = 4 intentos por diagrama (1 inicial + 3 remediaciones). Al
   llegar al 4.o fallo el dispatcher DETIENE el bucle -- no despacha un 5.o
   intento -- y escala al usuario con: (1) nombre del diagrama y su fase/§,
   (2) intentos usados vs. tope ("4/4 intentos"), (3) el mensaje de
   `figura.py` verbatim, (4) pedido explicito de guia al usuario. Nunca
   reintenta en silencio mas alla del tope ni abandona en silencio; no avanza a
   la siguiente fase sin la guia del usuario.

5. Task -> revisor-figuras (UNA sola vez por figura, FUERA del bucle)
   El bucle cierra con el PASS determinista del paso 3; recien ahi se pide el
   veredicto visual. Es la unica llamada a modelo de todo el bucle de figuras y
   esta acotada a proposito:

   - Una llamada por figura. Nunca se re-despacha dentro del bucle, asi que no
     se multiplica por los intentos. La version anterior lo metia dentro: hasta
     4 llamadas visuales por diagrama, y una de ellas midio 4,2 min
     (`artefactos/pipeline/30-fase2.md`, despacho #7).
   - Inyecta el reporte de auditoria completo (los chequeos mecanicos ya
     resueltos) y la RUTA EXACTA del unico archivo a leer:
     `redaccion/sections/figuras/fig_<name>-preview.png`. El preview esta
     limitado a 1400 px de lado mayor justamente para acotar la entrada.
   - Pidele SOLO los 4 criterios visuales. Los criterios mecanicos ya estan
     resueltos y no se re-evaluan.
   - PASS -> el diagrama esta listo.
   - FAIL -> NO reabre el bucle ni suma intentos. Corre UNA remediacion
     acotada: Task -> tikz-optimizer con las `CORRECCIONES` verbatim, un
     re-render y una re-verdicto. Si esa segunda verdicto tambien es FAIL, el
     dispatcher se detiene y escala al usuario. Nunca hay una tercera.
   - Si la Task vuelve sin reporte o supera 240 s de reloj, NO la re-despaches:
     registra el PASS determinista, deja el veredicto visual como
     `no obtenido` en el evento de la fase y dilo explicitamente al usuario.
     El estado por defecto ante un fallo del revisor visual es "no verificado",
     nunca "verificado".

   Regla de presupuesto: el presupuesto de 180 s de `figura.py` cubre el bucle
   DETERMINISTA. El veredicto visual se mide aparte (bloque `<usage>` del
   despacho, columna `Duracion` del `## Desglose por despacho`) y, sumado al
   determinista, no debe superar 240 s por figura. Un diagrama que lo exceda se
   reporta como degradado en el evento de la fase.
```

Presupuesto de reloj: `figura.py` sale con codigo distinto de cero si el bucle
completo supera `--budget-s` (180 s por defecto). Un diagrama que exceda los 3
minutos es un fallo del pipeline, no un caso a tolerar.

### Tamano de pagina de las figuras

`figura.py` **reporta siempre** el tamano fisico de la figura en cm (el raster de
200 DPI son 78,74 px/cm) y solo lo **exige** con `--page-fit WxH`. La plantilla
A4 de `main.tex` usa `margin=2.4cm`, asi que el presupuesto real de una figura
que deba entrar a tamano natural es `--page-fit 16.2x24`.

Regla: un diagrama entra a **tamano natural** o la corrida lo justifica por
escrito. Escalar con `\resizebox` no es gratis: en la corrida
`2026-09-tept-depresion-ia-portable` el mapa de 25 papers media 17,0 x 31,3 cm y
`main.tex` lo imprimia al ~74 %, de modo que los tamanos auditados se veian a
~9 pt reales.

Cuando un diagrama **no cabe** y no puede caber sin recortar contenido, la
salida es **partirlo en dos figuras** con nombres `<base>_a`, `<base>_b`, cada
una con su propia spec y su propia entrada en `main.tex`. Es lo que se hizo con
el mapa de estado del arte: 5 clusters x 5 papers son ~28,5 cm de alto a
cualquier tamano legible, asi que se entrego como `estado_arte_a` (grupos 1-3,
15,5 x 12,6 cm) y `estado_arte_b` (grupos 4-5 + cierre, 9,5 x 15,6 cm). El
dispatcher debe (a) partir el bloque de contenido autorizado entre las dos
specs, (b) correr el bucle de figuras una vez por cada una, y (c) pedir al
ensamblador de `main.tex` las dos entradas `\begin{figure}` con dos captions y
dos `\label`, y actualizar en §4 la referencia cruzada a ambas.

Nota de artefactos: `specs/<name>.spec.json` es la **unica fuente autoral** del
diagrama; `sections/diag_<name>.tex` es salida generada y **nunca se edita a
mano** (el siguiente render la sobrescribe). `specs/<name>.overrides.json`
guarda los anchos que el autofix determinista midio; si un nodo se acorta, la
entrada obsoleta debe borrarse para que el render vuelva a medir.

---
name: fundamentos-tesis
description: "\"Trigger: escribir los fundamentos (§4.2) o los capítulos de papers (§5F) de una tesis. Contrato de notación común, fundamentos por partes con ficha y diagrama de cada método, y adaptación de cada paper sin mover una cifra.\""
---

**Scope.** Trigger: fase T5 (fundamentos) y T7 final (capítulos) del flujo `tesis`, o cualquier momento en que un paper propio entra a la tesis como capítulo. Fija una notación común, escribe los fundamentos por partes y adapta los papers a esa notación. El texto del manuscrito va en inglés con `estilo-natural-en`.

# Fundamentos y capítulos de una tesis

Varios papers escritos por separado usan letras distintas para lo mismo y la misma
letra para cosas distintas. Unidos sin más, se leen como artículos grapados. Esta
skill ordena el trabajo para que el lector encuentre cada símbolo y cada método
definido una vez, antes de necesitarlo, y para que los capítulos remitan a esa
definición.

## 1. Inventario y contrato de notación

Antes de escribir una línea:

1. Un inventario por paper, `artefactos/notacion/inventario-pN.md`: cada símbolo con
   su significado, su unidad y la ecuación donde aparece; los métodos que usa; los
   términos propios; y las definiciones que da por sabidas.
2. Un solo contrato, `artefactos/notacion/contrato.md`, con:
   - la tabla de símbolos reservados: símbolo, significado, unidad. Una letra tiene un
     significado en toda la tesis;
   - los renombres de cada paper (`\varphi_j \to \phi_j`);
   - los nombres: una forma para cada componente, conjunto de datos y métrica;
   - las etiquetas: cada `\label{}` con la parte o el capítulo que la define;
   - las prohibiciones del usuario (nombres que no deben salir, documentos privados).
3. El usuario ve la tabla de símbolos y los renombres antes de que se reescriba un
   capítulo.

Lo que no está en el contrato es local: se define en la frase de su ecuación y no
reutiliza una letra reservada.

## 2. Fundamentos por partes

Una parte por tema en `artefactos/fundamentos/fN_nombre.tex`, con sus referencias en
`fN.bib`. La primera (`f0_notation.tex`) abre la sección, trae la tabla de símbolos y
la de definiciones. `python3 scripts/tesis_fundamentos.py <RUN_ROOT>` arma
`58_foundations.tex` y suma las referencias a `refs.bib`. La sección armada no se
edita: se edita su parte. Con partes, dos agentes pueden escribir a la vez sin tocar
el mismo archivo.

Qué temas entran: los del dominio que la pregunta necesita, cada método que un
capítulo prueba o usa de referencia, las explicaciones y la incertidumbre que
reporta, y la teoría que da nombre a un aporte. Una tabla final dice qué objetivo
usa cada método. Un tema que ningún capítulo usa no entra.

### Ficha de cada método

En prosa continua, en este orden:

1. la idea en palabras llanas y qué problema resuelve;
2. la función de representación o mapeo: qué entra, qué sale y en qué espacio;
3. el problema de optimización con su función de costo, y qué se estima;
4. lo que se fija de antemano y por qué;
5. fortaleza y límite para los datos de esta tesis;
6. un diagrama o una gráfica que enseñe el mecanismo, con su lectura en el texto.

La teoría abstracta se explica primero con un caso pequeño y conocido (una masa y un
resorte antes de un hamiltoniano económico) y después con el caso de la tesis: qué se
mide, qué se calcula y qué no se puede concluir.

### Diagramas y gráficas

- Esquemas en TikZ con `\begin{tikzpicture}[fnd]` y los estilos de
  `redaccion/estilo_diagramas.tex`; ancho máximo 15.5 cm, nada por debajo de
  `\scriptsize`.
- Curvas y mapas desde un script en `artefactos/fundamentos/`, con semilla, que
  guarda en `redaccion/figuras/fundamentos/`. Si los valores son inventados, el
  caption dice *simulated* o *illustrative*.
- Cada figura se compila y se mira como imagen antes de darla por buena: textos
  encima de líneas, flechas que cruzan cajas, leyendas tapadas.
- Una comparación de herramientas o modelos lleva la fuente y la fecha de cada dato;
  lo que solo afirma su fabricante se dice así.

### Conceptos del dominio, vistos en los datos

Una definición del dominio (tendencia, estación, persistencia, brecha, incidencia) se
entiende mejor sobre una serie, una imagen o un caso reales de la tesis que sobre una
curva inventada.

1. De cada ecuación del dominio, decidí si tiene algo que se pueda ver. Las que sí, van en
   una figura que las muestra en los datos de la tesis: la serie y sus partes, el cambio y
   su división en márgenes, dos casos que se comportan distinto.
2. La figura lleva los símbolos de las ecuaciones y el texto la lee: qué se ve, en qué
   fecha o lugar y qué símbolo lo mide.
3. Toda cifra leída en la figura se calcula en su script y se guarda junto a él. El caption
   dice fuente, periodo y unidad.
4. Solo se ilustra con datos que su licencia deja mostrar.

### Costos, medidas y pruebas estadísticas

Los fundamentos explican cada función de costo, medida de desempeño y prueba estadística
que usa algún capítulo, no solo los métodos. Por cada una:

- la ecuación con la notación del contrato y la idea en palabras llanas;
- qué favorece o castiga, y qué estima (la absoluta, la mediana; la cuadrática, la media);
- cuándo conviene, cuándo engaña y qué supone de los datos: unidades independientes,
  tamaño de muestra, diferencias casi normales;
- para qué se usa en la tesis y en qué capítulo.

Una tabla por grupo (costos, medidas, pruebas) reúne nombre, qué responde, cuándo conviene
y su uso. El texto razona y la tabla resume: no se copian. Antes de la primera prueba se
dice cuál es la unidad que se compara y por qué. Una prueba que solo se cita como usual en
el campo se marca *reference only*. `tesis.py check` avisa con `tesis-medida-sin-fundamento`
cuando un capítulo usa una que no está.

## 3. De paper a capítulo

El paper es la fuente y no se escribe en él.

1. Cambiá la notación con la tabla de renombres, ecuación por ecuación.
2. Reemplazá cada definición que ya está en §4 por una remisión y dejá solo lo que el
   capítulo decide distinto: particiones, umbrales, tamaños.
3. Reescribí la prosa para la tesis: la pregunta del capítulo, el empalme con el
   anterior y qué dice el resultado sobre su hipótesis. Ni frases copiadas del
   artículo ni giros de revista (*this paper*, *the manuscript includes*).
4. Ninguna cifra cambia, se redondea ni aparece si no está en el paper. Comprobá de a
   una las del abstract, los aportes y el cierre: el modelo al que pertenece, el
   horizonte, la muestra y el intervalo.
5. El veredicto de cada hipótesis sale de su regla de decisión. Si los datos no
   alcanzan, el veredicto es *undecided* y se escribe así.
6. El estado del arte del paper alimenta §1.3 y no se repite en el capítulo.
7. En la modalidad propuesta, lo que falta se cuenta una vez, en la metodología
   (§5P); el cierre del capítulo remite allí.
8. La prosa del capítulo es texto corrido, sin títulos dentro de los párrafos, también en
   la discusión y las limitaciones (skill `lectura-tesis`).
9. Un título de más de 60 caracteres lleva `\chaptermark{título corto}` después de su
   etiqueta.

## 4. Cierre

1. `python3 scripts/tesis.py check <RUN_ROOT>`: etiquetas repetidas, fundamentos sin
   armar, cifras ajenas, encabezados largos, medidas sin explicar y avisos de lectura.
2. `python3 scripts/estilo_en.py consistency <RUN_ROOT>`: términos y siglas antes de
   definirse, en el orden del libro.
3. Después de `grant-flow-auditor`, `python3 scripts/estilo_en.py verify <antes>
   <después>`.
4. Páginas del PDF vistas como imagen, sobre todo aperturas de capítulo, encabezados
   y figuras.

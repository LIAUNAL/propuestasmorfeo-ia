---
name: lectura-tesis
description: "\"Trigger: un capítulo, la discusión o las limitaciones de una tesis tienen títulos dentro de los párrafos, subsecciones muy cortas o saltos entre textos unidos. Contrato de texto corrido y de encabezados, con comparación antes y después.\""
---

**Scope.** Trigger: fases T7, T8 y T10 del flujo `tesis`, o cualquier momento en que se unan, muevan o acorten apartados de la tesis. Fija cuántos encabezados lleva el texto, cómo se escriben la discusión y las limitaciones y cómo se comprueba que una reorganización no perdió nada. El estilo de cada oración es de `estilo-natural-en`; la repetición, de `depuracion-redundancias-en`.

# Cómo se lee una tesis

Una tesis armada desde papers, fichas y respuestas a jurados tiende a quedar partida: una
subsección por idea, un título en cursiva al comienzo de cada párrafo y listas donde iba
un argumento. El lector recibe los datos y tiene que poner él las relaciones. Este
contrato le devuelve al texto esas relaciones.

## 1. Encabezados

1. Un encabezado anuncia un tema que ocupa varios párrafos. Un apartado de menos de unas
   90 palabras, sin tabla, figura ni ecuación, se une con el vecino que continúa su idea.
2. Dos encabezados no van seguidos. Entre el de un bloque y el primero de sus partes hay al
   menos una oración que dice la idea que las reúne. No sirve un índice en prosa (*this
   section first presents..., then...*).
3. El título del apartado unido nombra lo que reúne, no la suma de los dos anteriores
   («What Carries the Forecast, and the Seasonal Levels»). Todos los títulos usan la misma
   capitalización.
4. Al quitar un encabezado, su `\label{}` queda al inicio del primer párrafo que era suyo;
   así `\cref` da el número del apartado que lo absorbió. Después se buscan las remisiones
   que ahora apuntan a su propio apartado y las que repiten un número.
5. No se quitan los encabezados que pide la guía: uno por subproblema, `Research Question`,
   uno por familia del estado del arte, uno por conjunto de datos, los objetivos y el
   `Summary` de cada capítulo.

## 2. Unir dos textos

1. Leé el final del primero y el comienzo del segundo como un solo párrafo. El empalme
   retoma algo que el lector acaba de leer (*Apart from these groups, the season enters
   through...*) y nombra la relación.
2. Un conector afirma algo. *Therefore* exige que lo anterior sea la causa; *instead*, que
   una cosa reemplace a la otra; *then*, que haya ocurrido después; *second*, que haya
   existido un primero. Comprobá la relación en la fuente; si no existe, quitá el conector.
3. Lo que el primer texto ya dijo no se repite en el segundo. Una definición se deja donde
   se usa por primera vez.
4. Ninguna oración se escribe solo para anunciar la siguiente.

## 3. Texto corrido en capítulos, discusión y limitaciones

Rige desde la metodología (o el primer capítulo de un paper) hasta las conclusiones.

1. Ningún párrafo abre con un título: ni `\paragraph{}`, ni `\textbf{Scope.}`, ni
   `\emph{Use in practice.}`, ni una lista `description`. Abre con la afirmación.
2. Los pasos de un método y las actividades de un plan se cuentan en orden y con su código
   entre paréntesis (*Construction follows (E4.2)*). Las enumeraciones que son datos
   (variables, productos, criterios de aceptación) pueden seguir en tabla o lista.
3. **Discusión.** Qué dice el resultado sobre la hipótesis y con qué margen; cómo se compara
   con los trabajos citados y por qué coincide o difiere; qué explica lo que no se
   esperaba; qué puede hacer con eso quien lo use. Cada párrafo responde a la pregunta que
   dejó el anterior.
4. **Limitaciones.** Un solo hilo: primero el límite que más cambia la conclusión. De cada
   uno se dice de dónde viene, hacia dónde puede mover el resultado y qué lo resolvería. Si
   se cuentan (*First... Finally*), la cuenta coincide con los que hay. Una limitación no
   desmiente un aporte: lo acota, y se dice una vez.

## 4. Procedimiento

1. Copiá `redaccion/sections/` a una carpeta fuera de la corrida (`mktemp -d`).
2. `python3 scripts/tesis.py check <RUN_ROOT>`. Los avisos `tesis-apartado-corto`,
   `tesis-encabezados-seguidos`, `tesis-titulo-en-parrafo` y `tesis-remision-propia` son la
   lista de trabajo. Son avisos: un apartado corto con razón se queda y se anota.
3. Listá qué se une con qué y el título nuevo antes de editar. Si hay fundamentos por
   partes, se edita `artefactos/fundamentos/fN_*.tex` y se arma de nuevo.
4. Editá, y leé cada empalme con los dos párrafos que lo rodean.
5. `python3 scripts/tesis.py comparar <RUN_ROOT> <copia>`: ninguna cifra, cita ni etiqueta
   perdida. Una pérdida a propósito (una oración repetida que se quitó) se explica.
6. Compilá y mirá las páginas: unir apartados mueve figuras y puede dejar dos líneas solas
   al final de un capítulo.

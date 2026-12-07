# ¿Qué cambió de la primera a la segunda entrega? ¿Por qué un módulo aparte?

## Resumen en una frase

**El problema y los algoritmos son los mismos; lo que cambió fue la forma de los datos.** El código de la primera entrega está escrito para una fórmula concreta de utilidad y de cobertura, y los archivos nuevos traen otras.

## La diferencia, campo por campo

| | Primera entrega (`entrada_G2_red_15_nodos.json`) | Segunda entrega (`data-segunda-entrega/g2/*.json`) |
|---|---|---|
| Utilidad del ruido | una **fórmula**: u_i(x) = a_i·ln(1 + x); el archivo trae solo `coeficiente_utilidad` = a_i | una **tabla**: `utilidad` = [u(0), u(1), u(2), …]; cada nodo tiene la suya |
| Utilidad conjunta f | **cobertura probabilística**: f(S) = Σ_j a_j·[1 − Π(1 − w_ij)], con pesos w entre 0 y 1 | **contar**: f(A) = número de elementos distintos de la unión de `cubre` |
| Selección | cupo k **y** límite de costo L a la vez | V1: solo presupuesto W; V2: solo cupo k |
| Fallas en las rondas | aleatorias, con probabilidad q | **fijadas** en el archivo (`fallas.por_ronda`) |
| Políticas de gasto | `concentrado` = gastar todo lo restante; `uniforme` = ⌈restante/(T − t + 1)⌉ | las de la guía: uniforme = ⌊B/T⌋; concentrado ∝ T − t + 1; lo no gastado pasa a la siguiente ronda |
| Grafo de la variante 3 | vecinos = pares con w_ij > 0; h(x) = ln(1 + x) | aristas explícitas (`grafo`); h viene como tabla |

Al pasarle un archivo nuevo, el programa viejo pedía `coeficiente_utilidad`, `costo_participacion` y el `grafo` con `peso_influencia`, que no existen en ese formato, y respondía "entrada inválida".

## ¿Por qué no se adaptó el código viejo?

1. **Para no romper lo que ya se entregó y calificó.** La guía exige que "la solución base de la primera entrega siga corriendo". Las 729 pruebas y las cifras del informe dependen de `allocate.py`, `select.py` y `rounds.py` tal como están. Cambiarlos la noche anterior era arriesgarlo todo.
2. **Las funciones viejas están ligadas a la fórmula.** Por ejemplo, `allocate.asignar(a, topes, B)` recibe los coeficientes a_i y calcula ln(1 + x) por dentro. No sirve para una tabla sin reescribirla.
3. **Las políticas de rondas que pide la guía son otras.** Si se cambiaban en `rounds.py`, cambiaban los resultados de la primera entrega.

## ¿Entonces la teoría también es otra? No.

- **Contar elementos es un caso particular** de la cobertura con pesos: todos los a_j valen 1 y cada w_ij vale 1 si el nodo cubre el elemento y 0 si no. Por eso siguen valiendo la NP-dureza, la garantía 1 − 1/e del voraz y la ½(1 − 1/e) de Khuller, Moss y Naor.
- **Una tabla con ganancias que no crecen** (cóncava) cumple lo mismo que a·ln(1 + x) en el teorema del voraz de la Parte 1: lo único que usa la demostración es que cada unidad extra rinde igual o menos que la anterior. El programa revisa que las tablas sean cóncavas y lo reporta.
- **Los algoritmos son los mismos:** voraz con montículo para el reparto, voraz de cobertura para la selección, voraz por razón más el mejor individual para los costos, y búsqueda local desde dos arranques para la competencia.

**Cómo decirlo en la sustentación:** "Mantuvimos el modelo y los algoritmos. Agregamos un lector para el formato nuevo de datos (tablas y conjuntos) en un módulo aparte, para no tocar la solución base, que sigue corriendo con las mismas cifras."

# Guía de sustentación — segunda entrega (G2 · Red)

> Para leer esta noche y tener a mano mañana a las 8 a. m. sin IA.
> Todas las cifras salen de ejecutar el código (semilla 20261105). Si un número no coincide, gana lo que imprima el programa.

---

## 0. Cómo será mañana

1. **Etapa grupal:** la profesora o el monitor pasan sus datos. Hay que ejecutar el código y enviar los logs y los resultados.
2. **Etapa individual:** piden un cambio concreto en la solución y hay que hacerlo en vivo.

La entrega (código documentado, historial de ejecución con los datos de prueba y README) va **antes de las 8 a. m.**

### 0.1 Comandos de la etapa grupal (copiar y pegar)

Desde la carpeta del proyecto, en PowerShell:

```
.venv\Scripts\activate
python -m ada_g2 segunda --input RUTA\AL\ARCHIVO.json --out results\sustentacion
```

- Si el archivo trae el **formato nuevo** (`cubre`, tabla `utilidad`, `costo_participacion`, `fallas`), usa **`segunda`**.
- Si trae el **formato de la primera entrega** (`coeficiente_utilidad` en cada nodo y `grafo` con `peso_influencia`), usa **`run`**:
  `python -m ada_g2 run --input RUTA\AL\ARCHIVO.json --out results\sustentacion`
- Si no sabes cuál es: prueba `segunda`. Si responde "falta el campo…", prueba `run`.

**Qué enviar:** la carpeta `results\sustentacion\segunda_<nombre>\` completa:

| Archivo | Qué contiene |
|---|---|
| `log.txt` | lo mismo que salió en pantalla: resultado de cada variante y la línea "TODO CUMPLE" |
| `resultado.json` | todas las cifras: conjuntos, repartos, utilidades, óptimo de referencia |
| `traza.md` | cada elección de cada algoritmo, paso a paso |
| `tiempo.csv` | mediana del tiempo de cada fase (5 repeticiones más 1 de calentamiento) |

Código de salida: **0** = todo cumple, **2** = archivo mal formado (el mensaje dice qué campo falta), **3** = falló una comprobación.

Si el entorno virtual no existe en el PC de la sustentación:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

### 0.2 Por si preguntan por el "contraejemplo de (A1, B1)"

Ese caso es del **G1 (Oráculo)**: búsqueda local por coordenadas sobre ranuras A, B, … No es de nuestro grupo. **Nuestro control es el de la variante 3: dos nodos con u_A = (0, 6, 7) y u_B = (0, 5, 9)**, y está reproducido.

---

## 1. Qué cambió con respecto a la primera entrega (en una frase cada cosa)

- La profesora usa ahora un **formato de datos más simple**: la utilidad de cada nodo es una **tabla** (u(0), u(1), …) en lugar de a·ln(1+x), y f(A) es **cuántos elementos distintos cubren los nodos de A** (en vez de la cobertura con probabilidades).
- Para leer ese formato hice un **módulo nuevo**: `src/ada_g2/segunda.py`, con el subcomando `segunda`.
- **La solución de la primera entrega no se tocó**: `python -m ada_g2 run …` da las mismas cifras de siempre (Σf = 436.7386, Σu = 262.7387).
- La teoría no cambia: contar elementos es un caso particular de la cobertura con pesos (todos los pesos valen 1 y cada w vale 0 o 1), y una tabla con ganancias que no crecen se comporta como a·ln(1+x).

---

## 2. Las tres variantes, explicadas en llano

### Variante 1 — Costos de participación distintos

**Problema.** Cada nodo cuesta c_i y cubre algunos elementos. Hay presupuesto W. Se quieren cubrir la mayor cantidad posible de elementos distintos sin pasarse de W. Es NP-difícil (es Cobertura Máxima con presupuesto).

**Algoritmo** (Khuller, Moss y Naor, 1999): se calculan dos soluciones y se entrega la mejor.
1. **Voraz por razón:** en cada paso se mira a los nodos que **todavía caben** y que **aportan algo nuevo**, y se elige el de mayor *elementos nuevos / costo*. Los de costo 0 van primero. Se para cuando ningún nodo útil cabe.
2. **Mejor nodo individual:** el nodo solo que más cubre y cabe.

**¿Por qué hacen falta los dos?** El voraz por razón solo puede fallar feo. Ejemplo: un nodo barato que cubre 1 elemento (razón alta) gasta el presupuesto y deja por fuera a un nodo caro que cubre 100. El mejor individual tapa justo ese caso.

**Garantía:** el resultado vale al menos **½·(1 − 1/e) ≈ 0.316** del óptimo.

**T(n) = O(N²·τ):** hay a lo sumo N pasos; en cada uno se recalcula para ≤ N nodos cuántos elementos nuevos aportan, y eso cuesta O(τ), donde τ es el tamaño máximo de `cubre`.

**Con los datos de la profesora** (`variante_1.json`, W = 12): el voraz elige N01, N08, N05 y N02, con f = 12 y costo 12. El mejor individual es N05, con f = 4. Gana el voraz. La fuerza bruta (2¹⁰ = 1024 subconjuntos) confirma que 12 es el óptimo.

### Variante 2 — T rondas con fallas

**Problema.** Hay T rondas. En cada ronda algunos nodos fallan (en el archivo vienen fijados en `fallas.por_ronda`). Hay que elegir hasta k participantes y repartirles el presupuesto de ruido de esa ronda. Cada nodo tiene un tope **total** r_i para todas las rondas.

**En cada ronda t:**
1. Se quitan los que fallan y los que ya gastaron todo su tope.
2. **Selección:** voraz de cobertura, hasta k nodos, siempre el que más elementos nuevos cubre.
3. **Reparto:** el cupo de la ronda se reparte **solo entre los elegidos**, unidad por unidad, siempre al de mayor ganancia u(x+1) − u(x). Se usa un montículo.
4. **Lo que no se gasta pasa a la ronda siguiente.**

**Las dos políticas de cupo** (las de la guía):
- **Uniforme:** ⌊B/T⌋ por ronda.
- **Concentrado al inicio:** proporcional a T − t + 1. Con T = 3, los pesos son 3, 2 y 1.
- Supuesto nuestro (S2-1): **la última ronda se lleva el residuo del redondeo**, para que todo B quede disponible.
  Con B = 15 y T = 3: uniforme da 5, 5, 5; concentrado da 7, 5, 3.

**T(n) = O(T·(N·k·τ + N + B·log N)):** por ronda, la selección son k pasos, cada uno revisa N nodos con un costo O(τ); armar el montículo cuesta O(N); cada unidad repartida cuesta O(log N) y en total hay a lo sumo B unidades.

**Con los datos de la profesora** (`variante_2.json`, T = 3, k = 4, B = 15):

| Ronda | Fallan | Elegidos | Uniforme: cupo / gastado / pasa / u | Concentrado: cupo / gastado / pasa / u |
|---|---|---|---|---|
| 1 | N09, N10 | N01–N04 | 5 / 4 / 1 / 30 | 7 / 4 / 3 / 30 |
| 2 | N01–N04, N10 | N05–N08 | 6 / 6 / 0 / 143 | 8 / 8 / 0 / 178 |
| 3 | N01–N04 | N10, N05, N06, N07 | 5 / 5 / 0 / 171 | 3 / 3 / 0 / 118 |
| **Total** | | | **344** | **326** |

**Lectura:** en la ronda 1 los elegidos solo pueden recibir 1 unidad cada uno (4 en total), así que sobra cupo con las dos políticas, como anuncia el LEEME. **La uniforme gana** porque guarda presupuesto para la ronda 3, cuando vuelve N10, que es el nodo que más rinde (50, 40, 28). La concentrada gastó mucho en la ronda 2 con nodos peores. **Ninguna política es siempre mejor**: depende de cuándo aparecen los nodos buenos.

### Variante 3 — Nodos unidos por un grafo

**Caso aditivo.** La utilidad de i es u_i(x_i) + γ·Σ_{j vecino de i} h(x_j). Si se reordena la suma por nodo, cada x_j aparece una vez en su propia u_j y una vez por cada vecino (grado(j) veces) en h:

  U(x) = Σ_j [ u_j(x_j) + γ·grado(j)·h(x_j) ]

Cada sumando depende de **un solo nodo** y es cóncavo (suma de cóncavas con coeficientes ≥ 0). Por lo tanto **el voraz de la Parte 1 sigue siendo óptimo**: basta con aplicarlo a la tabla "agrupada" w_j(x) = u_j(x) + γ·grado(j)·h(x).
T(n) = O(N + m + B·log N): calcular los grados cuesta O(N + m) y el voraz con montículo, O(N + B log N).
Datos de la profesora (B = 8, γ = 1): **U = 118**, igual al óptimo que da la programación dinámica.

**Caso competencia.** La utilidad de i es u_i(x_i)·(1 − (γ/B)·Σ_{j vecino} x_j): lo que reciben tus vecinos **te quita** utilidad. Ya no es separable y el voraz puede fallar.

**Control de la guía** (dos nodos unidos, γ = 1, B = 2, u_A = (0, 6, 7), u_B = (0, 5, 9)):
- Voraz: la primera unidad va a A (6 > 5). Para la segunda, dársela a A da 7; dársela a B da (1, 1) = 6·½ + 5·½ = 5.5. Elige A: **(2, 0), U = 7**.
- Óptimo: **(0, 2), U = 9**.
- **Heurística H:** búsqueda local (agregar, quitar o **pasar** una unidad de un nodo a otro) desde dos arranques: el voraz sin competencia, que da (1, 1), y el voraz real, que da (2, 0). Desde (1, 1), pasar la unidad de A a B da (0, 2) = 9. **H llega a 9.**

Datos de la profesora (B = 2, γ = 1): el voraz da {N10: 2}, U = 16; **H da {N09: 2}, U = 18 = óptimo por enumeración.** N09 y N10 son vecinos, así que darle a los dos se castiga; conviene concentrar en N09, que rinde 18 con dos unidades.

T(n) de H en mi código: voraz O(B·(N + m)); búsqueda local O(B²·N·(N + m)). La razón: en cada pasada solo pueden ceder unidades los ≤ B nodos que tienen alguna, así que hay O(B·N) movimientos posibles, cada uno se evalúa en O(N + m), y hay a lo sumo B pasadas.

---

## 3. Medición contra la teoría (5 tamaños por pieza)

`python -m experimentos.segunda_tiempos` (unos 10 s) → `results/segunda_entrega/experimentos/RESUMEN.md`

| Pieza | Variable que crece | Pendiente medida | Esperada |
|---|---|---|---|
| V1 voraz por razón | N | 1.93 | 2 (N²τ) |
| V2 rondas | B | 1.00 | 1 (B log N con N fijo) |
| V3 aditivo | B | 1.00 | 1 |
| V3 heurística H | N (B = 6) | 2.06 | 2 |

**Cómo explicarlo:** si T(n) ≈ c·n^p, entonces log t = log c + p·log n. La pendiente en escala log-log estima p. Lección aprendida: con tamaños pequeños (milisegundos) mandan los costos fijos y la pendiente sale menor. Hay que medir con tamaños grandes y dejar fuera del cronómetro lo que no es el algoritmo.

---

## 4. Mapa del código: dónde está cada cosa

### 4.1 Archivos

| Archivo | Para qué sirve |
|---|---|
| `src/ada_g2/segunda.py` | **TODO lo de la segunda entrega** (variantes 1, 2 y 3 con el formato nuevo) |
| `src/ada_g2/cli.py` | los comandos `run`, `generar`, `ajustada`, `relacionados` y `segunda` (función `cmd_segunda` y bloque `sg = sp.add_parser("segunda"…)` en `main`) |
| `src/ada_g2/io.py` | lectura y validación del JSON de la primera entrega (`desde_dict`) |
| `src/ada_g2/model.py` | u_i = a·ln(1+x), ganancia marginal y cobertura probabilística (primera entrega) |
| `src/ada_g2/allocate.py` | `asignar`: reparto voraz con montículo (Parte 1, primera entrega) |
| `src/ada_g2/select.py` | `voraz`, `mejor_singleton`, `seleccionar`: selección (Parte 2, primera entrega) |
| `src/ada_g2/rounds.py` | `ejecutar`: las T rondas de la primera entrega |
| `src/ada_g2/related.py` | variante (c) con el modelo ln de la primera entrega |
| `tests/test_segunda.py` | pruebas de la segunda entrega |
| `experimentos/segunda_tiempos.py` | medición de tiempos de la segunda entrega |
| `casos_control/g2_control_competencia.json` | control de la guía (dos nodos) |

### 4.2 `segunda.py` por dentro (el encabezado del archivo trae este mismo mapa)

| Sección del archivo | Función | Qué hace |
|---|---|---|
| 0 | `ganancia(tabla, x)` | u(x+1) − u(x) |
| 0 | `_mejor(candidatos)` | **regla de desempate de todo el módulo**: max de tuplas (valor, …, −índice) ⇒ mayor valor y luego menor índice |
| 1 | `voraz_razon` | voraz por razón de la V1 |
| 1 | `mejor_individual` | mejor nodo solo |
| 1 | `variante_1` | junta las dos, elige la mejor y compara con la fuerza bruta |
| 2 | `cupos_por_ronda` | **las políticas**: uniforme y concentrado |
| 2 | `seleccion_cobertura` | elige hasta k nodos en una ronda |
| 2 | `reparto_tabla` | voraz con montículo (también lo usa el caso aditivo) |
| 2 | `fallas_de_ronda` | quién falla: fijadas o con probabilidad q |
| 2 | `variante_2` | el ciclo de las T rondas, con el **arrastre** (`arrastre = cupo - gast`) |
| 3 | `variante_3_aditivo` | arma la tabla agrupada `w` y llama a `reparto_tabla` |
| 3 | `utilidad_competencia`, `ganancia_agregar` | fórmula de la competencia |
| 3 | `voraz_competencia`, `busqueda_local`, `variante_3_competencia` | voraz real, búsqueda local y heurística H |
| 4 | `exacto_v1`, `dp_separable`, `enumerar_competencia` | óptimos de referencia (solo para comparar) |
| 5 | `cargar_segunda` | lee el JSON y detecta la variante (**si cambia el nombre de un campo, se cambia aquí**) |
| 6 | `resumen_texto`, `_traza_md`, `ejecutar_archivo` | lo que se imprime y los cuatro archivos de salida |

---

## 5. Cambios que pueden pedir mañana (cada uno es de 1 a 5 líneas)

> Versión ampliada, con cambios **ensayados de verdad** y sus resultados: [preparacion_sustentacion/02_guia_de_cambios.md](../preparacion_sustentacion/02_guia_de_cambios.md).

Después de cualquier cambio: correr el caso (`python -m ada_g2 segunda --input … --out …`) y, si hay tiempo, `python -m pytest -q tests/test_segunda.py`. Ojo: algunas pruebas fijan cifras (344, 326, 7, 9), así que **es normal** que fallen si el cambio altera el resultado. Dilo así en la sustentación.

**a) Desempate por MAYOR índice en vez de menor.** En las tuplas de candidatos, cambiar `-i` por `i` (y en la lectura, `i = -menos_i` por `i = menos_i`). Los lugares son `voraz_razon`, `mejor_individual`, `seleccion_cobertura` y `voraz_competencia`. En `reparto_tabla` el montículo guarda `(-ganancia, i)`, así que gana el menor i; para mayor i, guardar `(-ganancia, -i)` y usar `-i` al sacar.

**b) Una política nueva de cupo** (ejemplo: "todo en la primera ronda"). En `cupos_por_ronda`, agregar:
```python
elif politica == "todo_al_inicio":
    base = [B] + [0] * (T - 1)
```
y añadir `"todo_al_inicio"` a `POLITICAS` (arriba del archivo). `variante_2_comparar` corre todas las de `POLITICAS`, pero su línea `mejor = …` solo compara dos: cambiarla por
`mejor = max(POLITICAS, key=lambda p: res[p]["utilidad_total"])`.

**c) Que lo no gastado NO pase a la ronda siguiente.** En `variante_2`, cambiar `arrastre = cupo - gast` por `arrastre = 0`.

**d) Concentrado con otros pesos** (por ejemplo, 2^(T−t)). En `cupos_por_ronda`, rama `concentrado`: calcular `pesos = [2 ** (T - t) for t in range(1, T + 1)]` y `base = [B * p // sum(pesos) for p in pesos]`.

**e) Cambiar k, B o T sin tocar código.** Se editan en el JSON (`cupo_participantes_por_ronda_k`, `presupuesto_ruido_B`, `numero_rondas`). La lógica no se toca.

**f) V1 solo con el voraz por razón, sin el mejor individual.** En `variante_1`, forzar `gana = "voraz_razon"`. Para explicarlo: se pierde la garantía de 0.316; el ejemplo del nodo barato que cubre 1 contra el caro que cubre 100 muestra que la razón puede ser tan mala como se quiera.

**g) V1 con un tope de cantidad de nodos (|A| ≤ k).** En `voraz_razon`, al inicio del `while True:` agregar `if len(A) >= k: break` (y pasar `k` como parámetro desde `variante_1`, leyéndolo del JSON en `cargar_segunda`).

**h) La f de V1 ponderada** (cada elemento con un peso). En `voraz_razon`, cambiar `delta = len(set(nd["cubre"]) - cubiertos)` por `delta = sum(peso[e] for e in set(nd["cubre"]) - cubiertos)`, y lo mismo en `cobertura` y `mejor_individual`.

**i) Otra fórmula de competencia.** Cambiar `utilidad_competencia`. Si se usa la búsqueda local, ya funciona sola, porque evalúa recalculando U. **También hay que cambiar `ganancia_agregar`**, que usa el voraz real; lo más seguro es reemplazar su cuerpo por:
```python
y = list(x); y[p] += 1
return utilidad_competencia(tablas, y, B, gamma, ady) - utilidad_competencia(tablas, x, B, gamma, ady)
```
(Esto requiere pasar `B` y `gamma`; es más lento, pero siempre correcto.)

**j) Grafo dirigido.** En `vecinos`, quitar la línea `ady[v].add(u)`.

**k) Imprimir algo más en el log.** Agregarlo en `resumen_texto` (sección 6), en el bloque de la variante correspondiente.

**l) Si el cambio es en la solución de la PRIMERA entrega:** reparto → `allocate.py::asignar`; selección → `select.py::voraz`; rondas → `rounds.py::ejecutar` (políticas en las líneas con `politica == "uniforme"`); validación del JSON → `io.py::desde_dict`.

---

## 6. Preguntas probables y respuesta corta

- **¿Por qué el voraz es óptimo en el reparto?** Porque la utilidad es separable y cóncava: las ganancias de cada nodo no crecen. Las B unidades que toma el voraz son las B mayores ganancias de todo el multiconjunto, y ninguna otra elección suma más (argumento de intercambio).
- **¿Por qué la selección no tiene un algoritmo exacto rápido?** Es NP-difícil: Cobertura Máxima se reduce a ella (cada elemento es un "objetivo" y cada conjunto es un nodo con w = 1 donde cubre).
- **¿De dónde sale ½(1 − 1/e)?** Del análisis de Khuller, Moss y Naor: el voraz por razón, junto con el mejor elemento individual que no cupo, cubre al menos (1 − 1/e) del óptimo; por lo tanto el mejor de los dos (voraz o individual) vale al menos la mitad de eso.
- **¿Por qué el aditivo sigue siendo fácil y la competencia no?** El aditivo se reescribe como una suma de funciones de un solo nodo (separable). En la competencia aparecen productos u_i(x_i)·x_j entre vecinos: lo que le das a uno cambia el valor de otro.
- **¿Su heurística siempre da el óptimo?** No. Es búsqueda local y se puede quedar en un óptimo local. En el control y en los datos de la profesora sí llega al óptimo (lo confirma la enumeración). El informe (Sección 8) trae un contraejemplo donde H no es óptima y la garantía ρ = 1 − γ(B − 1)/B.
- **¿Por qué ganó la uniforme?** Por cuándo aparecen los nodos buenos: N10 falla en las rondas 1 y 2 y vuelve en la 3. La concentrada ya había gastado. Con otros datos puede ganar la concentrada.
- **¿Qué pasa si una tabla no es cóncava?** El voraz del reparto deja de ser exacto. El programa lo detecta y lo reporta en `cumple` ("tablas concavas"). En el aditivo se compara además con la programación dinámica, que es exacta siempre.
- **¿Qué es τ?** El tamaño máximo de la lista `cubre` de un nodo.
- **¿Por qué la pendiente medida no es exactamente 2?** Por las constantes, la caché y el ruido del sistema; la medición estima el exponente dominante, no lo iguala.

---

## 7. Lista de cumplimiento frente a la guía de la segunda entrega

| Requisito | Estado | Dónde |
|---|---|---|
| V1: mejor entre el voraz por razón y el mejor individual, garantía ½(1 − 1/e) | ✅ | `segunda.py` §1; informe §9.1 (y §6) |
| V2: uniforme ⌊B/T⌋ frente a concentrado ∝ T − t + 1, con arrastre | ✅ | `segunda.py` §2; informe §9.2 |
| V2: deducir O(T(Nkτ + N + B log N)) | ✅ | informe §9.2 |
| V3: aditivo, el voraz sigue siendo óptimo (demostración) | ✅ | informe §9.3 y §8 (teorema) |
| V3: control de competencia 7 frente a 9; la heurística llega a 9 | ✅ | `casos_control/`, `results/segunda_entrega/segunda_g2_control_competencia/` |
| Resultado, tiempo y traza de cada caso de control, con semilla fija | ✅ | `results/segunda_entrega/segunda_*/` |
| Tiempo de cada pieza en ≥ 5 tamaños, contrastado con T(n) | ✅ | `results/segunda_entrega/experimentos/`, informe §9.4 |
| README con el comando de cada caso de control | ✅ | README §13 |
| Manual técnico actualizado en los formatos y módulos nuevos | ✅ en Markdown (`manual/MANUAL_TECNICO.md` §8b); ⚠️ falta en `manual_tecnico.tex` y en el PDF | |
| La solución base sigue corriendo | ✅ mismas cifras; 740 pruebas pasan | |
| Informe en PDF de la misma versión | ⚠️ **hay que recompilar en letX** (se agregó la sección 9) | `informe/main.tex` |

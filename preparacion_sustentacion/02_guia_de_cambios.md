# Guía de cambios en vivo (sin IA)

> Los cambios marcados con **[ENSAYADO]** se hicieron el 6 de diciembre en una copia del código y se ejecutaron con los datos de la profesora. Al lado está el resultado que dio. Los demás se revisaron leyendo el código.

## 0. Método para cualquier cambio (5 pasos)

1. **Ubicar** la función en la tabla de abajo (Ctrl+F en VS Code por el nombre de la función).
2. **Leer** su comentario: dice qué hace, qué recibe (Pre), qué devuelve (Pos) y su costo T(n).
3. **Editar** lo mínimo. Guardar.
4. **Correr** el caso: `python -m ada_g2 segunda --input data-segunda-entrega\g2\variante_X.json --out results\cambio`
5. **Mostrar** el `log.txt` y explicar qué cambió y por qué. Si piden T(n), decir si el cambio lo altera.

Si algo se rompe: **Ctrl+Z en el editor** hasta volver al estado anterior. O, desde la terminal, `git diff` para ver lo cambiado y `git checkout -- src/ada_g2/segunda.py` para descartar los cambios **solo de ese archivo** (no usar nada más fuerte).

Las pruebas `tests/test_segunda.py` fijan cifras (344, 326, 7, 9, 16, 18). Si el cambio altera el resultado, **es normal que fallen**: dilo así.

## 1. ¿Dónde está cada cosa? (`src/ada_g2/segunda.py`)

| Si piden cambiar… | Función | Qué tocar |
|---|---|---|
| quién gana un empate | `voraz_razon`, `mejor_individual`, `seleccion_cobertura`, `voraz_competencia`, `reparto_tabla` | el `-i` de las tuplas |
| la regla de V1 | `voraz_razon` | la línea `clase, prioridad = …` |
| cuál de las dos soluciones entrega V1 | `variante_1` | la línea `gana = …` |
| el cupo de cada ronda / una política nueva | `cupos_por_ronda` y la constante `POLITICAS` | un `elif` nuevo |
| el arrastre entre rondas | `variante_2` | `arrastre = cupo - gast` |
| quién participa en una ronda | `variante_2` (lista `disp`) y `seleccion_cobertura` | |
| cómo se reparte el cupo | `reparto_tabla` | |
| quién falla | `fallas_de_ronda` | |
| la fórmula del caso aditivo | `variante_3_aditivo` (lista `w`) | |
| la fórmula de la competencia | `utilidad_competencia` y `ganancia_agregar` | |
| los movimientos de la heurística | `busqueda_local` (lista `opciones`) | |
| el grafo (dirigido, con pesos) | `vecinos` | |
| un campo del JSON con otro nombre | `cargar_segunda` | el texto entre comillas |
| lo que se imprime | `resumen_texto` | |

## 2. Cambios típicos, paso a paso

### A. Variante 2 (rondas): lo más probable

**A1. Que lo no gastado NO pase a la ronda siguiente. [ENSAYADO]**
En `variante_2`:
```python
        arrastre = cupo - gast      # antes
        arrastre = 0                # después
```
Resultado: uniforme 325, concentrado 272 (antes 344 y 326). Explicación: en la ronda 1 se pierde el cupo que N01–N04 no podían recibir.

**A2. Política nueva, por ejemplo "todo en la primera ronda". [ENSAYADO]**
1. Arriba del archivo: `POLITICAS = ("uniforme", "concentrado", "todo_al_inicio")`
2. En `cupos_por_ronda`, antes del `else:`:
```python
    elif politica == "todo_al_inicio":
        base = [B] + [0] * (T - 1)
```
3. En `variante_2_comparar`, reemplazar la línea `mejor = "empate" if …` por:
```python
    mejor = max(POLITICAS, key=lambda p: res[p]["utilidad_total"])
```
Resultado: todo_al_inicio 250, y la mejor sigue siendo la uniforme (344).

**A3. Concentrado con pesos de otra forma** (por ejemplo 2^(T−t)). En `cupos_por_ronda`, rama `concentrado`:
```python
        pesos = [2 ** (T - t) for t in range(1, T + 1)]
        base = [B * p // sum(pesos) for p in pesos]
```
(La línea `base[-1] += B - sum(base)` de abajo sigue asegurando que sumen B.)

**A4. Repartir el residuo en las primeras rondas en vez de en la última:** en la rama `uniforme`, `base = [B // T + (1 if t < B % T else 0) for t in range(T)]`. Esta lista ya suma B, así que la línea `base[-1] += B - sum(base)` suma 0 y no estorba. (Ojo: `base = [-(-B // T)] * T`, el techo, puede pasarse de B.)

**A5. Que un nodo pueda volver a participar aunque haya agotado su tope:** en `variante_2`, en la línea de `disp`, quitar `and rem[i] > 0`. (Igual no recibe unidades, porque `reparto_tabla` respeta `topes`.)

**A6. Que el tope de cada nodo sea POR RONDA y no total:** en `variante_2`, borrar el bloque `for i in S: rem[i] -= x[i]`.

**A7. Seleccionar por mayor utilidad u(1) en vez de por cobertura:** en `seleccion_cobertura`, cambiar el criterio de la tupla por `nodos[i]["utilidad"][1]` y quitar el `break` de delta == 0.

### B. Variante 1 (costos)

**B1. Entregar solo el voraz por razón (sin el mejor individual). [ENSAYADO]** En `variante_1`: `gana = "voraz_razon"`. Con estos datos la salida es la misma (f = 12). Hay que decir que **se pierde la garantía**: un nodo barato con razón alta puede dejar por fuera a uno caro que cubre mucho más.

**B2. Voraz por ganancia pura (sin dividir por el costo).** En `voraz_razon`: `clase, prioridad = (1, delta) if c == 0 else (0, delta)`.

**B3. Además, un tope de cantidad de nodos |A| ≤ k.** En `voraz_razon` agregar el parámetro `k=None` y, al inicio del `while True:`, `if k is not None and len(A) >= k: break`. En `variante_1`, pasar `datos.get("k")`. En `cargar_segunda` (rama V1), agregar `"k": p.get("cupo_participantes_por_ronda_k")` al diccionario.

**B4. Elementos con peso (f ponderada).** Cambiar `len(…)` por `sum(peso[e] for e in …)` en `voraz_razon` (cálculo de `delta`), en `mejor_individual`, en `cobertura` y en `exacto_v1`.

### C. Variante 3 (grafo)

**C1. Grafo dirigido. [ENSAYADO]** En `vecinos`, borrar `ady[v].add(u)`. Resultado: el aditivo pasa a U = 87 (cambian los grados) y la competencia queda en 16 y 18.

**C2. Aditivo con otra fórmula**, por ejemplo h aplicada solo una vez por nodo, sin multiplicar por el grado: en `variante_3_aditivo`, en `w = [[…]]`, cambiar `gamma * grado[j] * h[x]` por `gamma * h[x]`. Si además cambia la definición de U, cambiar `utilidad_aditiva` igual (la comprobación "agrupada = directa" lo detecta).

**C3. Competencia con otra fórmula.** Cambiar `utilidad_competencia`. La búsqueda local usa esa función, así que se adapta sola. El voraz real usa `ganancia_agregar`, que tiene la fórmula escrita a mano; reemplazar su cuerpo por esta versión segura:
```python
    B = ...   # pasar B y gamma como parámetros, o recalcular
    y = list(x); y[p] += 1
    return utilidad_competencia(tablas, y, B, gamma, ady) - utilidad_competencia(tablas, x, B, gamma, ady)
```

**C4. Más pasadas de búsqueda local:** en `busqueda_local`, `kmax = B if kmax is None else kmax` → `kmax = 10 * B …`. T(n) crece en la misma proporción.

### D. Desempate por MAYOR índice (todo el módulo). [ENSAYADO en `seleccion_cobertura`]

En cada tupla de candidatos, cambiar `-i` (o `-p`) por `i` (o `p`), y la línea que lo lee, de `i = -menos_i` a `i = menos_i`:
- `voraz_razon`: `cands.append((clase, prioridad, -i, delta))` → `i`; `i = -menos_i` → `i = menos_i`
- `mejor_individual`: `-i` → `i`; `return [-menos_i]…` → `return [menos_i]…`
- `seleccion_cobertura`: igual que arriba.
- `voraz_competencia`: `-p` → `p`; `x[-menos_p]` → `x[menos_p]` y `"nodo": -menos_p` → `menos_p`.
- `reparto_tabla` (montículo de mínimo): `(-ganancia, i)` → `(-ganancia, -i)` en las dos líneas donde se mete al montículo, y al sacar: `menos_g, menos_i = heapq.heappop(Q)`; `i = -menos_i`.

### E. Cambios en la solución de la PRIMERA entrega (`run`)

| Pieza | Archivo y función |
|---|---|
| fórmula de la utilidad (ln) | `src/ada_g2/model.py`: `utilidad`, `ganancia_marginal` |
| reparto voraz | `src/ada_g2/allocate.py`: `asignar` (el montículo es `heap`) |
| selección voraz | `src/ada_g2/select.py`: `voraz` (criterio `ganancia` o `razon`), `seleccionar` (mejor de tres) |
| rondas y políticas | `src/ada_g2/rounds.py`: `ejecutar` (busca `politica == "uniforme"`) |
| validación del JSON | `src/ada_g2/io.py`: `desde_dict` |

### F. Cambios sin tocar código

Parámetros como k, B, T, W, γ, las fallas, los costos o las tablas: **se editan en el JSON**. La guía exige que la lógica no se edite para correr otro caso.

## 3. Cómo explicar el efecto en T(n)

- Cambiar desempates o fórmulas de O(1): **no cambia** T(n).
- Política nueva: solo cambia `cupos_por_ronda`, que cuesta O(T); el total sigue siendo O(T(Nkτ + N + B log N)).
- Más pasadas de búsqueda local: multiplica ese término.
- Dirigido o no dirigido: no cambia el orden, porque m sigue siendo el número de aristas.

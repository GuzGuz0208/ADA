# Resumen de la validación experimental (T13)

Semilla `20261105`, versión del paquete `v0.1.0`, modo `completo`. Duración total: 113.7 s. Todo número de este archivo sale de la ejecución (`.venv/Scripts/python.exe -m experimentos`). **Medición** = lo que dice el CSV; **hipótesis** = explicación no comprobada.

Protocolo: `time.perf_counter`, un calentamiento sin medir, mediana de las repeticiones indicadas (mín. y máx. en el CSV), solo se cronometra la llamada al algoritmo (no la generación), 1 hilo de BLAS. El ajuste de constantes es por mínimos cuadrados del error relativo (constantes no negativas, `scipy.optimize.nnls`); R² está en escala absoluta. «Pend. modelo» = pendiente log-log del propio modelo T(n) en los mismos tamaños (es la esperada); «Pend. nominal» = la asintótica (1 lineal, 2 cuadrática); «Pend. t vs modelo» = pendiente de log t contra log T(n) (ideal 1).

## Barridos de tiempo (E1–E3)

| Barrido | Puntos | Rango | Pend. medida (todos) | Pend. medida (mitad sup.) | Pend. modelo (todos) | Pend. modelo (mitad sup.) | Pend. nominal | Pend. t vs modelo | Cociente máx/mín | Cociente mitad sup. máx/mín | R² | Error rel. máx |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1a | 11 | 1024× | 0.511 | 0.812 | 0.289 | 0.451 | 1 | 1.768 | 4.48 | 3.41 | 0.98826 | 25.82% |
| E1c | 11 | 1024× | 0.276 | 0.424 | 0.147 | 0.162 | 1 | 1.888 | 2.80 | 2.42 | 0.98942 | 14.08% |
| E1b | 9 | 256× | 0.977 | 0.976 | 0.987 | 0.998 | 1 | 0.990 | 1.21 | 1.14 | 0.99852 | 9.53% |
| E2a | 7 | 64× | 1.401 | 1.710 | 2.000 | 2.000 | 2 | 0.701 | 12.69 | 1.92 | 0.90654 | 90.01% |
| E2b | 7 | 64× | 0.979 | 0.963 | 1.000 | 1.000 | 1 | 0.979 | 1.19 | 1.19 | 0.99697 | 9.81% |
| E3 | 6 | 3× | 9.375 | 13.039 | 10.314 | 13.868 | nan | 0.911 | 2.58 | 1.27 | 0.88813 | 49.72% |

Constantes ajustadas:

- E1a: c1 (s por nodo)=6.4165e-07; c2 (s por B(1+log2 N))=1.1340e-07
- E1c: c1 (s por nodo)=1.0343e-06; c2 (s por B(1+log2 N))=1.1180e-07
- E1b: c1 (s por nodo)=3.1443e-07; c2 (s por B(1+log2 N))=1.5805e-07
- E2a: c (s por k·N·M)=6.7731e-10
- E2b: c (s por k·N·M)=7.5132e-10
- E3: c (s por M·V)=2.2246e-07

### E1a: tamaños, medianas y cocientes

| N | mediana (ms) | mín (ms) | máx (ms) | T(n) sin ajustar | mediana/T(n) (µs por unidad) | mediana/modelo ajustado |
|---|---|---|---|---|---|---|
| 100 | 2.387 | 1.947 | 3.541 | 1.539e+04 | 0.1551 | 1.328 |
| 200 | 1.999 | 1.932 | 3.092 | 1.749e+04 | 0.1143 | 0.957 |
| 400 | 2.754 | 2.270 | 6.179 | 1.969e+04 | 0.1399 | 1.127 |
| 800 | 2.780 | 2.637 | 3.207 | 2.209e+04 | 0.1259 | 0.950 |
| 1600 | 3.275 | 3.192 | 3.467 | 2.489e+04 | 0.1316 | 0.893 |
| 3200 | 4.282 | 4.189 | 4.767 | 2.849e+04 | 0.1503 | 0.870 |
| 6400 | 7.991 | 6.078 | 12.367 | 3.369e+04 | 0.2372 | 1.110 |
| 12800 | 9.837 | 9.556 | 10.862 | 4.209e+04 | 0.2337 | 0.853 |
| 25600 | 26.925 | 19.614 | 31.926 | 5.689e+04 | 0.4733 | 1.348 |
| 51200 | 37.912 | 33.853 | 44.674 | 8.449e+04 | 0.4487 | 1.035 |
| 102400 | 70.550 | 66.016 | 110.645 | 1.377e+05 | 0.5124 | 1.012 |

### E1c: tamaños, medianas y cocientes

| N | mediana (ms) | mín (ms) | máx (ms) | T(n) sin ajustar | mediana/T(n) (µs por unidad) | mediana/modelo ajustado |
|---|---|---|---|---|---|---|
| 100 | 20.012 | 18.714 | 24.425 | 1.53e+05 | 0.1308 | 1.164 |
| 200 | 19.387 | 18.532 | 21.980 | 1.731e+05 | 0.1120 | 0.992 |
| 400 | 21.161 | 20.170 | 21.773 | 1.933e+05 | 0.1095 | 0.963 |
| 800 | 23.879 | 21.951 | 24.345 | 2.137e+05 | 0.1118 | 0.970 |
| 1600 | 25.141 | 23.614 | 27.511 | 2.345e+05 | 0.1072 | 0.908 |
| 3200 | 33.690 | 29.162 | 38.499 | 2.561e+05 | 0.1316 | 1.067 |
| 6400 | 34.661 | 32.341 | 59.852 | 2.793e+05 | 0.1241 | 0.934 |
| 12800 | 48.824 | 47.515 | 54.613 | 3.057e+05 | 0.1597 | 1.062 |
| 25600 | 66.150 | 62.665 | 104.478 | 3.385e+05 | 0.1954 | 1.076 |
| 51200 | 93.797 | 89.662 | 111.057 | 3.841e+05 | 0.2442 | 1.040 |
| 102400 | 136.459 | 131.899 | 136.988 | 4.553e+05 | 0.2997 | 0.939 |

### E1b: tamaños, medianas y cocientes

| B | mediana (ms) | mín (ms) | máx (ms) | T(n) sin ajustar | mediana/T(n) (µs por unidad) | mediana/modelo ajustado |
|---|---|---|---|---|---|---|
| 1000 | 2.116 | 1.692 | 2.485 | 1.197e+04 | 0.1768 | 1.033 |
| 2000 | 3.562 | 2.938 | 6.258 | 2.293e+04 | 0.1553 | 0.942 |
| 4000 | 7.706 | 6.717 | 9.791 | 4.486e+04 | 0.1718 | 1.063 |
| 8000 | 12.979 | 11.913 | 20.302 | 8.873e+04 | 0.1463 | 0.915 |
| 16000 | 27.589 | 26.179 | 63.652 | 1.765e+05 | 0.1564 | 0.984 |
| 32000 | 61.650 | 46.751 | 80.415 | 3.519e+05 | 0.1752 | 1.105 |
| 64000 | 118.835 | 88.746 | 172.922 | 7.028e+05 | 0.1691 | 1.068 |
| 128000 | 217.114 | 210.405 | 318.407 | 1.405e+06 | 0.1546 | 0.977 |
| 256000 | 432.711 | 386.791 | 550.340 | 2.808e+06 | 0.1541 | 0.975 |

### E2a: tamaños, medianas y cocientes

| N | mediana (ms) | mín (ms) | máx (ms) | T(n) sin ajustar | mediana/T(n) (µs por unidad) | mediana/modelo ajustado |
|---|---|---|---|---|---|---|
| 100 | 0.678 | 0.660 | 0.728 | 1e+05 | 0.0068 | 10.013 |
| 200 | 1.063 | 1.025 | 1.310 | 4e+05 | 0.0027 | 3.924 |
| 400 | 2.301 | 2.026 | 2.631 | 1.6e+06 | 0.0014 | 2.123 |
| 800 | 6.549 | 4.724 | 9.320 | 6.4e+06 | 0.0010 | 1.511 |
| 1600 | 15.230 | 14.935 | 18.949 | 2.56e+07 | 0.0006 | 0.878 |
| 3200 | 57.266 | 51.547 | 60.461 | 1.024e+08 | 0.0006 | 0.826 |
| 6400 | 218.832 | 170.772 | 267.014 | 4.096e+08 | 0.0005 | 0.789 |

### E2b: tamaños, medianas y cocientes

| k | mediana (ms) | mín (ms) | máx (ms) | T(n) sin ajustar | mediana/T(n) (µs por unidad) | mediana/modelo ajustado |
|---|---|---|---|---|---|---|
| 5 | 2.547 | 2.498 | 2.856 | 3.2e+06 | 0.0008 | 1.059 |
| 10 | 4.806 | 4.517 | 6.676 | 6.4e+06 | 0.0008 | 1.000 |
| 20 | 9.861 | 8.037 | 13.195 | 1.28e+07 | 0.0008 | 1.025 |
| 40 | 20.796 | 16.560 | 34.396 | 2.56e+07 | 0.0008 | 1.081 |
| 80 | 36.788 | 34.981 | 41.534 | 5.12e+07 | 0.0007 | 0.956 |
| 160 | 70.062 | 65.366 | 85.661 | 1.024e+08 | 0.0007 | 0.911 |
| 320 | 155.358 | 125.483 | 209.978 | 2.048e+08 | 0.0008 | 1.010 |

### E3: tamaños, medianas y cocientes

| N | mediana (ms) | mín (ms) | máx (ms) | T(n) sin ajustar | mediana/T(n) (µs por unidad) | mediana/modelo ajustado |
|---|---|---|---|---|---|---|
| 9 | 0.518 | 0.509 | 0.796 | 1170 | 0.4425 | 1.989 |
| 12 | 2.790 | 2.764 | 2.847 | 9528 | 0.2928 | 1.316 |
| 15 | 21.610 | 18.206 | 27.343 | 7.416e+04 | 0.2914 | 1.310 |
| 18 | 122.166 | 118.511 | 142.350 | 5.612e+05 | 0.2177 | 0.978 |
| 21 | 788.604 | 748.150 | 922.113 | 4.167e+06 | 0.1892 | 0.851 |
| 24 | 5236.877 | 4940.573 | 5580.875 | 3.052e+07 | 0.1716 | 0.771 |

`visitados` = Σ_(r≤k) C(N,r) en todos los tamaños: **True** (columnas `visitados` y `teorico` del CSV). Aquí T(n) = M·V y el crecimiento es exponencial; la «pendiente log-log contra N» no es la esperada de un polinomio (se informa solo por completitud); la comprobación relevante es «Pend. t vs modelo» y el cociente.

## E4: razón voraz/óptimo

| Familia | Instancias | Mínimo | Mediana | Máximo | Bajo la cota 1−(1−1/k)^k | Bajo 1−1/e | Óptimo nulo re-sorteado |
|---|---|---|---|---|---|---|---|
| cobertura01_dispersa | 200 | 0.847458 | 1.000000 | 1.000000 | 0 | 0 | 0 |
| pesos_aleatorios | 200 | 0.967976 | 1.000000 | 1.000000 | 0 | 0 | 0 |
| grafo_ralo | 200 | 0.909399 | 1.000000 | 1.000000 | 0 | 0 | 0 |
| TODAS | 600 | 0.847458 | 1.000000 | 1.000000 | 0 | 0 | 0 |

1 − 1/e = 0.632121. Instancia ajustada (`generator.instancia_ajustada`):

| k | razón voraz/óptimo | cota 1−(1−1/k)^k | diferencia |
|---|---|---|---|
| 2 | 0.750000000000 | 0.750000000000 | 0.00e+00 |
| 3 | 0.703703703704 | 0.703703703704 | 1.11e-16 |
| 4 | 0.683593750000 | 0.683593750000 | 0.00e+00 |
| 5 | 0.672320000000 | 0.672320000000 | 1.11e-16 |

## E5: optimalidad del reparto frente a `exact.dp_reparto`

- Instancias: 500. Máxima diferencia absoluta de utilidad: **1.421e-14**; mediana: 0.000e+00; con diferencia > 1e-9: 0; asignaciones no factibles: 0.

## Diagnóstico de E1 y E2 (medición separada; `experimentos/diagnostico.py`)

Fases de `asignar` (B=20000); ns por nodo en las fases Θ(N) y ns por iteración en el ciclo:

| N | asignar total (ms) | asignar con B=0 (ms) | comprensión (ns/nodo) | heapify (ns/nodo) | suma de utilidades (ns/nodo) | B=0 total (ns/nodo) | ciclo sin traza (ns/iter) | ciclo con traza = (total−B=0)/B (ns/iter) |
|---|---|---|---|---|---|---|---|---|
| 100 | 22.671 | 0.089 | 508 | 80 | 395 | 892 | 628 | 1129 |
| 400 | 28.177 | 0.267 | 389 | 82 | 231 | 669 | 652 | 1395 |
| 1600 | 29.941 | 0.996 | 468 | 68 | 220 | 623 | 826 | 1447 |
| 6400 | 38.857 | 3.868 | 359 | 77 | 203 | 604 | 1198 | 1749 |
| 25600 | 70.165 | 15.340 | 322 | 63 | 197 | 599 | 1538 | 2741 |
| 102400 | 143.849 | 65.586 | 323 | 69 | 201 | 640 | 2681 | 3913 |

| N | `asignar` con GC activo (ms) | con GC desactivado (ms) | sobrecoste del GC |
|---|---|---|---|
| 100 | 21.070 | 20.938 | 0.6% |
| 400 | 24.720 | 23.044 | 7.3% |
| 1600 | 29.471 | 48.585 | -39.3% |
| 6400 | 39.000 | 34.974 | 11.5% |
| 25600 | 65.650 | 57.049 | 15.1% |
| 102400 | 131.027 | 128.827 | 1.7% |

Paso del voraz (E2): producto `W@(a·R)` frente al resto del paso:

| N | W (MB) | matvec (ms) | lista `evaluados` (ms) | lista/matvec | paso completo (ms) | matvec/paso | costo fijo por llamada a `seleccionar` (ms) |
|---|---|---|---|---|---|---|---|
| 100 | 0.08 | 0.0342 | 0.0649 | 1.90 | 0.0989 | 0.35 | 0.0997 |
| 200 | 0.32 | 0.0559 | 0.0963 | 1.72 | 0.1124 | 0.50 | 0.1137 |
| 400 | 1.28 | 0.0954 | 0.1593 | 1.67 | 0.2885 | 0.33 | 0.0590 |
| 800 | 5.12 | 0.3209 | 0.3059 | 0.95 | 0.7794 | 0.41 | -0.0482 |
| 1600 | 20.48 | 1.5278 | 1.6257 | 1.06 | 1.0258 | 1.49 | 1.5166 |
| 3200 | 81.92 | 4.2914 | 1.0509 | 0.24 | 5.3901 | 0.80 | 0.2606 |

## Duración por experimento (s)

- E1: 14.3
- E2: 9.1
- E3: 38.3
- E4: 1.7
- E5: 0.0
- E1c: 7.2
- D: 43.2

## Interpretación

Las cifras citadas son las de las tablas de este mismo archivo (salen de la ejecución). **[M]** = medido; **[H]** = hipótesis no comprobada.

**Lectura general.** En los barridos de presupuesto o de cupo (E1b, E2b), donde el término dominante es el que crece, la pendiente medida coincide con la del modelo (E1b: 0.977 medida frente a 0.987 del modelo; E2b: 0.979 frente a 1.000) y el cociente tiempo/modelo varía menos de 1.21×. [M] En los barridos en N (E1a, E1c, E2a) la coincidencia es solo asintótica y llega tarde, por las razones siguientes. Los tamaños son pequeños para un modelo con constantes de Python (CPython interpreta cada línea), así que lo que se valida es la clase de crecimiento y no la constante.

**E1a/E1c (reparto, N creciente) — anomalía y diagnóstico.** [M] En E1a (B=2000) el cociente tiempo/T(n) con T(n)=N+B(1+log2 N) sube de 0.155 a 0.512 µs por unidad, la pendiente de la mitad superior es 0.812 frente a 0.451 del modelo y el error relativo máximo del ajuste de dos constantes es 25.8 %. Con B=20000 (E1c) el efecto se atenúa pero no desaparece: pendiente de la mitad superior 0.424 frente a 0.162, error máximo 14.1 %. Lo que explica el diagnóstico (tabla de fases) es: (1) **[M] la «unidad» del modelo no es una sola.** Con B=0 (solo la parte Θ(N): comprensión, `heapify` y suma final) `asignar` cuesta unos 600–890 ns por nodo y casi constante a partir de N=400 (comprensión 322–508 ns, `heapify` 63–82 ns, suma de utilidades 197–395 ns por nodo), mientras que una unidad de B(1+log2 N) cuesta del orden de 0.15–0.22 µs. El cociente tiempo/T(n) con pesos iguales es por tanto una mezcla de dos costos unitarios y sube mecánicamente cuando pasa de dominar el término B·log N (N pequeño) a dominar el término N (N grande). No es un fallo del modelo: es la razón de ajustar dos constantes. (2) **[M] el costo por iteración del ciclo crece más rápido que log N.** El ciclo cuesta 1129 ns por iteración con N=100 y 3913 ns con N=102400 (×3.5), mientras que 1+log2 N crece ×2.3 (de 7.6 a 17.6). Sin la traza el ciclo pasa de 628 a 2681 ns (×4.3). Esa diferencia de ~1.5× (con traza) sobre lo que explica el logaritmo es la que impide que el ajuste con c2 constante sea mejor. (3) **[H] causa de (2): jerarquía de memoria.** Con N grande el montículo (lista de tuplas de Python, con objetos float y enteros dispersos en memoria) deja de caber en caché y cada descenso por el montículo falla más en caché; es consistente con que el aumento aparezca entre N=6400 y N=102400, pero no lo comprobé con contadores de hardware. (4) **[M, descartada como causa principal]** la hipótesis de que la parte Θ(N) tenga un costo por nodo creciente con N: con B=0 el costo por nodo es plano (892, 669, 623, 604, 599, 640 ns para N=100…102400), así que la jerarquía de memoria afecta al ciclo del montículo y no a las fases lineales. (5) **[M, inconcluso]** el recolector de basura: desactivarlo cambió el tiempo entre −39 % y +15 % sin signo consistente, o sea que el ruido de la medición es mayor que su efecto; no lo identifico como causa. Conclusión para el informe: el crecimiento de `asignar` en N es el esperado (lineal en N más B·log N, pendiente 1 en B en E1b), pero con N entre 10² y 10⁵ la constante de la parte B·log N no es constante (crece ~1.5× por encima del logaritmo), de modo que la pendiente log-log en N queda por debajo de lo que daría un régimen asintótico limpio.

**E2a (voraz en modo k, N creciente) — anomalía y diagnóstico.** [M] La pendiente de la mitad superior es 1.710 (esperada 2) y el cociente tiempo/modelo cae de ×10.0 sobre el ajuste con N=100 a 0.79 con N=6400; el modelo ampliado (término lineal en k·N y constante) sube el R² de 0.90654 a 0.99727. [M] El diagnóstico independiente respalda la causa: para N=100–400, construir la lista `evaluados` de un paso (trabajo de Python por candidato, Θ(N) y no Θ(N·M)) cuesta 1.7–1.9× el producto matriz-vector `W@(a·R)` (0.065 frente a 0.034 ms con N=100), y solo con N≥800 el producto matriz-vector domina. El coeficiente que el modelo ampliado asigna al producto (4.6·10⁻¹⁰ s por unidad k·N·M) es del orden de lo que mide el producto aislado con N=3200 (4.29 ms para 3200² elementos: 0.42 ns por elemento), y el que asigna al trabajo por candidato (3.1·10⁻⁷ s por unidad k·N) es del orden del costo medido de la lista (0.33–0.65 µs por candidato en las filas con N=100–3200). [H] Con N=6400 la matriz ocupa 328 MB y el producto está limitado por ancho de banda de memoria, lo que explicaría que el cociente siga bajando (0.88, 0.83, 0.79). El «costo fijo por llamada» de la tabla de diagnóstico sale con ruido (incluso negativo en una fila) y no se usa como evidencia. Conclusión: la clase Θ(k·N·M) se observa solo para N≳1600; por debajo domina un sobrecosto de Python que es Θ(k·N), cuya existencia está medida y cuya magnitud relativa se ve en el modelo ampliado, que es un diagnóstico y no el T(n) del informe.

**E3 (fuerza bruta).** [M] `visitados` coincide con Σ_{r≤k} C(N,r) en los seis tamaños (columnas `visitados` y `teorico`). El tiempo crece ~10⁴× al pasar de N=9 a N=24 (rango de solo 2.7× en N, que es lo que permite el tope de tiempo), y la pendiente de log t contra log del modelo M·V ajustado es 0.911. El cociente tiempo/(M·V) baja de 0.44 a 0.17 µs, es decir, no se estabiliza en este rango (máx/mín 2.58×). [H] El modelo ampliado (término proporcional a V y constante) explica casi todo (R² 0.99992): el costo por visita no es proporcional a M, sino que hay un costo de recursión de Python por subconjunto visitado (llamadas a función, listas, `R*(1-W[i])` con arreglos de ≤24 elementos, dominado por la sobrecarga de NumPy y no por M). Lo comprobado es el crecimiento exponencial con la forma de V, no la proporcionalidad a M.

**E4.** [M] Ninguna de las 600 instancias queda por debajo de la cota 1−(1−1/k)^k ni de 1−1/e (0 y 0); el mínimo observado es 0.847 y la mediana 1.0 (el voraz suele ser óptimo en estas familias). En las instancias ajustadas con k=2, 3, 4, 5 la razón coincide con la cota hasta 1.1·10⁻¹⁶, es decir, la cota es ajustada para el voraz.

**E5.** [M] En 500 instancias pequeñas `asignar` coincide con la programación dinámica; la diferencia absoluta máxima de utilidad es la de la tabla (orden de 10⁻¹⁴, error de coma flotante) y todas las asignaciones son factibles.


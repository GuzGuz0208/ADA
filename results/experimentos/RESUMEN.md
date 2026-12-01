# Resumen de la validación experimental (T13)

Semilla `20261105`, versión del paquete `v0.1.0`, modo `completo`. Duración total: 365.0 s. Todo número de este archivo sale de la ejecución (`.venv/Scripts/python.exe -m experimentos`). **Medición** = lo que dice el CSV; **hipótesis** = explicación no comprobada.

Protocolo: `time.perf_counter`, un calentamiento sin medir, mediana de las repeticiones indicadas (mín. y máx. en el CSV), solo se cronometra la llamada al algoritmo (no la generación), 1 hilo de BLAS. El ajuste de constantes es por mínimos cuadrados del error relativo (constantes no negativas, `scipy.optimize.nnls`); R² está en escala absoluta. «Pend. modelo» = pendiente log-log del propio modelo T(n) en los mismos tamaños (es la esperada); «Pend. nominal» = la asintótica (1 lineal, 2 cuadrática); «Pend. t vs modelo» = pendiente de log t contra log T(n) (ideal 1).

## Barridos de tiempo (E1–E3)

| Barrido | Puntos | Rango | Pend. medida (todos) | Pend. medida (mitad sup.) | Pend. modelo (todos) | Pend. modelo (mitad sup.) | Pend. nominal | Pend. t vs modelo | Cociente máx/mín | Cociente mitad sup. máx/mín | R² | Error rel. máx |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1a | 11 | 1024× | 0.511 | 0.812 | 0.289 | 0.451 | 1 | 1.768 | 4.48 | 3.41 | 0.98826 | 25.82% |
| E1c | 11 | 1024× | 0.276 | 0.424 | 0.147 | 0.162 | 1 | 1.888 | 2.80 | 2.42 | 0.98942 | 14.08% |
| E1b | 9 | 256× | 0.977 | 0.976 | 0.987 | 0.998 | 1 | 0.990 | 1.21 | 1.14 | 0.99852 | 9.53% |
| E2a | 7 | 64× | 1.401 | 1.710 | 2.000 | 2.000 | 2 | 0.701 | 12.69 | 1.92 | 0.90654 | 90.01% |
| E2b | 7 | 64× | 0.979 | 0.963 | 1.000 | 1.000 | 1 | 0.979 | 1.19 | 1.19 | 0.99697 | 9.81% |
| E2c | 9 | 500× | 1.010 | 1.092 | 1.000 | 1.000 | 1 | 1.010 | 2.11 | 1.38 | 0.95688 | 39.95% |
| E2d | 8 | 160× | 0.960 | 1.003 | 1.000 | 1.000 | 1 | 0.960 | 1.29 | 1.02 | 0.99772 | 18.41% |
| E3 | 6 | 3× | 9.375 | 13.039 | 10.314 | 13.868 | nan | 0.911 | 2.58 | 1.27 | 0.88813 | 49.72% |
| E3b | 8 | 3000× | 0.790 | 1.506 | 1.000 | 1.000 | 1 | 0.790 | 25.92 | 4.63 | 0.40539 | 94.39% |
| E3c | 8 | 3× | 6.707 | 10.816 | 6.943 | 10.713 | nan | 0.971 | 1.41 | 1.06 | 0.99881 | 23.67% |

Constantes ajustadas:

- E1a: c1 (s por nodo)=6.4165e-07; c2 (s por B(1+log2 N))=1.1340e-07
- E1c: c1 (s por nodo)=1.0343e-06; c2 (s por B(1+log2 N))=1.1180e-07
- E1b: c1 (s por nodo)=3.1443e-07; c2 (s por B(1+log2 N))=1.5805e-07
- E2a: c (s por k·N·M)=6.7731e-10
- E2b: c (s por k·N·M)=7.5132e-10
- E2c: c (s por k·N·M)=3.9262e-10
- E2d: c (s por k·N·M)=3.6252e-10
- E3: c (s por M·V)=2.2246e-07
- E3b: c (s por M·V)=1.9487e-09
- E3c: c (s por M·V)=2.0574e-09

Diagnóstico con modelo ampliado (**hipótesis de sobrecoste, no es el T(n) del informe**: se añaden un término proporcional al trabajo de Python por elemento y una constante; mismo ajuste NNLS relativo):

- E2c: c (k·N·M)=3.7340e-10; c' (k·M)=0.0000e+00; c'' (constante)=1.2385e-04; R²=0.93519; error rel. máx=28.45%
- E2d: c (k·N·M)=3.4425e-10; c' (k·N)=0.0000e+00; c'' (constante)=4.8071e-04; R²=0.99971; error rel. máx=1.57%
- E3b: c (M·V)=1.4607e-09; c' (V)=3.3175e-06; c'' (constante)=0.0000e+00; R²=0.26502; error rel. máx=76.30%
- E3c: c (M·V)=1.9479e-09; c' (V)=0.0000e+00; c'' (constante)=7.7268e-05; R²=0.99903; error rel. máx=3.42%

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

### E2c: tamaños, medianas y cocientes

| M | mediana (ms) | mín (ms) | máx (ms) | T(n) sin ajustar | mediana/T(n) (µs por unidad) | mediana/modelo ajustado |
|---|---|---|---|---|---|---|
| 2000 | 0.654 | 0.642 | 0.670 | 1e+06 | 0.0007 | 1.665 |
| 5000 | 0.932 | 0.915 | 1.229 | 2.5e+06 | 0.0004 | 0.949 |
| 10000 | 1.550 | 1.510 | 2.287 | 5e+06 | 0.0003 | 0.790 |
| 20000 | 3.366 | 3.263 | 4.376 | 1e+07 | 0.0003 | 0.857 |
| 50000 | 9.240 | 8.956 | 9.947 | 2.5e+07 | 0.0004 | 0.941 |
| 100000 | 18.878 | 18.450 | 29.685 | 5e+07 | 0.0004 | 0.962 |
| 200000 | 50.896 | 46.143 | 57.051 | 1e+08 | 0.0005 | 1.296 |
| 500000 | 116.954 | 114.692 | 121.360 | 2.5e+08 | 0.0005 | 1.192 |
| 1000000 | 238.087 | 236.435 | 247.019 | 5e+08 | 0.0005 | 1.213 |

Conteo determinista (corrida aparte, fuera del cronómetro): llamadas a `ganancias_todas` = k = pasos del voraz en todos los tamaños: **True**.

### E2d: tamaños, medianas y cocientes

| N | mediana (ms) | mín (ms) | máx (ms) | T(n) sin ajustar | mediana/T(n) (µs por unidad) | mediana/modelo ajustado |
|---|---|---|---|---|---|---|
| 10 | 2.222 | 2.047 | 2.599 | 5e+06 | 0.0004 | 1.226 |
| 20 | 3.863 | 3.645 | 4.089 | 1e+07 | 0.0004 | 1.065 |
| 50 | 9.156 | 8.976 | 10.051 | 2.5e+07 | 0.0004 | 1.010 |
| 100 | 17.475 | 17.292 | 18.753 | 5e+07 | 0.0003 | 0.964 |
| 200 | 34.892 | 33.980 | 39.996 | 1e+08 | 0.0003 | 0.962 |
| 400 | 68.661 | 67.258 | 71.428 | 2e+08 | 0.0003 | 0.947 |
| 800 | 139.297 | 135.737 | 151.732 | 4e+08 | 0.0003 | 0.961 |
| 1600 | 280.023 | 274.611 | 295.147 | 8e+08 | 0.0004 | 0.966 |

Conteo determinista (corrida aparte, fuera del cronómetro): llamadas a `ganancias_todas` = k = pasos del voraz en todos los tamaños: **True**.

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

### E3b: tamaños, medianas y cocientes

| M | mediana (ms) | mín (ms) | máx (ms) | T(n) sin ajustar | mediana/T(n) (µs por unidad) | mediana/modelo ajustado |
|---|---|---|---|---|---|---|
| 100 | 2.759 | 2.718 | 2.958 | 7.94e+04 | 0.0348 | 17.835 |
| 300 | 3.071 | 3.029 | 3.129 | 2.382e+05 | 0.0129 | 6.615 |
| 1000 | 4.021 | 3.811 | 9.453 | 7.94e+05 | 0.0051 | 2.599 |
| 3000 | 5.884 | 5.772 | 5.952 | 2.382e+06 | 0.0025 | 1.268 |
| 10000 | 12.082 | 12.014 | 12.660 | 7.94e+06 | 0.0015 | 0.781 |
| 30000 | 31.935 | 30.108 | 33.228 | 2.382e+07 | 0.0013 | 0.688 |
| 100000 | 479.003 | 476.040 | 480.383 | 7.94e+07 | 0.0060 | 3.096 |
| 300000 | 1478.940 | 1469.102 | 1494.093 | 2.382e+08 | 0.0062 | 3.186 |

`visitados` = Σ_(r≤k) C(N,r) en todos los tamaños: **True**.

### E3c: tamaños, medianas y cocientes

| N | mediana (ms) | mín (ms) | máx (ms) | T(n) sin ajustar | mediana/T(n) (µs por unidad) | mediana/modelo ajustado |
|---|---|---|---|---|---|---|
| 6 | 0.297 | 0.289 | 0.346 | 1.1e+05 | 0.0027 | 1.310 |
| 8 | 0.429 | 0.423 | 0.474 | 1.85e+05 | 0.0023 | 1.127 |
| 10 | 1.771 | 1.723 | 1.813 | 8.8e+05 | 0.0020 | 0.978 |
| 12 | 7.692 | 7.484 | 8.271 | 3.97e+06 | 0.0019 | 0.942 |
| 14 | 14.343 | 13.906 | 15.026 | 7.355e+06 | 0.0020 | 0.948 |
| 16 | 65.799 | 64.300 | 98.172 | 3.442e+07 | 0.0019 | 0.929 |
| 18 | 314.502 | 304.929 | 327.953 | 1.559e+08 | 0.0020 | 0.981 |
| 20 | 603.550 | 595.153 | 614.241 | 3.023e+08 | 0.0020 | 0.970 |

`visitados` = Σ_(r≤k) C(N,r) en todos los tamaños: **True**.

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

## E1d: conteo determinista de comparaciones del montículo (sin tiempos; `experimentos/conteos.py`)

Se cuentan las comparaciones de claves (`__lt__` contador) en `heapify` y en el ciclo de `asignar` con la versión en C de `heapq` y con la versión en Python (Lib/heapq.py); `reparto_identico` comprueba que la instrumentación no cambia el reparto. Cota exacta por operación (Lema heapq): comparaciones ≤ 2·⌊log2 h⌋ con h el tamaño sobre el que opera `_siftup`.

- E1d_N: constante ajustada de comps_ciclo ≈ c·B(1+log2 N): c=0.9439; R²=0.993757; pendiente log-log de comps_ciclo contra el modelo=1.0951 (esperada 1); pendiente de comps_heapify contra N=1.0024 (esperada 1, o 0 si N es fijo); cociente ciclo máx/mín=1.080; cociente heapify/N entre 1.590 y 1.657; C y Python coinciden en todos: True; reparto idéntico en todos: True; violaciones de la cota exacta: 0.
- E1d_B: constante ajustada de comps_ciclo ≈ c·B(1+log2 N): c=0.9177; R²=1.000000; pendiente log-log de comps_ciclo contra el modelo=0.9999 (esperada 1); pendiente de comps_heapify contra N=0.0000 (esperada 1, o 0 si N es fijo); cociente ciclo máx/mín=1.002; cociente heapify/N entre 1.626 y 1.654; C y Python coinciden en todos: True; reparto idéntico en todos: True; violaciones de la cota exacta: 0.

### E1d_N

| N | B | comps ciclo | B(1+log2 N) | cociente | comps heapify | heapify/N | comps/op mín–máx | cota 2·B·⌊log2 N⌋ | C = Python |
|---|---|---|---|---|---|---|---|---|---|
| 100 | 2000 | 13629 | 15287.7 | 0.8915 | 165 | 1.6500 | 6–9 | 24000 | sí |
| 200 | 2000 | 15576 | 17287.7 | 0.9010 | 318 | 1.5900 | 7–10 | 28000 | sí |
| 400 | 2000 | 17638 | 19287.7 | 0.9145 | 663 | 1.6575 | 8–11 | 32000 | sí |
| 800 | 2000 | 19594 | 21287.7 | 0.9204 | 1288 | 1.6100 | 9–11 | 36000 | sí |
| 1600 | 2000 | 21612 | 23287.7 | 0.9280 | 2646 | 1.6538 | 10–12 | 40000 | sí |
| 3200 | 2000 | 23655 | 25287.7 | 0.9354 | 5232 | 1.6350 | 11–14 | 44000 | sí |
| 6400 | 2000 | 25769 | 27287.7 | 0.9443 | 10501 | 1.6408 | 12–15 | 48000 | sí |
| 12800 | 2000 | 27937 | 29287.7 | 0.9539 | 21141 | 1.6516 | 13–16 | 52000 | sí |
| 25600 | 2000 | 29915 | 31287.7 | 0.9561 | 42227 | 1.6495 | 14–17 | 56000 | sí |
| 51200 | 2000 | 31932 | 33287.7 | 0.9593 | 84454 | 1.6495 | 15–18 | 60000 | sí |
| 102400 | 2000 | 33962 | 35287.7 | 0.9624 | 169122 | 1.6516 | 16–19 | 64000 | sí |

### E1d_B

| N | B | comps ciclo | B(1+log2 N) | cociente | comps heapify | heapify/N | comps/op mín–máx | cota 2·B·⌊log2 N⌋ | C = Python |
|---|---|---|---|---|---|---|---|---|---|
| 1000 | 1000 | 10071 | 10965.8 | 0.9184 | 1647 | 1.6470 | 9–11 | 18000 | sí |
| 1000 | 2000 | 20119 | 21931.6 | 0.9174 | 1644 | 1.6440 | 9–12 | 36000 | sí |
| 1000 | 4000 | 40215 | 43863.1 | 0.9168 | 1650 | 1.6500 | 9–12 | 72000 | sí |
| 1000 | 8000 | 80476 | 87726.3 | 0.9174 | 1654 | 1.6540 | 9–12 | 144000 | sí |
| 1000 | 16000 | 160933 | 175452.5 | 0.9172 | 1632 | 1.6320 | 9–12 | 288000 | sí |
| 1000 | 32000 | 321591 | 350905.1 | 0.9165 | 1637 | 1.6370 | 9–12 | 576000 | sí |
| 1000 | 64000 | 643332 | 701810.2 | 0.9167 | 1626 | 1.6260 | 9–13 | 1152000 | sí |
| 1000 | 128000 | 1287307 | 1403620.4 | 0.9171 | 1654 | 1.6540 | 9–18 | 2304000 | sí |
| 1000 | 256000 | 2576941 | 2807240.8 | 0.9180 | 1629 | 1.6290 | 9–18 | 4608000 | sí |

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

Paso del voraz (E2), mediciones intercaladas, 31 rondas por punto (medianas; entre paréntesis, mínimos). `t_k1` = `seleccionar` con k=1 (un producto + un paso + costo fijo); «consistente» = producto ≤ t_k1:

| N | W (MB) | matvec (ms) | lista `evaluados` (ms) | lista/matvec (mediana; mínimos) | t_k1 (ms) | paso = (t_k3−t_k1)/2 (ms) | matvec/t_k1 | consistente |
|---|---|---|---|---|---|---|---|---|
| 100 | 0.08 | 0.0049 (0.0047–0.0561) | 0.0261 | 5.33; 5.43 | 0.0605 | 0.0441 | 0.08 | sí |
| 200 | 0.32 | 0.0099 (0.0098–0.0468) | 0.0471 | 4.76; 4.74 | 0.0908 | 0.0713 | 0.11 | sí |
| 400 | 1.28 | 0.0223 (0.0218–0.0934) | 0.0929 | 4.17; 4.22 | 0.1592 | 0.1286 | 0.14 | sí |
| 800 | 5.12 | 0.1186 (0.1025–0.3034) | 0.2035 | 1.72; 1.80 | 0.3984 | 0.3509 | 0.30 | sí |
| 1600 | 20.48 | 0.9245 (0.8600–2.2944) | 0.3920 | 0.42; 0.43 | 1.4412 | 1.4827 | 0.64 | sí |
| 3200 | 81.92 | 4.6263 (3.7002–27.2616) | 0.9377 | 0.20; 0.23 | 5.9544 | 5.6418 | 0.78 | sí |

E3b: operaciones por visita de `fuerza_bruta` (`aw*R`, `W[i]@aR`, `R*(1-W[i])`) aisladas, sin recursión; V=794 visitas con N=12:

| M | array (KB) | W (MB) | tiempo de una visita aislada (µs) | ns por elemento | tiempo medido de E3b / V (µs) |
|---|---|---|---|---|---|
| 100 | 1 | 0.0 | 3.45 | 34.480 | 3.48 |
| 300 | 2 | 0.0 | 3.78 | 12.587 | 3.87 |
| 1000 | 8 | 0.1 | 5.45 | 5.448 | 5.06 |
| 3000 | 23 | 0.3 | 8.87 | 2.955 | 7.41 |
| 10000 | 78 | 1.0 | 21.01 | 2.101 | 15.22 |
| 30000 | 234 | 2.9 | 51.46 | 1.715 | 40.22 |
| 100000 | 781 | 9.6 | 792.67 | 7.927 | 603.28 |
| 300000 | 2344 | 28.8 | 2271.48 | 7.572 | 1862.64 |

## E6: políticas de gasto con fallas, uniforme frente a concentrado (variante b; `experimentos/politicas.py`)

Diseño fijado antes de medir en el informe (sec. «Diseño del experimento de políticas»). Modo `ambos`, `certificar=False`, semillas de falla 20261105+j, q ∈ {0, 0.1, 0.2, 0.3}. Bloque P: instancia de la profesora (200 semillas por q>0 y política). Bloque G: `generar(n=15, k=5, B=30, L por defecto)` con T ∈ {3, 6} y densidad ∈ {1.0, 0.3}, 30 instancias por celda (semillas 1..30) y 100 semillas de falla por q>0 y política; en G se promedia por instancia y el IC se calcula sobre las 30 medias. No hay tiempos: se mide calidad (F, U). D_F = F_uniforme − F_concentrado, D_U = U_uniforme − U_concentrado. IC 95 % por t de Student. Conteo +/0/− con |D| ≤ 1e-9 como cero (en G, sobre las medias por instancia). Contraste H0: E[D]=0 bilateral (t de una muestra); corrección de Holm sobre la familia de 6 pruebas {H0^F, H0^U} × q ∈ {0.1, 0.2, 0.3} de cada bloque/celda (5 familias; no se corrige entre familias). **Advertencia:** con la misma semilla las dos políticas no ven las mismas fallas en cuanto alguien se agota en una y no en la otra (`rounds.py` solo sortea nodos no agotados); los pares (D_F, D_U) siguen siendo independientes entre semillas y sus medias son insesgadas.

### Comprobaciones exactas

| Comprobación | Cumple | Detalle |
|---|---|---|
| ok=True en todas las ejecuciones | sí | 85442 ejecuciones, 0 con ok=False |
| P, q=0: D_F=0 | sí | D_F=0.0 |
| P, q=0: U_uniforme = 136.2*ln7 | sí | U_unif=265.03296230133367; 136.2 ln7=265.0329623013336 |
| P, q=0: D_U = 136.2*ln7 - U_conc > 0 | sí | D_U=2.29428123628378; U_conc=262.7386810650499 |
| uniforme y q=0: S_t constante (R_i>=T en S_1) | sí | 121 ejecuciones; con S_t no constante: 0; con R_i<T en S_1 (hipotesis no valida): 0 |
| uniforme: gasto acumulado <= s*d_i+min(s,rho_i) | sí | 42721 ejecuciones uniformes, 0 con violacion |
| umbral q=0.1: media de D_U a < 4 errores estandar del exacto | sí | n=2000; media=0.188246; exacto=0.196531; ee=0.004847; z=-1.709 |
| umbral q=0.3: media de D_U a < 4 errores estandar del exacto | sí | n=2000; media=0.056464; exacto=0.055817; ee=0.005940; z=0.109 |
| umbral q=0.5: media de D_U a < 4 errores estandar del exacto | sí | n=2000; media=-0.028805; exacto=-0.029446; ee=0.005492; z=0.117 |

### Diferencias por celda y q (uniforme − concentrado)

| Bloque | Celda | q | n | D̄_F [IC 95 %] | +/0/− (F) | p Holm (F) | D̄_U [IC 95 %] | +/0/− (U) | p Holm (U) |
|---|---|---|---|---|---|---|---|---|---|
| P | profesora | 0.0 | 1 | 0.0000 [nan, nan] | 0/1/0 | — | 2.2943 [nan, nan] | 1/0/0 | — |
| P | profesora | 0.1 | 200 | 0.0000 [0.0000, 0.0000] | 0/200/0 | 1 | 0.7491 [0.5587, 0.9396] | 123/0/77 | 2.66e-12 |
| P | profesora | 0.2 | 200 | 0.0016 [-0.0016, 0.0048] | 1/199/0 | 0.956 | 0.3054 [0.0431, 0.5678] | 85/0/115 | 0.114 |
| P | profesora | 0.3 | 200 | -0.0049 [-0.0146, 0.0048] | 0/199/1 | 0.956 | 0.2627 [0.0311, 0.4943] | 69/0/131 | 0.114 |
| G | T=3,dens=1.0 | 0.0 | 30 | 0.2638 [0.0068, 0.5208] | 16/9/5 | — | -3.0216 [-7.2383, 1.1952] | 14/2/14 | — |
| G | T=3,dens=1.0 | 0.1 | 30 | 0.2868 [0.1324, 0.4413] | 25/2/3 | 0.00277 | -0.6734 [-2.4446, 1.0978] | 16/0/14 | 0.443 |
| G | T=3,dens=1.0 | 0.2 | 30 | 0.3195 [0.1809, 0.4581] | 25/1/4 | 0.000281 | -0.8394 [-1.8358, 0.1570] | 12/0/18 | 0.191 |
| G | T=3,dens=1.0 | 0.3 | 30 | 0.3513 [0.2206, 0.4821] | 28/0/2 | 3.85e-05 | -1.6276 [-2.5792, -0.6761] | 7/0/23 | 0.00459 |
| G | T=3,dens=0.3 | 0.0 | 30 | 5.6700 [3.6044, 7.7356] | 23/6/1 | — | -0.3722 [-4.4022, 3.6577] | 15/3/12 | — |
| G | T=3,dens=0.3 | 0.1 | 30 | 3.8508 [2.4088, 5.2927] | 26/2/2 | 2.81e-05 | -0.1006 [-2.2879, 2.0867] | 15/0/15 | 0.926 |
| G | T=3,dens=0.3 | 0.2 | 30 | 3.0699 [1.9992, 4.1407] | 29/1/0 | 1.16e-05 | -0.7764 [-2.3710, 0.8181] | 14/0/16 | 0.655 |
| G | T=3,dens=0.3 | 0.3 | 30 | 2.7979 [1.9038, 3.6920] | 29/0/1 | 3.21e-06 | -1.5198 [-2.8623, -0.1774] | 9/0/21 | 0.0836 |
| G | T=6,dens=1.0 | 0.0 | 30 | 11.8290 [8.9679, 14.6901] | 30/0/0 | — | -111.1625 [-125.8616, -96.4634] | 0/0/30 | — |
| G | T=6,dens=1.0 | 0.1 | 30 | 11.5598 [8.7752, 14.3444] | 30/0/0 | 7.06e-09 | -76.7167 [-87.5880, -65.8453] | 0/0/30 | 4.52e-14 |
| G | T=6,dens=1.0 | 0.2 | 30 | 10.8977 [8.1634, 13.6320] | 30/0/0 | 7.06e-09 | -61.0715 [-70.0331, -52.1100] | 0/0/30 | 8.79e-14 |
| G | T=6,dens=1.0 | 0.3 | 30 | 10.9482 [8.2655, 13.6309] | 30/0/0 | 7.06e-09 | -53.3697 [-60.6695, -46.0699] | 0/0/30 | 2.19e-14 |
| G | T=6,dens=0.3 | 0.0 | 30 | 62.0850 [49.8178, 74.3521] | 30/0/0 | — | -100.5071 [-118.5386, -82.4755] | 0/0/30 | — |
| G | T=6,dens=0.3 | 0.1 | 30 | 54.0211 [44.5711, 63.4711] | 30/0/0 | 3.4e-12 | -67.2192 [-79.0894, -55.3490] | 0/0/30 | 3.4e-12 |
| G | T=6,dens=0.3 | 0.2 | 30 | 47.8284 [39.7430, 55.9139] | 30/0/0 | 2.23e-12 | -56.3868 [-65.4589, -47.3147] | 0/0/30 | 1.1e-12 |
| G | T=6,dens=0.3 | 0.3 | 30 | 43.2943 [36.3163, 50.2723] | 30/0/0 | 1.1e-12 | -52.0613 [-59.0221, -45.1006] | 0/0/30 | 1.21e-14 |

### Medias por política (IC 95 %) y auxiliares

| Bloque | Celda | q | Política | F̄ [IC] | Ū [IC] | unidades | Σ_t(B−Σx) | agotados | rondas con #(S_t) < k |
|---|---|---|---|---|---|---|---|---|---|
| P | profesora | 0.0 | concentrado | 436.739 [nan, nan] | 262.739 [nan, nan] | 90.00 | 0.00 | 5.00 | 0.00 |
| P | profesora | 0.0 | uniforme | 436.739 [nan, nan] | 265.033 [nan, nan] | 90.00 | 0.00 | 5.00 | 0.00 |
| P | profesora | 0.1 | concentrado | 435.648 [435.511, 435.786] | 271.324 [270.306, 272.343] | 90.00 | 0.00 | 2.44 | 0.00 |
| P | profesora | 0.1 | uniforme | 435.648 [435.511, 435.786] | 272.073 [271.134, 273.013] | 90.00 | 0.00 | 2.55 | 0.00 |
| P | profesora | 0.2 | concentrado | 434.537 [434.333, 434.741] | 275.303 [274.197, 276.409] | 90.00 | 0.00 | 1.55 | 0.01 |
| P | profesora | 0.2 | uniforme | 434.539 [434.335, 434.742] | 275.608 [274.495, 276.722] | 89.97 | 0.03 | 1.66 | 0.01 |
| P | profesora | 0.3 | concentrado | 433.275 [433.001, 433.548] | 277.339 [276.088, 278.590] | 90.00 | 0.00 | 1.12 | 0.02 |
| P | profesora | 0.3 | uniforme | 433.270 [432.994, 433.546] | 277.602 [276.323, 278.881] | 89.94 | 0.06 | 1.22 | 0.02 |
| G | T=3,dens=1.0 | 0.0 | concentrado | 436.864 [425.037, 448.690] | 279.269 [262.133, 296.405] | 89.53 | 0.47 | 3.10 | 0.13 |
| G | T=3,dens=1.0 | 0.0 | uniforme | 437.128 [425.338, 448.918] | 276.247 [258.948, 293.547] | 84.77 | 5.23 | 4.23 | 0.00 |
| G | T=3,dens=1.0 | 0.1 | concentrado | 436.297 [424.511, 448.083] | 280.763 [265.469, 296.058] | 89.77 | 0.23 | 2.60 | 0.26 |
| G | T=3,dens=1.0 | 0.1 | uniforme | 436.584 [424.812, 448.356] | 280.090 [264.868, 295.312] | 87.26 | 2.74 | 2.74 | 0.17 |
| G | T=3,dens=1.0 | 0.2 | concentrado | 435.564 [423.831, 447.298] | 281.102 [267.476, 294.728] | 89.83 | 0.17 | 2.22 | 0.43 |
| G | T=3,dens=1.0 | 0.2 | uniforme | 435.884 [424.152, 447.616] | 280.263 [266.513, 294.012] | 87.57 | 2.43 | 2.00 | 0.35 |
| G | T=3,dens=1.0 | 0.3 | concentrado | 434.541 [422.880, 446.202] | 279.527 [267.342, 291.713] | 89.86 | 0.14 | 1.96 | 0.65 |
| G | T=3,dens=1.0 | 0.3 | uniforme | 434.892 [423.217, 446.568] | 277.900 [265.506, 290.293] | 87.34 | 2.66 | 1.54 | 0.58 |
| G | T=3,dens=0.3 | 0.0 | concentrado | 355.320 [342.440, 368.199] | 301.013 [286.021, 316.005] | 89.47 | 0.53 | 3.10 | 0.40 |
| G | T=3,dens=0.3 | 0.0 | uniforme | 360.990 [348.227, 373.753] | 300.641 [285.202, 316.080] | 85.03 | 4.97 | 4.13 | 0.10 |
| G | T=3,dens=0.3 | 0.1 | concentrado | 351.704 [339.177, 364.232] | 297.484 [283.840, 311.127] | 89.77 | 0.23 | 2.58 | 0.55 |
| G | T=3,dens=0.3 | 0.1 | uniforme | 355.555 [343.034, 368.076] | 297.383 [283.558, 311.209] | 86.81 | 3.19 | 2.64 | 0.39 |
| G | T=3,dens=0.3 | 0.2 | concentrado | 346.221 [333.918, 358.525] | 292.620 [279.885, 305.356] | 89.83 | 0.17 | 2.26 | 0.75 |
| G | T=3,dens=0.3 | 0.2 | uniforme | 349.291 [336.933, 361.649] | 291.844 [278.935, 304.752] | 86.93 | 3.07 | 1.97 | 0.64 |
| G | T=3,dens=0.3 | 0.3 | concentrado | 339.392 [327.402, 351.381] | 287.154 [275.170, 299.138] | 89.81 | 0.19 | 2.04 | 0.98 |
| G | T=3,dens=0.3 | 0.3 | uniforme | 342.189 [330.103, 354.276] | 285.634 [273.428, 297.840] | 86.56 | 3.44 | 1.58 | 0.89 |
| G | T=6,dens=1.0 | 0.0 | concentrado | 862.426 [839.704, 885.149] | 506.572 [483.026, 530.118] | 176.93 | 3.07 | 8.43 | 1.90 |
| G | T=6,dens=1.0 | 0.0 | uniforme | 874.255 [850.676, 897.835] | 395.410 [369.121, 421.698] | 87.50 | 92.50 | 5.00 | 0.00 |
| G | T=6,dens=1.0 | 0.1 | concentrado | 861.588 [838.981, 884.195] | 510.142 [489.481, 530.803] | 177.61 | 2.39 | 8.14 | 1.99 |
| G | T=6,dens=1.0 | 0.1 | uniforme | 873.148 [849.632, 896.664] | 433.425 [408.916, 457.934] | 108.69 | 71.31 | 4.51 | 0.36 |
| G | T=6,dens=1.0 | 0.2 | concentrado | 860.874 [838.300, 883.448] | 512.276 [492.487, 532.064] | 177.64 | 2.36 | 7.86 | 2.16 |
| G | T=6,dens=1.0 | 0.2 | uniforme | 871.772 [848.331, 895.212] | 451.204 [428.325, 474.084] | 118.81 | 61.19 | 3.96 | 0.70 |
| G | T=6,dens=1.0 | 0.3 | concentrado | 858.729 [836.207, 881.251] | 511.309 [492.194, 530.423] | 177.64 | 2.36 | 7.55 | 2.45 |
| G | T=6,dens=1.0 | 0.3 | uniforme | 869.677 [846.356, 892.999] | 457.939 [436.925, 478.952] | 124.07 | 55.93 | 3.34 | 1.18 |
| G | T=6,dens=0.3 | 0.0 | concentrado | 659.895 [635.169, 684.621] | 532.667 [508.022, 557.311] | 175.07 | 4.93 | 8.43 | 2.33 |
| G | T=6,dens=0.3 | 0.0 | uniforme | 721.980 [696.453, 747.507] | 432.159 [406.782, 457.537] | 88.43 | 91.57 | 4.97 | 0.20 |
| G | T=6,dens=0.3 | 0.1 | concentrado | 656.956 [632.921, 680.992] | 529.943 [507.826, 552.060] | 177.20 | 2.80 | 8.10 | 2.39 |
| G | T=6,dens=0.3 | 0.1 | uniforme | 710.977 [686.026, 735.929] | 462.724 [439.146, 486.301] | 109.45 | 70.55 | 4.41 | 0.76 |
| G | T=6,dens=0.3 | 0.2 | concentrado | 650.822 [627.013, 674.630] | 527.215 [505.887, 548.542] | 177.52 | 2.48 | 7.72 | 2.61 |
| G | T=6,dens=0.3 | 0.2 | uniforme | 698.650 [674.033, 723.268] | 470.828 [448.438, 493.218] | 118.43 | 61.57 | 3.83 | 1.26 |
| G | T=6,dens=0.3 | 0.3 | concentrado | 640.220 [616.666, 663.774] | 521.713 [501.131, 542.296] | 177.51 | 2.49 | 7.45 | 2.94 |
| G | T=6,dens=0.3 | 0.3 | uniforme | 683.514 [659.316, 707.713] | 469.652 [448.342, 490.962] | 122.67 | 57.33 | 3.22 | 1.79 |

### Conjetura (no demostrada): E[D_U] decrece con q; IC de D̄_U(0.1) − D̄_U(0.3)

| Bloque | Celda | n | Diferencia media | IC 95 % | IC excluye 0 |
|---|---|---|---|---|---|
| P | profesora | 200 | 0.4864 | [0.2199, 0.7529] | sí |
| G | T=3,dens=1.0 | 30 | 0.9542 | [-0.5600, 2.4685] | no |
| G | T=3,dens=0.3 | 30 | 1.4192 | [-0.1718, 3.0103] | no |
| G | T=6,dens=1.0 | 30 | -23.3470 | [-29.0637, -17.6302] | sí |
| G | T=6,dens=0.3 | 30 | -15.1579 | [-22.7985, -7.5173] | sí |

### Instancia del umbral (Proposición del informe), simulación frente a valor exacto

| q | n | D̄_U simulada | D_U exacta | error estándar | z | D̄_F simulada | D_F exacta (1−q)² |
|---|---|---|---|---|---|---|---|
| 0.1 | 2000 | 0.188246 | 0.196531 | 0.004847 | -1.71 | 0.7960 | 0.8100 |
| 0.3 | 2000 | 0.056464 | 0.055817 | 0.005940 | 0.11 | 0.4845 | 0.4900 |
| 0.5 | 2000 | -0.028805 | -0.029446 | 0.005492 | 0.12 | 0.2480 | 0.2500 |

## Duración por experimento (s)

- E1: 14.3
- E2: 9.1
- E3: 38.3
- E4: 1.7
- E5: 0.0
- E1c: 7.2
- D: 43.2
- E2c: 6.2
- E2d: 7.2
- E3b: 13.7
- E3c: 7.6
- E1d: 7.3
- D2: 6.6
- E6: 202.7

## Interpretación

Las cifras citadas son las de las tablas de este mismo archivo (salen de la ejecución). **[M]** = medido; **[H]** = hipótesis no comprobada.

**Lectura general.** En los barridos de presupuesto o de cupo (E1b, E2b), donde el término dominante es el que crece, la pendiente medida coincide con la del modelo (E1b: 0.977 medida frente a 0.987 del modelo; E2b: 0.979 frente a 1.000) y el cociente tiempo/modelo varía menos de 1.21×. [M] En los barridos en N (E1a, E1c, E2a) la coincidencia es solo asintótica y llega tarde, por las razones siguientes. Los tamaños son pequeños para un modelo con constantes de Python (CPython interpreta cada línea), así que lo que se valida es la clase de crecimiento y no la constante.

**E1a/E1c (reparto, N creciente) — anomalía y diagnóstico.** [M] En E1a (B=2000) el cociente tiempo/T(n) con T(n)=N+B(1+log2 N) sube de 0.155 a 0.512 µs por unidad, la pendiente de la mitad superior es 0.812 frente a 0.451 del modelo y el error relativo máximo del ajuste de dos constantes es 25.8 %. Con B=20000 (E1c) el efecto se atenúa pero no desaparece: pendiente de la mitad superior 0.424 frente a 0.162, error máximo 14.1 %. Lo que explica el diagnóstico (tabla de fases) es: (1) **[M] la «unidad» del modelo no es una sola.** Con B=0 (solo la parte Θ(N): comprensión, `heapify` y suma final) `asignar` cuesta unos 600–890 ns por nodo y casi constante a partir de N=400 (comprensión 322–508 ns, `heapify` 63–82 ns, suma de utilidades 197–395 ns por nodo), mientras que una unidad de B(1+log2 N) cuesta del orden de 0.15–0.22 µs. El cociente tiempo/T(n) con pesos iguales es por tanto una mezcla de dos costos unitarios y sube mecánicamente cuando pasa de dominar el término B·log N (N pequeño) a dominar el término N (N grande). No es un fallo del modelo: es la razón de ajustar dos constantes. (2) **[M] el costo por iteración del ciclo crece más rápido que log N.** El ciclo cuesta 1129 ns por iteración con N=100 y 3913 ns con N=102400 (×3.5), mientras que 1+log2 N crece ×2.3 (de 7.6 a 17.6). Sin la traza el ciclo pasa de 628 a 2681 ns (×4.3). Esa diferencia de ~1.5× (con traza) sobre lo que explica el logaritmo es la que impide que el ajuste con c2 constante sea mejor. (3) **[H] causa de (2): jerarquía de memoria.** Con N grande el montículo (lista de tuplas de Python, con objetos float y enteros dispersos en memoria) deja de caber en caché y cada descenso por el montículo falla más en caché; es consistente con que el aumento aparezca entre N=6400 y N=102400, pero no lo comprobé con contadores de hardware. (4) **[M, descartada como causa principal]** la hipótesis de que la parte Θ(N) tenga un costo por nodo creciente con N: con B=0 el costo por nodo es plano (892, 669, 623, 604, 599, 640 ns para N=100…102400), así que la jerarquía de memoria afecta al ciclo del montículo y no a las fases lineales. (5) **[M, inconcluso]** el recolector de basura: desactivarlo cambió el tiempo entre −39 % y +15 % sin signo consistente, o sea que el ruido de la medición es mayor que su efecto; no lo identifico como causa. Conclusión para el informe: el crecimiento de `asignar` en N es el esperado (lineal en N más B·log N, pendiente 1 en B en E1b), pero con N entre 10² y 10⁵ la constante de la parte B·log N no es constante (crece ~1.5× por encima del logaritmo), de modo que la pendiente log-log en N queda por debajo de lo que daría un régimen asintótico limpio.

**E1d (reparto, conteo determinista de comparaciones; sin tiempos).** [M] Se instrumentó el montículo sin tocar `src/` (claves con `__lt__` contador, `experimentos/conteos.py`); el reparto instrumentado es idéntico al original en los 20 puntos (`x`, utilidad y unidades), y la versión en C de `heapq` y la de Python (Lib/heapq.py) hacen exactamente las mismas comparaciones en `heapify` y en el ciclo en los 20 puntos. En E1d_N (B=2000, N=100…102400) las comparaciones del ciclo son 0.8915·B(1+log2 N) con N=100 y 0.9624·B(1+log2 N) con N=102400 (cociente máx/mín 1.080; ajuste c=0.9439, R²=0.993757; pendiente de comparaciones contra el modelo 1.0951), y las de `heapify` son entre 1.590·N y 1.657·N (pendiente contra N: 1.0024). En E1d_B (N=1000, B=1000…256000) las comparaciones del ciclo son proporcionales a B(1+log2 N): c=0.9177, R²=1.000000, pendiente 0.9999, cociente máx/mín 1.002; `heapify` queda en 1626–1654 comparaciones (constante en B). Por operación, las comparaciones nunca superaron 2·⌊log2 h⌋ (0 violaciones en los 20 puntos) y esa cota se alcanzó (máximo 18 = 2·⌊log2 1000⌋ en E1d_B con B≥128000). Conclusión [M]: el conteo de operaciones coincide con T(N,B)=Θ(N+B(1+log2 N)); la pendiente 1.0951 (no exactamente 1) refleja que el modelo lleva un «+1» por iteración que no es una comparación (promedio de 16.98 comparaciones por iteración con N=102400 frente a log2 N=16.64), y por eso el cociente sube lentamente de 0.89 a 0.96. **Efecto sobre la anomalía de E1a/E1c:** el costo por iteración del ciclo en tiempo crece ×3.5 entre N=100 y N=102400, mientras que las comparaciones por iteración crecen ×2.5 (6.81 → 16.98, de 13629/2000 a 33962/2000). El conteo explica ×2.5 de ×3.5; el factor restante, ≈1.4 por comparación, no está en el conteo de operaciones. [H, no comprobada] jerarquía de memoria (cada comparación toca tuplas y floats de Python dispersos). No hay contadores de hardware que lo confirmen.

**E2a (voraz en modo k, N creciente, M=N) — anomalía y diagnóstico.** [M] La pendiente de la mitad superior es 1.710 (esperada 2) y el cociente tiempo/modelo cae de ×10.0 sobre el ajuste con N=100 a 0.79 con N=6400; el R² del modelo c·k·N·M es 0.90654 (el ajuste con modelo ampliado no se guarda para E2a en los CSV, por lo que no se cita su R²). [M] Diagnóstico (segunda medición, 31 rondas por punto con las partes intercaladas; reemplaza a una primera tabla de 9 repeticiones que era internamente inconsistente: en N=1600 daba paso completo < producto): la construcción de la lista `evaluados` (trabajo de Python por candidato) cuesta 5.33, 4.76, 4.17 y 1.72 veces el producto `W@(a·R)` con N=100, 200, 400 y 800, y 0.42 y 0.20 veces con N=1600 y 3200 (comparando mínimos: 5.43, 4.74, 4.22, 1.80, 0.43, 0.23). Todas las filas son consistentes (producto ≤ `seleccionar` con k=1); la fracción que el producto representa de `seleccionar` con k=1 es 0.08, 0.11, 0.14, 0.30, 0.64 y 0.78. Es decir, el producto domina (más de la mitad del tiempo) solo desde N=1600; con N≤800 domina el trabajo de Python por candidato, Θ(k·N). Esto corrige la frase de la versión anterior (producto dominante desde N≥800): en N=800 la lista todavía cuesta 1.7 veces el producto. El ruido sigue siendo visible en los máximos del producto (por ejemplo 27.3 ms frente a una mediana de 4.6 ms en N=3200), pero las medianas y los mínimos coinciden. [H] Con N=6400 la matriz ocupa 328 MB y el producto está limitado por ancho de banda de memoria; el cociente tiempo/modelo sigue bajando (0.88, 0.83, 0.79). Conclusión: la clase Θ(k·N·M) con M=N se observa solo para N≳1600; por debajo domina un sobrecosto Θ(k·N) de Python, medido.

**E2c y E2d (voraz con W rectangular N×M; separan los factores de Θ(k·N·M)).** [M] En ambos, las llamadas a `ganancias_todas` son exactamente k=10 y los pasos del voraz son 10 en todos los tamaños (conteo en corrida aparte, fuera del cronómetro; 9 + 8 tamaños). E2d (M=50000, k=10, N=10…1600, 160×; W llega a 640 MB): pendiente 0.960 (todos) y 1.003 (mitad superior) frente a 1; cociente tiempo/modelo entre 1.226 (N=10) y 0.947, con máx/mín 1.29 en todo el rango y 1.02 en la mitad superior; R² 0.99772; constante 3.63e-10 s por unidad k·N·M. Los únicos puntos fuera del 5 % son N=10 (1.226) y N=20 (1.065), compatibles con un costo fijo por llamada (el modelo ampliado da 4.8e-4 s de constante, R² 0.99971). E2c (N=50, k=10, M=2000…1 000 000, 500×; W llega a 400 MB): pendiente 1.010 (todos) y 1.092 (mitad superior); el cociente máx/mín es 2.11 en todo el rango y 1.38 en la mitad superior; R² 0.95688; error relativo máximo 39.95 %; constante 3.93e-10. La pendiente es ≈1 sobre 500×, pero el costo por unidad no es constante: es mínimo (0.79 sobre el ajuste) hacia M=10⁴ y sube a 1.19–1.30 con M≥2·10⁵, y con M=2000 es 1.665 (costo fijo). [H, no comprobada] Con M≥2·10⁵ la matriz (80 MB o más) ya no cabe en caché y el producto queda limitado por memoria; no explico por qué el costo por unidad de E2c (≈0.47 ns con M≥2·10⁵) es ≈25 % mayor que el de E2d (≈0.35 ns) estando ambos fuera de caché. Resumen [M]: los tres factores de k·N·M se observan por separado con pendiente ≈1 (k: E2b 0.979; N: E2d 1.003 arriba; M: E2c 1.010 todos / 1.092 arriba), con constante que varía entre ≈0.35 y ≈0.47 ns por unidad según la forma de la matriz; eso confirma la clase de crecimiento y no la constante.

**E3, E3b y E3c (fuerza bruta).** [M] `visitados` coincide con Σ_{r≤k} C(N,r) en los tres barridos (6, 8 y 8 tamaños). E3 (M=N, N=9…24): el tiempo crece ~10⁴×, la pendiente de log t contra log del modelo ajustado es 0.911 y el cociente tiempo/(M·V) baja de 0.44 a 0.17 µs (máx/mín 2.58×): no se estabiliza porque con M pequeño (≤24) el costo por visita es sobre todo sobrecarga de Python/NumPy, no M. **E3c (M=5000 fijo, N=6…20, k=⌊N/3⌋, V de 22 a 60460, 2748×):** con M grande el cociente tiempo/(M·V) sí se estabiliza: 0.0020 µs por unidad para N≥10 (0.0027 y 0.0023 para N=6 y 8), cociente máx/mín 1.41 en todo el rango y 1.06 en la mitad superior, pendiente de log t contra log del modelo 0.971, R² 0.99881, constante 2.06e-9 s por unidad M·V. [M] Esto confirma que el crecimiento en V es el de Σ C(N,r) cuando el costo por visita es el de M. **E3b (N=12, k=4, V=794 fijos, M=100…300000, 3000×):** no es proporcional a M en todo el rango: pendiente 0.790 (todos) y 1.506 (mitad superior), cociente máx/mín 25.92, R² 0.40539. Por visita, el tiempo es 3.48 µs con M=100, 40.22 µs con M=30000 y 603.28 µs con M=100000: entre M=30000 y M=10⁵ (×3.3 en M) el tiempo se multiplica por 15. [M] El salto no viene del algoritmo: las tres operaciones NumPy que `fuerza_bruta` hace por visita (`aw*R`, `W[i]@aR`, `R*(1-W[i])`), medidas aisladas sin recursión, dan 51.46 µs con M=30000 y 792.67 µs con M=100000 (×15.4), con 1.715 y 7.927 ns por elemento. Por tramos sí hay proporcionalidad: ≈1.7–2.1 ns por elemento con M=10⁴–3·10⁴, y ≈7.6–7.9 ns por elemento con M=10⁵–3·10⁵ (≈4× más); con M≤3000 domina el costo fijo por visita (≈3.5 µs). [H, no comprobada] la causa es de NumPy y memoria: a partir de arreglos de ≈780 KB (M=10⁵) los temporales dejan de caber en la caché cercana o el asignador devuelve esos bloques al sistema en cada visita. No tengo contadores que lo distingan. Conclusión: V (E3c) queda confirmado como factor del crecimiento; la proporcionalidad a M no es lineal pura sino por tramos, con un salto de ≈4× en la constante entre ≈234 KB y ≈781 KB por arreglo.

**E4.** [M] Ninguna de las 600 instancias queda por debajo de la cota 1−(1−1/k)^k ni de 1−1/e (0 y 0); el mínimo observado es 0.847 y la mediana 1.0 (el voraz suele ser óptimo en estas familias). En las instancias ajustadas con k=2, 3, 4, 5 la razón coincide con la cota hasta 1.1·10⁻¹⁶, es decir, la cota es ajustada para el voraz.

**E5.** [M] En 500 instancias pequeñas `asignar` coincide con la programación dinámica; la diferencia absoluta máxima de utilidad es la de la tabla (orden de 10⁻¹⁴, error de coma flotante) y todas las asignaciones son factibles.

**E6 (políticas de gasto con fallas, variante b; tablas de la sección E6 de este archivo).** Lectura honesta: **no hay política que domine**; el signo de D_U depende de la celda y D_F favorece al uniforme donde se distingue de cero. [M] Comprobaciones exactas: `ok` en las 85442 ejecuciones; con q=0 en el bloque P, D_F=0 y D_U=2.2943 (U_uniforme = 136.2·ln7 = 265.0330, U_concentrado = 262.7387); S_t constante con uniforme y q=0 en las 121 ejecuciones; cota de gasto acumulado del uniforme sin violaciones en 42721 ejecuciones; en la instancia del umbral (2000 semillas) las medias de D_U están a |z| ≤ 1.71 del valor exacto (0.188246 frente a 0.196531, 0.056464 frente a 0.055817, −0.028805 frente a −0.029446). [M] **Bloque P** (instancia de la profesora): D_F es nula en casi todas las semillas (0/200/0, 1/199/0 y 0/199/1 en +/0/− para q=0.1, 0.2, 0.3; p Holm ≥ 0.956); D̄_U vale 0.7491 [0.5587, 0.9396] con q=0.1 (123 positivas, 77 negativas, p Holm 2.7e-12), 0.3054 [0.0431, 0.5678] con q=0.2 y 0.2627 [0.0311, 0.4943] con q=0.3; en estos dos últimos el IC sin corregir excluye 0, pero con Holm p=0.114 y no se rechaza H0. El uniforme gana en promedio en U, pero en 77, 115 y 131 de 200 semillas (q=0.1, 0.2, 0.3) pierde. **Bloque G**: en F gana el uniforme en las 4 celdas y los 3 valores de q (p Holm ≤ 0.0028); la ventaja es 0.29–0.35 con T=3 y densidad 1, 2.8–3.9 con T=3 y densidad 0.3, 10.9–11.6 con T=6 y densidad 1, y 43.3–54.0 con T=6 y densidad 0.3. En U el signo depende de T: con T=3 el IC de D̄_U incluye 0 salvo en densidad 1 con q=0.3 (−1.6276 [−2.5792, −0.6761], p Holm 0.0046); con T=6 gana el concentrado en las 30 instancias de cada celda y cada q (D̄_U entre −76.7 y −52.1, p Holm ≤ 4.5e-14). [M] Auxiliares con T=6: el uniforme deja sin usar 55.9–71.3 de las 180 unidades de presupuesto de ronda con q>0 (92.5 y 91.6 con q=0), el concentrado menos de 5; el concentrado agota 7.5–8.4 nodos y tiene 1.9–2.9 rondas con |S_t|<k, el uniforme 3.2–5.0 nodos agotados y 0–1.8 rondas incompletas. [H, no aislada] Con R_i en [10, 24] y T=6 el tope uniforme ⌈R_i/m⌉ es de 2–4 unidades; con k=5 la suma de topes queda por debajo de B=30, el reparto no consume el presupuesto de ronda y U baja; el concentrado, en cambio, agota nodos y rota los participantes, lo que reparte las unidades entre más nodos con ganancia marginal alta, pero deja rondas sin cupo completo y F menor. No se hizo un experimento que separe estas dos causas. **Conjetura E[D_U] decreciente en q** (IC de D̄_U(0.1) − D̄_U(0.3)): [M] se cumple en el bloque P (0.4864 [0.2199, 0.7529]); no se puede afirmar con T=3 (los dos IC incluyen 0); y se contradice con T=6, donde la diferencia es negativa (−23.3470 [−29.0637, −17.6302] con densidad 1 y −15.1579 [−22.7985, −7.5173] con 0.3): ahí D̄_U crece hacia 0 al subir q. Alcance: instancia de la profesora y generador de D-36 con N=15, k=5, B=30; una distribución con B menor o con R_i mayores podría invertir los signos. La misma semilla no reproduce las mismas fallas en las dos políticas cuando un nodo se agota (`rounds.py` solo sortea nodos no agotados); las medias siguen siendo insesgadas, pero no hay reducción de varianza por pareo.


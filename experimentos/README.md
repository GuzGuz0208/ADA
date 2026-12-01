# Validación experimental (T13)

Arnés que mide `ada_g2` (sin modificarlo), ajusta el T(n) teórico y escribe en `results/experimentos/`.

## Reproducir (desde la raíz del repositorio)

```
.venv/Scripts/python.exe -m experimentos                      # barrido completo (~1.5 min), semilla 20261105
.venv/Scripts/python.exe -m experimentos --rapido --salida /ruta/tmp   # humo: tamaños pequeños, segundos
.venv/Scripts/python.exe -m experimentos --exp E1c D          # solo algunos (sobrescribe solo sus archivos)
.venv/Scripts/python.exe -m experimentos --solo-resumen       # regenera RESUMEN.md desde los CSV, sin medir
```

Opciones: `--exp {E1,E1c,E1d,E2,E2c,E2d,E3,E3b,E3c,E4,E5,D,D2}`, `--semilla`, `--reps` (>= 5), `--rapido`, `--salida`, `--sin-graficas`.

| Id | Qué mide | Modelo contrastado |
|---|---|---|
| E1a/E1b/E1c | `allocate.asignar`, topes r_i > B: N creciente (B=2000 y B=20000) y B creciente | c1·N + c2·B(1+log2 N) |
| E2a/E2b | `select.seleccionar` modo `k`: N creciente (k=10) y k creciente (N=800) | c·k·N·M, M=N |
| E3 | `exact.fuerza_bruta`, k=⌊N/3⌋; compara `visitados` con Σ C(N,r) | c·M·V |
| E4 | razón voraz/óptimo en 3 familias x 200 instancias + instancia ajustada | cota 1−(1−1/k)^k y 1−1/e |
| E5 | `asignar` frente a `exact.dp_reparto`, 500 instancias | igualdad hasta 1e-9 |
| E1d | conteo determinista de comparaciones del montículo en `asignar` (C y Python puro), sin tiempos | c·B(1+log2 N) y N |
| E2c/E2d | `voraz` con W rectangular: M creciente (N=50) y N creciente (M=50000), k=10; cuenta llamadas a `ganancias_todas` | c·k·N·M |
| E3b/E3c | fuerza bruta con M creciente (N=12, k=4) y con V creciente (M=5000) | c·M·V |
| D / D2 | diagnóstico de sobrecostes (fases de `asignar`, GC, paso del voraz, operaciones por visita); D2 repite solo el paso del voraz y E3b | solo diagnóstico |

## Protocolo (D-11)

`time.perf_counter`; un calentamiento sin medir por punto y otro global de ~0.6 s; mediana de >= 5 repeticiones (mín., máx. y MAD en el CSV); solo se cronometra la llamada al algoritmo; `gc.collect()` antes de cada repetición (fuera del cronómetro). Instancias generadas con `numpy.random.default_rng([semilla, id, tamaño])` con la distribución del generador (a en [5,15], w en [0.1,0.9]); las matrices W se construyen directamente (sin pasar por JSON) para tamaños que el generador no soportaría.

**Hilos.** `experimentos/__init__.py` fija `OMP/OPENBLAS/MKL_NUM_THREADS=1` antes de importar NumPy (cámbielo con `ADA_EXP_HILOS`). Motivo: el producto matriz-vector está limitado por memoria y con varios hilos el tiempo depende de la carga del sistema; con 1 hilo T(n) es un costo secuencial, que es el modelo del informe. Si NumPy ya estaba importado (p. ej. bajo `pytest`) el cambio no surte efecto; los metadatos lo registran.

## Salidas

CSV por barrido (`E1a_seed20261105_v0.1.0.csv`, ...), PNG, `ajustes_*.csv`, `DIAG_*.csv`, `metadatos_*.json` (entorno) y `RESUMEN.md`. La interpretación de `RESUMEN.md` sale de `notas_interpretacion.md`, que se edita a mano a partir de los números reales; **[M]** = medido, **[H]** = hipótesis.

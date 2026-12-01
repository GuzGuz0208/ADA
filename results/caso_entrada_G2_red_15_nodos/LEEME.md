# Caso `entrada_G2_red_15_nodos`: resultados generados por `ada_g2` 0.1.0

- **Generado:** 2026-12-01T08:30:30-05:00 (hora local de la maquina que ejecuto el programa).
- **Version del paquete:** `ada_g2` 0.1.0; Python 3.12.10 en Windows-11-10.0.26300-SP0.
- **Entrada:** `entrada_G2_red_15_nodos.json` (SHA-256 `d643788fd73415419baaa3b5c18694bd837d671630a0907ce1a483d64842b9ca`).
- **Parametros:** N=15, T=3, k=5, B=30, L=24; modo `ambos`, politica `concentrado`, q=0.0, semilla 20261105.
- **Comando que genero esta carpeta:** `python -m ada_g2 run --input entrada_G2_red_15_nodos.json --out <carpeta_salida> --modo ambos --politica concentrado --q 0.0 --seed 20261105 --repeticiones 5` (con `<carpeta_salida>` = la carpeta padre de esta).
- **Resultado de la verificacion:** TODO CUMPLE (restricciones y certificados).

Estos archivos los escribe el programa y se **sobrescriben** cada vez que se ejecuta con el mismo `--out`.

## Archivos

| archivo | contenido |
|---|---|
| `resultado.json` | Resultado completo. Campos: `version`, `caso`, `entorno` (Python y plataforma; lo unico que depende de la maquina), `procedencia` (version, archivo y SHA-256 de la entrada, comando equivalente, semilla, modo, politica, q), `parametros`, `avisos`, `rondas` (por ronda: `disponibles`, `seleccion`, `detalle_seleccion` con las tres heuristicas, `f`, `costo_participacion`, `topes_antes`, `topes_efectivos`, `reparto`, `unidades_asignadas`, `gasto_ruido`, `utilidad`, `verificacion_restricciones`, `certificado_reparto`, `certificado_seleccion`, `comparacion_exacto`), `totales`, `verificacion_global`, `todo_cumple`. Determinista salvo `entorno`. |
| `tiempo.csv` | Tiempos de ejecucion, **en segundos**. Columnas: `fase`, `repeticiones` (numero de muestras), `mediana_s`, `minimo_s`, `maximo_s`. Cambia en cada ejecucion. |
| `traza.md` | Traza legible: por ronda, la seleccion paso a paso (ganancia marginal de cada paso y de los candidatos), el reparto unidad a unidad (ganancia marginal de cada unidad), la tabla de verificacion de restricciones, los certificados y la comparacion con el exacto. Determinista. |
| `traza.csv` | La misma traza, una fila por evento. Columnas: `ronda`, `fase` (`seleccion`, `seleccion_candidato`, `reparto`, `verificacion`, `certificado`), `heuristica_o_restriccion`, `paso`, `nodo`, `valor` (ganancia marginal, valor verificado o medida del certificado), `detalle`. Determinista. |
| `LEEME.md` | Este archivo (unico con fecha y hora). |

## Verificacion de restricciones (por ronda)

Cada fila de `verificacion_restricciones` tiene `restriccion`, `descripcion`, `valor` (lo calculado en esta ronda), `limite`, `aplica` (si el modo la declara activa) y `cumple`. Filas: `|S|<=k`, `sum c<=L`, `sum x<=B`, `x_i<=tope_i`, `x_i<=restante_i`, `x_i>=0 entero`, `x_i entero (tipo)`, `S subconjunto de disponibles`, `S sin repetidos`, `S indices validos`, `sum x = unidades de la traza`, `f incremental = f directa`. Ademas, `verificacion_global` comprueba `sum_t x_it<=R_i`.

## Cronometraje (protocolo del codigo, `cli.py`)

1. `carga_json` se mide 5 veces (una por repeticion) sin calentamiento.
2. Se ejecuta una vez `rounds.ejecutar` como **calentamiento, sin medir**.
3. Se ejecuta `rounds.ejecutar` 5 veces (`--repeticiones`, 5 por defecto); dentro, cada fase se mide con `time.perf_counter` (reloj monotono de alta resolucion).
4. Para cada fase, `tiempo.csv` informa la mediana, el minimo y el maximo de sus muestras, en segundos. Las medianas se toman por fase de forma independiente, asi que la suma de medianas de las fases no tiene por que coincidir con la mediana de `pipeline_total`.
5. `referencia_exacta (1 corrida)` se mide una sola vez, sobre la ultima repeticion.

No se mide la escritura de archivos ni la impresion en pantalla.

| fase | que mide |
|---|---|
| `carga_json` | leer y validar el JSON de entrada (`io.cargar`); se mide en cada una de las N repeticiones, sin calentamiento previo |
| `seleccion` | Parte 2 (`select.seleccionar`: voraz por ganancia, por razon y mejor singleton), sumada sobre las T rondas |
| `reparto` | Parte 1 (`allocate.asignar`: voraz con monticulo, unidad a unidad), sumada sobre las T rondas |
| `verificacion` | `rounds.verificar_ronda` (filas de verificacion de restricciones), sumada sobre las T rondas |
| `certificados` | certificado de dualidad del reparto + cota por programa lineal de la seleccion (D-14), sumados sobre las T rondas |
| `seleccion_r<t>` | seleccion de la ronda t sola |
| `reparto_r<t>` | reparto de la ronda t sola |
| `pipeline_total` | toda la llamada a `rounds.ejecutar` (T rondas: disponibles, seleccion, reparto, verificacion, certificados, comprobacion f incremental = f directa y verificacion global) |
| `referencia_exacta (1 corrida)` | `rounds.comparar_exacto`: fuerza bruta de la seleccion y programacion dinamica del reparto en las T rondas; UNA sola corrida (repeticiones = 1), sobre la ultima repeticion; solo se calcula si N <= 20 |

### Tiempos de esta ejecucion (copia de `tiempo.csv`, segundos)

| fase | repeticiones | mediana_s | minimo_s | maximo_s |
|---|---|---|---|---|
| carga_json | 5 | 0.000500300 | 0.000421800 | 0.006494600 |
| seleccion | 5 | 0.001135000 | 0.001060000 | 0.001193600 |
| reparto | 5 | 0.000107400 | 0.000101400 | 0.000118700 |
| verificacion | 5 | 0.000072600 | 0.000066000 | 0.000084900 |
| certificados | 5 | 0.004777600 | 0.004411200 | 0.004802300 |
| seleccion_r1 | 5 | 0.000374000 | 0.000349800 | 0.000396400 |
| reparto_r1 | 5 | 0.000035300 | 0.000034000 | 0.000054800 |
| seleccion_r2 | 5 | 0.000374900 | 0.000353700 | 0.000376500 |
| reparto_r2 | 5 | 0.000034600 | 0.000032700 | 0.000035900 |
| seleccion_r3 | 5 | 0.000384000 | 0.000356500 | 0.000448100 |
| reparto_r3 | 5 | 0.000036400 | 0.000031200 | 0.000036800 |
| pipeline_total | 5 | 0.006254800 | 0.005790800 | 0.006286100 |
| referencia_exacta (1 corrida) | 1 | 0.048839700 | 0.048839700 | 0.048839700 |

## Regenerar sin sobrescribir

Desde la raiz del repositorio, con otra carpeta de salida (aqui `results_nuevo/`):

```
python -m ada_g2 run --input entrada_G2_red_15_nodos.json --out results_nuevo/ --modo ambos --politica concentrado --q 0.0 --seed 20261105 --repeticiones 5
```

(`--input` es la ruta al archivo `entrada_G2_red_15_nodos.json`; en este repositorio el caso docente esta en `project-docs/`.) La carpeta nueva `results_nuevo/caso_entrada_G2_red_15_nodos/` se puede comparar con esta: `resultado.json`, `traza.md` y `traza.csv` deben coincidir (salvo `entorno` si cambia la maquina); `tiempo.csv` y este `LEEME.md` cambian en cada ejecucion.

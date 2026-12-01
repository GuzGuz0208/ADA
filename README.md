# ADA 2026-B — Grupo 2 · Proyecto Red
## Subproyecto 2: Reparto de presupuesto y selección de participantes

## 1. Identificación

| Campo | Valor |
|---|---|
| Curso | Análisis y Diseño de Algoritmos, 2026-B |
| Profesora | Luz Enith Guerrero |
| Universidad | Universidad de Caldas (Facultad de Inteligencia Artificial e Ingenierías) |
| Subproyecto | 2 — Reparto de presupuesto y selección de participantes (Grupo 2) |
| Integrante | Juan Esteban Guzmán Henao (trabajo individual) |
| Repositorio | https://github.com/GuzGuz0208/ADA |
| Rama | `main` |
| Versión del paquete | 0.1.0 (`src/ada_g2/__init__.py`, `pyproject.toml`) |
| Primera entrega | 2026-11-06, etiqueta `v0.1-primera-entrega` |
| Entrega final | en preparación; este README describe el estado actual del repositorio |

> Pendiente de confirmar por el integrante: que el repositorio sea accesible para la profesora (público o por invitación).

## 2. Qué resuelve

Una red de N nodos entrena un modelo durante T rondas. En cada ronda se resuelven dos problemas encadenados (Parte 2 y luego Parte 1):

- **Parte 2 — selección de participantes (NP-difícil).** Elegir un subconjunto S de nodos con |S| ≤ k y Σ costo ≤ L que maximice la utilidad conjunta f(S) = Σ_j a_j·[1 − Π_{i∈S}(1 − w_ij)]. Se demuestra NP-dureza por reducción desde Cobertura Máxima (informe, Sección 2). Algoritmo: voraz por ganancia marginal; con garantía 1 − (1 − 1/k)^k ≥ 1 − 1/e **solo en el modo `k`** (cupo sin costo). Con cupo y costo a la vez no se afirma garantía teórica (R-01); se certifica a posteriori.
- **Parte 1 — reparto del presupuesto de ruido (exacto, polinomial en N y pseudo-polinomial en B).** Repartir B unidades enteras entre los participantes para maximizar Σ a_i·ln(1 + x_i), con tope por nodo. Algoritmo voraz con montículo, T(N, B) = O(N + B log N), óptimo (teorema de optimalidad, informe Sección 3.1).

Supuestos de modelado (D-01…D-13, más D-21 a D-29) en `agent/DECISIONS.md` y en la Sección 1.5 del informe. Los principales: u_i(x) = a_i·ln(1+x) (D-01); f de cobertura probabilística con w_ii = 1 (D-02); selección con cupo y costo a la vez (D-03); grafo no dirigido (D-10); q = 0 en el caso de la profesora (D-07); desempate por menor índice (D-12); un nodo con presupuesto restante 0 deja de ser candidato (D-21).

## 3. Entorno y dependencias

- **Python ≥ 3.10** (probado con Python 3.12.10 en Windows 11).
- Dependencias de ejecución (`pyproject.toml`): `numpy>=1.26`, `scipy>=1.11`.
- Dependencias de desarrollo y pruebas (`requirements.txt`): `numpy>=1.26`, `scipy>=1.11`, `matplotlib>=3.8`, `pytest>=8.0`, `hypothesis>=6.100`.
- Dependencia **opcional** de la interfaz gráfica (`requirements-ui.txt`): `streamlit>=1.40`. Sin ella, todo lo demás funciona igual (la prueba de la interfaz, `tests/test_ui.py`, se omite sola).
- Versiones con las que se probó el código (entorno `.venv`, salida de `pip list`): pytest 9.2.0, numpy 2.5.4, scipy 1.18.1, matplotlib 3.11.2, hypothesis 6.170.14, streamlit 1.67.0.

## 4. Instalación

Desde la raíz del repositorio.

**Windows (PowerShell o Git Bash):**
```
python -m venv .venv
.venv\Scripts\activate          # en Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt
pip install -e .
```

**Linux / macOS:**
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

`pip install -e .` registra el paquete `ada_g2` (carpeta `src/`) para poder usar `python -m ada_g2` desde cualquier directorio. Solo se ha probado en Windows 11; en Linux/macOS el código no usa nada específico del sistema, pero no se ha ejecutado allí.

## 5. Ejecución del caso de la profesora

```
python -m ada_g2 run --input project-docs/entrada_G2_red_15_nodos.json --out results/
```

Opciones (`python -m ada_g2 run --help`):

| Opción | Valores | Por defecto | Significado |
|---|---|---|---|
| `--input` | ruta | (obligatoria) | JSON de entrada con el esquema de la profesora |
| `--out` | carpeta | (obligatoria) | se crea `<out>/caso_<nombre del JSON>/` |
| `--modo` | `ambos`, `k`, `costo` | `ambos` | restricciones de la selección: cupo y costo, solo cupo, solo costo (D-03) |
| `--seed` | entero | 20261105 | semilla (solo afecta si `--q > 0`) |
| `--repeticiones` | entero | 5 | repeticiones para la mediana de tiempos (más 1 de calentamiento) |
| `--q` | [0, 1) | 0.0 | probabilidad de falla por nodo y ronda (D-07: 0 en el caso base) |
| `--politica` | `concentrado`, `uniforme` | `concentrado` | tope de gasto por ronda: todo el restante, o `ceil(restante/(T−t+1))` (D-22) |

Cada ejecución escribe en `<out>/caso_<nombre>/` cinco archivos:

| Archivo | Contenido |
|---|---|
| `resultado.json` | selección, f, costo, reparto, utilidad, verificación, certificados y comparación con el exacto, por ronda; totales; campo `procedencia` (versión, archivo de entrada y su SHA-256, comando equivalente, semilla, modo) |
| `tiempo.csv` | mediana, mínimo y máximo **en segundos** por fase (`time.perf_counter`); depende de la máquina |
| `traza.md` | traza legible: elecciones del voraz con su ganancia marginal, reparto unidad a unidad, verificación de restricciones |
| `traza.csv` | la misma traza, una fila por evento |
| `LEEME.md` | descripción de la carpeta: fecha y hora, versión, parámetros, comando que la generó, qué es cada archivo, protocolo de cronometraje y cómo regenerarla sin sobrescribir (es el único archivo con fecha y hora) |

El significado de cada campo, de cada columna y de cada tipo de evento está en el manual técnico (`manual/MANUAL_TECNICO.md`, Sección 4.3).

> **Archivos versionados frente a archivos que usted regenera.** Los archivos de `results/caso_entrada_G2_red_15_nodos/` que trae el repositorio los generó nuestra versión 0.1.0 (campo `version` de `resultado.json`) en nuestra máquina. **Si ejecuta el comando anterior con `--out results/`, esos archivos se sobrescriben** con los de su máquina. Para comparar sin perder los nuestros, use otra carpeta, por ejemplo `--out salida_evaluador/`. `resultado.json` (salvo `entorno`), `traza.md` y `traza.csv` son deterministas y deben coincidir; `tiempo.csv` y `LEEME.md` cambian en cada ejecución.

### Códigos de salida (D-25)

| Código | Significado |
|---|---|
| 0 | todo cumple (restricciones y certificados) |
| 2 | entrada inválida (archivo inexistente, JSON mal formado o esquema incumplido; el mensaje lista todos los problemas con su ruta) |
| 3 | falla alguna restricción o algún certificado (ver `resultado.json`) |

### Resultados esperados del caso de la profesora

Salida real de la ejecución versionada (`results/caso_entrada_G2_red_15_nodos/`; semilla 20261105, modo `ambos`; todas las cifras salen de `resultado.json` y `tiempo.csv`):

| Ronda | Selección | f | Costo | Reparto N09/N11/N13/N14/N15 | Utilidad |
|---|---|---|---|---|---|
| 1 | N09, N11, N13, N14, N15 | 145.5795 | 23 | 7 / 5 / 5 / 7 / 6 | 88.5640 |
| 2 | N09, N11, N13, N14, N15 | 145.5795 | 23 | 7 / 5 / 5 / 7 / 6 | 88.5640 |
| 3 | N09, N11, N13, N14, N15 | 145.5795 | 23 | 4 / 8 / 8 / 4 / 6 | 85.6108 |

- Σ f = 436.7386 · Σ utilidad = 262.7387 · `todo_cumple = true` · código de salida 0.
- Certificado del reparto: brecha de dualidad 0 en las tres rondas.
- Certificado de la selección: cota superior del óptimo 151.9871, razón certificada 0.9578. Es una **cota inferior** de la razón real y es válida hasta la tolerancia del solver de programación lineal (HiGHS).
- Exacto por fuerza bruta (modo `ambos`): razón voraz/óptimo 1.0000 (3 893 subconjuntos evaluados de 4 944). En modo `k`: óptimo 145.9072, razón 0.99775 (`tests/test_caso_profesora.py`; no está en `results/`, se reproduce con `--modo k`).
- Tiempo del pipeline completo (mediana de 5): 6.2548 ms; referencia exacta (1 corrida): 48.8397 ms (`tiempo.csv`, medido en nuestra máquina). Protocolo: la carga del JSON se mide 5 veces sin calentamiento; luego una corrida completa de calentamiento sin medir y 5 corridas medidas; la referencia exacta se mide una sola vez. `pipeline_total` incluye la comprobación de f incremental/directa, que no tiene fase propia, así que las fases no suman el total.
- Verificaciones por ronda (11 en `verificar_ronda` más la coherencia f incremental = f directa): `|S|<=k`, `sum c<=L`, `sum x<=B`, `x_i<=tope_i`, `x_i<=restante_i`, `x_i>=0 entero` (signo y tipo entero), `x_i entero (tipo)`, `S subconjunto de disponibles`, `S sin repetidos`, `S indices validos`, `sum x = unidades de la traza`; y al final la global `sum_t x_it<=R_i`.
- **Advertencia de saturación (R-02):** el grafo es completo con pesos ≥ 0.2, f se satura (145.5795 de Σ a = 147.8, es decir 0.9850) y el caso discrimina poco entre selecciones. Detalle en el informe, Sección 4.

## 6. Ejemplo pequeño (generar y ejecutar)

El generador crea instancias con el mismo esquema JSON, deterministas por semilla (`python -m ada_g2 generar --help`: `--n`, `--rondas`, `--k`, `--B`, `--L`, `--seed`, `--densidad`, `--out`).

```
python -m ada_g2 generar --n 6 --rondas 2 --k 3 --B 10 --L 12 --seed 7 --out ejemplo_n6.json
python -m ada_g2 run --input ejemplo_n6.json --out salida/ --repeticiones 3
```

Salida real de esas dos órdenes (los tiempos cambian de una máquina a otra; lo demás es determinista):

```
escrito ejemplo_n6.json (N=6, aristas=15, semilla=7)
Caso ejemplo_n6: N=6 T=2 k=3 B=10 L=12 modo=ambos
  ronda 1: S=['N01', 'N04', 'N06'] f=48.8055 costo=12 reparto={'N01': 3, 'N04': 5, 'N06': 2} u=44.7612
  ronda 2: S=['N01', 'N04', 'N06'] f=48.8055 costo=12 reparto={'N01': 3, 'N04': 5, 'N06': 2} u=44.7612
  suma f=97.6109  suma u=89.5223  pipeline (mediana)=3.366 ms
  restricciones y certificados: TODO CUMPLE
  salida: salida\caso_ejemplo_n6
```
Código de salida: 0. Con un archivo inexistente (`--input noexiste.json`) la salida es `ERROR: no existe el archivo de entrada: noexiste.json` y el código es 2.

### 6.1 Instancia ajustada de la cota del voraz (D-15)

`python -m ada_g2 ajustada` construye la familia en la que el voraz de la Parte 2 logra **exactamente** 1 − (1 − 1/k)^k del óptimo, lo que muestra que la cota (≥ 1 − 1/e ≈ 0.632) no se puede mejorar para este algoritmo. Salida real:

```
k | N x M | voraz S | f(voraz) | f(optimo) | razon | 1-(1-1/k)^k
2 | 4 x 8 | [0, 1] | 6 | 8 | 3/4 = 0.75000 | 3/4
3 | 6 x 81 | [0, 1, 2] | 57 | 81 | 19/27 = 0.70370 | 19/27
5 | 10 x 15625 | [0, 1, 2, 3, 4] | 10505 | 15625 | 2101/3125 = 0.67232 | 2101/3125
cota alcanzada exactamente
```
Es de la familia general (N = 2k candidatos ≠ M objetivos), por eso no se expresa en el esquema JSON de la profesora; se construye en `src/ada_g2/generator.py::instancia_ajustada`.

## 7. Interfaz gráfica (opcional)

Una interfaz web local, hecha con Streamlit, para cargar un JSON, elegir opciones y ver el resultado sin usar la terminal. **No calcula nada por su cuenta:** guarda el JSON en una carpeta temporal, llama en el mismo proceso al mismo programa de la línea de comandos (`ada_g2 run`) y muestra los cuatro archivos que ese programa escribe. Por construcción, el resultado es idéntico al del CLI. Su dependencia (`streamlit`) es opcional.

- **Windows, doble clic:** `Iniciar_interfaz.bat` (raíz del repositorio). Si no existe `.venv`, lo crea e instala todo (necesita Python 3.10 o superior y conexión a internet la primera vez) y abre la interfaz en el navegador.
- **A mano** (desde la raíz, con el entorno de la Sección 4):
  ```
  pip install -r requirements-ui.txt
  python -m streamlit run ui/app.py
  ```
- Archivos: `ui/app.py` (solo dibuja), `ui/envoltura.py` (llama al CLI), `requirements-ui.txt`, `.streamlit/config.toml` (oculta el botón Deploy y el menú de desarrollador; por eso hay que lanzarla desde la raíz) y `Iniciar_interfaz.bat`. Guía de uso y pestañas (Resumen, Por ronda, Traza completa, Tiempos, Descargas): `ui/README.md`.
- Estado de verificación: la envoltura y una prueba de humo de la app están cubiertas por `tests/test_ui.py`. **No se ha verificado** el doble clic real sobre el `.bat` desde cero ni la carga de archivo por el selector (la prueba automática usa la misma función que el botón del caso de ejemplo).

## 8. Pruebas

```
.venv/Scripts/python.exe -m pytest -q      # en Linux/macOS: .venv/bin/python -m pytest -q
```
Resultado ejecutado el 2026-12-01 (Windows 11, Python 3.12.10): **`435 passed, 1 xfailed in 25.92s`**. En esta cifra, `xfailed` es una prueba que **falla a propósito y está marcada como tal**: documenta el defecto conocido **H5** (ver Sección 10). La cifra anterior ("240 pruebas") quedó desactualizada; la cifra vigente es la de esta sección. Conviene ejecutar `pytest` con el Python del entorno virtual: con otro intérprete que no tenga `ada_g2` instalado la recolección falla.

| Archivo (`tests/`) | Pruebas | Qué cubre |
|---|---|---|
| `test_reparto.py` | 7 | reparto voraz = programación dinámica exacta (hasta 700 instancias con hypothesis); restricciones; certificado de dualidad |
| `test_funcion_f.py` | 4 | f(∅) = 0, monotonía, submodularidad, ganancia incremental = diferencia directa, caso Cobertura Máxima |
| `test_seleccion.py` | 65 | restricciones en los tres modos; razón voraz/exacto ≥ 1 − (1 − 1/k)^k en modo `k`; certificado LP ≥ óptimo; instancia ajustada (3/4, 19/27, 2101/3125); contraejemplos; conteo de evaluaciones; regresión de BUG-1 |
| `test_np_reduccion.py` | 102 | reducción desde Cobertura Máxima: ejemplo del informe, instancia negativa, equivalencia en la subfamilia M = N |
| `test_reduccion_total.py` | 10 | reducción total (casos T1–T4 y G): 19 340 instancias exhaustivas más aleatorias, comparadas con fuerza bruta |
| `test_ejemplos_informe.py` | 96 | cada ejemplo numérico y conteo escrito en las secciones 2 y 3 del informe, con la etiqueta LaTeX que comprueba |
| `test_fuerza_bruta_conteo.py` | 8 | visitas de la fuerza bruta = recurrencia V(m,q) = suma de binomiales; con poda por costo = conteo independiente |
| `test_casos_complejidad.py` | 33 | mejor, peor y promedio contando operaciones (montículo, llamadas a `ganancias_todas`, visitas), sin medir tiempos |
| `test_conteos_pendientes.py` | 7 | conteos puntuales: `heapreplace` = B con topes holgados; llamadas del voraz en modo `costo`; cotas de I |
| `test_parada_temprana.py` | 4 | en modo `k`, si el voraz para antes de k pasos, ya es óptimo |
| `test_certificados_adversarial.py` | 8 | dualidad débil con muchos λ arbitrarios; ganancias no crecientes; cota a posteriori ≥ óptimo para S arbitrario |
| `test_caso_profesora.py` | 13 | valores de referencia del caso (selección, f, exacto en modo `k`, reparto) |
| `test_cli_validacion.py` | 44 | JSON inválidos → código 2 con mensaje; válidos → código 0; CLI sobre JSON sintéticos |
| `test_cli_codigo3.py` | 9 | código de salida 3 (forzado con `monkeypatch`, porque el código correcto nunca viola una restricción) |
| `test_smoke.py` | 5 | humo: reparto = DP, caso de la profesora cumple, voraz frente a fuerza bruta en instancia generada, generador determinista |
| `test_h5_razon.py` | 3 (1 `xfail`) | defecto H5 del voraz por razón con costos 0 (ver Sección 10) |
| `test_verificacion_r11.py` | 9 | las cuatro verificaciones nuevas por ronda, el campo `procedencia` de `resultado.json` y el `LEEME.md` de cada caso |
| `test_experimentos.py` | 4 | prueba de humo del arnés de experimentos (modo rápido, escribe en carpeta temporal) |
| `test_ui.py` | 5 | interfaz: la envoltura da lo mismo que el CLI; JSON inválido → código 2; prueba de humo (se omite sin Streamlit) |

(`tests/helpers.py` son funciones auxiliares, no pruebas.) Detalle en `manual/MANUAL_TECNICO.md`, Sección 5.

## 9. Estructura de carpetas

| Ruta | Contenido |
|---|---|
| `src/ada_g2/` | código: `io.py`, `model.py`, `select.py`, `allocate.py`, `rounds.py`, `certificates.py`, `exact.py`, `generator.py`, `trace.py`, `cli.py` |
| `tests/` | pruebas con pytest y hypothesis |
| `ui/`, `Iniciar_interfaz.bat`, `requirements-ui.txt`, `.streamlit/` | interfaz gráfica opcional (Sección 7) |
| `results/` | salidas por caso (`caso_<nombre>/`: resultado, tiempo, traza, LEEME) y `results/experimentos/` (validación experimental: CSV, PNG, `RESUMEN.md`) |
| `experimentos/` | arnés de la validación experimental (`python -m experimentos`); ver la Sección 11 |
| `informe/` | informe técnico en LaTeX (`main.tex`, `secciones/`, `figuras/`, `referencias.tex`), PDF compilado `informe.pdf` y espejo `INFORME.md` (resumen del LaTeX; si difieren, manda el LaTeX) |
| `manual/` | manual técnico: `manual_tecnico.tex` (fuente LaTeX, PDF compilado en letX) y `MANUAL_TECNICO.md` (misma información en Markdown) |
| `tools/` | utilidades de apoyo, no forman parte de la solución (`leer_docs.py`: extrae el texto de PDF/DOCX; requiere `requirements-dev.txt`) |
| `project-docs/` | enunciados y JSON de la profesora (solo lectura) |
| `agent/`, `prompts/` | memoria de trabajo de los agentes de IA y sus prompts (ver `AGENTS.md`) |
| `docs/` | material de consulta local (no versionado) |

El PDF del informe se recompila en letX a partir de `main.tex`; hasta que se suba la versión nueva, `informe/informe.pdf` puede ser anterior a los `.tex`. Si difieren, manda el `.tex`.

## 10. Límites y defectos conocidos

- La Parte 2 es NP-difícil: el código es un algoritmo de aproximación. **Garantía demostrada solo en modo `k`** (1 − (1 − 1/k)^k). **Sin garantía en el modo `ambos`** (R-01). Para el modo `costo` no se afirma garantía en este documento.
- La fuerza bruta de referencia solo se ejecuta con N ≤ 20 y se corta a 3·10⁶ visitas; la DP de referencia del reparto se omite si |S|·B² > 5·10⁷ (D-24).
- El certificado del programa lineal vale hasta la tolerancia de HiGHS; no es un certificado en aritmética exacta.
- El caso de la profesora satura f (R-02); la validación de la cota 1 − 1/e usa familias sintéticas.
- **Defecto conocido H5 (pendiente de corregir):** en `src/ada_g2/select.py`, el voraz por razón ganancia/costo asigna puntaje infinito a todo costo 0 y puede cortar con candidatos útiles todavía disponibles. En la instancia mínima de `tests/test_h5_razon.py` el voraz por razón devuelve f = 9 frente a 12 del voraz por ganancia. En los modos `costo` y `ambos` el código toma el mejor de tres heurísticas, lo que tapa el defecto en ese caso, pero la heurística por sí sola está mal. La prueba `xfail` registra el defecto. No afecta al caso de la profesora (todos sus costos son positivos). El resto de las limitaciones está en el manual, Sección 6.
- BUG-1 (la selección fallaba con N ≠ M en la familia general) está corregido y tiene prueba de regresión. El código de salida 3 tiene prueba automática (`test_cli_codigo3.py`).

## 11. Validación experimental

Mide el tiempo real de `asignar`, `seleccionar` (modo `k`) y `fuerza_bruta` para tamaños crecientes, lo contrasta con el T(n) del informe, y comprueba la razón voraz/óptimo frente a la cota y el reparto frente a la programación dinámica. El arnés no modifica `ada_g2`.

```
python -m experimentos                  # barrido completo (unos dos minutos), semilla 20261105
python -m experimentos --rapido --salida carpeta_tmp   # prueba de humo, segundos
python -m experimentos --solo-resumen   # regenera RESUMEN.md desde los CSV sin medir
```
Se ejecuta desde la raíz del repositorio con el Python del entorno (`.venv/Scripts/python.exe -m experimentos`). Opciones y protocolo (un calentamiento, mediana de al menos 5 repeticiones, solo se cronometra la llamada al algoritmo, 1 hilo de BLAS): `experimentos/README.md`. Resultados: `results/experimentos/` (CSV por experimento, gráficas PNG, `metadatos_*.json` con el entorno y `RESUMEN.md`); análisis en la Sección 5 del informe. Los tiempos dependen de la máquina; el barrido completo **sobrescribe** esos archivos.

## 12. En desarrollo

Siguen en curso y **no se describen aquí todavía** las variantes del enunciado (costos de participación con garantía demostrada, fallas con probabilidad q y comparación de políticas, nodos relacionados). Lo que existe hoy en el código es lo descrito arriba (las opciones `--q` y `--politica` existen; los experimentos con ellas no están reportados).

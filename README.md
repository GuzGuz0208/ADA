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
| Entrega final | 2026-12-07, etiqueta `v1.0-entrega-final` |

## Documentos de entrega (leer en el navegador)

| Documento | Enlace |
|---|---|
| Informe técnico (PDF) | [informe/informe.pdf](https://github.com/GuzGuz0208/ADA/blob/main/informe/informe.pdf) |
| Manual técnico (PDF) | [manual/manual_tecnico.pdf](https://github.com/GuzGuz0208/ADA/blob/main/manual/manual_tecnico.pdf) |
| Fuente LaTeX del informe | [informe/](informe/) |
| Guía de la sustentación | [guia/](guia/) |
| Resultados del caso de la profesora | [results/](results/) |

Estado verificado: `pytest -q` pasa con 744 pruebas (el texto del manual cita 729 porque se ejecutó el 1 de diciembre, antes de añadir las pruebas de la segunda entrega).

## 2. Qué resuelve

Una red de N nodos entrena un modelo durante T rondas. En cada ronda se resuelven dos problemas encadenados (Parte 2 y luego Parte 1):

- **Parte 2 — selección de participantes (NP-difícil).** Elegir un subconjunto S de nodos con |S| ≤ k y Σ costo ≤ L que maximice la utilidad conjunta f(S) = Σ_j a_j·[1 − Π_{i∈S}(1 − w_ij)]. Se demuestra NP-dureza por reducción desde Cobertura Máxima (informe, Sección 2). Algoritmo: voraz por ganancia marginal (y, en los modos con costo, el mejor de tres heurísticas). Garantía según el modo, tal como la demuestra el informe:
  - **`k`** (cupo sin costo): 1 − (1 − 1/k)^k ≥ 1 − 1/e (Nemhauser–Wolsey–Fisher 1978, *citado*; la prueba y su extensión a la parada temprana son nuestras, informe Sección 3.5).
  - **`costo`** (costo sin cupo): ½(1 − 1/e) ≈ 0.316, **demostrado por nosotros** para nuestra f (`teo:va-garantia`, informe Sección 6), con el método de Khuller–Moss–Naor 1999.
  - **`ambos`** (cupo y costo a la vez; el del caso de la profesora): **demostrado que no hay garantía constante** para este algoritmo (`ce:va-ambos`, informe Sección 6): solo la cota trivial OPT/k (`prop:va-unok`) y el certificado a posteriori por ejecución.
- **Parte 1 — reparto del presupuesto de ruido (exacto, polinomial en N y pseudo-polinomial en B).** Repartir B unidades enteras entre los participantes para maximizar Σ a_i·ln(1 + x_i), con tope por nodo. Algoritmo voraz con montículo, T(N, B) = O(N + B log N), óptimo (teorema de optimalidad, informe Sección 3.1).

Además hay tres variantes del enunciado (costos de participación, T rondas con fallas y políticas de gasto, nodos relacionados), descritas en la Sección 12.

Supuestos de modelado (D-01…D-13, más D-21 a D-29) en `agent/DECISIONS.md` y en la Sección 1.5 del informe. Los supuestos propios de la variante (c) se llaman VC-1 a VC-6 y están en la Sección 8 del informe. Los principales: u_i(x) = a_i·ln(1+x) (D-01); f de cobertura probabilística con w_ii = 1 (D-02); selección con cupo y costo a la vez (D-03); grafo no dirigido (D-10); q = 0 en el caso de la profesora (D-07); desempate por menor índice (D-12); un nodo con presupuesto restante 0 deja de ser candidato (D-21).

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

Una interfaz web local, hecha con Streamlit, para cargar un JSON, elegir opciones y ver el resultado sin usar la terminal. **No calcula nada por su cuenta:** guarda el JSON en una carpeta temporal, llama en el mismo proceso al mismo programa de la línea de comandos (`ada_g2 run`) y muestra cuatro de los cinco archivos que ese programa escribe (`resultado.json`, `tiempo.csv`, `traza.md`, `traza.csv`; **no** lee ni muestra `LEEME.md`). Por construcción, el resultado es idéntico al del CLI. Su dependencia (`streamlit`) es opcional.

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
Resultado ejecutado el 2026-12-01 (Windows 11, Python 3.12.10; salida real): **`729 passed in 48.60s`**. Ninguna prueba está marcada como fallo esperado. La auditoría independiente de la variante (c) halló tres defectos, ya corregidos y con prueba de regresión: AUD-01 (el voraz real agregaba una unidad de ganancia nula por redondeo; ahora usa la tolerancia 10⁻¹²), AUD-02 (el informe contaba Θ(N+m) donde el programa recorre los N(N−1)/2 pares de la matriz; se aclaró en el texto) y AUD-03 (`--out` que es un archivo o `--input` que es un directorio terminaban con traceback; ahora dan código 2). H5 también está corregido. Conviene ejecutar `pytest` con el Python del entorno virtual: con otro intérprete que no tenga `ada_g2` instalado la recolección falla.

| Archivo (`tests/`) | Pruebas | Qué cubre |
|---|---|---|
| `test_reparto.py` | 7 | reparto voraz = programación dinámica exacta (hasta 700 instancias con hypothesis); restricciones; certificado de dualidad |
| `test_funcion_f.py` | 4 | f(∅) = 0, monotonía, submodularidad, ganancia incremental = diferencia directa, caso Cobertura Máxima |
| `test_seleccion.py` | 65 | restricciones en los tres modos; razón voraz/exacto ≥ 1 − (1 − 1/k)^k en modo `k`; certificado LP ≥ óptimo; instancia ajustada (3/4, 19/27, 2101/3125); contraejemplos; conteo de evaluaciones; regresión de BUG-1 |
| `test_np_reduccion.py` | 102 | reducción desde Cobertura Máxima: ejemplo del informe, instancia negativa, equivalencia en la subfamilia M = N |
| `test_reduccion_total.py` | 10 | reducción total (casos T1–T4 y G): 19 340 instancias exhaustivas más aleatorias, comparadas con fuerza bruta |
| `test_ejemplos_informe.py` | 104 | cada ejemplo numérico y conteo escrito en las secciones 2 y 3 del informe, con la etiqueta LaTeX que comprueba |
| `test_fuerza_bruta_conteo.py` | 8 | visitas de la fuerza bruta = recurrencia V(m,q) = suma de binomiales; con poda por costo = conteo independiente |
| `test_casos_complejidad.py` | 33 | mejor, peor y promedio contando operaciones (montículo, llamadas a `ganancias_todas`, visitas), sin medir tiempos |
| `test_conteos_pendientes.py` | 7 | conteos puntuales: `heapreplace` = B con topes holgados; llamadas del voraz en modo `costo`; cotas de I |
| `test_parada_temprana.py` | 4 | en modo `k`, si el voraz para antes de k pasos, ya es óptimo |
| `test_certificados_adversarial.py` | 8 | dualidad débil con muchos λ arbitrarios; ganancias no crecientes; cota a posteriori ≥ óptimo para S arbitrario |
| `test_caso_profesora.py` | 13 | valores de referencia del caso (selección, f, exacto en modo `k`, reparto) |
| `test_cli_validacion.py` | 44 | JSON inválidos → código 2 con mensaje; válidos → código 0; CLI sobre JSON sintéticos |
| `test_cli_codigo3.py` | 9 | código de salida 3 (forzado con `monkeypatch`, porque el código correcto nunca viola una restricción) |
| `test_smoke.py` | 5 | humo: reparto = DP, caso de la profesora cumple, voraz frente a fuerza bruta en instancia generada, generador determinista |
| `test_h5_razon.py` | 2 | corrección de H5: el voraz por razón con costos 0 ya no corta con candidatos útiles disponibles (ver Sección 10) |
| `test_variante_a.py` | 16 | variante (a), modo `costo`: contraejemplos del informe (`ce:va-razon`, `ce:va-ganancia`, `ce:va-h5`, `ce:va-ambos`), `prop:va-unok`, garantía ½(1−1/e) y prefijo de la corrida de referencia en instancias aleatorias, conteos de `prop:va-costo` y `prop:va-enum` |
| `test_variante_b.py` | 17 | variante (b): contraejemplos `ce:vb-*`, caso docente con `uniforme`, umbral exacto `prop:vb-umbral` enumerando las fallas, invariantes de las políticas |
| `test_variante_c.py` | 74 | variante (c), nodos relacionados: ejemplos y contraejemplos de la Sección 8 del informe, voraz con montículo indexado contra barrido lineal, heurística H contra enumeración, DP del grafo completo, subcomando `relacionados` (códigos 0, 2 y 3) |
| `test_verificacion_r11.py` | 9 | las cuatro verificaciones nuevas por ronda, el campo `procedencia` de `resultado.json` y el `LEEME.md` de cada caso |
| `test_auditoria_variante_c.py` | 84 | auditoría independiente de la variante (c): casos borde, entradas inválidas, conteos, mutantes y regresión de AUD-01 a AUD-03 |
| `test_revision_r9.py` | 92 | afirmaciones nuevas de la revisión adversarial del informe (hipótesis de 1 − 1/e, dureza con pesos en (0,1), water-filling, testigos de costo, `cor:vb-rotacion`, `vc:ce-K2`) |
| `test_experimentos.py` | 7 | prueba de humo del arnés de experimentos (modo rápido, escribe en carpeta temporal) |
| `test_ui.py` | 5 | interfaz: la envoltura da lo mismo que el CLI; JSON inválido → código 2; prueba de humo (se omite sin Streamlit) |

(`tests/helpers.py` son funciones auxiliares, no pruebas.) Detalle en `manual/MANUAL_TECNICO.md`, Sección 5.

## 9. Estructura de carpetas

| Ruta | Contenido |
|---|---|
| `src/ada_g2/` | código: `io.py`, `model.py`, `select.py`, `allocate.py`, `rounds.py`, `certificates.py`, `exact.py`, `generator.py`, `trace.py`, `cli.py` y, de la variante (c), `related.py` (modelos aditivo y de competencia, heurística H), `related_exact.py` (referencias exactas para comparar: enumeración y DP del grafo completo) y `related_trace.py` (escribe `resultado.json`, `tiempo.csv`, `traza.md` y `LEEME.md` de la variante) |
| `tests/` | pruebas con pytest y hypothesis |
| `ui/`, `Iniciar_interfaz.bat`, `requirements-ui.txt`, `.streamlit/` | interfaz gráfica opcional (Sección 7) |
| `results/` | salidas por caso (`caso_<nombre>/`: resultado, tiempo, traza, LEEME), `results/variantes/` (variante (c) sobre el caso de la profesora, Sección 12) y `results/experimentos/` (validación experimental: CSV, PNG, `RESUMEN.md`) |
| `experimentos/` | arnés de la validación experimental (`python -m experimentos`); ver la Sección 11 |
| `informe/` | informe técnico en LaTeX (`main.tex`, `secciones/01…08`, `figuras/`, `referencias.tex`), PDF compilado `informe.pdf` y espejo `INFORME.md` (resumen del LaTeX; si difieren, manda el LaTeX). Las secciones 6 a 8 (variantes) están escritas en `secciones/`; `main.tex` las incluirá al aceptarlas |
| `manual/` | manual técnico: `manual_tecnico.tex` (fuente LaTeX, PDF compilado en letX) y `MANUAL_TECNICO.md` (misma información en Markdown) |
| `tools/` | utilidades de apoyo, no forman parte de la solución (`leer_docs.py`: extrae el texto de PDF/DOCX; requiere `requirements-dev.txt`) |
| `project-docs/` | enunciados y JSON de la profesora (solo lectura) |
| `agent/`, `prompts/` | memoria de trabajo de los agentes de IA y sus prompts (ver `AGENTS.md`) |
| `docs/` | material de consulta local (no versionado) |

El PDF del informe se recompila en letX a partir de `main.tex`; hasta que se suba la versión nueva, `informe/informe.pdf` puede ser anterior a los `.tex`. Si difieren, manda el `.tex`.

## 10. Límites y defectos conocidos

- La Parte 2 es NP-difícil: el código es un algoritmo de aproximación. Garantía por modo: `k`, 1 − (1 − 1/k)^k; `costo`, ½(1 − 1/e) (demostrado por nosotros para nuestra f, `teo:va-garantia`); `ambos`, **demostrado que no hay garantía constante** (`ce:va-ambos`), solo OPT/k y el certificado a posteriori. Es un hecho sobre este algoritmo, no sobre el problema. El informe no afirma que ½(1 − 1/e) sea la mejor constante posible.
- La fuerza bruta de referencia solo se ejecuta con N ≤ 20 y se corta a 3·10⁶ visitas; la DP de referencia del reparto se omite si |S|·B² > 5·10⁷ (D-24).
- El certificado del programa lineal vale hasta la tolerancia de HiGHS; no es un certificado en aritmética exacta.
- El caso de la profesora satura f (R-02); la validación de la cota 1 − 1/e usa familias sintéticas.
- **H5 (corregido).** El voraz por razón ganancia/costo daba puntaje infinito a todo costo 0 y podía cortar con candidatos útiles disponibles. Ahora aplica la regla `alg:va-razon` del informe: solo compiten los candidatos con ganancia > 0; primero los de costo 0 (por mayor ganancia) y, si no hay, el de mayor ganancia/costo; empate por menor índice (`src/ada_g2/select.py`). En la instancia mínima de `tests/test_h5_razon.py` el voraz por razón ya alcanza el óptimo, 12 (antes devolvía 9). La prueba que estaba marcada `xfail` se quitó y pasa. El contraejemplo `ce:va-h5` del informe (N = 15, L = 12) muestra que importaba: con la regla anterior el mejor de tres daba f = 4 frente a OPT = 14, por debajo de ½(1 − 1/e)·OPT. No afectaba al caso de la profesora (todos sus costos son positivos).
- Lo demostrado y lo no demostrado de cada variante está en la Sección 12. El resto de las limitaciones está en el manual, Sección 6.
- BUG-1 (la selección fallaba con N ≠ M en la familia general) está corregido y tiene prueba de regresión. El código de salida 3 tiene prueba automática (`test_cli_codigo3.py`; para `relacionados`, `test_variante_c.py`).

## 11. Validación experimental

Mide el tiempo real de `asignar`, `seleccionar` (modo `k`) y `fuerza_bruta` para tamaños crecientes, lo contrasta con el T(n) del informe, y comprueba la razón voraz/óptimo frente a la cota y el reparto frente a la programación dinámica. Incluye conteos deterministas de operaciones (E1d: comparaciones del montículo; E2c y E2d: llamadas a `ganancias_todas`), barridos que separan cada factor (E2c y E2d: M y N del voraz; E3b y E3c: M y V de la fuerza bruta) y un rediagnóstico del paso del voraz. El arnés no modifica `ada_g2`. Los modos `costo` y `ambos` y las políticas de gasto **no** están en estos barridos.

```
python -m experimentos                  # barrido completo (unos seis minutos en total: 162 s sin E6 y 203 s de E6), semilla 20261105
python -m experimentos --rapido --salida carpeta_tmp   # prueba de humo, segundos
python -m experimentos --solo-resumen   # regenera RESUMEN.md desde los CSV sin medir
```
Se ejecuta desde la raíz del repositorio con el Python del entorno (`.venv/Scripts/python.exe -m experimentos`). Opciones y protocolo (un calentamiento, mediana de al menos 5 repeticiones, solo se cronometra la llamada al algoritmo, 1 hilo de BLAS): `experimentos/README.md`. Resultados: `results/experimentos/` (CSV por experimento, gráficas PNG, `metadatos_*.json` con el entorno y `RESUMEN.md`); análisis en la Sección 5 del informe. Los tiempos dependen de la máquina; el barrido completo **sobrescribe** esos archivos.

## 12. Variantes del enunciado

Las tres variantes están teorizadas en el informe (secciones 6, 7 y 8 de `informe/secciones/`). Se mantiene la distinción: **demostrado por nosotros** = prueba completa en el informe; **citado** = tomado de la bibliografía.

### 12.1 Variante (a): costos de participación (modo `costo`)

- **Qué hace.** Cada nodo tiene costo c_i y no hay cupo k: se maximiza f(S) con Σ c_i ≤ L (cobertura máxima con presupuesto). Es el modo `costo` del código.
- **Cómo se ejecuta.** `python -m ada_g2 run --input <json> --out <carpeta> --modo costo`. Escribe los mismos cinco archivos de la Sección 5.
- **Algoritmo.** El mejor de tres: voraz por ganancia, voraz por razón ganancia/costo (con la regla corregida de H5) y mejor nodo individual factible.
- **Demostrado por nosotros** (informe, Sección 6): correctitud del voraz por razón corregido (`prop:va-correcto`); garantía max{razón, nodo individual} ≥ ½(1 − 1/e)·OPT ≈ 0.316·OPT para toda f monótona, submodular y con f(∅) = 0, que incluye la nuestra (`teo:va-garantia`); la misma cota para el mejor de tres (`cor:va-dos`); T(n) = Θ(I·N·M) con I ≤ min(N, L+1) si todo c_i ≥ 1 (`prop:va-costo`); costo de la enumeración parcial, Θ(N⁵M) en el peor caso (`prop:va-enum`). El método es de Khuller–Moss–Naor 1999; el enunciado para nuestra f y la prueba son nuestros.
- **Citado, no demostrado** (los originales de Khuller–Moss–Naor 1999, Wolsey 1982 y Sviridenko 2004 no se consultaron: se citan a través de Tang et al. 2021 y de Kulik–Schwartz–Shachnai 2021): las garantías de Khuller–Moss–Naor y la garantía 1 − 1/e con enumeración parcial (Sviridenko 2004). La versión con enumeración parcial **no está implementada**.
- **Modo `ambos`:** no hay garantía constante (`ce:va-ambos`, familia cuya razón tiende a 0); lo único a priori es OPT/k (`prop:va-unok`).
- **Resultados guardados:** no hay carpeta propia en `results/variantes/` para (a); su evidencia son las pruebas de `tests/test_variante_a.py`.

### 12.2 Variante (b): T rondas con fallas y políticas de gasto

- **Qué hace.** Cada nodo falla con probabilidad q en cada ronda y el presupuesto de cada nodo es total para las T rondas. Dos políticas: `concentrado` (el tope de la ronda es todo lo que le queda al nodo) y `uniforme` (⌈restante/(T−t+1)⌉).
- **Cómo se ejecuta.** Con `run`: `--q <probabilidad de falla>` y `--politica concentrado|uniforme` (por defecto q = 0 y `concentrado`); con `--seed` fija las fallas son reproducibles. El subcomando `relacionados` acepta las mismas dos opciones.
- **Demostrado por nosotros** (informe, Sección 7): costo total O(T·(N·k·τ + N + B log k)), dentro de la cota del enunciado (`prop:vb-costo`); Σ_t x_it ≤ R_i con cualquier política (`prop:vb-invariante`); la política uniforme es óptima en utilidad para una selección fija bajo ciertas condiciones, que cumple el caso de la profesora (`teo:vb-uniforme`); ninguna política domina a la otra (`ce:vb-unif`, `ce:vb-tension`, `ce:vb-conc`); en una instancia concreta con fallas, el umbral q* = 2 − log₂3 ≈ 0.415 decide cuál conviene en utilidad esperada (`prop:vb-umbral`).
- **No demostrado:** qué política conviene *en promedio* en general. Es la pregunta del experimento E6 (informe, Sección 7). Resultados de E6 (políticas de gasto): `results/experimentos/` (`E6_*.csv`, `RESUMEN.md`); análisis en la Sección 7 del informe: ninguna política domina: en las instancias generadas `uniforme` gana en F, y `concentrado` tiene mejor media de U en las 16 celdas (significativo tras Holm con T = 6); en el caso de la profesora gana `uniforme` con q = 0. Con q = 0 la causa está demostrada: `concentrado` rota participantes (`cor:vb-rotacion`). No se afirma una política mejor en general.

### 12.3 Variante (c): nodos relacionados

- **Qué hace.** El presupuesto dado a un nodo afecta a sus vecinos en el grafo del JSON (vecino de i: j ≠ i con w_ij > 0, supuesto VC-1). La selección (Parte 2) no cambia; solo cambia el reparto dentro de cada ronda, y por eso desde la ronda 2 la selección y los topes pueden diferir de los de `run`. Dos modelos:
  - **`aditiva`:** U(x) = Σ_i [u_i(x_i) + γ·Σ_{j∈N(i)} ln(1+x_j)]. La utilidad sigue siendo separable y cóncava por nodo; el voraz de la Parte 1 con coeficientes ã_j = a_j + γ·d(j) sigue siendo **exacto**.
  - **`competencia`:** U(x) = Σ_i u_i(x_i)·(1 − (γ/B)·Σ_{j∈N_S(i)} x_j). No es separable, los dos voraces naturales fallan y el problema es NP-difícil. Se usa la heurística H (voraz con montículo indexado y búsqueda local de una unidad, desde dos arranques).
- **Cómo se ejecuta** (subcomando propio):
  ```
  python -m ada_g2 relacionados --input project-docs/entrada_G2_red_15_nodos.json --out results/variantes/ --relacion aditiva
  python -m ada_g2 relacionados --input project-docs/entrada_G2_red_15_nodos.json --out results/variantes/ --relacion competencia
  ```
  Opciones: `--relacion {aditiva,competencia}` (obligatoria), `--gamma` (por defecto 0.5; aditiva: γ ≥ 0; competencia: γ ∈ [0, 1]), `--beneficiarios {S,V}` (solo aditiva: cuenta la utilidad de los participantes o la de todos los nodos), `--modo`, `--seed`, `--q`, `--politica`. Códigos de salida: 0 todo cumple; 2 entrada o parámetro inválido (p. ej. γ fuera de rango); 3 falla una restricción, un certificado o la referencia exacta. **Con `--out results/variantes/` se sobrescriben los archivos versionados** (mismo aviso que en la Sección 5).
- **Archivos que produce**, en `<out>/variante_c_<relacion>_<caso>/`: `resultado.json`, `tiempo.csv` (una sola corrida sin calentamiento: no sirve para comparar tiempos), `traza.md` y `LEEME.md`. No escribe `traza.csv`.
- **Resultados guardados** (`results/variantes/`; caso de la profesora, γ = 0.5, modo `ambos`, semilla 20261105; ambas corridas tienen `todo_cumple = true` en `resultado.json`):

| Corrida | Σ utilidad (3 rondas) | Origen |
|---|---|---|
| `variante_c_aditiva_entrada_G2_red_15_nodos/` | 320.6104 (107.9406 + 107.9406 + 104.7292) | `resultado.json`: `totales.suma_U` y `rondas[].U` |
| `variante_c_competencia_entrada_G2_red_15_nodos/` | 163.8843 (54.6281 en cada ronda) | ídem |

  En la competencia, ronda 1: el reparto de la Parte 1 evaluado con la utilidad de la variante vale 53.3567 y el de la heurística H vale 54.6281. La enumeración de los 302 792 repartos factibles confirma que 54.6281 es el óptimo (razón real 1.0). La garantía a priori es ρ = 1 − γ(B−1)/B = 0.5167 y la razón certificada, con la cota superior OPT₀ = 88.5640, es 0.6168 (`resultado.json`, `rondas[0]`: `rho`, `razon_certificada`, `OPT_0`, `reparto_parte1`, `comparacion_exacto`). En la aditiva, ronda 1: el óptimo por DP con los coeficientes ã coincide con el del voraz (diferencia 0.0) y la brecha de dualidad es 0 (`rondas[0]`: `comparacion_exacto`, `certificado_reparto`).
- **Demostrado por nosotros** (informe, Sección 8): caso aditivo, utilidad separable y cóncava por nodo, voraz exacto (`vc:teo-aditivo`, `vc:cor-ln`); con γ < 0 el voraz puede fallar (`vc:ce-gneg`); competencia no separable (`vc:prop-nosep`), los dos voraces naturales fallan (`vc:ce-comp`), NP-dificultad por reducción desde Clique (`vc:prop-np`); garantía ρ = 1 − γ(B−1)/B del voraz que ignora la competencia y de H (`vc:teo-garantia`, `vc:teo-heur`), ajustada para el voraz (`vc:obs-ajustada`); costo de H, O(N + m + n² + B(Δ+1)(1+log n) + K_max·n²) (`vc:teo-heur`). **Citado:** solo la NP-completitud de Clique (Karp 1972, p. 94, problema 3, leído en copia del original).
- **No demostrado:** que ρ sea ajustada para H (con γ = 1 y B = 3 solo se sabe que su peor razón está entre 1/3 y 20/27, `vc:ce-H`); ninguna razón de aproximación para el voraz real por sí solo; nada sobre elegir S pensando en el reparto; caso promedio de H.
- **Límite del caso de la profesora:** su grafo es completo (K₁₅), así que G[S] es completo para todo S y la relación entre nodos no da motivo para cambiar la selección.

### 12.4 Estado de las variantes

Evidencia por código: `tests/test_variante_a.py` (16 pruebas), `tests/test_variante_b.py` (17), `tests/test_variante_c.py` (74), `tests/test_auditoria_variante_c.py` (84) y `tests/test_revision_r9.py` (92). El texto de las tres variantes pasó una revisión adversarial independiente el 2026-12-01 y sus hallazgos están corregidos.

## 13. Segunda entrega: variantes con el formato de datos de la profesora

La profesora entregó datos de prueba en `data-segunda-entrega/g2/` con un formato distinto al de la primera entrega: la utilidad de cada nodo es una **tabla** (`utilidad[x]` = u(x)) y f(A) es el **número de elementos distintos** en la unión de `cubre`. Ese formato lo lee el módulo `src/ada_g2/segunda.py`, con el subcomando `segunda`. La solución de la primera entrega (`run`) no cambia.

**Un comando por archivo** (cada uno escribe `results/segunda_entrega/segunda_<nombre>/` con `resultado.json`, `traza.md`, `tiempo.csv` y `log.txt`):

```
python -m ada_g2 segunda --input data-segunda-entrega/g2/variante_1.json --out results/segunda_entrega
python -m ada_g2 segunda --input data-segunda-entrega/g2/variante_2.json --out results/segunda_entrega
python -m ada_g2 segunda --input data-segunda-entrega/g2/variante_3.json --out results/segunda_entrega
python -m ada_g2 segunda --input casos_control/g2_control_competencia.json --out results/segunda_entrega
```

El programa reconoce la variante por `parametros.variante` (o por los campos presentes). Un archivo con los bloques `aditivo` y `competencia` corre los dos. Código de salida: 0 = todo cumple, 2 = entrada inválida, 3 = falló alguna comprobación.

| Archivo | Qué hace | Resultado (salida del código) |
|---|---|---|
| `variante_1.json` | Mejor entre el voraz por razón cobertura/costo y el mejor nodo individual (Khuller, Moss y Naor 1999, garantía ½(1 − 1/e)) | A = {N01, N08, N05, N02}, f = 12, costo 12 = W; óptimo por fuerza bruta f = 12 |
| `variante_2.json` | T = 3 rondas, fallas fijadas, cupo uniforme (⌊B/T⌋) frente a concentrado (∝ T − t + 1); lo no gastado pasa a la siguiente ronda | uniforme U = 344; concentrado U = 326 |
| `variante_3.json` (aditivo) | Voraz de la Parte 1 sobre la tabla agrupada u_j + γ·grado(j)·h | U = 118, igual al óptimo por programación dinámica |
| `variante_3.json` (competencia) | Voraz real frente a la heurística H (búsqueda local desde dos arranques) | voraz {N10: 2}, U = 16; H {N09: 2}, U = 18 = óptimo por enumeración |
| `g2_control_competencia.json` | Control de la guía: dos nodos, γ = 1, B = 2, u_A = (0, 6, 7), u_B = (0, 5, 9) | voraz (2, 0), U = 7; H (0, 2), U = 9 = óptimo |

Supuesto propio (S2-1): en las dos políticas, la última ronda recibe además el residuo del redondeo, para que los cupos sumen B exactamente. Ejemplo: con B = 15 y T = 3, los cupos son 5, 5, 5 (uniforme) y 7, 5, 3 (concentrado).

**Medición de tiempos** (cinco tamaños por pieza; `python -m experimentos.segunda_tiempos`, unos 8 s): `results/segunda_entrega/experimentos/RESUMEN.md`. Pendientes log-log medidas: V1 1,93 (esperada 2, O(N²τ)); V2 1,00 (esperada 1 en B); V3 aditivo 1,00 (esperada 1 en B); V3 heurística 2,06 (esperada 2 en N con B fijo, O(B²N(N + m))).

**Pruebas:** `tests/test_segunda.py` (control de la guía, datos de la profesora, garantía de Khuller frente a fuerza bruta, voraz aditivo = programación dinámica, cupos que suman B).

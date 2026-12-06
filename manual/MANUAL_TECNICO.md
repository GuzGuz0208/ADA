# Manual técnico
**Reparto de presupuesto y selección de participantes** · Integrante: Juan Esteban Guzmán Henao · Profesora: Luz Enith Guerrero · Universidad de Caldas · Repositorio: https://github.com/GuzGuz0208/ADA · versión: entrega final (paquete 0.1.0; primera entrega: etiqueta `v0.1-primera-entrega`)

**Versión PDF de este manual:** `manual/manual_tecnico.pdf` (fuente LaTeX: `manual/manual_tecnico.tex`, se compila con pdfLaTeX en letX; si el PDF es anterior a los `.tex`, manda el `.tex`). Este archivo Markdown es el espejo del mismo contenido.

Este manual describe el código de `src/ada_g2/` tal como está, y la interfaz opcional de `ui/`. Lo que el código no hace, y lo que no está demostrado, se dice en la Sección 6; las variantes del enunciado, en las Secciones 4.6 y 8. Las demostraciones (NP-dureza, optimalidad, cota 1 − 1/e, fuerza bruta, validez de los certificados) están en `informe/`, no aquí; este manual las resume y remite al informe por nombre de sección.

---

## 1. Entorno

| Elemento | Detalle |
|---|---|
| Lenguaje | Python ≥ 3.10 (probado con 3.12.10) |
| Dependencias de ejecución | `numpy>=1.26`, `scipy>=1.11` (`pyproject.toml`) |
| Desarrollo y pruebas | `matplotlib>=3.8`, `pytest>=8.0`, `hypothesis>=6.100` (`requirements.txt`) |
| Interfaz gráfica (opcional) | `streamlit>=1.40` (`requirements-ui.txt`); sin ella todo lo demás funciona |
| Versiones probadas (`pip list` del `.venv`) | pytest 9.2.0, numpy 2.5.4, scipy 1.18.1, matplotlib 3.11.2, hypothesis 6.170.14, streamlit 1.67.0 |
| Sistema compatible | Probado en Windows 11 (Git Bash y PowerShell). No usa rutas absolutas ni nada específico del sistema, por lo que debería funcionar en Linux y macOS, pero allí **no se ha probado** |
| Instalación | `python -m venv .venv` → activar → `pip install -r requirements.txt` → `pip install -e .` |
| Punto de entrada | `python -m ada_g2 {run, generar, ajustada, relacionados}` (`src/ada_g2/__main__.py` → `cli.main`) |
| Semilla por defecto | 20261105 (`ada_g2.SEMILLA_POR_DEFECTO`), D-11 |

En Linux/macOS se activa con `source .venv/bin/activate`; en Windows con `.venv\Scripts\activate`.

---

## 2. Arquitectura

### 2.1 Carpetas

| Carpeta | Responsabilidad |
|---|---|
| `src/ada_g2/` | el código (paquete instalable) |
| `tests/` | pruebas (24 archivos de prueba más `helpers.py`; 729 pruebas, todas pasan; ver Sección 5.1) |
| `ui/`, `Iniciar_interfaz.bat`, `requirements-ui.txt`, `.streamlit/` | interfaz gráfica opcional (Sección 2.3 y 4.5) |
| `results/` | salidas por caso: `caso_<nombre>/`; `variantes/` (variante c) y `experimentos/` (validación experimental) |
| `informe/` | informe técnico LaTeX + espejo Markdown |
| `manual/` | este manual |
| `project-docs/` | enunciado y JSON de la profesora (solo lectura) |
| `agent/` | memoria de trabajo de los agentes (decisiones D-xx, bitácora); no es parte de la solución |

### 2.2 Módulos de `src/ada_g2/`

| Módulo | Responsabilidad | Funciones y clases principales |
|---|---|---|
| `io.py` | Cargar y validar el JSON. Reúne **todos** los errores con su ruta (p. ej. `nodos[3].costo_participacion`) y lanza `EntradaInvalida`. Construye la matriz simétrica `W` con `W[i,i] = 1` | `cargar`, `desde_dict`, `Instancia`, `EntradaInvalida` |
| `model.py` | Modelo matemático: utilidad u(x) = a·ln(1+x), ganancia marginal, función de cobertura f y vector residual R_j | `utilidad`, `ganancia_marginal`, `residual_inicial`, `ganancias_todas`, `ganancia_uno`, `actualizar_residual`, `f_directa` |
| `select.py` | **Parte 2.** Voraz por ganancia marginal (criterios `ganancia` y `razon`), mejor nodo individual (`mejor_singleton`) y escogencia según el modo | `seleccionar`, `voraz`, `mejor_singleton`, `limites`, `MODOS` |
| `allocate.py` | **Parte 1.** Reparto voraz con montículo (`heapq`) y topes por nodo | `asignar`, `ResultadoReparto`, `PasoReparto` |
| `rounds.py` | Cadena de T rondas (Parte 2 → Parte 1), topes restantes, política de gasto, fallas con probabilidad q, verificación explícita de restricciones, comparación con el exacto | `ejecutar`, `verificar_ronda`, `comparar_exacto`, `Corrida`, `Ronda` |
| `certificates.py` | Certificados por ejecución (D-14): dualidad de Lagrange para el reparto; cota por programa lineal (HiGHS) para la selección | `certificar_reparto`, `certificar_seleccion` |
| `exact.py` | Referencias exactas para validar: fuerza bruta de la selección (DFS con poda por costo) y DP del reparto | `fuerza_bruta`, `dp_reparto`, `num_subconjuntos` |
| `generator.py` | Instancias sintéticas con el mismo esquema JSON, deterministas por semilla; instancia ajustada D-15 (`instancia_ajustada(k)`, familia general N≠M) | `generar`, `ajustada` |
| `trace.py` | Escribe `resultado.json`, `tiempo.csv`, `traza.md`, `traza.csv` | `escribir_json`, `escribir_tiempos`, `escribir_traza`, `a_dict` |
| `related.py` | **Variante (c), nodos relacionados.** Grafo y grados; modelo aditivo (voraz de la Parte 1 con coeficientes ã_j = a_j + γ·d(j)); modelo de competencia (voraz con montículo indexado, búsqueda local de una unidad y heurística H con garantía ρ); certificados de cada modelo; cadena de T rondas con el reparto de la variante y validación de parámetros | `ejecutar_relacionados`, `reparto_aditivo`, `heuristica_competencia`, `voraz_competencia`, `busqueda_local`, `MonticuloIndexado`, `utilidad_competencia`, `rho_garantia`, `CorridaRelacionada` |
| `related_exact.py` | Referencias exactas de la variante (c), solo para comparar: enumeración de todos los repartos factibles y programación dinámica para grafo completo | `enumerar_competencia`, `dp_competencia_completo`, `contar_repartos`, `comparar_exacto_relacionados` |
| `related_trace.py` | Escribe `resultado.json`, `tiempo.csv`, `traza.md` y `LEEME.md` de la variante (c), en `variante_c_<relacion>_<caso>/` | `escribir`, `a_dict`, `nombre_carpeta` |
| `cli.py` | Línea de comandos `run`, `generar`, `ajustada` y `relacionados`; protocolo de medición de tiempos; códigos de salida | `main`, `cmd_run`, `cmd_generar`, `cmd_ajustada`, `cmd_relacionados` |

Dependencias entre módulos: `cli → io, rounds, trace, generator` (y, solo en `relacionados`, `related`, `related_exact`, `related_trace`); `related → rounds, select, allocate, certificates, model, io`; `related_exact → related, exact, model`; `related_trace → related, trace`; `rounds → select, allocate, certificates, exact, model, io`; `select → model`; `allocate → model`; `certificates → model, allocate`.

### 2.3 Interfaz gráfica (`ui/`, opcional)

| Archivo | Responsabilidad |
|---|---|
| `ui/envoltura.py` | Sin Streamlit. Guarda el JSON cargado en una carpeta temporal, llama en el mismo proceso a `ada_g2.cli.main(["run", ...])`, captura la salida y el código de salida, y lee cuatro de los cinco archivos que el CLI escribió (`resultado.json`, `tiempo.csv`, `traza.md`, `traza.csv`; no lee `LEEME.md`) |
| `ui/app.py` | Solo dibuja (Streamlit): pestañas Resumen, Por ronda (Selección, Reparto, Verificación), Traza completa, Tiempos y Descargas |
| `Iniciar_interfaz.bat` | Lanzador de doble clic en Windows (crea `.venv` e instala si no existe) |
| `.streamlit/config.toml` | Oculta el botón Deploy y el menú de desarrollador (`toolbarMode = "viewer"`); por eso se lanza desde la raíz |
| `requirements-ui.txt` | `streamlit>=1.40` |

**La interfaz no calcula nada propio:** todo resultado sale de llamar al mismo CLI. Por construcción es idéntico al de la línea de comandos (comprobado por `tests/test_ui.py` en el caso de la profesora). Su dependencia es opcional: sin Streamlit, `tests/test_ui.py` se omite y el resto del proyecto no cambia. Cada ejecución corre el CLI completo, así que con N grande tarda lo mismo que en la terminal. Los valores por defecto de q y de repeticiones están copiados como constantes en `ui/envoltura.py` (en `cli.py` solo existen como literales).

---

## 3. Funcionamiento

### 3.1 Flujo general (por ronda t = 1…T)

1. **Disponibles.** A_t = nodos con presupuesto total restante > 0 (D-21) que no fallan en la ronda (cada uno falla con probabilidad q; D-07: q = 0 por defecto). Son los candidatos de la selección.
2. **Parte 2 — selección.** `seleccionar` devuelve S_t ⊆ A_t según el modo (`k`, `costo`, `ambos`).
3. **Topes.** r_i(t) = restante del nodo i (política `concentrado`) o `ceil(restante/(T−t+1))` (política `uniforme`, D-22).
4. **Parte 1 — reparto.** `asignar(a_S, topes_S, B)` reparte B unidades entre S_t.
5. **Verificación.** `verificar_ronda` comprueba las restricciones de la lista de abajo y `ejecutar` añade la coherencia f incremental = f directa.
6. **Certificados.** dualidad (reparto) y LP (selección).
7. **Actualización.** `restante_i ← restante_i − x_i`.

Al final se verifica la restricción global Σ_t x_{i,t} ≤ R_i. La corrida es correcta (`ok`) si todo cumple.

**Restricciones que el código verifica por ronda** (son 11 de `rounds.py::verificar_ronda`, más la coherencia numérica que añade `ejecutar`, 12 filas por ronda; cada una aparece en `resultado.json`, `traza.md` y `traza.csv`):

| Nombre en la salida | Qué comprueba | Aplica en |
|---|---|---|
| `\|S\|<=k` | cupo de participantes | modos `k` y `ambos` |
| `sum c<=L` | costo de participación | modos `costo` y `ambos` |
| `sum x<=B` | presupuesto de ruido de la ronda | siempre |
| `x_i<=tope_i` | tope por nodo de la política (valor = máx. x_i − tope_i; ≤ 0 cumple) | siempre |
| `x_i<=restante_i` | presupuesto total restante del nodo | siempre |
| `x_i>=0 entero` | dominio: no negativo **y** entero (valor = mínimo de x) | siempre |
| `x_i entero (tipo)` | cada x_i es un entero de Python o NumPy, no un real (valor = ids que no lo son) | siempre |
| `S subconjunto de disponibles` | los elegidos estaban disponibles | siempre |
| `S sin repetidos` | los nodos de S son distintos (valor = ids repetidos) | siempre |
| `S indices validos` | cada índice de S está en [0, N) (valor = índices inválidos) | siempre |
| `sum x = unidades de la traza` | el reparto es coherente con su traza unidad a unidad (valor = Σ x; límite = unidades de la traza) | siempre |
| `f incremental = f directa` | coherencia numérica (tolerancia 10⁻⁹ relativa) | siempre |

Al final, una restricción global: `sum_t x_it<=R_i`.

### 3.2 Algoritmo de la Parte 2 (`select.py`)

- **Modelo.** f(S) = Σ_j a_j [1 − Π_{i∈S}(1 − w_ij)]. Con el vector residual R_j = Π_{l∈S}(1 − w_lj) (inicial R_j = 1), la ganancia de agregar i ∉ S es Δ(i|S) = Σ_j a_j·w_ij·R_j. Al elegir i se actualiza R_j ← R_j·(1 − w_ij), en O(M).
- **Implementación.** En cada paso `ganancias_todas` calcula el producto matriz-vector `W @ (a*R)` (las ganancias de **todos** los candidatos, O(N·M)); se enmascaran los ya elegidos, los que no son candidatos y los que no caben en el costo; se escoge con `np.argmax` (primer máximo = menor índice, D-12). Se detiene con |S| = kmax, cuando no hay candidato factible o cuando la mejor ganancia es ≤ 0.
- **Modos** (`limites`): `k` → |S| ≤ k; `costo` → Σ c ≤ L; `ambos` → las dos. En todos |S| ≤ k significa "a lo sumo" (D-27).
- **Heurísticas.** Modo `k`: solo `voraz_ganancia`. Modos `costo` y `ambos`: el mejor entre `voraz_ganancia`, `voraz_razon` (ganancia/costo) y `singleton` (mejor nodo individual factible). En empate gana la primera en ese orden (D-23). El voraz factible salta a los candidatos que no caben en vez de detenerse (D-29).
- **Regla del voraz por razón (H5 corregido; informe, Sección 6, `alg:va-razon`).** Solo compiten los candidatos factibles con ganancia > 0 (si no hay ninguno, el voraz termina); entre ellos, primero los de costo 0, por mayor ganancia; si no hay, el de mayor ganancia/costo; empate por menor índice (D-12). Antes, todo costo 0 recibía puntaje infinito aunque su ganancia fuera 0, y el voraz podía cortar con candidatos útiles disponibles.
- **Garantías (resumen; el detalle está en la Sección 6).** Modo `k`: 1 − (1 − 1/k)^k ≥ 1 − 1/e (Nemhauser–Wolsey–Fisher 1978, citado; demostrada en el informe, Sección 3.5, incluida la observación de que la cota se conserva con parada temprana y con candidatos parciales). Modo `costo`: ½(1 − 1/e) ≈ 0.316, demostrada por nosotros para nuestra f con el método de Khuller–Moss–Naor 1999 (informe, Sección 6, `teo:va-garantia`). Modo `ambos`: demostrado que **no** hay garantía constante (`ce:va-ambos`); solo la cota OPT/k (`prop:va-unok`) y el certificado a posteriori.
- **Costo.** Peor caso Θ(k·N·M) en los modos `k` y `ambos` (Θ(k·N²) con M = N en el JSON). Las evaluaciones útiles son P = kN − k(k−1)/2, pero el código calcula las N ganancias en cada paso, así que hace literalmente k·N·M multiplicaciones; la clase no cambia (informe, Sección 3.2, nota de fidelidad). Por la parada temprana, el mejor caso es Θ(N·M): una o dos llamadas a `ganancias_todas` (ver 3.6).

### 3.3 Algoritmo de la Parte 1 (`allocate.py`)

- Ganancia marginal de dar la unidad (x+1) al nodo i: g_i(x) = a_i·ln((x+2)/(x+1)), estrictamente decreciente en x.
- **Estructura de datos:** montículo de máximos con `heapq` (que es de mínimos, por lo que se guarda `(-g, i)`). Contiene, para cada nodo con tope > 0, su próxima ganancia. Construcción con `heapify` en O(N).
- **Ciclo:** mientras se hayan asignado menos de B unidades y el montículo no esté vacío: se toma la mayor ganancia (la raíz); se incrementa `x[i]`; si `x[i] < tope[i]` se reemplaza la raíz por la nueva ganancia (`heapreplace`, O(log N)), si no se saca (`heappop`, O(log N)). Desempate por menor índice (D-12).
- **Condición de parada:** B unidades asignadas **o** montículo vacío (D-28: si Σ topes < B, sobra presupuesto y no es un error).
- **Invariante:** tras j pasos, las j unidades tomadas son las j mayores ganancias marginales del multiconjunto; por eso el resultado es óptimo (teorema de optimalidad del informe, Sección 3.1, por intercambio y concavidad).
- **Costo:** mejor caso Θ(N) (B = 0) y peor caso Θ(N + B(1 + log N)) (topes r_i > B). El peor caso es Θ y no solo O porque `heappop` y `heapreplace` de CPython siempre bajan hasta una hoja (informe, Sección 3.4). La utilidad final se recalcula directamente (`sum a_i ln(1+x_i)`), no se acumula.

### 3.4 Referencias exactas (`exact.py`, solo validación)

- **`fuerza_bruta` (selección).** Recorrido en profundidad: cada subconjunto {i₁ < i₂ < … < i_r} se construye agregando sus elementos en orden creciente de posición, así que se visita **exactamente una vez** (teorema de correctitud, informe Sección 3.3). Actualiza f, R y el costo de forma incremental (cada visita cuesta Θ(M)) y poda la rama cuando agregar un nodo excede L (válido porque c_i ≥ 0, que el validador exige). `run` solo la invoca (vía `comparar_exacto`) con N ≤ 20, y se aborta con `ExactoDemasiadoGrande` si pasa de 3·10⁶ visitas.
- **Visitas y T(n).** Sin poda, las visitas son V = Σ_{r≤min(k_max,n)} C(n, r) (recurrencia V(m,q) = 1 + Σ_{t=1}^{m} V(m−t, q−1), con V(m,0) = 1), y el tiempo es **T_fb ∈ Θ(M·V)**, exponencial en k (informe, Sección 3.3). En el modo `k` el costo es invariante; con poda (`costo`, `ambos`) depende de los costos y V ≤ V_max (ver 3.6).
- **`dp_reparto` (reparto).** Programación dinámica sobre nodos y presupuesto; Θ(N(B+1)²) en el peor caso.

### 3.5 Certificados (`certificates.py`) y su validez

- **Reparto (dualidad).** Con λ = ganancia de la última unidad asignada (0 si los topes impiden gastar B), la cota UB(λ) = λ·B + Σ_i máx_{0≤x≤r_i} [a_i ln(1+x) − λx] es ≥ al óptimo. El programa exige brecha |UB − utilidad| ≤ 10⁻⁹ (relativa). Si se cumple, el reparto es óptimo salvo esa tolerancia, y no hace falta conocer el óptimo por otro método.
  - *Por qué vale (informe, Sección 3.6):* **dualidad débil** (para todo λ ≥ 0 y todo reparto factible x, U(x) ≤ UB(λ); no necesita concavidad) y **brecha cero** (con la salida del voraz, UB(λ\*) = U(x); sí usa concavidad). Hecho: demostrado por nosotros.
- **Selección (LP).** Para cualquier S (factible o no) y f monótona y submodular: f(S\*) ≤ f(S) + P(S), con P(S) = máx{Σ Δ(e|S)·z_e : Σ z_e ≤ k, Σ c_e z_e ≤ L, 0 ≤ z ≤ 1}. Se resuelve con `scipy.optimize.linprog` (HiGHS). Razón certificada ρ = f(S)/(f(S)+P(S)); es una **cota inferior** de la razón real f(S)/OPT, no la razón. Vale con cupo y costo a la vez. Demostrado por nosotros (informe, Sección 3.6).
  - **Límite numérico.** La prueba habla del valor exacto P(S); el código usa el que devuelve HiGHS en punto flotante, óptimo solo hasta la tolerancia del solver. Las tolerancias de factibilidad primal y dual valen 1e-7 por defecto (documentación de SciPy 1.18.1, la versión instalada). Por tanto la cota y ρ valen hasta esa tolerancia y **no** son un certificado en aritmética exacta. El informe describe cómo independizarse del solver (multiplicadores μ, ν); no está implementado.

### 3.6 Casos de complejidad (mejor, peor y promedio)

Resumen de la Sección 3.4 del informe, donde están las demostraciones. Las afirmaciones de conteo se comprueban en `tests/test_casos_complejidad.py` y `tests/test_conteos_pendientes.py`. Notación: log = log₂; I = número de llamadas a `ganancias_todas`; V_max = Σ_{r≤kmax} C(N, r); |E| = número de aristas del JSON. **Modelo A**: los a_i son aleatorios continuos, con r y B fijos. **Modelo G**: la distribución de `generator.py` (pesos en [0.1, 0.9], a ≥ 5, c ∈ {2..7}).

| Algoritmo | T_mejor | T_peor | T_prom | S(n) | Instancia testigo (mejor / peor) |
|---|---|---|---|---|---|
| Reparto `asignar` | Θ(1+N) | Θ(N + B(1+log N)) | = T_peor (A, r_i > B) | Θ(N + J) | r ≡ 0 / r_i > B |
| Reparto en ronda (sobre S) | Θ(\|S\| + m(1+log\|S\|)), m = min(B, \|S\|) | Θ(k + B(1+log k)) | = T_peor (A, topes > B) | Θ(k + B) | topes ≡ 1 / \|S\| = k, topes > B |
| DP del reparto | Θ(N(B+1)) | Θ(N(B+1)²) | invariante en a | Θ(N(B+1)) | r ≡ 0 / r_i ≥ B |
| Voraz, modos `k`/`ambos` | Θ(N·M) | Θ(k·N·M) | Θ(k·N·M) (G) | Θ(N·M) + Θ(N + M + kN) | estrella o c_i > L / w ≡ ½, L ≥ Σc |
| Voraz, modo `costo` | Θ(N·M) | Θ(min(N, L+1)·N·M); Θ(N²M) si hay c_i = 0 | Θ(min(N, L+1)·N·M) (G, L ≥ 7) | Θ(N·M) + Θ(N²) | c_i > L / c ≡ 1, w ≡ ½ |
| Fuerza bruta, modo `k` | invariante | Θ(N + M·Σ_{r≤k} C(N, r)) | invariante | Θ(N + kM) | cualquiera |
| Fuerza bruta, `costo`/`ambos` | Θ(N + M) | Θ(N + M·V_max) | entre las cotas de G (sin fórmula cerrada) | Θ(N + kmax·M) | c_i > L / L ≥ Σc |
| Certificado del reparto | Θ(\|S\|) | Θ(\|S\|) | Θ(\|S\|) | Θ(\|S\|) | cualquiera |
| Certificado de la selección | Θ(N·M) + C_PL | Θ(N·M) + C_PL | — | Θ(N + M) + PL | C_PL no acotado |
| Solución completa (`k`/`ambos`, M = N, sin certificados) | Θ(N² + \|E\| + T_r·N²) | Θ(N² + \|E\| + T_r(kN² + B(1+log k))) | Θ(T_r·k·N²) (G, N ≥ T_r·k) | Θ(N² + T_r(kN + B)) | c_i > L (`ambos`) o pesos 1 y R ≡ 1 (`k`) / w_ij < 1, R_i > T_r·B |

Una frase por algoritmo:
- **Reparto**: cuesta Θ(N + Σ_j (1 + log h_j)), donde h_j es el tamaño del montículo. Con topes que se agotan, `heappop` lo encoge: por ejemplo, con r ≡ 1 y B ≥ N el costo es Θ(N log N) aunque B sea enorme.
- **Voraz**: T = Θ(I·N·M) con p ≤ I ≤ min(kmax, p+1). La iteración que termina con `break` también paga el producto W·(a∘R). En el caso promedio del modelo G, modo `ambos`, I ≥ max(1, min(k, ⌊L/7⌋)); el mínimo con k es necesario porque I ≤ k (con k = 2 y L = 100 sale I = 2, no 14). Con el L por defecto la cota es Θ(k).
- **Fuerza bruta**: S se visita si y solo si |S| ≤ kmax y c(S) ≤ L. Por eso E[visitas] = Σ_S Pr[c(S) ≤ L]; no se da fórmula cerrada.
- **Certificados**: el del reparto no depende de B. El de la selección resuelve un programa lineal con `linprog(method="highs")`, que elige entre símplex dual y punto interior; es una verificación y no forma parte del algoritmo.
- **Solución completa**: leer W cuesta Θ(N²). En cada ronda hay al menos una llamada a `ganancias_todas`, así que T_mejor es Θ(T_r·N²). `comparar_exacto` (subcomando `run`) solo se ejecuta si N ≤ 20.

---

## 4. Uso paso a paso

### 4.1 Formato del JSON de entrada

Esquema de la profesora (`project-docs/entrada_G2_red_15_nodos.json`). Todos los campos son obligatorios.

```json
{
  "parametros": {
    "numero_nodos": 15,
    "numero_rondas": 3,
    "cupo_participantes_por_ronda_k": 5,
    "presupuesto_ruido_por_ronda_B": 30,
    "presupuesto_costos_participacion_por_ronda": 24
  },
  "grafo": [
    { "u": "N01", "v": "N02", "peso_influencia": 0.25 }
  ],
  "nodos": [
    { "id": "N01", "coeficiente_utilidad": 8.5, "presupuesto_total_nodo": 18, "costo_participacion": 3 }
  ]
}
```

| Campo | Tipo y regla | Significado en el código |
|---|---|---|
| `parametros.numero_nodos` | entero ≥ 1; debe coincidir con `len(nodos)` | N |
| `parametros.numero_rondas` | entero ≥ 1 | T |
| `parametros.cupo_participantes_por_ronda_k` | entero ≥ 1 | k. Si k ≥ N se emite un aviso (el enunciado supone k < N); no es error |
| `parametros.presupuesto_ruido_por_ronda_B` | entero ≥ 0 | B: unidades a repartir por ronda |
| `parametros.presupuesto_costos_participacion_por_ronda` | entero ≥ 0 | L: costo máximo por ronda |
| `grafo[]` | lista de aristas | cada par se lista una vez; se trata como no dirigido (D-10): w_uv = w_vu |
| `grafo[].u`, `grafo[].v` | ids de `nodos`; sin autolazos | extremos |
| `grafo[].peso_influencia` | real en [0, 1]; una arista repetida debe tener el mismo peso | w_uv. Pares ausentes: w = 0. La diagonal w_ii = 1 la fija el modelo (D-02) |
| `nodos[].id` | texto no vacío, único | nombre; el orden de la lista define el índice y el desempate (D-12) |
| `nodos[].coeficiente_utilidad` | real > 0 | a_i (en f, a_j; en u, a_i) |
| `nodos[].presupuesto_total_nodo` | entero ≥ 0 | R_i: tope de ruido en las T rondas (D-06) |
| `nodos[].costo_participacion` | entero ≥ 0 | c_i |

Cualquier incumplimiento produce el código de salida 2 y un mensaje que lista todos los problemas, por ejemplo: `grafo[0].peso_influencia: debe estar en [0,1], se recibio 1.5`. La lógica no contiene constantes del caso: otro JSON con este esquema se ejecuta sin cambiar código.

### 4.2 Pasos

1. Instalar el entorno (README, Sección 4).
2. (Opcional) generar una instancia: `python -m ada_g2 generar --n 6 --rondas 2 --k 3 --B 10 --L 12 --seed 7 --out ejemplo_n6.json`. Parámetros: `--n` (obligatorio), `--rondas` (3), `--k` (5), `--B` (30), `--L` (por defecto round(0.8·k·costo medio)), `--seed` (20261105), `--densidad` (1.0 = grafo completo; con <1 cada par aparece con esa probabilidad), `--out` (obligatorio).
3. Ejecutar: `python -m ada_g2 run --input <json> --out <carpeta> [--modo ambos|k|costo] [--seed S] [--repeticiones R] [--q Q] [--politica concentrado|uniforme]`. Variante (a): `--modo costo`. Variante (b): `--q` y `--politica`. Variante (c): subcomando `relacionados` (Sección 4.6).
4. Leer la salida en consola (resumen por ronda y veredicto) y los archivos en `<carpeta>/caso_<nombre del json>/` (Sección 4.3).
5. Revisar el código de salida (`echo $?` o `echo %ERRORLEVEL%`): 0, 2 o 3.

### 4.3 Archivos de salida: dónde están y cómo leerlos

`run` escribe cinco archivos (`resultado.json`, `tiempo.csv`, `traza.md`, `traza.csv` y `LEEME.md`) en `<out>/caso_<nombre del JSON sin extensión>/`. Por ejemplo, para `entrada_G2_red_15_nodos.json` con `--out results/`: `results/caso_entrada_G2_red_15_nodos/`.

> **Archivos versionados frente a archivos regenerados.** Los archivos que trae el repositorio en `results/caso_entrada_G2_red_15_nodos/` los generó **nuestra versión 0.1.0** (campo `version` de `resultado.json`) en nuestra máquina (campo `entorno`). **Al ejecutar el comando con `--out results/` se sobrescriben** con los de la máquina de quien ejecuta. Para comparar sin perder los nuestros, use otra carpeta (`--out salida_evaluador/`). `resultado.json` (salvo `entorno`), `traza.md` y `traza.csv` son deterministas y deben coincidir; **no** `tiempo.csv` ni `LEEME.md`, que cambian en cada ejecución (los tiempos dependen de la máquina; `LEEME.md` lleva fecha y hora). El tiempo que imprime la consola es el del `tiempo.csv` de esa ejecución.

**`resultado.json`** (campos principales; codificación UTF-8)

| Campo | Contenido |
|---|---|
| `version`, `caso`, `entorno` | versión del paquete, nombre del caso, `entorno.python` y `entorno.plataforma` |
| `procedencia` | de dónde sale el archivo: `paquete`, `version`, `archivo_entrada` (solo el nombre, sin ruta), `sha256_entrada` (huella del JSON de entrada), `comando_equivalente`, `semilla`, `modo`, `politica_gasto`, `q`, `carpeta`, `archivos` (los cinco de la carpeta) y una `nota` sobre sobrescritura |
| `parametros` | `N`, `T`, `k`, `B`, `L`, `aristas`, `modo`, `q`, `politica_gasto`, `semilla` |
| `avisos` | lista de avisos de la carga (p. ej. k ≥ N); vacía si no hay |
| `rondas[]` | una entrada por ronda (ver abajo) |
| `totales` | `suma_f`, `suma_utilidad`, `gasto_por_nodo` (solo los nodos que gastaron algo), `presupuesto_total_nodo` (todos) |
| `verificacion_global` | lista con la restricción Σ_t x_{i,t} ≤ R_i (`restriccion`, `descripcion`, `valor`, `limite`, `aplica`, `cumple`) |
| `todo_cumple` | `true` si todas las restricciones y certificados cumplen (código de salida 0) |

Cada elemento de `rondas[]`: `ronda` (1…T); `disponibles` (ids de A_t); `seleccion` (ids de S_t, ordenados por índice de nodo); `detalle_seleccion` (`elegida`: heurística ganadora; `alternativas`: por heurística, `S` en orden de elección, `f` y `costo`); `f` (valor de f(S_t)); `costo_participacion` (Σ c de S_t); `topes_antes` (presupuesto restante de cada participante al empezar la ronda, como diccionario id → unidades); `topes_efectivos` (tope que aplica la política); `reparto` (id → unidades); `unidades_asignadas` y `gasto_ruido` (total repartido); `utilidad` (Σ a_i ln(1+x_i) de la ronda); `verificacion_restricciones` (lista de objetos `{restriccion, descripcion, valor, limite, aplica, cumple}`; `valor` es un número o la lista de ids que violan; `aplica` es `false` si el modo no impone esa restricción); `certificado_reparto` (`lambda`, `cota_superior`, `utilidad`, `brecha`, `tolerancia`, `ok`); `certificado_seleccion` (`f_S`, `extra`, `cota_superior`, `razon_certificada`, `ok`); `comparacion_exacto` (`seleccion_optima`, `f_optima`, `razon_voraz_sobre_optimo`, `subconjuntos_evaluados`, `subconjuntos_teoricos`, `reparto_dp_utilidad`, `reparto_voraz_utilidad`, `reparto_dif_abs`, `reparto_optimo`; es `null` si N > 20; `reparto_dp_utilidad` y los campos de reparto que dependen de él son `null` si |S|·B² > 5·10⁷).

**`tiempo.csv`** — una fila por fase. Columnas: `fase`, `repeticiones` (número de muestras de esa fase), `mediana_s`, `minimo_s`, `maximo_s`. **Unidad: segundos** (9 decimales; p. ej. `0.006254800` s = 6.2548 ms).
- *Protocolo (`cli.py::cmd_run`):* se mide con `time.perf_counter`. Primero se carga el JSON `--repeticiones` veces (fase `carga_json`; sin calentamiento). Después se ejecuta **una vez la corrida completa sin medir (calentamiento)** y luego `--repeticiones` corridas medidas (por defecto 5); cada columna resume esas muestras (mediana, mínimo y máximo). La referencia exacta se mide **una sola vez** (`repeticiones` = 1) y no entra en el pipeline.
- *Fases:* `carga_json`; `seleccion` y `reparto` (suma de las T rondas); `verificacion` (solo `verificar_ronda`); `certificados` (dualidad y LP); `seleccion_r<t>` y `reparto_r<t>` por ronda; `pipeline_total` (todo el bucle de rondas, incluida la comparación f incremental/directa, que no tiene fase propia, por lo que las cuatro fases no suman exactamente el total); `referencia_exacta (1 corrida)` (fuerza bruta + DP, una sola vez; solo aparece si N ≤ 20).
- *Qué mide y qué no:* el tiempo depende de la máquina, de su carga y del intérprete; no es un resultado del algoritmo ni se compara entre máquinas. Los certificados cuestan más que el algoritmo mismo (programa lineal): en el caso versionado, 4.7776 ms de 6.2548 ms (`tiempo.csv`).

**`LEEME.md`** — descripción de la propia carpeta del caso, escrita por el programa: fecha y hora de generación (es el único archivo con fecha), versión, entrada y su SHA-256, parámetros, el comando que la generó, qué contiene cada archivo, la lista de verificaciones, el protocolo de cronometraje (las fases y qué mide cada una), una copia de los tiempos y cómo regenerar sin sobrescribir.

**`traza.md`** — texto legible. Encabezado con modo, parámetros, política, q, semilla y versión. Por ronda (`## Ronda t`): lista de disponibles; `### Seleccion (Parte 2)` con, para cada heurística, la línea `S = {…}, f, costo` y una tabla por paso (`paso | elegido | ganancia marginal | puntaje | costo acum. | f acum. | ganancias de los candidatos factibles`, truncada a 10 candidatos con "(+n)"; la heurística elegida lleva `(elegida)`); `### Reparto (Parte 1), unidad a unidad` (participantes y topes, y una fila por unidad: `unidad | nodo | x antes | ganancia marginal | utilidad acum.`; cierra con el reparto final y la utilidad); `### Verificacion de restricciones` (`restriccion | valor | limite | aplica | cumple`); y las líneas de los certificados y del exacto. Cierra con `## Verificacion global` y la suma de f y de utilidades.

**`traza.csv`** — una fila por evento. Columnas: `ronda`, `fase`, `heuristica_o_restriccion`, `paso`, `nodo`, `valor`, `detalle`. Tipos de evento (`fase`):

| `fase` | `heuristica_o_restriccion` | `paso` y `nodo` | `valor` | `detalle` |
|---|---|---|---|---|
| `seleccion` | nombre de la heurística (`voraz_ganancia`, `voraz_razon`, `singleton`) | paso y nodo elegido | ganancia marginal | `costo_acum=…;f_acum=…;puntaje=…` |
| `seleccion_candidato` | heurística | paso y nodo candidato | ganancia de ese candidato en ese paso | vacío |
| `reparto` | `voraz_monticulo` | unidad y nodo que la recibe | ganancia marginal de la unidad | `x_antes=…;utilidad_acum=…` |
| `verificacion` | nombre de la restricción | vacíos | valor (lista de ids separada por `;` si hay) | `limite=…;aplica=…;cumple=…`. La restricción global tiene `ronda` = 0 |
| `certificado` | `dualidad_reparto` o `lp_seleccion` | vacíos | brecha (dualidad) o razón certificada (LP) | `ok=…` |

### 4.4 Ejemplo ejecutado

Con los pasos 2 y 3 (`--seed 7`) se obtuvo (salida real, consola):

```
escrito ejemplo_n6.json (N=6, aristas=15, semilla=7)
Caso ejemplo_n6: N=6 T=2 k=3 B=10 L=12 modo=ambos
  ronda 1: S=['N01', 'N04', 'N06'] f=48.8055 costo=12 reparto={'N01': 3, 'N04': 5, 'N06': 2} u=44.7612
  ronda 2: S=['N01', 'N04', 'N06'] f=48.8055 costo=12 reparto={'N01': 3, 'N04': 5, 'N06': 2} u=44.7612
  suma f=97.6109  suma u=89.5223  pipeline (mediana)=3.366 ms
  restricciones y certificados: TODO CUMPLE
  salida: salida\caso_ejemplo_n6
```
En la ronda 1, `traza.md` muestra que el voraz por ganancia elige N04 (ganancia 38.223000), luego N06 (7.988310) y N01 (2.594150), con costo acumulado 2, 7 y 12 (límite L = 12). Para el caso de la profesora, ver `results/caso_entrada_G2_red_15_nodos/` y la Sección 4 del informe.

### 4.5 Interfaz gráfica

Para quien prefiera no usar la terminal. Instalación y apertura: doble clic en `Iniciar_interfaz.bat` (Windows; crea `.venv` e instala lo necesario la primera vez, con conexión a internet) o, a mano desde la raíz, `pip install -r requirements-ui.txt` y `python -m streamlit run ui/app.py`. Barra lateral: cargar el JSON (mismo esquema) o usar el caso de ejemplo; elegir modo, política de gasto, q, semilla y repeticiones (mismos valores por defecto que el CLI); botón Ejecutar. Pestañas: Resumen (TODO CUMPLE o FALLO, parámetros, totales, avisos), Por ronda (selección con alternativas y pasos, reparto frente a topes, restricciones, certificados y comparación con el exacto), Traza completa (el `traza.md`), Tiempos (el `tiempo.csv`) y Descargas (los cuatro archivos de datos; no incluye `LEEME.md`). Entrada inválida: muestra la lista de errores del programa (código 2). Detalle en `ui/README.md`. **No se ha verificado** el doble clic real sobre el `.bat` desde cero ni la carga de archivo por el selector. La interfaz ejecuta solo `run`; no tiene la variante (c).

### 4.6 Uso de las variantes

- **Variante (a), costos de participación:** `python -m ada_g2 run --input <json> --out <carpeta> --modo costo`. Mismos archivos que `run` (Sección 4.3).
- **Variante (b), rondas con fallas y políticas de gasto:** `python -m ada_g2 run ... --q 0.2 --politica uniforme` (ejemplo de sintaxis; por defecto q = 0 y `concentrado`). Con `--seed` fija las fallas son reproducibles. Resultados de E6 (políticas de gasto): `results/experimentos/` (`E6_*.csv`, `RESUMEN.md`); análisis en la Sección 7 del informe: ninguna política domina: en las instancias generadas `uniforme` gana en F, y `concentrado` tiene mejor media de U en las 16 celdas (significativo tras Holm con T = 6); en el caso de la profesora gana `uniforme` con q = 0. Con q = 0 la causa está demostrada: `concentrado` rota participantes (`cor:vb-rotacion`).
- **Variante (c), nodos relacionados:**
  ```
  python -m ada_g2 relacionados --input <json> --out <carpeta> --relacion aditiva|competencia [--gamma G] [--beneficiarios S|V] [--modo ambos|k|costo] [--seed S] [--q Q] [--politica concentrado|uniforme]
  ```
  `--relacion` es obligatoria. `--gamma` vale 0.5 por defecto; en la aditiva γ ≥ 0 y en la competencia γ ∈ [0, 1] (VC-4). `--beneficiarios` solo afecta a la aditiva: `S` cuenta la utilidad de los participantes (por defecto) y `V` la de todos los nodos (VC-2). Códigos de salida: 0 todo cumple; 2 entrada o parámetro inválido; 3 falla una restricción, un certificado o la referencia exacta. Escribe en `<carpeta>/variante_c_<relacion>_<caso>/` cuatro archivos: `resultado.json` (por ronda: selección, topes, reparto, U, certificados, comparación con el exacto, verificación y traza; en la competencia, además `rho`, `OPT_0`, `razon_certificada` y `arranque_ganador`; en la aditiva, `grado_d_W` y `a_modificado`), `tiempo.csv` (una sola corrida sin calentamiento: **no sirve para comparar tiempos**), `traza.md` y `LEEME.md`. No escribe `traza.csv`. La selección de cada ronda usa el mismo método que `run`; como los topes restantes se descuentan con el reparto de la variante, desde la ronda 2 la selección puede diferir de la de `run`.
- **Resultados guardados:** `results/variantes/variante_c_aditiva_entrada_G2_red_15_nodos/` y `results/variantes/variante_c_competencia_entrada_G2_red_15_nodos/` (caso de la profesora, γ = 0.5, modo `ambos`, semilla 20261105). Σ utilidad en tres rondas: 320.6104 (aditiva) y 163.8843 (competencia), de `resultado.json`, `totales.suma_U`. Con `--out results/variantes/` se sobrescriben.

---

## 5. Validación

### 5.1 Pruebas (`pytest -q`)

Resultado ejecutado el 2026-12-01 con `.venv/Scripts/python.exe -m pytest -q` (Python 3.12.10, Windows 11; salida real): **`729 passed in 48.60s`**. Ninguna prueba está marcada como fallo esperado. La auditoría independiente de la variante (c) halló tres defectos, ya corregidos y con prueba de regresión: AUD-01 (el voraz real agregaba una unidad de ganancia nula por redondeo; ahora usa la tolerancia 10⁻¹²), AUD-02 (el informe contaba Θ(N+m) donde el programa recorre los N(N−1)/2 pares de la matriz; se aclaró en el texto) y AUD-03 (`--out` que es un archivo o `--input` que es un directorio terminaban con traceback; ahora dan código 2). H5 también está corregido. Conviene ejecutar `pytest` con el Python del entorno virtual: con otro intérprete que no tenga `ada_g2` instalado la recolección falla.

| Archivo | Pruebas | Qué prueba |
|---|---|---|
| `test_reparto.py` | 7 | el voraz coincide con la DP exacta (hasta 700 instancias con hypothesis); restricciones (Σx ≤ B, 0 ≤ x ≤ tope, entero); certificado de dualidad (brecha ≤ 10⁻⁹) |
| `test_funcion_f.py` | 4 | f(∅) = 0, monotonía, submodularidad (600 instancias), ganancia incremental = diferencia directa, caso Cobertura Máxima |
| `test_seleccion.py` | 65 | restricciones en los tres modos; sin nodos repetidos; razón voraz/exacto ≥ 1 − (1 − 1/k)^k en modo `k` (con hypothesis); certificado LP ≥ óptimo; instancia ajustada D-15 (razones exactas 3/4, 19/27, 2101/3125 para k = 2, 3, 5); contraejemplos (voraz no óptimo, falla de submodularidad, falla con costos); conteo de evaluaciones P y k·N·M; regresión BUG-1; subcomando `ajustada` |
| `test_np_reduccion.py` | 102 | la reducción desde Cobertura Máxima: ejemplo 4×5 del informe, instancia negativa, equivalencia CobMax-Dec ⇔ Sel-Dec en la subfamilia M = N, w_ii = 1, a > 0 (60 instancias) |
| `test_reduccion_total.py` | 10 | la reducción **total** (casos T1–T4 y G) implementada de forma independiente: 19 340 instancias exhaustivas (n, m ≤ 3, k y t en todo el rango) más aleatorias; respuestas iguales a la fuerza bruta; números acotados por max(n, m); subfamilia simétrica |
| `test_ejemplos_informe.py` | 104 | cada ejemplo numérico y afirmación contable de las secciones 2 y 3 del informe (cada prueba cita la etiqueta LaTeX que comprueba): tablas de la reducción, costeo de φ, orden de visita, V(15,5) = 4 944, cota por multiplicadores, contraejemplo de `prop:casos-voraz`, números de línea citados de `src/ada_g2/` |
| `test_fuerza_bruta_conteo.py` | 8 | `visitados` = V(n,k) por recurrencia = Σ C(n,r) para n ≤ 12; con poda por costo, igual al conteo con `itertools` |
| `test_casos_complejidad.py` | 33 | mejor, peor y promedio **contando operaciones** (extracciones del montículo, comparaciones de `heappop`, llamadas a `ganancias_todas`, visitas de la fuerza bruta), sin medir tiempos |
| `test_conteos_pendientes.py` | 7 | `heapreplace` = B y `heappop` = 0 con r_i > B; min(N, L+1) llamadas en modo `costo` con c ≡ 1; p ≤ I ≤ min(kmax, p+1) |
| `test_parada_temprana.py` | 4 | en modo `k`, si el voraz para antes de k, su f es el óptimo (incluye máscara de candidatos parcial) |
| `test_certificados_adversarial.py` | 8 | dualidad débil para ~9 500 valores de λ frente a la DP; `_max_entero` frente a enumeración; ganancias del reparto no crecientes; cota a posteriori para S arbitrario en los tres modos |
| `test_caso_profesora.py` | 13 | valores de referencia del caso (selección, f, exacto en modo `k`, reparto) re-derivados con el código |
| `test_cli_validacion.py` | 44 | JSON inválidos con salida 2 y mensaje; válidos con salida 0; CLI sobre JSON sintéticos; invariancia por permutación de nodos |
| `test_cli_codigo3.py` | 9 | código de salida 3 del CLI, forzado con `monkeypatch` sobre los verificadores (el código correcto nunca viola una restricción) |
| `test_smoke.py` | 5 | humo: reparto = DP, el caso de la profesora cumple, voraz frente a fuerza bruta en una instancia generada, generador determinista, mensajes de validación |
| `test_h5_razon.py` | 2 | corrección de H5 en la instancia mínima: el voraz por razón alcanza el óptimo (12) y no se detiene mientras quede un candidato factible con ganancia positiva |
| `test_variante_a.py` | 16 | variante (a): instancia H5 pequeña y de N = 15, contraejemplos `ce:va-razon`, `ce:va-ganancia`, `ce:va-ambos` (familia k = 2…6), `prop:va-unok`, garantía ½(1−1/e) y prefijo de la corrida de referencia (`teo:va-garantia`, `lem:va-prefijo`, `cor:va-dos`) en instancias aleatorias, conteos de I (`prop:va-costo`) y de la enumeración parcial (`prop:va-enum`), representación como cobertura con pesos |
| `test_variante_b.py` | 17 | variante (b): contraejemplos `ce:vb-*`, caso docente con `uniforme`, umbral exacto `prop:vb-umbral` enumerando las fallas, invariantes de las políticas |
| `test_variante_c.py` | 74 | variante (c): ejemplo aditivo, `vc:ce-gneg`, agrupación = directa = óptimo por enumeración, `vc:ce-comp`, `vc:ej-sobra`, `vc:ce-H`, `vc:obs-ajustada`, `vc:prop-np` en la subfamilia, identidades incrementales, montículo indexado contra diccionario, voraz con montículo contra barrido lineal, H contra enumeración, DP del grafo completo, conteo de repartos, γ = 0 recupera `run`, caso de la profesora, CLI `relacionados` (códigos 0, 2 y 3, determinismo) y casos borde (B = 0, topes 0) |
| `test_verificacion_r11.py` | 9 | las cuatro verificaciones nuevas por ronda, el campo `procedencia` de `resultado.json` y el `LEEME.md` de cada caso |
| `test_auditoria_variante_c.py` | 84 | auditoría independiente de la variante (c): casos borde, entradas inválidas, conteos, mutantes y regresión de AUD-01 a AUD-03 |
| `test_revision_r9.py` | 92 | afirmaciones nuevas de la revisión adversarial del informe (hipótesis de 1 − 1/e, dureza con pesos en (0,1), water-filling, testigos de costo, `cor:vb-rotacion`, `vc:ce-K2`) |
| `test_experimentos.py` | 7 | prueba de humo del arnés de experimentos (modo rápido, carpeta temporal) |
| `test_ui.py` | 5 | interfaz: la envoltura da el mismo resultado que el CLI; JSON inválido → código 2; prueba de humo de la app (se omite sin Streamlit) |

(`tests/helpers.py` contiene funciones auxiliares; no son pruebas.) Las pruebas de conteo acompañan a las demostraciones del informe y no las reemplazan.

### 5.2 Certificados por ejecución
Cada corrida falla (exit 3) si algún certificado no se cumple: dualidad del reparto (brecha ≤ 10⁻⁹) o cota LP de la selección (cota ≥ f(S)). Para el caso de la profesora (`resultado.json` versionado): brecha 0 en las tres rondas, cota 151.9871, razón certificada 0.9578 (cota inferior; válida hasta la tolerancia de HiGHS).

### 5.2b Instancia ajustada (D-15)
`python -m ada_g2 ajustada [--k 2 3 5]` corre voraz y fuerza bruta sobre la instancia ajustada e imprime la razón exacta (3/4, 19/27, 2101/3125); sale con 0 si coincide con 1 − (1 − 1/k)^k y con 3 si no.

### 5.3 Códigos de salida (D-25)
0 = todo cumple · 2 = entrada inválida (archivo inexistente, JSON mal formado, esquema incumplido) · 3 = falla una restricción o un certificado. El código 3 de `run` tiene prueba automática (`test_cli_codigo3.py`, forzado con `monkeypatch`); no se ha observado en ejecuciones reales con el código actual (el código no viola sus propias restricciones).

### 5.4 Razón con el exacto
En el caso de la profesora (modo `ambos`) la razón voraz/óptimo es 1.0000 (`resultado.json`). En el modo `k` es 0.99775 con óptimo 145.9072 (`tests/test_caso_profesora.py`). Razones mínimas medidas (3 familias × 250 instancias, `tests/test_seleccion.py`, cifras registradas en `agent/CHANGELOG.md`, C-0008): modo `k` 0.8885, siempre ≥ 1 − (1 − 1/k)^k; modo `costo` 0.8864 y modo `ambos` 0.8148, **solo mediciones**; lo que sí está demostrado por modo figura en la Sección 6 (c) y (d). Se midieron antes de corregir H5; el informe (Sección 6) dice que la de `ambos` se repitió después con el mismo resultado, pero ese rerun no tiene archivo en `results/`.

---

## 6. Supuestos, límites y garantías

Se separan cinco cosas que conviene no mezclar.

### (a) Supuestos de modelado (decisiones nuestras; el enunciado no las fija)
- **D-01:** u_i(x) = a_i·ln(1 + x). **D-02:** f de cobertura probabilística con w_ii = 1 (familia N×M). **D-03:** la base resuelve cupo y costo a la vez; los modos `k` y `costo` son por bandera. **D-10:** grafo no dirigido y simétrico. **D-07:** q = 0 en el caso de la profesora. **D-12:** desempate por menor índice. **D-13:** ln natural, enteros, `float64` con tolerancia 10⁻⁹ en pruebas. **D-06:** topes r_i = R_i − gastado. **D-21:** un nodo con tope restante 0 deja de ser candidato; el criterio de selección no cambia entre rondas. **D-22:** política de gasto `concentrado` o `uniforme`. **D-23, D-27, D-28, D-29:** reglas de empate entre heurísticas, cupo como desigualdad, parada del reparto con topes agotados, voraz que salta lo que no cabe.
- **El modelo es una decisión nuestra:** el enunciado no define u_i ni f; la profesora puede preferir otras formas. Un nodo con tope restante 0 deja de ser candidato (D-21); si Σ topes < B el ciclo termina sin gastar todo (D-28).
- **Saturación del caso (R-02):** el grafo de la profesora es completo con pesos ≥ 0.2; f(S) alcanza 145.5795 de un máximo Σ a = 147.8 (0.9850) y las heurísticas dan valores muy cercanos. El caso discrimina poco; la cota 1 − 1/e se verifica en familias sintéticas.

### (b) Límites operativos (del programa, no de la teoría)
- **Fuerza bruta de referencia solo con N ≤ 20** (`comparar_exacto`, `max_n = 20`) y con un tope de **3·10⁶ visitas** (`exact.py`, `ExactoDemasiadoGrande`). Con N mayor, `comparacion_exacto` es `null` y el tiempo de referencia exacta no se mide.
- **DP del reparto omitida si |S|·B² > 5·10⁷** (D-24); entonces `reparto_dp_utilidad`, `reparto_dif_abs` y `reparto_optimo` son `null`. El certificado de dualidad sigue disponible.
- **Tolerancias numéricas:** 10⁻⁹ en la brecha de dualidad y en la coherencia f incremental/directa; 10⁻¹² como mejora mínima en la fuerza bruta. **El certificado del programa lineal vale hasta la tolerancia de HiGHS** (valor no cotejado; ver 3.5): no es un certificado en aritmética exacta.
- **Reparto pseudo-polinomial en B:** O(N + B log N) es lineal en el valor de B, no en sus bits. Con B enorme y sin topes activos ni fallas es costoso (informe, Sección 1.3); el caso continuo con *water-filling* está demostrado en el informe (Sección 3.1), no implementado.
- **Aritmética de punto flotante:** la positividad de las ganancias en el modelo G se usa en doble precisión (irrelevante a los tamaños del proyecto; el informe lo señala).
- **Ids repetidos:** un id repetido en `nodos` genera errores en cascada de "arista a nodo inexistente" que pueden ocultar otros mensajes (mejora pendiente en `io.py`).
- **Sistema:** solo probado en Windows 11.

### (c) Garantías demostradas
Demostradas por nosotros en el informe (el manual no repite las pruebas):
- **Reparto exacto** (Parte 1): el voraz con montículo y topes es óptimo (teorema de optimalidad, informe 3.1) y su costo es O(N + B log N). Además, cada ejecución comprueba el óptimo por dualidad (3.5 de este manual; informe 3.6), hasta la tolerancia indicada en (b).
- **Fuerza bruta exacta** (referencia de la Parte 2): visita cada subconjunto factible exactamente una vez y devuelve un óptimo (teorema de correctitud, informe 3.3); T_fb ∈ Θ(M·V), exponencial en k.
- **Voraz de selección, modo `k`:** f(S) ≥ [1 − (1 − 1/k)^k]·OPT ≥ (1 − 1/e)·OPT (Nemhauser–Wolsey–Fisher 1978, **citado**; la prueba estándar y su extensión a la parada temprana y a los candidatos de la ronda están escritas por nosotros, informe 3.5). La cota es ajustada para este voraz (instancia D-15: 3/4, 19/27, 2101/3125).
- **Voraz de selección, modo `costo`:** el mejor de {voraz por razón corregido, mejor nodo individual} cumple f ≥ ½(1 − 1/e)·OPT ≈ 0.316·OPT para toda f monótona, submodular y con f(∅) = 0, que incluye la nuestra (informe, Sección 6, `teo:va-garantia`; el mismo resultado vale para el mejor de tres que ejecuta el código, `cor:va-dos`). **Demostrado por nosotros** con el método de Khuller–Moss–Naor 1999; ese resultado ya se conocía: Leskovec et al. 2007, Teorema 3 (leído), dan la misma cota para el mejor de los dos voraces. Las garantías de Khuller–Moss–Naor y de Wolsey se **citan a través de** Tang et al. 2021 (arXiv:2008.05391); sus originales no se consultaron.
- **Variante (a), costo:** T(n) del modo `costo` = Θ(I·N·M) con I ≤ min(N, L+1) si todo c_i ≥ 1 (`prop:va-costo`).
- **Variante (b), rondas:** costo total O(T·(N·k·τ + N + B log k)) (`prop:vb-costo`); Σ_t x_it ≤ R_i con cualquier política (`prop:vb-invariante`); optimalidad de la política `uniforme` para una selección fija bajo condiciones que cumple el caso de la profesora (`teo:vb-uniforme`); ninguna política domina a la otra (contraejemplos); umbral q* = 2 − log₂3 en una instancia (`prop:vb-umbral`).
- **Variante (c), nodos relacionados:** caso aditivo, voraz exacto (`vc:teo-aditivo`); competencia, NP-dificultad (`vc:prop-np`, con la dureza de Clique **citada**, Karp 1972, p. 94, problema 3, leído en copia del original), fallo de los dos voraces naturales (`vc:ce-comp`) y garantía ρ = 1 − γ(B−1)/B para la heurística H (`vc:teo-heur`).
- **NP-dureza de la Parte 2** (reducción desde Cobertura Máxima, total y con las dos direcciones; informe, Sección 2). La dureza de Cobertura de Conjuntos es citada (Karp 1972, p. 94, problema 6, leído en copia del original: subfamilia con ≤ k conjuntos y la misma unión).

### (d) Lo que NO tiene garantía
- **Modo `ambos`** (cupo y costo a la vez; el del caso de la profesora): **está demostrado que no hay garantía constante** para el mejor de tres del código (`ce:va-ambos`: una familia cuya razón tiende a 0 con k; `prop:va-unok`: solo f ≥ OPT/k). Es un hecho sobre este algoritmo y no sobre el problema. Lo que sí hay son dos evidencias por ejecución: la razón certificada a posteriori (cota inferior de la razón real, hasta la tolerancia del solver) y la razón contra el exacto cuando N ≤ 20. La razón mínima medida (0.8148) es una medición, no una garantía.
- **Modo `costo`:** la constante ½(1 − 1/e) es la que pide el enunciado; el informe **no** afirma que sea la mejor posible. La razón mínima medida (0.8864) es solo una medición.
- La garantía de cardinalidad (modo `k`) **no se traslada** a restricciones de costos sin justificación (el informe da el contraejemplo de la hipótesis (H4), cuya razón tiende a 0).
- La razón 1.0000 del caso de la profesora es una medición sobre un caso saturado, no una garantía.
- **Variante (a):** la versión con enumeración parcial (1 − 1/e, Sviridenko 2004) **no está implementada**; solo se cita y se calcula su costo (`prop:va-enum`).
- **Variante (b):** no se demostró qué política conviene en promedio en general; el experimento E6 muestra que ninguna política domina (`results/experimentos/`, informe Sección 7).
- **Variante (c):** no se demostró que ρ sea ajustada para H (solo que lo es para el voraz que ignora la competencia); no hay razón de aproximación para el voraz real por sí solo ni caso promedio de H; no se analiza elegir S pensando en el reparto.

### (e) Defectos conocidos
- **H5 está corregido.** Antes, en `src/ada_g2/select.py`, el voraz por razón daba puntaje infinito a todo costo 0 aunque su ganancia fuera 0 y podía cortar con candidatos útiles disponibles. Ahora solo compiten los candidatos con ganancia > 0, primero los de costo 0 y luego el de mayor ganancia/costo (`alg:va-razon`). En la instancia mínima de `tests/test_h5_razon.py` (W = I₃ con w₀₁ = w₁₀ = 1, a = (5, 4, 3), c = (0, 0, 1), k_max = 3, L = 10) el voraz por razón ya da el óptimo, 12 (antes 9). Importaba: con N = 15 y L = 12 (informe, `ce:va-h5`) el mejor de tres daba f = 4 frente a OPT = 14, por debajo de la garantía ½(1 − 1/e). No afectaba al caso de la profesora (sus costos son positivos). La prueba `xfail` se quitó.
- BUG-1 (la selección usaba la longitud de `a`, es decir M, como número de candidatos N; fallaba con N ≠ M en la familia general) está corregido (`W.shape[0]`) y tiene prueba de regresión. No afectaba al caso de la profesora (M = N).
- Mensajes en cascada con ids repetidos (ver (b)).
- La interfaz gráfica no lee `LEEME.md` (solo cuatro de los cinco archivos) y no ejecuta el subcomando `relacionados`.

---

## 7. Validación experimental: cómo reproducirla y dónde están los resultados

El arnés `experimentos/` (no modifica `ada_g2`) mide el tiempo real de `asignar`, `seleccionar` (modo `k`) y `fuerza_bruta` con tamaños crecientes y lo contrasta con el T(n) del informe (experimentos E1 a E3); además comprueba la razón voraz/óptimo frente a la cota (E4) y el reparto frente a la programación dinámica (E5), y hace un diagnóstico de sobrecostes. Incluye conteos deterministas de operaciones (E1d: comparaciones del montículo; E2c y E2d: llamadas a `ganancias_todas`), barridos que separan cada factor (E2c y E2d para M y N del voraz; E3b y E3c para M y V de la fuerza bruta) y un rediagnóstico del paso del voraz. Los modos `costo` y `ambos` y las políticas de gasto no están en estos barridos; los resultados del experimento de políticas (E6) están en `results/experimentos/` (informe, Sección 7). El análisis está en la Sección 5 del informe; aquí solo se dice cómo reproducirlo.

- **Comando** (desde la raíz, con el Python del entorno): `.venv/Scripts/python.exe -m experimentos` (barrido completo, semilla 20261105, unos seis minutos en total: 162 s sin E6 y 203 s de E6). Variantes: `--rapido --salida <carpeta>` (prueba de humo), `--exp E1c D` (solo algunos experimentos), `--solo-resumen` (regenera `RESUMEN.md` desde los CSV sin medir). Detalle en `experimentos/README.md`.
- **Protocolo:** `time.perf_counter`, un calentamiento sin medir, mediana de al menos 5 repeticiones, solo se cronometra la llamada al algoritmo (no la generación de la instancia) y 1 hilo de BLAS, porque con varios el tiempo del producto matriz-vector depende de la carga del sistema.
- **Resultados:** `results/experimentos/` (un CSV y un PNG por experimento, `ajustes_*.csv`, `DIAG_*.csv`, `metadatos_*.json` con el entorno y `RESUMEN.md`). Las gráficas usadas en el informe están copiadas en `informe/figuras/`. Los tiempos dependen de la máquina; el barrido completo **sobrescribe** esos archivos.
- **Límite:** son tiempos de CPython en una máquina; validan la clase de crecimiento, no las constantes.

## 8. Variantes del enunciado: qué se demostró y qué no

Resumen de las secciones 6, 7 y 8 de `informe/secciones/` (las demostraciones están allí). Cómo se ejecuta cada una: Sección 4.6. "Demostrado por nosotros" = prueba completa en el informe; "citado" = tomado de la bibliografía.

| Variante | Qué hace | Demostrado por nosotros | Citado o no demostrado |
|---|---|---|---|
| (a) costos (`--modo costo`) | cobertura máxima con presupuesto: Σ c_i ≤ L, sin cupo; mejor de tres heurísticas | voraz por razón corregido (H5) y su correctitud; garantía ½(1 − 1/e)·OPT para nuestra f; T(n) = Θ(I·N·M), I ≤ min(N, L+1); en modo `ambos`, sin garantía constante | garantías de Khuller–Moss–Naor 1999 (a través de Tang et al. 2021) y 1 − 1/e con enumeración parcial (Sviridenko 2004, a través de Kulik–Schwartz–Shachnai 2021), citadas; la enumeración parcial no está implementada |
| (b) rondas con fallas (`--q`, `--politica`) | T rondas; cada nodo falla con prob. q; presupuesto total por nodo; políticas `concentrado` y `uniforme` | costo total O(T·(N·k·τ + N + B log k)); Σ_t x_it ≤ R_i; `uniforme` óptima para S fija bajo condiciones; ninguna política domina; umbral q* = 2 − log₂3 en una instancia | qué política conviene en promedio: pregunta abierta; ninguna domina según E6 (`results/experimentos/`, informe Sección 7) |
| (c) nodos relacionados (`relacionados`) | el presupuesto de un nodo afecta a sus vecinos; modelos `aditiva` y `competencia` | aditiva: separable, voraz exacto; competencia: no separable, voraces fallan, NP-difícil, garantía ρ = 1 − γ(B−1)/B de H; T de H | NP-completitud de Clique (Karp 1972, p. 94, problema 3); ρ ajustada para H: no demostrado |

Evidencia por código: `tests/test_variante_a.py` (16 pruebas), `tests/test_variante_b.py` (17), `tests/test_variante_c.py` (74), `tests/test_auditoria_variante_c.py` (84) y `tests/test_revision_r9.py` (92). El texto de las tres variantes pasó una revisión adversarial independiente el 2026-12-01 y sus hallazgos están corregidos.

## 8b. Segunda entrega: formato nuevo y módulo `segunda.py`

**Formato de entrada** (`data-segunda-entrega/g2/`, LEEME de la profesora):

| Variante | Campos de `parametros` | Campos por nodo | Otros bloques |
|---|---|---|---|
| 1 costos | `variante: costos_participacion`, `presupuesto_participacion_W` | `id`, `costo_participacion` (> 0), `cubre` | — |
| 2 rondas | `variante: rondas_con_fallas`, `numero_rondas`, `cupo_participantes_por_ronda_k`, `presupuesto_ruido_B` | `id`, `presupuesto_total_nodo`, `utilidad` (tabla), `cubre` | `fallas.por_ronda` (una lista por ronda) o `fallas.q` (probabilidad, con `--seed`) |
| 3 grafo | `variante: grafo_aditivo` o `grafo_competencia`, `presupuesto_ruido_B`, `gamma` | `id`, `presupuesto_total_nodo`, `utilidad` | `grafo` (aristas `u`–`v`, no dirigido); `h` (tabla) en el aditivo |

Un archivo puede traer los bloques `aditivo` y `competencia` a la vez. Validaciones (salida 2): ids repetidos, campos faltantes, costos ≤ 0, `presupuesto_total_nodo` mayor que el último índice de `utilidad`, número de listas de fallas distinto de T, arista con nodo desconocido.

**Comando:** `python -m ada_g2 segunda --input <json> --out <carpeta> [--repeticiones 5] [--seed 20261105]`. Escribe `<carpeta>/segunda_<nombre>/` con `resultado.json` (todas las cifras), `traza.md` (cada elección de cada algoritmo), `tiempo.csv` (mediana por fase) y `log.txt` (lo mismo que se ve en consola).

**Módulo `src/ada_g2/segunda.py`** (el encabezado tiene un mapa con las funciones que se cambian con más frecuencia):

| Parte | Funciones | T(n) |
|---|---|---|
| V1 | `voraz_razon`, `mejor_individual`, `variante_1`, `exacto_v1` (referencia) | O(N²τ); referencia O(2^N·N·τ), solo con N ≤ 20 |
| V2 | `cupos_por_ronda`, `seleccion_cobertura`, `reparto_tabla`, `variante_2`, `variante_2_comparar` | O(T(Nkτ + N + B log N)) |
| V3 aditivo | `variante_3_aditivo` (usa `reparto_tabla`), `dp_separable` (referencia) | O(N + m + B log N); referencia O(N·B·r) |
| V3 competencia | `voraz_competencia`, `busqueda_local`, `variante_3_competencia`, `enumerar_competencia` (referencia) | voraz O(B(N + m)); H O(B²N(N + m)) |

Desempate en todo el módulo: mayor valor y, si empatan, menor índice (`_mejor`). Pruebas: `tests/test_segunda.py`. Tiempos: `python -m experimentos.segunda_tiempos`.

---

## 9. Identificación y enlace

- **Curso:** Análisis y Diseño de Algoritmos 2026-B · **Profesora:** Luz Enith Guerrero · **Universidad de Caldas**
- **Subproyecto 2 (Grupo 2):** Reparto de presupuesto y selección de participantes
- **Integrante:** Juan Esteban Guzmán Henao (trabajo individual)
- **Repositorio:** https://github.com/GuzGuz0208/ADA · rama `main` · primera entrega: etiqueta `v0.1-primera-entrega`
- **Informe:** `informe/main.tex` (+ `informe/INFORME.md`, espejo resumido) · **Resultados:** `results/caso_entrada_G2_red_15_nodos/`

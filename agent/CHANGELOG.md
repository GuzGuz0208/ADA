# CHANGELOG — registro de cambios (SOLO AÑADIR)

**Regla 0:** cada cambio de archivos deja una entrada aquí, al final. Prohibido editar o borrar entradas previas (`agent/hooks/pre-commit` lo bloquea). Hora de America/Bogota. Quien escribe: el subagente `scribe` (Claude Code) o la propia IA (Codex).

## Formato de entrada
```
### C-NNNN · AAAA-MM-DD HH:MM · <agente/modelo> · tarea <T-xx>
- **Tipo:** feat | fix | docs | test | chore | refactor | decision
- **Archivos:** A crear · M modificar · D borrar · R renombrar — ruta (qué cambió, 1 línea)
- **Qué y por qué:** 1-3 líneas
- **Verificación:** comando ejecutado y resultado real, o "sin verificar"
- **Commit:** hash corto o "pendiente"
- **Siguiente paso:** 1 línea
```

---

### C-0001 · 2026-11-05 20:04 · claude-sonnet-5.5 (chat de Claude app) · tarea T-SC
- **Tipo:** chore
- **Archivos:**
  - A `AGENTS.md` — reglas universales para todos los agentes (Regla 0 de registro, orden de lectura, reglas de trabajo, mapa del repo)
  - A `CLAUDE.md` — importa AGENTS.md + notas de Claude Code (subagentes, hooks, modelos)
  - A `README.md` — esqueleto con placeholders (integrantes, URL, comandos)
  - A `.gitignore`, `.gitattributes`, `requirements.txt` — ignorar `docs/` y basura; LF en todo; dependencias mínimas
  - A `agent/CONTEXT.md`, `agent/CHANGELOG.md`, `agent/DECISIONS.md`, `agent/TASKS.md` — memoria compartida
  - A `agent/ROLES.md`, `agent/HANDOFF.md` — roles/modelos y protocolo de traspaso Claude ⇄ Codex
  - A `agent/SPEC.md` — requisitos del Grupo 2 con trazabilidad, modelo matemático, esqueletos de demostración, valores de referencia, plan experimental, checklist
  - A `agent/STYLE_PROFESORA.md` — convenciones de formalización de la profesora (de sus notas y su libro)
  - A `agent/hooks/pre-commit` — git: exige CHANGELOG en commits que tocan el proyecto y lo mantiene solo-añadir
  - A `agent/log/.gitkeep` — carpeta de la traza cruda automática
  - A `.claude/settings.json` — permisos para autonomía + hooks PostToolUse y Stop
  - A `.claude/hooks/log_change.py`, `.claude/hooks/check_logged.py` — traza automática de Write/Edit y bloqueo de cierre con cambios sin registrar
  - A `.claude/agents/{scribe,theorist,implementer,verifier,experimenter,report-writer}.md` — 6 subagentes con modelo asignado
  - A `prompts/PROMPT_VSCODE_CLAUDE.md`, `prompts/PROMPT_CODEX.md` — prompts de arranque para cada IA
- **Qué y por qué:** el usuario pidió trabajar con varias IAs (Claude y Codex) con un contexto compartido "sagrado" y un agente que registre cada cambio. Se leyó todo `project-docs/` y `docs/`, se fijó el modelo con el usuario (D-01…D-04) y se montó el andamiaje para arrancar la ejecución en VS Code. No hay código del proyecto todavía.
- **Verificación:** hooks probados en un repo temporal de Linux — log_change.py escribe la línea esperada; check_logged.py bloquea con cambio sin registrar, no bloquea con `stop_hook_active` ni tras registrar; pre-commit bloquea commit sin CHANGELOG, bloquea CHANGELOG con líneas borradas y deja pasar commits válidos y de solo `agent/`; `settings.json` es JSON válido. **No probado:** los hooks dentro de Claude Code real en Windows (comando `python` y variable `$CLAUDE_PROJECT_DIR`) → lo prueba T00. Prototipo numérico descartable (no versionado) usado para SPEC §6.
- **Commit:** pendiente (no hay repositorio git aún; lo crea T00)
- **Siguiente paso:** T00 en VS Code: `git init -b main`, hooksPath, `update-index --chmod=+x`, primer commit, probar hooks (ver `agent/TASKS.md`).

### C-0002 · 2026-11-05 20:09 · claude-sonnet-5.5 (chat de Claude app) · tarea T-SC
- **Tipo:** fix
- **Archivos:**
  - A `agent/claude-config/settings.json`, `agent/claude-config/hooks/{log_change.py,check_logged.py}`, `agent/claude-config/agents/{scribe,theorist,implementer,verifier,experimenter,report-writer}.md` — C-0001 listó estos 9 archivos bajo `.claude/`, pero la herramienta remota rechazó escribir en `.claude/` ("Writing to .claude is not permitted via remote tools"). Se entregaron en `agent/claude-config/` con el mismo contenido para que el usuario los mueva a `.claude/` con `robocopy agent\claude-config .claude /E /MOVE` antes de abrir Claude Code (hasta entonces hooks y subagentes NO están activos).
  - M `AGENTS.md`, `CLAUDE.md`, `agent/TASKS.md` (T00), `agent/CONTEXT.md`, `prompts/PROMPT_VSCODE_CLAUDE.md` — documentan ese paso de instalación.
- **Qué y por qué:** corregir la ubicación de la config de Claude Code sin saltarse la restricción de la herramienta; la instalación la hace el usuario (una línea) o T00.
- **Verificación:** `device_commit_files` confirmó 14 archivos escritos y 0 rechazados en esta tanda (sin verificar que robocopy funcione en la máquina del usuario ni que los hooks corran en Claude Code real).
- **Commit:** pendiente (no hay repositorio git aún; lo crea T00)
- **Siguiente paso:** el usuario ejecuta el `robocopy`; luego abrir Claude Code y pegar `prompts/PROMPT_VSCODE_CLAUDE.md`.

### C-0003 · 2026-11-05 21:50 · claude-sonnet-5.5 (chat de Claude app) · tarea T00 (preparación)
- **Tipo:** decision
- **Archivos:**
  - A `agent/ACTUALIZACION_C-0003.md` — cambios acordados en el chat de Claude app (marcado como YA APLICADO; queda como historia)
  - M `README.md`, `AGENTS.md`, `agent/CONTEXT.md` — proyecto individual (Juan Esteban Guzmán Henao), URL del repo https://github.com/GuzGuz0208/ADA, `.claude/` ya instalado
  - M `agent/DECISIONS.md` — A D-14…D-19 (certificados por ejecución, instancia ajustada 1−(1−1/k)^k, guía de estudio, avisos de sesión, remoto GitHub, entorno de informe/letX); M Q-02 (resuelta salvo aceptación de la profesora), Q-03, R-01, R-04; A R-06
  - M `agent/TASKS.md` — T00 (remoto origin, sin push), T14 (completar §8 de la guía), A Fase 2b con W1…W5
  - M `agent/ROLES.md` — tabla de modelos por momento y formato del aviso «CAMBIO DE SESIÓN RECOMENDADO»
  - M `prompts/PROMPT_VSCODE_CLAUDE.md`, `prompts/PROMPT_CODEX.md` — trabajo individual, remoto sin push, avisos de sesión, robocopy ya hecho
- **Qué y por qué:** el proyecto lo hace una sola persona; el usuario creó el repo en GitHub y quiere arrancar Claude Code. Se añaden los certificados por ejecución (el "wow" matemático), la instancia ajustada para 1−1/e, el enlace a la guía de estudio y los avisos de cambio de sesión. Las referencias de R-01 se comprobaron en resúmenes/registros bibliográficos, no en texto completo.
- **Verificación:** sin código nuevo; solo documentos. Se comprobó con `grep` que las filas D-14…D-19, Q-02/Q-03 y R-01/R-04/R-06 quedaron en `agent/DECISIONS.md` y que `agent/claude-config/` ya no existe (`.claude/` tiene settings.json, 6 agentes y 2 hooks). Las cifras de la guía (UB(λ*), 0.9578, 0.7037, 0.67232) siguen siendo de un prototipo descartable → R-06.
- **Commit:** pendiente (no hay repositorio git aún; lo crea T00 y el hash se anotará en una entrada nueva)
- **Siguiente paso:** T00 en VS Code: `git init -b main`, `git config core.hooksPath agent/hooks`, `git update-index --chmod=+x agent/hooks/pre-commit`, `git remote add origin https://github.com/GuzGuz0208/ADA.git`, primer commit (sin push), probar hooks en Windows, `.venv`.

### C-0004 · 2026-11-05 21:55 · claude-sonnet-5.5 (chat de Claude app) · tarea T00 (preparación)
- **Tipo:** docs
- **Archivos:**
  - M `AGENTS.md`, `CLAUDE.md` — quitar las instrucciones obsoletas sobre `agent/claude-config/` y `robocopy` (la config ya está en `.claude/`); `CLAUDE.md` no figuraba en C-0003
- **Qué y por qué:** una revisión con `grep` encontró dos textos que seguían diciendo que la config no estaba instalada.
- **Verificación:** `grep claude-config AGENTS.md CLAUDE.md` solo deja la mención condicional de CLAUDE.md.
- **Commit:** pendiente (lo crea T00)
- **Siguiente paso:** T00 en VS Code.

### C-0005 · 2026-11-05 21:56 · claude-opus-5.5 (Claude Code en VS Code, orquestador; registro por subagente scribe) · tarea T00
- **Tipo:** chore
- **Archivos:**
  - M `.claude/hooks/log_change.py` — escribe con `newline="\n"` (en Windows metía CRLF y git avisaba) e ignora rutas fuera del repo (`../`, p. ej. planes de Claude Code)
  - M `agent/DECISIONS.md` — A D-20 (informe en PDF vía LaTeX en letX; fuente `informe/main.tex` + `informe/secciones/*.tex` + espejo Markdown; sin compilación local); Q-03 marcada RESUELTA
  - M `agent/CONTEXT.md` — estado tras T00, siguiente paso (T01 ‖ T04), Q-03 fuera de pendientes del usuario
  - M `agent/TASKS.md` — T00 → ✅ con nota
  - M `agent/log/auto_changes.log` — traza automática de Write/Edit (PostToolUse) de esta sesión
  - Además, sin archivos nuevos de contenido: `git init -b main`, `git config core.hooksPath agent/hooks`, `git update-index --chmod=+x agent/hooks/pre-commit`, `git remote add origin https://github.com/GuzGuz0208/ADA.git` (sin push)
- **Qué y por qué:** cierra T00 (arranque en Windows). El primer commit `5054456` (C-0001…C-0004) incluye esas cuatro entradas; sus campos "Commit: pendiente" no se editaron (solo-añadir). Se usa la hora de Bogotá 21:56 calculada con `zoneinfo`: en Git Bash `TZ=America/Bogota date` devolvió la hora UTC (02:56 del 2026-11-06).
- **Verificación:**
  - Ejecutado por el orquestador: `git init`/`hooksPath`/`chmod` (modo 100755 confirmado); `git remote -v` muestra origin; PostToolUse escribe en `agent/log/auto_changes.log`; `check_logged.py` probado a mano: bloquea con archivo sin registrar (`prueba_hook.txt`, borrado después), no bloquea con `stop_hook_active=true` ni con árbol limpio; pre-commit rechazó un commit sin CHANGELOG (exit 1); Python 3.12.10 (`python` y `py`), git 2.56; `.venv` con requirements.txt → pytest 9.2.0, numpy 2.5.4, scipy 1.18.1, matplotlib 3.11.2, hypothesis 6.170.14; `agent/claude-config/` no existe y `.claude/` completo.
  - Ejecutado por el scribe: `git status --short` (3 M, sin no rastreados), `git diff --stat`, `git ls-files -s agent/hooks/pre-commit`, `git config core.hooksPath`, hora con `zoneinfo`.
  - Sin verificar: `pytest -q` (aún no hay pruebas; T05); pandoc/LaTeX no instalados (comprobado en T00, no hace falta para T00).
- **Commit:** `5054456` (C-0001…C-0004). El de este cambio (T00 cerrada) se anota en la siguiente entrada.
- **Siguiente paso:** `theorist` T01 y `implementer` T04 en paralelo (ver `agent/CONTEXT.md`, "Siguiente paso inmediato").

### C-0006 · 2026-11-05 22:07 · implementer (claude-sonnet-5.5), orquestado por claude-opus-5.5; registro por scribe (claude-haiku-5.5) · tarea T04
- **Tipo:** feat
- **Archivos:**
  - A `pyproject.toml` — setuptools, src layout, paquete `ada_g2` 0.1.0, Python ≥3.10 (instalado con `pip install -e .` en `.venv`)
  - A `src/ada_g2/__init__.py`, `src/ada_g2/__main__.py` — paquete y entrada `python -m ada_g2`
  - A `src/ada_g2/io.py` — carga y validación del JSON con todos los errores y su ruta
  - A `src/ada_g2/model.py` — u_i = a_i·ln(1+x); f de cobertura probabilística con R_j incremental (τ = O(M))
  - A `src/ada_g2/allocate.py` — reparto voraz con montículo (heapify O(N)), topes y desempate por menor índice
  - A `src/ada_g2/select.py` — selección voraz, modos `k` / `costo` / `ambos`, mejor-de-3 (ganancia, razón, singleton)
  - A `src/ada_g2/exact.py` — exacto por DFS con poda; DP exacto de referencia del reparto
  - A `src/ada_g2/certificates.py` — certificados D-14: dualidad de Lagrange (W1) y cota LP con highs (W2)
  - A `src/ada_g2/rounds.py` — T rondas en cadena con q y políticas concentrado/uniforme
  - A `src/ada_g2/trace.py` — traza por ronda (md y csv)
  - A `src/ada_g2/cli.py` — subcomandos `run` y `generar`
  - A `src/ada_g2/generator.py` — generador sintético con semilla
  - A `tests/test_smoke.py` — 5 pruebas de humo
  - A `results/caso_entrada_G2_red_15_nodos/` — `resultado.json`, `tiempo.csv`, `traza.md`, `traza.csv` (salida del CLI sobre el JSON de la profesora)
  - M `agent/CONTEXT.md`, `agent/TASKS.md`, `agent/DECISIONS.md` (A D-21…D-25), `agent/log/auto_changes.log` (traza automática)
  - No incluidos: `informe/` y `agent/SPEC.md` (los escribe el theorist en paralelo; sin commit).
- **Qué y por qué:** base del código (T04) para que el verifier pruebe y el caso de la profesora se ejecute sin editar código. La carpeta de salida usa el nombre del JSON (`caso_entrada_G2_red_15_nodos`), no `caso_G2_15_nodos` como decía TASKS T06.
- **Verificación:**
  - Ejecutado por el scribe: `pytest -q` → `5 passed in 1.25s`.
  - Reportado por el implementer (no re-ejecutado por el scribe): `pip install -e .` OK; CLI `run` sobre `project-docs/entrada_G2_red_15_nodos.json`: exit 0, «restricciones y certificados: TODO CUMPLE»; ronda 1 S={N09,N11,N13,N14,N15}, f=145.5795, costo 23; Σf=436.7386, Σu=262.7387; certificado de dualidad con brecha 0 en las 3 rondas; LP cota 151.9871, razón certificada 0.95784; modo `k` exacto f=145.9072, razón 0.99775; mediana del pipeline 8.75 ms. Coincide con SPEC §6 sin ajustar código.
  - Sin verificar: pruebas de propiedades con hypothesis; W1 y W2 sobre ≥500 instancias (T05, verifier); W3 razones exactas; reproducción en otra máquina.
- **Commit:** pendiente (lo anota la siguiente entrada)
- **Siguiente paso:** `verifier` T05: crear `tests/test_propiedades.py` con hypothesis y ejecutar `.venv\Scripts\python -m pytest -q`.

### C-0007 · 2026-11-05 22:13 · theorist (claude-opus-5.5), orquestado por claude-opus-5.5; registro por scribe (claude-haiku-5.5) · tarea T01, T02, T03 (y avances T10, T11)
- **Tipo:** docs
- **Archivos:**
  - A `informe/main.tex` — preámbulo estándar (babel spanish con es-nodecimaldot/es-noshorthands), portada, índice, convenciones
  - A `informe/secciones/01_formalizacion.tex` — T02: Parte 1 y Parte 2 por separado; tamaños (N,B) y (N,k)(+M,L); lemas de concavidad de u_i y monotonía/submodularidad de f; tabla D-01…D-13
  - A `informe/secciones/02_np_dureza.tex` — T03: CobMax NP-completo desde Set Cover; Sel-Dec ∈ NP; transformación φ con costeo Θ(N·|U|); equivalencia ⇒/⇐; ejemplo 4×5 con k=2; dureza de la subfamilia del JSON (W simétrica, w_ii=1); corolarios para modos costo/ambos; dureza fuerte
  - A `informe/secciones/03_optimalidad_y_cota.tex` — T1 optimalidad del reparto con topes por intercambio e invariante de lazo; costeo O(N+B log N); pseudo-polinomial; water-filling en esbozo; voraz de selección Θ(kNM); Nemhauser–Wolsey–Fisher con cota 1−(1−1/k)^k y prueba propia; contraejemplos
  - A `informe/referencias.tex` — bibliografía con marcas [VERIFICAR]
  - A `informe/INFORME.md` — espejo Markdown (manda el LaTeX)
  - M `agent/SPEC.md` — §4-5: 11 correcciones (ver abajo)
  - M `agent/DECISIONS.md` — A D-26…D-29; D-21 anotada como confirmada por theorist (misma regla, no duplicada)
  - M `agent/TASKS.md` — T01 ✅, T02 ✅, T03 ✅ (verificación del verifier pendiente), T10 🔄, T11 🔄
  - M `agent/CONTEXT.md` — estado, siguiente paso, pendientes del usuario (portada), testigo
  - M `agent/log/auto_changes.log` — traza automática de Write/Edit
- **Correcciones a SPEC (T01):** (1) el ciclo del reparto es "mientras b<B y el montículo no esté vacío", J=min(B,Σr_i), T=O(N+J log N); si Σr_i≤B, x=r; (2) hipótesis a_j≥0, w_ij∈[0,1]; (3) la fórmula de Δ vale solo para i∉S; (4) "a lo sumo k"; (5) el voraz del modo ambos salta a los candidatos que no caben; (6) Σ_{r=1..5} C(15,r)=4 943 sin ∅ (4 944 con ∅); (7) propuesta de candidatos en rondas (= D-21); (8) T1: cuatro huecos cerrados (q sigue en el montículo, j≤B, terminación por topes, g≥0); (9) T3: la cita pasa a Prop. 4.3.1 del enunciado + Karp 1972, más k≥N, NP con racionales, dureza de la subfamilia, modos con costo, dureza fuerte; (10) T4: cota exacta 1−(1−1/k)^k, solo modo k; (11) T5: Θ(kNM).
- **Qué y por qué:** primer bloque del informe de la primera entrega (P0). Las decisiones nuevas D-26…D-29 se registran aquí porque los textos del informe y de SPEC dependen de ellas. Citas: NWF 1978 y Feige 1998 (solo nivel resumen, R-04) y Khuller–Moss–Naor 1999 (solo mencionada); no se afirma garantía para cupo+costo (R-01).
- **Corrección de referencias de commit (sin editar entradas previas):** la entrada C-0005 quedó en el commit `35db17c`, no en `5054456` (que contiene C-0001…C-0004). C-0006 quedó en `5f98f59`. Se corrigió `agent/CONTEXT.md`.
- **Verificación:**
  - Ejecutado por el scribe: `git status --short --untracked-files=all` (6 archivos nuevos en `informe/`, M `agent/SPEC.md`, M `agent/log/auto_changes.log`; `tests/` con `test_smoke.py` y `__pycache__`, sin tocar y fuera de este commit); `git diff --stat`; `git log --oneline`; hora con zoneinfo.
  - Sin verificar: compilación LaTeX (no hay TeX local; D-20); `pytest -q` en este bloque (no ejecutado; `tests/` lo escribe el verifier); verificación de T03 (instancia 4×5 a mano y por código, pendiente del verifier); cifras `[RESULTADO-T06]` y cota `[RESULTADO-T12]` sin rellenar a propósito (vienen del código).
- **Commit:** pendiente (ver `git log`; el hash lo anota la siguiente entrada)
- **Siguiente paso:** `verifier`: cuando termine `tests/test_propiedades.py`, ejecutar `.venv\Scripts\python -m pytest -q` y verificar la instancia 4×5 de `informe/secciones/02_np_dureza.tex` contra `src/ada_g2/select.py`; luego `implementer` (T06) para llenar `[RESULTADO-T06]`.

### C-0008 · 2026-11-05 22:21 · scribe (claude-haiku-5.5), registrando trabajo de verifier (claude-sonnet) y fix de orquestador (claude-opus-5.5) · tarea T05, T06 (y W1, W2, W3, T12, verificación de T03)
- **Tipo:** test + fix (BUG-1)
- **Archivos:**
  - A `tests/helpers.py` — utilidades compartidas por las pruebas
  - A `tests/test_reparto.py` — reparto = DP exacto (hypothesis, 700 instancias, incl. Σr<B); dualidad con brecha ≤1e-9 (700) y dualidad débil
  - A `tests/test_funcion_f.py` — f monótona y submodular, f(∅)=0, Δ incremental = directa (600 instancias)
  - A `tests/test_seleccion.py` — 2250 instancias (3 familias × 3 modos): restricciones, voraz ≥ 1−(1−1/k)^k en modo k, óptimo ≤ cota LP; regresión de BUG-1 (`test_rectangular_sin_cuadrar`, 40 semillas)
  - A `tests/test_np_reduccion.py` — tabla 4×5 del informe, instancia negativa, CobMax-Dec ⇔ Sel-Dec en subfamilia simétrica (60 instancias); instancia ajustada D-15 (razones 3/4, 19/27, 2101/3125)
  - A `tests/test_caso_profesora.py` — reproduce los valores de SPEC §6; contraejemplos de la sección 03 (5/6, 0.1 y el de costos 2/L)
  - A `tests/test_cli_validacion.py` — CLI: 13 JSON inválidos → exit 2; 5 JSON sintéticos válidos → exit 0
  - M `src/ada_g2/select.py` — BUG-1: `voraz` y `mejor_singleton` usaban `len(a)` (M) como N; ahora `W.shape[0]`. Fallaba con N≠M (familia general y reducción); el caso de la profesora (M=N) no cambia
  - M `tests/test_seleccion.py` — la prueba xfail pasa a regresión y se añade `test_rectangular_sin_cuadrar`
  - M `results/caso_entrada_G2_red_15_nodos/tiempo.csv` — tiempos de la ejecución de T06 (resultado sin cambios)
  - M `informe/main.tex` — portada: "Facultad de Inteligencia Artificial e Ingenierías" (corrección del usuario)
  - M `agent/SPEC.md` — §4: "propuesta D-21, pendiente de registrar" → "D-21 (registrada)"
  - M `agent/CONTEXT.md`, `agent/TASKS.md` (T05, T06, W1, W2 ✅; W3, T12 🔄; nota de T03), `agent/DECISIONS.md` (A Q-06), `agent/log/auto_changes.log` (traza automática)
- **Qué y por qué:** verificación independiente de la Parte 1, f, selección, reducción NP y CLI, más allá de los 5 smoke tests. Esta verificación encontró BUG-1 (N≠M), ya corregido. T06: el caso de la profesora se ejecutó sin editar código. Dato para el informe (sección 03): el conteo literal del voraz es k·N·M multiplicaciones (calcula también los ya elegidos); P = kN−k(k−1)/2 evaluaciones útiles; la clase Θ(kNM) se mantiene.
- **Verificación:**
  - Verifier, antes del arreglo: `pytest -q` → 198 passed, 1 xfailed.
  - Orquestador, tras el arreglo: `.venv/Scripts/python -m pytest -q` → **239 passed in 17.32s**.
  - Orquestador: `python -m ada_g2 run --input project-docs/entrada_G2_red_15_nodos.json --out results/` → exit 0, TODO CUMPLE. R1=R2 S={N09,N11,N13,N14,N15} f=145.5795 costo 23 reparto 7/5/5/7/6 u=88.5640; R3 reparto N09:4 N11:8 N13:8 N14:4 N15:6 u=85.6108; Σf=436.7386, Σu=262.7387; pipeline mediana 6.685 ms; exacto de referencia 51.2 ms.
  - Razón mínima medida (3 familias × 3 modos): modo k 0.8885 (familia rala); costo 0.8864; ambos 0.8148 (familia rala, mínima global). Sin garantía en costo ni ambos (R-01).
  - No probado: exit 3 de la CLI; instancias aleatorias N>9; tiempos y T(n) (T13).
  - Sin verificar: compilación LaTeX (sin TeX local). Hook pre-commit: se ejecuta en el commit de esta entrada.
  - No bloqueante (`io.py`): un id repetido produce cascada de "arista a nodo inexistente" y el error de nodo inexistente oculta el de peso.
- **Commit:** pendiente (commit de esta misma entrada; el hash se anota en la siguiente entrada)
- **Siguiente paso:** `report-writer` (T07): `grep -rn "RESULTADO-T06" informe/` y sustituir los marcadores por las cifras de `results/caso_entrada_G2_red_15_nodos/resultado.json`; luego README y manual.

### C-0009 · 2026-11-05 22:32 · scribe (claude-haiku-5.5), registrando trabajo de report-writer (claude-sonnet) y revisión de consistencia parcial del orquestador (claude-opus-5.5) · tarea T07, T08 (parcial)
- **Tipo:** docs
- **Archivos:**
  - M `README.md` — reescrito: identificación, Python 3.12.10, instalación, ejemplo pequeño (`generar --n 6 --seed 7`: exit 0, Σf=97.6109, Σu=89.5223), resultados esperados, pruebas, códigos de salida
  - A `manual/MANUAL_TECNICO.md` — entorno, arquitectura, funcionamiento, uso, validación, límites
  - A `informe/secciones/04_caso_profesora.tex` — tabla por ronda, traza resumida de la ronda 1, verificación de restricciones, certificados, comparación con el exacto, tiempos, saturación R-02
  - M `informe/main.tex` — quita la macro `\RES`; añade el `\input` de la sección 04
  - M `informe/secciones/01_formalizacion.tex`, `informe/secciones/03_optimalidad_y_cota.tex` — marcadores [RESULTADO-T06] / [RESULTADO-T12] sustituidos por cifras reales; nota k·N·M frente a P = kN−k(k−1)/2 (en 03)
  - M `informe/INFORME.md` — espejo sincronizado con el LaTeX
  - M `agent/SPEC.md` — §8: ítems 1–4 marcados con nota; ítem 5 pendiente
  - M `agent/TASKS.md` — T07 ✅; T08 🔄; nota en T10
  - M `agent/DECISIONS.md` — D-30 (estructura de README y manual sin poder leer las guías)
  - M `agent/CONTEXT.md` — reescrito (estado, siguiente paso, pendientes, testigo)
  - M `agent/CHANGELOG.md` — solo esta entrada añadida
  - M `agent/log/auto_changes.log` — traza automática
- **Qué y por qué:** cierra la documentación de la primera entrega (T07) y deja T08 en parcial. Informe, README y manual usan las mismas cifras del código ejecutado. El agente de documentación no pudo leer las guías PDF/DOCX, así que la estructura sigue SPEC §1 y §8 (D-30); el usuario debe contrastarla antes de entregar.
- **Verificación:**
  - report-writer: `pytest -q` → 239 passed in 16.34s.
  - orquestador: chequeo estructural del LaTeX (sin caracteres de control; entornos begin/end y llaves balanceadas; $ pares; cada \ref con su \label y cada \cite con su \bibitem; \input de 01–04): OK.
  - orquestador: grep de cifras (145.5795, 88.5640, 85.6108, 436.7386, 262.7387, 145.9072, 0.9578, 151.9871, λ=1.3220/0.8952) coincide entre informe, INFORME.md, README, manual, `results/caso_entrada_G2_red_15_nodos/resultado.json` y `traza.md`. Sin marcadores sin rellenar.
  - Ejemplo del README (`generar --n 6 --seed 7`): reportado por report-writer; scribe no lo re-ejecutó.
  - Sin verificar: compilación LaTeX (sin TeX local, D-20); contraste con las guías de la profesora (D-30).
  - Tag `v0.1-primera-entrega`: NO creado, a propósito (se crea tras la compilación en letX y la confirmación de la portada).
- **Commit:** pendiente (hash en la siguiente entrada)
- **Siguiente paso:** el usuario compila `informe/` en letX y confirma la fecha de portada; después `git tag v0.1-primera-entrega` (T08).

### C-0010 · 2026-11-05 22:45 · claude-opus-5.5 (orquestador), registro por scribe (claude-haiku-5.5) · tarea W3, Q-06, T08 (parcial), T07 (manual en LaTeX en curso)
- **Tipo:** feat + docs
- **Archivos:**
  - M `src/ada_g2/generator.py` — añade `instancia_ajustada(k)`: familia general N=2k ≠ M, no expresable en el esquema JSON (D-15)
  - M `src/ada_g2/cli.py` — subcomando `ajustada [--k 2 3 5]` (`cmd_ajustada`): voraz modo k frente a fuerza bruta, razón exacta con `Fraction`; exit 0 si coincide con 1−(1−1/k)^k, 3 si no
  - M `tests/test_seleccion.py` — la prueba de la instancia ajustada usa la función del generador (sin `cuadrar()` ni constructor local); nueva prueba `test_cli_ajustada_sale_con_cero`
  - M `README.md` — §6.1 (`ajustada`); §10 "Alcance: solución base frente a variantes" (variantes (a) y (b) parciales, (c) no desarrollada, T13 no desarrollada; errores conocidos: ninguno abierto); fila `tools/` en la estructura; manual en LaTeX
  - M `informe/secciones/03_optimalidad_y_cota.tex`, M `informe/INFORME.md` — la instancia ajustada se cita como construida por `instancia_ajustada` y reproducible con `python -m ada_g2 ajustada`
  - A `tools/leer_docs.py` — extrae texto de PDF y DOCX a `.txt` (pdfplumber, pypdf, python-docx)
  - A `requirements-dev.txt` — pdfplumber 0.11.10, pypdf 6.21.4, python-docx (herramientas de lectura)
  - A `informe/informe.pdf` — compilado por el usuario en letX (21 páginas). Revisado con pdfplumber: portada (Facultad de Inteligencia Artificial e Ingenierías; Manizales, 6 de noviembre de 2026), índice de las secciones 1-4, sin "??". Anterior al cambio de 03: hay que recompilarlo antes del tag
  - M `.gitignore` — ignora `informe/*.zip` y `manual/*.zip`
  - M `agent/DECISIONS.md` (Q-06 resuelta; D-30 marcada VERIFICADA por D-31; añade D-31 y D-32), `agent/TASKS.md` (W3 ✅; T07 🔄; T08 anotada), `agent/CONTEXT.md`, `agent/CHANGELOG.md`, `agent/log/auto_changes.log`
  - Excluido a propósito: `manual/MANUAL_TECNICO.md` (M) y `manual/manual_tecnico.tex` (en curso, report-writer). Irán en una entrada posterior.
- **Qué y por qué:** Q-06 resuelta por delegación del usuario: la instancia ajustada (D-15) entra en el generador, así la cota 1−(1−1/k)^k se reproduce con un comando y no solo con un test. El usuario pidió herramientas para leer las guías; con ellas se contrastó la estructura de README y manual (D-30 → D-31). El README declara la solución base frente a las variantes (guía §5).
- **Verificación:**
  - orquestador: `.venv/Scripts/python -m pytest -q` → 240 passed in 17.18s (scribe no lo re-ejecutó)
  - orquestador: `python -m ada_g2 ajustada` con k=2,3,5 → 3/4, 19/27, 2101/3125; "cota alcanzada exactamente"; exit 0. Son las mismas fracciones que 6/8, 57/81, 10505/15625 de W3, sin reducir
  - orquestador: pdfplumber sobre `informe/informe.pdf` (portada, índice 1-4, sin "??")
  - scribe: `git status --short` y `git diff --stat` revisados; ningún archivo cambiado queda fuera de la lista salvo `manual/` (excluido a propósito)
  - Sin verificar: compilación de `informe/main.tex` tras el cambio de 03; compilación de `manual/manual_tecnico.tex` (aún no existe; el usuario compila en letX)
- **Commit:** pendiente (hash en C-0011). C-0009 quedó en `4376f41`.
- **Siguiente paso:** el usuario recompila `informe/main.tex` en letX y sustituye `informe/informe.pdf`; luego compila `manual/manual_tecnico.tex`, sube ambos PDF al repo y solo entonces crea el tag `v0.1-primera-entrega`.

### C-0011 · 2026-11-05 22:48 · claude-haiku-5.5 (scribe), con report-writer (claude-sonnet) · tarea T07, T08 (manual en LaTeX)
- **Tipo:** docs
- **Archivos:**
  - A `manual/manual_tecnico.tex` — manual técnico en LaTeX: un solo archivo con el preámbulo y la portada de `informe/main.tex` (título "Manual técnico de la solución base"); paquetes extra longtable, tabularx, listings, xcolor, tikz (sin minted ni shell-escape); secciones 1:1 con la guía §6 (Entorno · Arquitectura · Funcionamiento · Uso · Validación y límites · Identificación); figura TikZ del pipeline por ronda (sin compilar; si falla, la lista numerada la reemplaza); pseudocódigos de los 2 algoritmos; tablas de módulos, JSON de entrada, columnas de salida, códigos de salida, pruebas y alcance; salida de consola de `run`, `ajustada` y `generar`
  - M `manual/MANUAL_TECNICO.md` — remite al PDF `manual/manual_tecnico.pdf`; "sistema compatible": Windows 11 probado, Linux/macOS no probados; incluye `ajustada`; 240 pruebas; nueva sección 6b con errores conocidos y tabla de alcance base frente a variantes
  - M `agent/CONTEXT.md` (reescrito), `agent/TASKS.md` (notas en T07 y T08), `agent/DECISIONS.md` (D-33 manual en LaTeX; D-34 tag diferido), `agent/CHANGELOG.md` (solo esta entrada añadida), `agent/log/auto_changes.log` (traza automática)
- **Qué y por qué:** pedido del usuario: manual técnico en LaTeX para compilar en letX (D-20), además del Markdown. El contenido sigue la guía §6 (D-31). C-0010 quedó en el commit `730c8fa` (no se edita su entrada).
- **Verificación:**
  - report-writer: `python -m ada_g2 run --input project-docs/entrada_G2_red_15_nodos.json --out results/` → exit 0, Σf=436.7386, Σu=262.7387, TODO CUMPLE (re-ejecutado por report-writer)
  - report-writer: `python -m ada_g2 ajustada` → exit 0; 3/4, 19/27, 2101/3125 (re-ejecutado por report-writer)
  - report-writer: `generar` → salida copiada del manual en Markdown (no re-ejecutada en este turno)
  - report-writer: chequeo estructural por script de `manual_tecnico.tex` (entornos y anidamiento, llaves, $, \left/\right, \ref↔\label, sin Unicode dentro de lstlisting) → OK
  - scribe: `git status --short` = `M manual/MANUAL_TECNICO.md`, `?? manual/manual_tecnico.tex`, sin otros cambios fuera de agent/; C-0010 presente en `730c8fa`
  - scribe: no hubo cambios de código; `pytest` no re-ejecutado en esta entrada (último resultado: 240 passed, C-0010)
  - Sin verificar: compilación LaTeX de `manual/manual_tecnico.tex` (sin TeX local, D-20); figura TikZ; recompilación de `informe/informe.pdf` tras el cambio de 03 (pendiente del usuario en letX)
  - Tag `v0.1-primera-entrega`: NO creado (D-34)
- **Commit:** pendiente (hash en la respuesta del scribe; se registra en la siguiente entrada)
- **Siguiente paso:** el usuario compila en letX `manual/manual_tecnico.tex` (pdfLaTeX, 2 pasadas) → `manual/manual_tecnico.pdf`, y recompila `informe/main.tex` → `informe/informe.pdf`; después commit de ambos PDF y `git tag v0.1-primera-entrega` sobre ese commit.

### C-0012 · 2026-11-05 23:09 · claude-haiku-5.5 (scribe), por orden del orquestador · tarea T08 (cierre de la primera entrega; tag v0.1-primera-entrega)
- **Tipo:** docs + chore
- **Archivos:**
  - M `informe/informe.pdf` — recompilado por el usuario en letX: 21 págs.; incluye el cambio de la sección 3 (`instancia_ajustada`, `python -m ada_g2 ajustada`); sustituye al PDF de C-0010
  - A `manual/manual_tecnico.pdf` — compilado por el usuario en letX: 13 págs.; figura TikZ compiló; portada correcta
  - M `agent/SPEC.md` — §8 ítem 5 marcado `[x]` (consistencia)
  - M `agent/TASKS.md` — T07 ✅ y T08 ✅ con nota
  - M `agent/DECISIONS.md` — D-34 cumplida; D-35 (push y tag autorizados por el usuario); Q-02: visibilidad resuelta, pregunta de trabajo individual abierta
  - M `agent/CONTEXT.md` — reescrito: P0 completo, siguiente paso P1 (T13) en sesión nueva
  - M `agent/CHANGELOG.md` — solo esta entrada añadida
  - M `agent/log/auto_changes.log` — traza automática (si hubo cambios)
  - Tag anotado `v0.1-primera-entrega` sobre el commit de esta entrada (no es archivo)
  - Excluido a propósito: `informe/informe.zip` (ignorado por `.gitignore`)
- **Qué y por qué:** cierra la primera entrega (P0). PDF finales compilados en letX por el usuario; checklist SPEC §8 completo; tag según D-34. El usuario dejó el repo público (Q-02, visibilidad) y pidió push (D-35).
- **Verificación:**
  - orquestador: pdfplumber sobre `informe/informe.pdf` → 21 págs., 0 "??"; sobre `manual/manual_tecnico.pdf` → 13 págs., 0 "??", portada correcta, figura TikZ compiló.
  - scribe: `git status --short` antes de añadir = `M informe/informe.pdf` y `?? manual/manual_tecnico.pdf`; `git diff --stat` de informe.pdf: 565421 → 565484 bytes. `agent/log/auto_changes.log` sin cambios en ese momento.
  - Sin cambios de código: `pytest` no re-ejecutado en esta entrada (último: 240 passed, C-0010).
  - Pre-commit: resultado en la respuesta del scribe (sin `--no-verify`).
  - Sin verificar: visibilidad pública del repo (declarada por el usuario; no comprobada por el scribe); revisión visual de los PDF más allá de pdfplumber.
- **Commit:** el commit que contiene esta entrada (`git log -1`); tag `v0.1-primera-entrega` sobre él. C-0011 = `72cca80`; C-0010 = `730c8fa`; C-0009 = `4376f41`.
- **Siguiente paso:** sesión nueva; leer `agent/CONTEXT.md` y empezar P1 con T13 (experimentos E1–E3 en `results/experimentos/`, según `agent/SPEC.md`).

### C-0013 · 2026-11-06 09:07 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code) · tarea T10 (mejor caso, peor caso y caso promedio); nueva T10b
- **Tipo:** test + docs (la parte de informe y manual aún no está escrita)
- **Archivos:**
  - A `tests/test_casos_complejidad.py` — 33 pruebas que cuentan operaciones: reparto (iteraciones = J = min(B, Σr_i) en 405 instancias); `heappop` con al menos floor(log2 n) comparaciones para n≥3 y 0 para n=2; voraz en modo k con nodo "estrella" (2 llamadas a `ganancias_todas`, |S|=1) y con todo c_i>L (1 llamada, S=∅); caso promedio del generador (exactamente kmax pasos); fuerza bruta (visitas=1 si nada cabe; sin poda, visitas = nº de subconjuntos)
  - M `agent/CONTEXT.md` (reescrito), `agent/TASKS.md` (nota en T10; T10b nueva), `agent/DECISIONS.md` (D-36: caso promedio bajo el modelo del generador), `agent/CHANGELOG.md` (solo esta entrada añadida), `agent/log/auto_changes.log` (traza automática)
- **Qué y por qué:** pedido del usuario: verificar que el informe dé la notación del mejor caso, el peor caso y el caso promedio. La revisión encontró: (1) reparto con mejor caso Θ(N) y peor caso solo O(N+B log N), sin cota ajustada; (2) el voraz de selección se presentaba como Θ(kNM), pero `select.py` se detiene antes de k pasos cuando no hay candidatos que quepan, así que su mejor caso es Θ(NM); (3) fuerza bruta solo con cota O; (4) rondas, certificados y solución completa sin analizar; (5) caso promedio ausente. Las pruebas de este bloque respaldan los conteos de (1), (2) y (3). Plan aprobado: theorist añade la subsección "Mejor caso, peor caso y caso promedio" con tabla resumen en `informe/secciones/03_optimalidad_y_cota.tex` y la replica en `informe/INFORME.md` y `manual/MANUAL_TECNICO.md`.
- **Verificación:**
  - orquestador: `.venv/Scripts/python.exe -m pytest -q` → 273 passed, 0 failed (240 previas + 33 nuevas). Con el `py` del sistema la recolección falla (ModuleNotFoundError: ada_g2); usar el venv.
  - scribe: no re-ejecutó pytest (el resultado es el reportado por el orquestador). Confirmado por `git status --short`: `?? tests/test_casos_complejidad.py` y `M agent/log/auto_changes.log`; el archivo define 11 funciones `test_` (33 casos al parametrizar).
  - scribe: `git status --short` en el momento del registro no muestra cambios en `informe/` ni en `manual/`.
  - Sin verificar: la subsección de informe y manual (aún no escrita); la deducción formal de T(n) (T10); el caso promedio frente a experimentos reales (T13).
- **Commit:** pendiente (no se hace commit en esta entrada; el commit se hará al final, con los cambios del theorist en `informe/` y `manual/`, que deben registrarse en una entrada posterior)
- **Siguiente paso:** theorist escribe la subsección "Mejor caso, peor caso y caso promedio" en `informe/secciones/03_optimalidad_y_cota.tex`, replica en `informe/INFORME.md` y `manual/MANUAL_TECNICO.md`, y el scribe registra con C-0014.

### C-0014 · 2026-11-06 09:17 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code); análisis del theorist (claude-opus-5.5) · tarea T10b (mejor caso, peor caso y caso promedio; cierre teórico)
- **Tipo:** docs + test + chore (solo docstrings en `src/`)
- **Archivos:**
  - M `informe/secciones/03_optimalidad_y_cota.tex` — subsección "Mejor caso, peor caso y caso promedio" (`\label{sec:casos}`): lema lem:heapq, prop:casos-reparto, prop:casos-voraz, prop:casos-fb, DP, certificados, solución completa y tabla tab:casos; reparto peor caso Θ(N+B(1+log N)); espacio Θ(N+J); Θ(kNM) invariante solo en el pseudocódigo (mejor caso del código Θ(NM)); nota de fidelidad de la fuerza bruta
  - M `informe/INFORME.md` — nueva §3.3 (espejo); la cota 1−1/e pasa a §3.4
  - M `manual/MANUAL_TECNICO.md` — nueva §3.5 (espejo)
  - M `manual/manual_tecnico.tex` — `sec:casos-manual` como longtable
  - A `tests/test_casos_complejidad.py` — 33 pruebas que cuentan operaciones (su registro es C-0013; se commitea aquí)
  - M `src/ada_g2/select.py` — solo docstring de `seleccionar` (T = O(kmax·N·M); en modo `costo` kmax = |cand|)
  - M `src/ada_g2/rounds.py` — solo docstring de `ejecutar` (kmax en modo `costo`)
  - M `agent/CHANGELOG.md` (C-0013 y C-0014 añadidas), `agent/CONTEXT.md`, `agent/TASKS.md`, `agent/DECISIONS.md` (D-37), `agent/log/auto_changes.log`
- **Qué y por qué:** pedido del usuario (C-0013): el informe debe dar mejor caso, peor caso y caso promedio. Al redactar, el theorist halló que en modo `costo` `limites` fija kmax = |cand|, así que el voraz cuesta Θ(min(N,L+1)·N·M), o Θ(N²M) si hay c_i = 0, y no Θ(kNM). Por eso se corrigieron los docstrings (solo comentarios; la lógica no cambió). Quedan [VERIFICAR] (fuera de la bibliografía verificada): costo C_PL de HiGHS en el certificado de la selección, Khachiyan 1979 y el umbral de underflow. Los PDF `informe/informe.pdf` y `manual/manual_tecnico.pdf` quedan DESACTUALIZADOS hasta recompilar en letX.
- **Verificación:**
  - scribe: `.venv/Scripts/python.exe -m pytest -q` → `273 passed in 14.37s` (re-ejecutado en esta entrada).
  - orquestador (reportado, no re-ejecutado por el scribe): caso de la profesora `python -m ada_g2 run --input project-docs/entrada_G2_red_15_nodos.json --out results/` → "TODO CUMPLE".
  - orquestador (reportado): chequeo estático de LaTeX (entornos balanceados, `$` pares, 0 `\ref` sin `\label`, entornos de teorema definidos, longtable cargado) → limpio.
  - Sin verificar: compilación LaTeX de `informe/main.tex` y `manual/manual_tecnico.tex` (sin TeX local, D-20); costo C_PL de HiGHS; Khachiyan 1979; umbral de underflow.
- **Commit:** pendiente. Este commit único incluye C-0013 y C-0014; el hash se anota en la siguiente entrada.
- **Siguiente paso:** el usuario compila en letX `informe/main.tex` y `manual/manual_tecnico.tex` (pdfLaTeX, 2 pasadas) y sube los PDF; después T14 (incorporar la tabla de casos en la guía de estudio).

### C-0015 · 2026-11-06 14:40 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code) · tarea T08 (reabierta: maquetación y citas de informe y manual; PDF pendientes de recompilar)
- **Tipo:** fix (typesetting y bibliografía; sin cambios de código)
- **Archivos:**
  - M `informe/main.tex` — paquetes graphicx, xurl y `\emergencystretch=3em`; macro `\cod` (expl3, `\str_map_function` con `\discretionary` tras `_ . / [ - :`) para identificadores que sí se pueden cortar; viñeta en Convenciones que explica el ■ (fin de demostración)
  - M `informe/referencias.tex` — nuevas entradas `cpython_heapq`, `scipy_linprog` (URL, consultadas el 2026-11-06) y `khachiyan1979` (marcada `\VER`: no cotejada con el original); comentario de `fnw1978` actualizado
  - M `informe/secciones/01_formalizacion.tex`, `02_np_dureza.tex` — `\texttt` de identificadores largos pasan a `\cod`; en 02, "$S_1,\dots,S_n\subseteq U$" pasa a "$S_1,\dots,S_n$ de subconjuntos de $U$" para que el renglón pueda cortarse
  - M `informe/secciones/03_optimalidad_y_cota.tex` — columna "Instancia testigo" de tab:casos de 3.6 a 3.0 cm; citas nuevas: `villegas2016` (cap. 5 en el contraejemplo del voraz; cap. 9 al inicio de sec:cota), `notas` (§2.3 invariante; §2.1 costeo; §2.1.1 y cap. 1 en sec:casos), `fnw1978` en el teorema NWF, `cpython_heapq` (2 veces), `scipy_linprog`, `khachiyan1979`; `\cod` en lugar de `\texttt`
  - M `informe/secciones/04_caso_profesora.tex` — tab:rondas compactada (reparto "7/5/5/7/6", leyenda en el caption) y envuelta en `\resizebox` (solo reduce si no cabe)
  - M `manual/manual_tecnico.tex` — `\cod` igual que en el informe; xurl y `\emergencystretch`; `\noindent` antes de las 3 tabularx (sangría de 17 pt que babel en español añade al primer párrafo); columnas de las longtable de módulos (6.4→6.2, 6.2→6.0) y de campos (5.2→5.0, 4.4→4.2); la ruta `.venv\Scripts\activate` pasa a `\texttt` con `\textbackslash`
  - M `agent/CHANGELOG.md` (solo esta entrada añadida), `agent/CONTEXT.md` (reescrito; corrige el commit de C-0013+C-0014 a `586beec`), `agent/TASKS.md` (T08 reabierta; nota en T10b), `agent/DECISIONS.md` (D-38), `agent/log/auto_changes.log` (traza automática)
  - **No se commitean** `informe/informe.pdf` y `manual/manual_tecnico.pdf`: siguen modificados porque son los compilados por el usuario antes de estas correcciones (muestran los defectos). Se commitean cuando el usuario recompile.
- **Qué y por qué:** el usuario compiló en letX y reportó: (1) texto encimado en la tabla de campos del JSON del manual; (2) tablas del informe que se salen del margen; (3) preguntó si las referencias se citan donde se usan; (4) preguntó qué son los cuadrados negros. Diagnóstico con pdfplumber (orquestador): unos 20 renglones del informe y 17 del manual se salen del margen derecho. Causas: `\texttt` no corta; tab:rondas medía ~626 pt frente a 453 pt del renglón; tab:casos sumaba ~16.15 cm frente a 16 cm; tres tabularx del manual sangradas 17 pt. Los ■ son `\qedsymbol` (fin de demostración), intencionales según el estilo de la profesora. Citas: villegas2016 y fnw1978 estaban en la bibliografía sin citarse; notas se citaba una vez; las fuentes nuevas de sec:casos no tenían entrada.
- **Verificación:**
  - orquestador (reportado, no re-ejecutado por el scribe): chequeo estático de LaTeX: entornos balanceados, `$` pares, llaves balanceadas, 0 `\ref` sin `\label`, 0 `\cite` sin `\bibitem`, 0 `\bibitem` sin citar, ningún `\cod` con `%`, `#`, `{` o `\`, ningún `\cite[]` sin proteger dentro de argumento opcional.
  - pytest: no aplica (sin cambios de código). Último resultado conocido: 273 passed (C-0014).
  - scribe: `git status --short` y `git diff --stat` confirman los 10 archivos modificados (sin archivos sin seguimiento).
  - Sin verificar: compilación en letX de `informe/main.tex` y `manual/manual_tecnico.tex`. Riesgo principal: la macro `\cod` (expl3) exige LaTeX ≥ 2020-10; xurl también. Si letX falla en `\cod`, alternativa: `\newcommand{\cod}[1]{\texttt{\detokenize{#1}}}`.
- **Commit:** pendiente (el hash del commit que contiene esta entrada se reporta en la respuesta del scribe y se anota en la siguiente entrada). Commit anterior de C-0013 y C-0014: `586beec`.
- **Siguiente paso:** el usuario recompila en letX `informe/main.tex` y `manual/manual_tecnico.tex` (pdfLaTeX, 2 pasadas); el orquestador mide los desbordes con pdfplumber; después commit de los dos PDF.

### C-0016 · 2026-11-06 09:48 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code) · tarea T08 (cierre: PDF recompilados en letX), T10b (cierre)
- **Tipo:** docs
- **Archivos:**
  - M `informe/informe.pdf` — recompilado en letX por el usuario (27 págs., 740897 bytes; antes 565484 bytes)
  - M `manual/manual_tecnico.pdf` — recompilado en letX por el usuario (15 págs., 480044 bytes; antes 403137 bytes)
  - M `agent/CHANGELOG.md` (esta entrada), `agent/CONTEXT.md` (reescrito), `agent/TASKS.md` (T08 y T10b a ✅), `agent/DECISIONS.md` (D-39 cierra la verificación de D-38; D-40 registra el pedido de push a `main`), `agent/log/auto_changes.log` (traza automática)
- **Qué y por qué:** el usuario compiló `informe/main.tex` y `manual/manual_tecnico.tex` en letX (pdfLaTeX, 2 pasadas), revisó los PDF y dio el visto bueno. Con eso se cierra el riesgo de `\cod` (expl3) y xurl anotado en D-38 y C-0015. Se commitean los PDF para que el repo quede con la maquetación corregida. El tag `v0.1-primera-entrega` no se mueve (sigue en `6a25d0f`).
- **Verificación:**
  - orquestador (reportado con pdfplumber sobre los PDF nuevos; no re-ejecutado por el scribe): 0 renglones fuera del margen derecho y 0 palabras encimadas (antes unos 20 en el informe y unos 17 en el manual); 0 "??" y 0 "[?]"; el informe contiene "Mejor caso, peor caso y caso promedio", la entrada de Khachiyan y la convención del ■; el manual contiene "Casos de complejidad" y la tabla de campos legible.
  - scribe: `git status --short` y `git diff --stat` confirman solo los dos PDF modificados antes de esta entrada; tamaños 740897 y 480044 bytes coinciden con lo reportado.
  - pytest: no aplica (sin cambios de código). Último resultado conocido: 273 passed (C-0014).
  - Nota de hora: las cabeceras de C-0015 y la versión anterior de `CONTEXT.md` dicen 14:40, pero esa hora era UTC; en America/Bogota fue 09:40. No se corrigen (solo-añadir).
  - Sin verificar: ninguna compilación la ejecutó el scribe (sin TeX local, D-20).
- **Commit:** pendiente (el hash lo reporta el scribe al orquestador). Commit de C-0015: `fec0826`.
- **Siguiente paso:** ejecutar `.venv/Scripts/python.exe -m ada_g2 run --input project-docs/entrada_G2_red_15_nodos.json --out results/` y contrastar las cifras PRELIMINARES de la guía §5 con `results/caso_entrada_G2_red_15_nodos/resultado.json` (T14, R-06).

### C-0017 · 2026-11-06 09:59 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code) · tarea T08 (etiqueta `v0.1-primera-entrega` movida a la versión corregida), decisión D-41
- **Tipo:** decision
- **Archivos:**
  - M `agent/CHANGELOG.md` (esta entrada), `agent/CONTEXT.md` (reescrito), `agent/TASKS.md` (nota en T08), `agent/DECISIONS.md` (D-41 nueva; notas añadidas a D-34, D-35 y D-40), `agent/log/auto_changes.log` (traza automática)
- **Qué y por qué:** el usuario pidió que la etiqueta `v0.1-primera-entrega`, citada en README, informe y manual, apunte a la versión corregida actual y no a la original. Eligió mover la etiqueta (no crear v0.2) y autorizó el force-push solo de la etiqueta. La regla de permisos de Claude Code bloqueó `git tag -f` y `git push --force` al agente; el usuario ejecutó los dos comandos: `git tag -f -a v0.1-primera-entrega 5beb850 -m "..."` ("Updated tag (was 6c021f1)") y `git push --force origin refs/tags/v0.1-primera-entrega` ("+ 6c021f1...223f484 (forced update)"). La etiqueta pasa de `6a25d0f` a `5beb850` (decisión D-41). La rama `main` no se forzó: push normal `6a25d0f..5beb850` (D-40, orquestador).
- **Verificación:**
  - scribe (solo lectura): `git rev-parse v0.1-primera-entrega^{}` → `5beb850`; `git tag --points-at 5beb850` → `v0.1-primera-entrega`; `git ls-remote --tags origin v0.1-primera-entrega 'v0.1-primera-entrega^{}'` → objeto `223f484`, `^{}` = `5beb850`; `git ls-remote origin refs/heads/main` → `5beb850`; `git rev-parse HEAD` antes de esta entrada → `5beb850`.
  - pytest: no aplica (sin cambios de código). Último resultado conocido: 273 passed (C-0014).
  - Sin verificar: ninguna compilación de PDF (sin cambios en informe ni manual).
- **Commit:** pendiente (el hash lo reporta el scribe al orquestador). Commit de C-0016: `5beb850`; commit de C-0015: `fec0826`. Este commit queda por delante de la etiqueta; solo toca `agent/`.
- **Siguiente paso:** T14: ejecutar `.venv/Scripts/python.exe -m ada_g2 run --input project-docs/entrada_G2_red_15_nodos.json --out results/` y contrastar con `results/caso_entrada_G2_red_15_nodos/resultado.json` las cifras PRELIMINARES de la guía §5 (R-06); después T13.

### C-0018 · 2026-11-16 15:14 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-fable-5-2) · tarea R0 (fijar modelos) y revisión de punta a punta (plan `agent/PLAN_REVISION.md`), decisiones D-42 y D-43
- **Tipo:** docs
- **Archivos:**
  - A `agent/PLAN_REVISION.md` — auditoría de punta a punta y plan de corrección aprobado por el usuario el 2026-11-16: hallazgos H1–H9, lo que falta frente al enunciado, decisión de interfaz (D-43), plan en 10 pasos con modelo, subagente y esfuerzo, anexo matemático de las correcciones (§6) y reglas vigentes (§7)
  - M `.claude/agents/theorist.md` — `model: opus` → `model: fable`
  - M `.claude/agents/implementer.md` — `model: sonnet` → `model: opus`
  - M `agent/ROLES.md` — nueva sección "Asignación vigente desde el 2026-11-16 (D-42)"
  - M `agent/CHANGELOG.md` (esta entrada), `agent/CONTEXT.md` (reescrito), `agent/TASKS.md` (fase 4 añadida), `agent/DECISIONS.md` (D-42, D-43 y Q-07), `agent/log/auto_changes.log` (traza automática)
  - No incluidos en este commit (se registran en C-0019 cuando terminen): `informe/secciones/`, `tests/`, `ui/`, `requirements-ui.txt`, `Iniciar_interfaz.bat`, y cualquier otro archivo que los subagentes editen en paralelo.
- **Qué y por qué:** el usuario pidió una revisión completa del proyecto y un plan de corrección, y lo aprobó el 2026-11-16. No hay afán: la presentación final es en aproximadamente un mes (alrededor del 2026-12-16; la fecha exacta no está en `project-docs/`, Q-07). Metas: pulir la solución, poder sustentarla y que todo sea válido matemáticamente y fundamentado en los documentos. Este bloque no cambia código (`src/ada_g2/`) ni pruebas. Asignación de modelos (D-42): Fable 5.2 para demostraciones y revisión (`theorist`, orquestador); Opus 5.5 para implementar (`implementer`); Sonnet 5.5 para interfaz, pruebas, experimentos y redacción (`verifier`, `experimenter`, `report-writer`, y `implementer` cuando hace la interfaz); Haiku 5.5 para `scribe`. Interfaz (D-43): Streamlit en `ui/`, que llama en el mismo proceso a `ada_g2.cli.main(["run", ...])`; no toca `src/ada_g2/`; dependencia opcional en `requirements-ui.txt`; plan B: informe HTML estático (W4).
- **Verificación:**
  - orquestador (ejecutado el 2026-11-16, antes de cualquier cambio; no re-ejecutado por el scribe): `.venv/Scripts/python.exe -m pytest -q` → 273 passed in 20.45s; caso de la profesora en modos `ambos` y `k` → exit 0, TODO CUMPLE, `resultado.json` idéntico al versionado; `python -m ada_g2 ajustada` → 3/4, 19/27, 2101/3125; razones mínimas 0.8885/0.8864/0.8148 reproducidas con `pytest -s`. Las demostraciones solo se leyeron.
  - scribe: `git status --short` y `git diff --stat` confirman los 3 archivos de configuración y memoria del bloque (`.claude/agents/theorist.md`, `.claude/agents/implementer.md`, `agent/ROLES.md`) y el `PLAN_REVISION.md` nuevo.
  - Sin verificar: los cambios de R1–R3, R-V y R7 que siguen en curso (registro en C-0019).
- **Commit:** pendiente (hash en la siguiente entrada). Commit anterior: `a3ac204` (registro de C-0017 y D-41, según git log).
- **Siguiente paso:** cuando terminen R1, R2, R3, R-V y R7, el orquestador revisa sus reportes, corre la suite completa y `scribe` registra C-0019; después el usuario recompila `informe/main.tex` en letX.

### C-0019 · 2026-11-16 20:24 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-fable-5-2) · tareas R-V (pruebas independientes, verifier claude-sonnet-5.5) y R7 (interfaz Streamlit, implementer claude-sonnet-5.5), decisión D-43
- **Tipo:** test
- **Archivos:**
  - A `tests/test_reduccion_total.py` — reducción total desde Cobertura Máxima (anexo A de `agent/PLAN_REVISION.md`): 19 340 instancias exhaustivas (n, m ≤ 3, k de 0 a n+1, t de −1 a m+1) más aleatorias; salida válida de Sel-Dec; respuestas iguales a fuerza bruta; números acotados por max(n, m); documenta el defecto de la versión anterior (k = 0, m = 0, t > m); subfamilia simétrica
  - A `tests/test_fuerza_bruta_conteo.py` — `visitados` = V(n,k) por recurrencia = Σ C(n,r) para n ≤ 12; con poda por costo, igual al conteo con itertools (300 instancias)
  - A `tests/test_certificados_adversarial.py` — dualidad débil para ~9 500 valores de λ frente a la DP; `_max_entero` frente a enumeración; ganancias del reparto no crecientes; cota a posteriori para S arbitrario en los tres modos
  - A `tests/test_parada_temprana.py` — en modo `k`, si el voraz para antes de k, su f es el óptimo
  - A `tests/test_conteos_pendientes.py` — heapreplace = B y heappop = 0 con r_i > B; min(N, L+1) llamadas en modo `costo` con c ≡ 1; p ≤ I ≤ min(kmax, p+1)
  - A `tests/test_cli_codigo3.py` — código de salida 3 del CLI (forzado con monkeypatch), nunca probado antes
  - A `tests/test_h5_razon.py` — hallazgo H5 confirmado como fallo real de `select.py` (voraz por razón con costos 0 devuelve f = 9 frente a 12); prueba del comportamiento deseado con `xfail(strict=True)`; `src/` no se tocó
  - A `tests/test_ui.py` — 5 pruebas (se saltan si no hay Streamlit): envoltura = CLI en el caso de la profesora; JSON inválido → código 2; prueba de humo de la app
  - A `ui/envoltura.py` — sin Streamlit: guarda el JSON en carpeta temporal, llama en el mismo proceso a `ada_g2.cli.main(["run", ...])`, captura salida y código, lee los cuatro archivos
  - A `ui/app.py` — solo dibuja: Resumen, Por ronda (Selección, Reparto, Verificación), Traza completa, Tiempos, Descargas
  - A `ui/__init__.py`, `ui/README.md` — paquete y guía de uso de la interfaz
  - A `requirements-ui.txt` — `streamlit>=1.40` (instalada 1.67.0 en `.venv`, con pandas 3.1.1); `requirements.txt` no se tocó
  - A `.streamlit/config.toml` — `client.toolbarMode = "viewer"`
  - A `Iniciar_interfaz.bat` — lanzador de doble clic
  - M `agent/log/auto_changes.log` (traza automática), `agent/CHANGELOG.md` (esta entrada), `agent/CONTEXT.md` (reescrito), `agent/TASKS.md` (R-V y R7 a ✅; nota de H5 en R8)
  - No incluido en este commit: `informe/secciones/` (los `theorist` R1–R3 siguen editando; irán en C-0020) y cualquier otro archivo de `informe/`
- **Qué y por qué:** R-V cierra la verificación independiente de R1–R3 sobre las afirmaciones 1–6 (el verifier no vio el trabajo previo). H5 queda como fallo real confirmado y pendiente (paso 8 del plan): al corregirlo hay que quitar el xfail y `test_comportamiento_actual_documentado_razon_para_con_f_9`. R7 añade la interfaz de D-43 sobre el CLI existente, sin tocar `src/ada_g2/`. Limitaciones conocidas de R7: los valores por defecto de q y de repeticiones están copiados como constantes en `ui/envoltura.py` (en `cli.py` solo existen como literales); cada ejecución corre el CLI completo, así que con N grande tarda.
- **Verificación:**
  - orquestador (ejecutado el 2026-11-16; no re-ejecutado por el scribe): `.venv/Scripts/python.exe -m pytest -q` → `326 passed, 1 xfailed in 25.52s` (el xfail es el de H5)
  - orquestador: interfaz revisada en un navegador real (Playwright) dos veces: levanta; el botón del caso de ejemplo muestra TODO CUMPLE; las pestañas funcionan; tras los retoques, tildes correctas y sin el botón Deploy
  - scribe: `git status --short` confirma que `src/` e `informe/` no tienen cambios en ese momento (salvo `informe/secciones/` de los `theorist` en curso, excluidos del commit); `ui/__pycache__/` está ignorado por `.gitignore`
  - Sin verificar: doble clic real sobre `Iniciar_interfaz.bat` y su rama que crea `.venv` desde cero; carga de archivo por el uploader (AppTest no la simula; usa la misma función que el botón de ejemplo); aspecto en pantallas pequeñas
- **Commit:** pendiente (hash en la respuesta del scribe). Commit anterior: `0c24517` (C-0018).
- **Siguiente paso:** al terminar los `theorist` (R1–R3), el orquestador revisa el texto de `informe/secciones/` contra el código, hace el chequeo estático de LaTeX y registra C-0020; después el usuario recompila `informe/main.tex` en letX.

### C-0020 · 2026-11-16 20:38 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-fable-5-2) · tareas R1, R2 (= T10) y R3 (plan `agent/PLAN_REVISION.md`)
- **Tipo:** docs
- **Archivos:**
  - M `informe/secciones/02_np_dureza.tex` (R1; H1 y H8): reducción total. Cuatro casos triviales evaluados en orden (T1 t≤0; T2 k=0; T3 t>m, incluido universo vacío; T4 k≥n) que devuelven instancias fijas Y_0 o N_0; caso general G con 1≤k<n y 1≤t≤m. Nuevos `def:cobmax`, `def:cobconj`, `obs:cobhechos`, `obs:lecturask` ("exactamente k" frente a "a lo sumo k"), `tab:casosphi`, `alg:phi` (21 líneas) con `tab:costophi`, `obs:hipotesisphi`, `obs:exactared`, `obs:piezasrefuerzo`. `teo:equiv` prueba validez de φ(X) y equivalencia. `prop:np` acota la longitud en bits de la suma de M racionales (H8a). `cor:opt`(c) cierra la dureza fuerte con t≤m (H8b). Universo dado explícitamente; costo O((n+1)(m+1)). Etiquetas conservadas.
  - M `informe/secciones/03_optimalidad_y_cota.tex` (R2 y R3; H2, H3, H4, H6): de 384 a 805 líneas. Nueva `sec:fb` (fuerza bruta y su T(n)): `alg:fb` y `alg:explorar` con correspondencia línea a línea con `src/ada_g2/exact.py`; `teo:fb-correcto`; recurrencia V(m,q) con `lem:hockey` y `prop:visitas`; costeo; `teo:tfb` (T_fb ∈ Θ(M·V)); `obs:fb-exp`. `obs:parada` (cota 1−1/e con parada temprana y universo de candidatos; H4). Nueva `sec:cert-validez`: `lem:gnocrece`, `prop:dualidad`, `lem:maxentero`, `prop:posteriori`, `obs:cert-limites` (validez hasta la tolerancia de HiGHS; `\VER` pendiente de ese valor). Referencias a `rounds.py` corregidas (l. 128→129 y l. 117→118; H6).
  - M `informe/secciones/01_formalizacion.tex` (H7): candidatos de cada ronda = nodos no agotados (D-21) que no fallaron; tabla de supuestos añade D-21, D-22, D-23, D-26, D-27, D-28, D-29.
  - M `informe/secciones/04_caso_profesora.tex` (H3): los certificados ya no se describen como "demostrados en el código"; su validez es la de `prop:dualidad` y `prop:posteriori`; se advierte que la razón certificada es cota inferior y depende de la tolerancia del solver. Ninguna cifra cambió.
  - M `agent/CHANGELOG.md` (esta entrada), `agent/CONTEXT.md` (reescrito), `agent/TASKS.md` (R1, R2, R3 y T10 ✅; nota en R-V), `agent/log/auto_changes.log` (traza automática). `agent/DECISIONS.md` sin cambios (ninguna decisión nueva en este bloque).
- **Qué y por qué:** cierre de la corrección del informe según H1–H4, H6–H8 de `agent/PLAN_REVISION.md`. Los textos los escribieron dos subagentes `theorist` (claude-fable-5-2, esfuerzo alto).
- **Incidencias:** (1) el límite de uso de 5 horas cortó a mitad al theorist de 01/03/04 y al scribe de C-0019; se reanudaron con SendMessage. (2) La sesión de Claude Code se cerró antes de que ese theorist entregara su reporte final; el trabajo escrito quedó guardado y completo. El orquestador lo revisó directamente, sin reporte.
- **Verificación:**
  - Orquestador (2026-11-16), chequeo estático de `informe/main.tex`, `referencias.tex` y 01–04 con script: entornos balanceados, `$` emparejados, llaves balanceadas, 0 etiquetas duplicadas, 0 `\ref` sin `\label`, 0 `\cite` sin `\bibitem`, 0 `\bibitem` sin citar.
  - Orquestador, lectura contra el código: en 02, definición, tabla de casos, algoritmo y teorema de equivalencia; en 03, pasos 1, 2, 3 (enunciados) y 5 de `sec:fb`, `obs:parada` y `sec:cert-validez` completa. Correspondencias de línea con `exact.py`, `certificates.py`, `select.py` y `rounds.py` coinciden. `main.tex` usa `algpseudocode` con `noend`.
  - Nombres de prueba y de archivos de `tests/` citados en el informe existen (grep del orquestador).
  - Pruebas de C-0019 (verifier) cubren φ total, conteo de visitas, dualidad débil, cota a posteriori y parada temprana. Sin cambios de código en C-0020; último pytest: `326 passed, 1 xfailed` (C-0019).
  - Scribe (C-0020): solo git (estado y diff); no se ejecutó pytest ni LaTeX.
  - **Sin verificar:** compilación en letX (sin TeX local, D-20); anchos de `tab:casosphi` (≈15,4 cm estimado) y de fórmulas en display; paso 4 de `sec:fb` (tabla de costeo) y demostraciones de `prop:visitas`, no leídos línea por línea por el orquestador; formulación exacta de Karp 1972 (`\VER`); revisión adversarial R9 pendiente.
  - Desactualizados por este cambio: `informe/informe.pdf` (recompilar), `informe/INFORME.md` (espejo) y numeración de teoremas/observaciones de las secciones 2 y 3 (revisar números escritos a mano en `INFORME.md`, el manual y la guía de estudio).
- **Commit:** pendiente (hash en el reporte del scribe). Commit de C-0019: `01148b6`.
- **Siguiente paso:** el usuario recompila `informe/main.tex` en letX (pdfLaTeX, 2 pasadas) y avisa de errores o desbordes; luego el orquestador registra C-0021 con las pruebas de la segunda ronda del verifier.

### C-0021 · 2026-11-16 20:52 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-fable-5-2) · tarea R-V (segunda ronda, verifier claude-sonnet-5.5, esfuerzo alto) y corrección del orquestador
- **Tipo:** test + fix (texto del informe)
- **Archivos:**
  - A `tests/test_ejemplos_informe.py` — pruebas que respaldan por código cada ejemplo numérico y afirmación contable de las secciones 2 y 3 reescritas en C-0020; cada prueba cita la etiqueta LaTeX que comprueba. Cubre: `ej:reduccion` (matriz, tabla de f(A), casos triviales); `alg:phi` literal igual a la φ de `test_reduccion_total.py` en las 19 340 instancias; contraejemplos de `obs:hipotesisphi`; lectura "exactamente k" frente a "a lo sumo k" (`obs:lecturask`, `obs:exactared`); contraejemplo de la limpieza y variante de pesos enteros (`obs:piezasrefuerzo`); cotas de bits de `prop:np` con `Fraction`; ejecuciones por línea de `tab:costophi`; orden de visita de `ej:fb` (capturado del código real); `prop:visitas`(c); `obs:fb-exp` (V(15,5) = 4 944; cotas con binomiales hasta N = 30); `lem:hockey`; ejemplo sin concavidad de `obs:dualidad-uso`; cota por multiplicadores de `obs:cert-limites`; tablas de costeo de `alg:explorar`, `alg:reparto` y `alg:voraz`; `eq:tfb`; y que 63 números de línea de `src/ada_g2/` citados en el informe contienen lo que el texto dice.
  - M `informe/secciones/03_optimalidad_y_cota.tex` (línea 529, `prop:casos-voraz`(c)) — corrige una discrepancia hallada por el verifier en texto de C-0014. En modo `ambos` decía I ≥ max(1, ⌊L/7⌋), falso cuando ⌊L/7⌋ > k, porque I ≤ k (contraejemplo: `generar(15, k=2, seed=1, L=100)` da I = 2, no 14). Pasa a I ≥ max(1, min(k, ⌊L/7⌋)), que con L = round(3.6k) es Θ(k). En modo `costo` la cota pasa a min(N, ⌊L/7⌋) ≤ p ≤ min(N, ⌊L/2⌋). No afecta a la clase Θ(kNM).
  - M `agent/CHANGELOG.md` (esta entrada), `agent/CONTEXT.md` (reescrito), `agent/TASKS.md` (R-V con nota de segunda ronda; R5 en 🔄), `agent/log/auto_changes.log` (traza automática).
  - No incluido en este commit: `experimentos/`, `results/experimentos/` y `tests/test_experimentos.py` (experimenter, en curso; irán en C-0022).
- **Qué y por qué:** el verifier comprobó los ejemplos y conteos del texto de C-0020 contra el código. La prueba que mostraba la discrepancia pasó de xfail estricto a prueba normal de la cota corregida, que conserva el contraejemplo. Se añadió una prueba del caso L por defecto.
- **Verificación:**
  - Orquestador (ejecutado el 2026-11-16; no re-ejecutado por el scribe, por carga de CPU de los experimentos): `.venv/Scripts/python.exe -m pytest -q` → `422 passed, 1 xfailed in 28.62s` (el xfail es H5, `tests/test_h5_razon.py`).
  - Orquestador: chequeo estático de LaTeX de `03_optimalidad_y_cota.tex` tras la corrección: entornos, `$` y llaves balanceados; sin referencias rotas.
  - Veredicto del verifier: todos los ejemplos y conteos comprobados se sostienen; única discrepancia (`prop:casos-voraz`(c)), ya corregida.
  - No comprobado (no es comprobable por código, o solo en tamaños pequeños): demostraciones en sí; asintótica (se probaron conteos exactos, no tiempos); tolerancia de HiGHS en instancias grandes; cotas de bits de `prop:np` solo con N, M ≤ 5; citas `\VER`.
  - Scribe: solo `git status` y `git diff --stat`; no se ejecutó pytest ni LaTeX.
  - **Sin verificar:** compilación en letX.
- **Commit:** pendiente (hash en el reporte del scribe). Commit de C-0020: `f4b2c60`.
- **Siguiente paso:** el usuario recompila `informe/main.tex` en letX (pdfLaTeX, 2 pasadas); en paralelo, el experimenter termina R5 (T13) y el orquestador registra C-0022.

### C-0022 · 2026-12-01 08:24 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5) · tarea R5 en curso (T13) y decisión D-44; registro de R6, R10 y R11
- **Tipo:** decision
- **Archivos:**
  - M `.claude/agents/theorist.md` — frontmatter `model: fable` → `model: opus` (D-44).
  - M `agent/ROLES.md` — sección nueva "Cambio del 2026-12-01 (D-44)": `theorist` y la sesión principal en Opus 5.5; resto de la tabla sin cambios.
  - M `agent/DECISIONS.md` — D-44 nueva (`theorist` y sesión principal con Opus 5.5; reemplaza en eso a D-42). D-42 marcada con la nota "parcialmente reemplazada por D-44". Nada borrado.
  - M `agent/TASKS.md` — R5 (🔄, barrido en `results/experimentos/`; faltan prueba, README y diagnóstico de E1a); R6 (🔄, dos theorist en curso); R10 (decisión del usuario: compilar en letX solo al final; sincronización de README, manual e `INFORME.md` en curso); R11 nueva (⬜): (i) H5 y verificación ampliada por ronda, (ii) garantía del modo `costo` (parte de R6), (iii) procedencia de `results/`.
  - M `agent/CONTEXT.md` — reescrito con el estado de este checkpoint y el siguiente paso.
  - M `agent/CHANGELOG.md` — esta entrada.
  - M `agent/log/auto_changes.log` — traza automática.
  - Fuera del repo, no versionado: la carpeta `Claude outputs/` (talleres de otras tareas del curso, sin relación con el proyecto) se movió de la raíz del repo a `C:\Users\danna\OneDrive\Documentos\Claude outputs` por pedido del usuario. No se borró nada. Ningún archivo versionado cambió por esto.
  - No incluido en este commit (en curso, de otros agentes): `experimentos/`, `results/experimentos/`, `tests/test_experimentos.py`, `informe/secciones/06_variante_costos.tex`, `07_variante_rondas.tex`, `08_variante_relacionados.tex`, `README.md`, `manual/` e `informe/INFORME.md`.
- **Qué y por qué:** el usuario decidió que los agentes de teoría pasen a Opus 5.5 (D-44). El usuario recibió los comentarios del evaluador de la primera entrega; todos describen criterios cumplidos y ninguno pide corrección. El orquestador derivó tres mejoras (R11, incluida la garantía del modo `costo` dentro de R6). El registro de R5, R6 y R10 refleja el estado de trabajos en curso; no cierra ninguna tarea.
- **Verificación:**
  - Scribe: `git status --short` y `git diff --stat` antes de registrar. Los cambios de la lista del orquestador coinciden con el repo; no faltaba ningún archivo versionado.
  - Hora de Bogotá: `python -c` con `zoneinfo` (America/Bogota) → 2026-12-01 08:24. El `TZ=America/Bogota date` de Git Bash devolvió 13:24 (UTC) y no se usó.
  - Ediciones de DECISIONS, TASKS y CONTEXT leídas tras editar; las tres de TASKS siguen presentes tras un cambio concurrente del archivo (diff de TASKS: 4 inserciones, 3 borrados, sin otros cambios).
  - **Sin verificar:** `pytest` (no se ejecutó por instrucción del orquestador: el experimenter mide tiempos); compilación de LaTeX en letX; `theorist` con Opus 5.5 todavía no invocado con el nuevo modelo.
- **Commit:** pendiente (hash en el reporte del scribe). Commit de C-0021: `1313f5e`.
- **Siguiente paso:** cuando terminen R5 (experimenter) y R6 (dos theorist), el orquestador lanza R11 con implementer (Opus 5.5): empezar por `src/ada_g2/select.py` (H5) y `src/ada_g2/certificates.py` (verificación ampliada de S y del reparto entero).

### C-0023 · 2026-12-01 08:27 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5) · tarea R5 = T13 (experimenter, claude-sonnet-5.5, esfuerzo medio)
- **Tipo:** feat
- **Archivos:**
  - A `experimentos/README.md`, `experimentos/__init__.py`, `experimentos/__main__.py`, `experimentos/nucleo.py`, `experimentos/diagnostico.py`, `experimentos/notas_interpretacion.md` — arnés de experimentos. Se reproduce con `.venv/Scripts/python.exe -m experimentos` desde la raíz; opciones `--exp {E1,E1c,E2,E3,E4,E5,D}`, `--semilla`, `--reps`, `--rapido`, `--salida`, `--sin-graficas`, `--solo-resumen`. Fija 1 hilo de BLAS antes de importar numpy (motivo en metadatos y README). Semilla 20261105; mediana de ≥5 repeticiones con `perf_counter`, un calentamiento y solo la llamada al algoritmo.
  - A `tests/test_experimentos.py` — prueba de humo en modo rápido (4 pruebas, ~2.5 s).
  - A `results/experimentos/` (21 archivos, añadidos por nombre): CSV y PNG de E1a, E1b, E1c, E2a, E2b, E3 y E4 (razones); CSV de E4 (ajustada, resumen), E5, DIAG y ajustes; `metadatos_seed20261105_v0.1.0.json` (entorno); `RESUMEN.md` (tablas e interpretación; separa medición [M] de hipótesis [H]).
- **Qué y por qué:** T13 (E1–E3 y E5, ≥5 tamaños, tiempo frente a T(n)) y E4 (razón frente a fuerza bruta). Resultados según el reporte del experimenter y `RESUMEN.md`:
  - E1b (reparto, B creciente): pendiente 0.977 frente a 0.987 esperada.
  - E2b (voraz, k creciente): pendiente 0.979 frente a 1.
  - E2a (voraz, N creciente): pendiente de la mitad superior 1.710 frente a 2. Por debajo de N ≈ 1600 domina un sobrecosto Θ(kN) de Python (medido).
  - E1a (reparto, N creciente): el cociente tiempo/T(n) sube de 0.155 a 0.512 µs. Medido: el modelo mezcla dos costos unitarios y el ciclo del montículo crece más que log N. Hipótesis de caché sin comprobar [H]. E1c (B = 20000) lo atenúa.
  - E3 (fuerza bruta): `visitados` = Σ C(N,r) en los 6 tamaños; crecimiento exponencial hasta N = 24 (5.2 s).
  - E4: 600 instancias; razón mínima 0.847458; 0 casos bajo la cota 1−1/e.
  - E5: 500 instancias; diferencia máxima con la DP 1.421e-14.
  - Duración total del barrido: 113.7 s.
- **Verificación:**
  - Experimenter: `.venv/Scripts/python.exe -m pytest -q` → `426 passed, 1 xfailed in 28.26s`, ejecutado después de medir y sin otra carga. Lo ejecutó el experimenter; el scribe no lo repitió.
  - Orquestador: revisó `results/experimentos/RESUMEN.md` y las gráficas de E2a y E3 (legibles; ejes y unidades en español; modelo frente a medición y cociente).
  - Scribe: solo `git status` y `git diff --stat`; no se ejecutó nada más.
  - Sin verificar: hipótesis de caché de E1a (sin contadores de hardware); hilos reales de BLAS (sin threadpoolctl); E3 solo hasta N = 24.
- **Commit:** pendiente (hash en el reporte del scribe). Commit de C-0022: `dded4fd`.
- **Siguiente paso:** el implementer (Opus 5.5) corrige H5 en `src/ada_g2/select.py` y quita el xfail de `tests/test_h5_razon.py` (R11 i); después `.venv/Scripts/python.exe -m pytest -q` y el registro en CHANGELOG.

### C-0024 · 2026-12-01 08:34 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5); cambios hechos por implementer (claude-opus-5-5, esfuerzo medio) · tarea R11 (i) parcial y (iii); R11b abierta
- **Tipo:** feat
- **Archivos:**
  - M `src/ada_g2/rounds.py` — `verificar_ronda` pasa de 7 a 11 filas: `x_i entero (tipo)`, `S sin repetidos`, `S indices validos` y `sum x = unidades de la traza`. La fila `x_i>=0 entero` exige x ≥ 0 Y entero (antes solo x ≥ 0). Los índices inválidos ya no se usan para indexar. Nuevo `_es_entero`. Nuevo parámetro opcional `unidades_traza`, que `ejecutar` le pasa. Líneas citadas de la función: 118 → 154 y 129 → 165.
  - M `src/ada_g2/trace.py` — `resultado.json` lleva el campo determinista `procedencia` (versión, archivo de entrada y su SHA-256, comando equivalente sin rutas absolutas, semilla, modo, política, q y nota de sobrescritura; sin fecha). Nuevo `escribir_leeme`. En `traza.csv`, el `join` de valores en lista usa `map(str, ...)`.
  - M `src/ada_g2/cli.py` — escribe `LEEME.md` en cada carpeta de caso: fecha y hora, versión, entorno, descripción de los 4 archivos, unidades (segundos), protocolo de cronometraje y cómo regenerar en otra carpeta.
  - A `tests/test_verificacion_r11.py` — 9 pruebas: nodo repetido, índice inválido, x float o negativo y unidades incoherentes dan `cumple=False`; el caso docente cumple todo; `procedencia` es determinista; existe `LEEME.md`.
  - M `tests/test_ejemplos_informe.py` — números de línea de `rounds.py` citados en el informe (118 → 154; 129 → 165). La prueba que vigila las líneas citadas detectó el desplazamiento.
  - M `informe/secciones/01_formalizacion.tex` (l. 154), `informe/secciones/03_optimalidad_y_cota.tex` (l. 154–158 y l. 165) — referencias a `rounds.py` actualizadas.
  - M `informe/secciones/04_caso_profesora.tex` — tabla `tab:verif` con las 4 filas nuevas (valores de la ronda 1); el texto pasa de "siete restricciones" a "once condiciones", con la frase de que cada fila es un cálculo y no una afirmación genérica.
  - M `results/caso_entrada_G2_red_15_nodos/resultado.json` (+ campo `procedencia`), `tiempo.csv` (mismas fases y columnas; cambian los tiempos), `traza.csv` y `traza.md` (filas nuevas de verificación). Regenerado con `.venv/Scripts/python.exe -m ada_g2 run --input project-docs/entrada_G2_red_15_nodos.json --out results/`.
  - A `results/caso_entrada_G2_red_15_nodos/LEEME.md` — procedencia y protocolo de cronometraje de la carpeta.
  - M `agent/CHANGELOG.md` (esta entrada), `agent/CONTEXT.md`, `agent/TASKS.md` (R11 en 🔄; R11b nueva ⬜), `agent/log/auto_changes.log` (traza automática).
  - No incluido en este commit (en curso, de otros agentes): `README.md`, `manual/MANUAL_TECNICO.md`, `manual/manual_tecnico.tex`, `informe/INFORME.md`, `informe/secciones/05_*.tex`, `informe/figuras/`, `informe/secciones/06_*.tex`, `07_*.tex`, `08_*.tex`.
- **Qué y por qué:** el evaluador de la primera entrega valoró como cumplidos "verificaciones calculadas por caso de cupo, validez/distinción de nodos y factibilidad del reparto", "tiempos con unidad asociados inequívocamente al caso y explicación del cronometraje" y "no se confunden los resultados guardados con los nuevos que generó el evaluador". Estos cambios refuerzan esos criterios para la entrega final. Ninguna cifra del algoritmo cambió: el implementer comparó la nueva salida con la anterior ignorando `entorno`, `procedencia` y las filas nuevas; resultado.json, traza.csv y traza.md son idénticos en lo demás, y tiempo.csv solo cambia en los tiempos.
- **Verificación:**
  - Orquestador (2026-12-01): `.venv/Scripts/python.exe -m pytest -q` → `435 passed, 1 xfailed in 28.87s`. El xfail es H5 (`tests/test_h5_razon.py`). Ejecutado por el orquestador; el scribe no lo repitió (instrucción expresa).
  - Implementer: `.venv/Scripts/python.exe -m ada_g2 run --input project-docs/entrada_G2_red_15_nodos.json --out results/` → exit 0, TODO CUMPLE; comparación con la salida anterior (script que ignora `entorno`, `procedencia` y filas nuevas) → sin diferencias en resultado, traza.csv y traza.md.
  - Orquestador: chequeo estático de LaTeX de 01, 03 y 04 (entornos, `$` y llaves balanceados; sin referencias rotas).
  - Scribe: `git status --short` y `git diff --stat`; la lista del orquestador estaba completa, solo faltaban los archivos nuevos que ya figuran arriba (no se añadió ningún archivo ajeno).
  - Hora de Bogotá: `python -c` con `zoneinfo` (America/Bogota) → 2026-12-01 08:34.
  - **Sin verificar:** compilación de `informe/secciones/0{1,3,4}` en letX (decisión del usuario: solo al final); tiempos nuevos de `tiempo.csv` en otra máquina (el evaluador los regenerará con su propio cronometraje).
  - Commit de C-0022: `dded4fd`; commit de C-0023: `03747a6` (las entradas C-0022 y C-0023 decían "pendiente").
- **Commit:** pendiente (hash en el reporte del scribe).
- **Siguiente paso:** R11 (i) H5 — esperar la especificación de la variante (a) del theorist (R6) y luego el implementer corrige `src/ada_g2/select.py` y quita el xfail de `tests/test_h5_razon.py`. Mientras tanto, R11b (report-writer) alinea README, manual e `informe/INFORME.md` con 11 verificaciones, 5 archivos por caso y la procedencia (`agent/TASKS.md`).

### C-0025 · 2026-12-01 08:45 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5) · tarea R6, R5b y R11b en curso (TRABAJO EN CURSO, SIN REVISAR)
- **Tipo:** wip
- **Archivos:**
  - M `README.md` — sincronización con C-0024 (report-writer, segunda pasada, R11b). Sin revisar.
  - M `manual/MANUAL_TECNICO.md`, `manual/manual_tecnico.tex` — sincronización con C-0024 (report-writer, R11b). Sin revisar.
  - M `informe/INFORME.md` — espejo de sincronización (report-writer, R11b/R10). Sin revisar.
  - M `informe/secciones/01_formalizacion.tex`, `03_optimalidad_y_cota.tex` — referencias a `rounds.py` y ajustes de sincronización (report-writer, R11b). Sin revisar.
  - M `informe/secciones/04_caso_profesora.tex` — tabla `tab:verif` y tabla de tiempos regenerada con el `tiempo.csv` nuevo (report-writer, R11b). Sin revisar.
  - A `informe/secciones/05_validacion_experimental.tex` (321 líneas) — sección de validación experimental (report-writer, R5b). Sin revisar.
  - A `informe/figuras/` — 7 PNG copiados de `results/experimentos/` (report-writer, R5b). Sin revisar.
  - A `informe/secciones/06_variante_costos.tex` (325 líneas) — variante (a), costos (theorist, Opus 5.5, R6). Sin revisar.
  - A `informe/secciones/08_variante_relacionados.tex` (656 líneas) — variante (c), relacionados (theorist, Opus 5.5, R6). Sin revisar.
  - Pendiente: `informe/secciones/07_variante_rondas.tex` (variante b, R6) no existe aún.
  - Pendiente: `informe/main.tex` no incluye 05–08 (los `\input` los añade el orquestador al aceptar cada sección).
  - M `agent/CHANGELOG.md` (esta entrada), `agent/CONTEXT.md`, `agent/TASKS.md` (R6, R5b y R11b en 🔄), `agent/log/auto_changes.log` (traza automática).
- **Qué y por qué:** registro de trabajo a medias antes de cerrar la sesión. Los tres agentes se cortaron por el límite de uso de 5 h (se restablecía a la 1:10 p. m. de Bogotá) y el orquestador los reanudó con SendMessage hacia las 08:45. El sistema avisó de que su trabajo quedó sin revisión de seguridad; el orquestador lo inspeccionó: solo tocaron sus archivos, sin instrucciones ni código ajenos; las únicas URL añadidas son la del repositorio y la de CPython. Se registra como wip porque el orquestador aplazó varias veces el registro que pedía el hook Stop mientras los agentes trabajaban; a partir de ahora el trabajo a medias se registra como wip.
- **Verificación:**
  - Orquestador (chequeo estático de LaTeX): entornos y llaves balanceados en 01–06 y 08; única referencia rota `sec:vb` (la sección 07 falta por escribir).
  - pytest: no ejecutado en este bloque. Último resultado: `435 passed, 1 xfailed` (C-0024, orquestador).
  - Scribe: no ejecutó nada más que `git status --short` y `git diff --stat`.
  - **Sin verificar:** demostraciones de 06 y 08 (en particular el contraejemplo `ce:va-ambos` y la garantía de la heurística de 08); cifras de 05 frente a los CSV de `results/experimentos/`; compilación en letX de todo lo anterior.
  - Hora de Bogotá: `python -c` con `zoneinfo` (America/Bogota) → 2026-12-01 08:45. (`TZ=America/Bogota date` en Git Bash devuelve UTC; no usarlo.)
- **Commit:** `pendiente` (hash en el reporte del scribe). Commit anterior (C-0024): `473401e`.
- **Siguiente paso:** `agent/CONTEXT.md` § "Siguiente paso inmediato": pedir a los agentes (o a nuevos con los encargos de TASKS R6, R5b y R11b) que terminen `informe/secciones/07_variante_rondas.tex`, el espejo y sus reportes; luego revisar 05 contra `results/experimentos/` y 06–08 con el verifier por fuerza bruta.

### C-0026 · 2026-12-01 08:46 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5) · tarea R11b (cerrada) y R5b (en curso); registro de R5c
- **Tipo:** docs
- **Archivos:**
  - A `informe/secciones/05_validacion_experimental.tex` — sección `sec:experimentos`: protocolo, E1–E5 con tablas y figuras, separación [M] medido / [H] hipótesis y tabla final de qué se confirmó y qué no
  - A `informe/figuras/` — 7 PNG copiados de `results/experimentos/` (E1a, E1b, E1c, E2a, E2b, E3, E4_razones; semilla 20261105)
  - M `informe/main.tex` — `\input{secciones/05_validacion_experimental}` (orquestador)
  - M `informe/secciones/01_formalizacion.tex` — D-36 y D-37 en la tabla de supuestos
  - M `informe/secciones/03_optimalidad_y_cota.tex` — menciones de T13 sustituidas por `sec:experimentos`; E[V] con poda dicho como no medido
  - M `informe/secciones/04_caso_profesora.tex` — tabla de tiempos con el `tiempo.csv` regenerado (pipeline_total 6.2548 ms); protocolo tal como está en `cli.py`
  - M `informe/INFORME.md` — espejo sincronizado con 01–05
  - M `README.md` — interfaz; 11 verificaciones más la coherencia de f; cinco archivos por caso (`LEEME.md`, `procedencia`); 19 archivos de prueba; `435 passed, 1 xfailed`; garantías separadas por modo; reproducción de los experimentos
  - M `manual/MANUAL_TECNICO.md` y M `manual/manual_tecnico.tex` — mismos cambios que el README
  - M `agent/TASKS.md` — R11b ✅; R5b sigue 🔄; nueva R5c 🔄
  - M `agent/CONTEXT.md` — estado por producto, siguiente paso y testigo
  - M `agent/CHANGELOG.md` — esta entrada (solo añadida)
  - M `agent/log/auto_changes.log` — traza cruda del hook
- **Qué y por qué:** R11b (documentación alineada con C-0024) y R5b (validación experimental en el informe). Las cifras de 05 se contrastaron con los CSV de `results/experimentos/`; no hay cifras nuevas. Corrección del orquestador: los datos no sostienen "el producto matriz-vector domina desde N ≥ 800" ni "Θ(kNM) se observa para N ≳ 1600". Razones lista/producto 0.95 (N=800), 1.06 (N=1600) y 0.24 (N=3200); pendiente medida 1.710. Esa frase sigue en `experimentos/notas_interpretacion.md` y `results/experimentos/RESUMEN.md`; la corrige el experimenter (R5c).
- **Verificación:**
  - Orquestador: cifras de 05 comparadas con `ajustes_*.csv`, `E3_*.csv`, `E4_*.csv` y `RESUMEN.md`: coinciden.
  - Orquestador: chequeo estático de LaTeX de 01–05 (entornos, llaves, etiquetas y citas): correcto. Las 7 figuras existen en `informe/figuras/`.
  - pytest: no ejecutado en este bloque (sin cambios de código; el experimenter está midiendo). Último resultado: `435 passed, 1 xfailed` (C-0024).
  - Scribe: solo `git status --short`, `git diff --stat`, lectura de `agent/CONTEXT.md` y `agent/TASKS.md`, y la hora con `zoneinfo`.
  - Sin verificar: compilación en letX de 01–05, `informe/main.tex` y `manual/`; lectura completa de README y manual por el orquestador.
  - Pendiente detectado: `ui/README.md` y la interfaz dicen "cuatro archivos" (son cinco); portada de `informe/main.tex` todavía de la primera entrega (R10).
- **Commit:** pendiente (hash en el reporte del scribe). Commit anterior (C-0025, wip): `66c7158`.
- **Siguiente paso:** experimenter (R5c) corrige la frase de N ≥ 800 en `results/experimentos/RESUMEN.md` y `experimentos/notas_interpretacion.md`, y después ejecuta E1d, E2c/E2d y E3b/E3c.
---

### C-0027 · 2026-12-01 08:51 · claude-haiku-5.5 (scribe, por orden de Claude Code claude-opus-5-5) · tarea T22 (R6, variante c, teoría)
- **Tipo:** docs
- **Archivos:**
  - A `informe/secciones/08_variante_relacionados.tex` — sección `sec:vc` (687 l.), escrita por `theorist` (claude-opus-5-5, esfuerzo alto): caso aditivo (teorema: U separable y cóncava por nodo, ã_j = a_j + γ·d_W(j); el voraz sigue óptimo); caso competencia (no separable; contraejemplo `vc:ce-comp` donde fallan los dos voraces; NP-dureza por reducción desde Clique `vc:prop-np`; cota ρU⁰ ≤ U ≤ U⁰ con ρ = 1 − γ(B−1)/B; heurística H = mejor de dos búsquedas locales, con T(n) y garantía U(x^H) ≥ ρ·OPT_0; contraejemplo `vc:ce-H` donde H no es óptima); tabla resumen
  - M `agent/DECISIONS.md` — D-45: parámetros de la variante (c) (origen claude/theorist; el enunciado no los fija): vecinos = pares con peso > 0, sin ponderar; beneficiarios W = S por defecto (V por bandera); h(x) = ln(1+x); γ = 0.5 por defecto (aditiva γ ≥ 0; competencia γ ∈ [0,1]); con B = 0 el reparto es 0; K_max = B y ε = 1e-12 en la búsqueda local. En el texto figuran como VC-1 a VC-6
  - M `agent/TASKS.md` — T22 y R6: teoría ✅ (C-0027); implementación 🔄 (implementer con Opus: `src/ada_g2/related.py`, subcomando `relacionados`)
  - M `agent/CONTEXT.md` — estado por producto, siguiente paso, bloqueos y testigo
  - M `agent/CHANGELOG.md` — esta entrada (solo añadida)
  - M `agent/log/auto_changes.log` — traza cruda del hook
- **Qué y por qué:** cierra la teoría de la variante (c) del informe (R6/T22). `main.tex` aún no incluye 06–08 (se añaden juntas). Abierto, dicho en el texto: si ρ es ajustada para H; aproximabilidad; caso promedio.
- **Verificación:**
  - Orquestador (2026-12-01, script propio por fuerza bruta, fuera del repo): CE-1, CE-2, CE-3, CE-4 y el ejemplo aditivo coinciden a 4 decimales; ρU⁰ ≤ U ≤ U⁰ y U(x^H) ≥ ρ·OPT_0 sin violaciones en 2252 instancias aleatorias (n ≤ 5, B ≤ 4, γ ∈ {0, 0.25, 0.5, 1}); reducción desde Clique sin discrepancias en 400 grafos (n ≤ 6); peor razón U(x^H)/OPT_γ observada 0.7273.
  - Chequeo estático del theorist: entornos y referencias correctos.
  - Sin verificar: compilación en letX; pruebas en el repo (las escribe el implementer en `tests/test_variante_c.py`); lectura línea a línea de las demostraciones por el orquestador (leyó enunciados y comprobó ρ y la reducción); Karp 1972 sigue `\VER`.
  - Scribe: sin pytest (orden del orquestador); solo `git status --short`, `git log` y lectura de agent/.
- **Commit:** pendiente (hash en el reporte del scribe). Commit anterior (C-0026, docs): `1ca39e3`.
- **Trabajo en curso, SIN REVISAR (no entra en C-0027):** sin commitear en el árbol, de otros agentes: `experimenter` (R5c) `experimentos/conteos.py` (?), `experimentos/diagnostico.py` (M), `experimentos/nucleo.py` (M), `results/experimentos/` (M: `DIAG_seed20261105_v0.1.0.csv`, `RESUMEN.md`, `ajustes_seed20261105_v0.1.0.csv`, `metadatos_seed20261105_v0.1.0.json`; ?: `E1d_*`, `E2c_*`, `E2d_*`, `E3b_*`, `E3c_*`, con sus PNG); `theorist` (variantes a y b) `informe/secciones/06_variante_costos.tex` (?) y `07_variante_rondas.tex` (?); `implementer` (variante c) `src/ada_g2/related.py` y `tests/test_variante_c.py`, cuando aparezcan. Nada verificado; no revisar el commit de C-0027 como aceptación de estos archivos.
- **Siguiente paso:** implementer (Opus 5.5) crea `src/ada_g2/related.py` y el subcomando `relacionados` con `tests/test_variante_c.py`; después verifier revisa las demostraciones de 08.

### C-0028 · 2026-12-01 08:54 · claude-haiku-5.5 (scribe, por orden de Claude Code claude-opus-5-5) · tarea T20, T21 (variantes a y b, teoría); R6; R11 (i)
- **Tipo:** docs
- **Archivos:**
  - A `informe/secciones/06_variante_costos.tex` — sección `sec:va` (variante a, costos de participación): `alg:va-razon` (voraz por razón corregido, D-46); `teo:va-garantia` (½(1−1/e) demostrada para nuestra f en modo `costo`, con costos 0 y nodos con c > L tratados); `prop:va-costo` (T(n)); `prop:va-enum` (enumeración parcial, Θ(N⁵M), descrita y no elegida); `ce:va-ambos` (familia con razón → 0 en modo `ambos`); `prop:va-unok` (cota trivial OPT/k)
  - A `informe/secciones/07_variante_rondas.tex` — sección `sec:vb` (variante b, rondas con fallas): `prop:vb-costo`; invariantes de las políticas; `teo:vb-uniforme` (uniforme óptima en utilidad de reparto bajo hipótesis; con q = 0, U = 136.2·ln 7 ≈ 265.033 frente a 262.7387 de concentrado, misma F); contraejemplos de que ninguna política domina; `prop:vb-umbral`; especificación de E6
  - M `agent/DECISIONS.md` — D-46 (regla corregida del voraz por razón; precisa D-29) y D-47 (versión de Khuller et al. elegida: mejor entre voraz por razón y mejor nodo individual); R-01 con la actualización de C-0028
  - M `agent/PLAN_REVISION.md` — §8 "Correcciones posteriores al plan": H5 sube de gravedad Baja a ALTA (tabla de hallazgos sin editar)
  - M `agent/TASKS.md` — T20 🔄 (teoría ✅; implementación de H5 🔄); T21 🔄 (teoría ✅; E6 ⬜); R6 y R11 (i) con la nota de H5
  - M `agent/CONTEXT.md` — estado por producto, testigo, siguiente paso y bloqueos
  - M `agent/CHANGELOG.md` — esta entrada (solo añadida)
  - M `agent/log/auto_changes.log` — traza cruda del hook
- **Qué y por qué:** teoría de las variantes (a) y (b) del informe (T20, T21, R6). Hallazgo H5 (voraz por razón con costos 0 en modo `costo`): el mejor-de-tres da f = 4 frente a OPT = 14 con N=15, L=12, cota 4.4248; incumple la garantía. El caso docente no se afecta. Sube de Baja a Alta. `main.tex` aún no incluye 06–08. El código todavía tiene el defecto H5 hasta que el implementer corrija `src/ada_g2/select.py`.
- **Verificación:**
  - Orquestador (2026-12-01, script propio contra el código real, fuera del repo): H5 con N=15 (viola) y con la regla corregida (f = 14); `ce:va-ambos` k = 2..6 (4.5/8, 6.5/18, 8.5/32, 10.5/50, 12.5/72); garantía con la regla corregida, 0 violaciones en 2825 instancias aleatorias (N ≤ 8, con costos 0); caso docente con `--politica uniforme`: 6 unidades a cada nodo en cada ronda, U = 265.0330, F = 436.7386, ok; los tres contraejemplos de 07 coinciden.
  - Orquestador: leídas completas las demostraciones de `lem:va-prefijo`, `lem:va-paso` y `teo:va-garantia`: correctas.
  - Sin verificar: resto de demostraciones de 06 y 07 (revisión R9); `prop:vb-umbral`; citas `\VER` (Khuller–Moss–Naor 1999 original, Sviridenko 2004, Tang et al.); compilación en letX; razones mínimas de `costo` y `ambos` tras corregir H5.
  - Pytest: no ejecutado (orden del orquestador; sin cambios de código en este commit).
  - Scribe: solo `git status --short`, `git diff --stat`, lectura de agent/ y la hora con `zoneinfo`. (`TZ=America/Bogota date` en Git Bash devolvió UTC; no usado.)
- **Pendiente anotado por theorist sobre `informe/secciones/03_optimalidad_y_cota.tex` (no tocado aquí):** en "Solución completa", J_t(1+log|S_t|) debe ser Σ_j(1+log h_{t,j}) (con topes que se agotan, solo O); en `ambos`, I_t ≤ 2k+1. Lo corrige el orquestador.
- **Commit:** pendiente (hash en el reporte del scribe). Commit anterior (C-0027, docs): `25b4ce0`.
- **Siguiente paso:** implementer (Opus 5.5) corrige H5 en `src/ada_g2/select.py` según D-46, quita el xfail de `tests/test_h5_razon.py` y ejecuta `.venv/Scripts/python.exe -m pytest -q`.

### C-0029 · 2026-12-01 08:57 · claude-haiku-5.5 (scribe, por orden de Claude Code claude-opus-5-5); trabajo de experimenter (claude-sonnet-5.5) · tarea R5c (y R5b en lo que depende de ella)
- **Tipo:** feat
- **Archivos:**
  - A `experimentos/conteos.py` — conteo de operaciones del montículo y de comparaciones (E1d)
  - M `experimentos/nucleo.py` — tamaños independientes y conteo de operaciones
  - M `experimentos/diagnostico.py` — rediagnóstico del paso del voraz (31 rondas intercaladas)
  - M `experimentos/notas_interpretacion.md` — corrige la frase "el producto matriz-vector domina desde N ≥ 800", que estaba mal; ahora "desde N = 1600"
  - M `experimentos/README.md` — opciones de E1d, E2c, E2d, E3b y E3c
  - M `tests/test_experimentos.py` — pruebas de los nuevos experimentos
  - M `results/experimentos/DIAG_seed20261105_v0.1.0.csv`, `RESUMEN.md`, `ajustes_seed20261105_v0.1.0.csv`, `metadatos_seed20261105_v0.1.0.json` — regenerados (semilla 20261105)
  - A `results/experimentos/E1d_B_seed20261105_v0.1.0.csv`, `E1d_N_seed20261105_v0.1.0.csv`, `E1d_resumen_seed20261105_v0.1.0.csv`, `E1d_seed20261105_v0.1.0.png` — conteo de comparaciones del montículo
  - A `results/experimentos/E2c_seed20261105_v0.1.0.csv` y `.png` — M creciente
  - A `results/experimentos/E2d_seed20261105_v0.1.0.csv` y `.png` — N creciente, M fijo (pendiente 1.003)
  - A `results/experimentos/E3b_seed20261105_v0.1.0.csv` y `.png` — M creciente, fuerza bruta
  - A `results/experimentos/E3c_seed20261105_v0.1.0.csv` y `.png` — V creciente, M fijo (pendiente 0.971)
  - M `agent/TASKS.md` — R5c ✅; R5b 🔄 (sigue hasta compilar en letX)
  - M `agent/CONTEXT.md` — estado, testigo, siguiente paso
  - M `agent/CHANGELOG.md` — esta entrada (solo añadida)
  - M `agent/log/auto_changes.log` — traza cruda del hook
- **Qué y por qué:** cierra R5c (validación experimental confirmatoria). Confirmado: T(n) del reparto en operaciones; evaluaciones del voraz = k; factor N; factor V; sobrecosto fijo de E2a. Cota por operación del montículo 2⌊log₂ h⌋ con 0 violaciones; C y Python coinciden en comparaciones; reparto idéntico. Rediagnóstico: el producto matriz-vector domina desde N = 1600 (no desde 800). Parcial: factor M del voraz (0.79–1.30) y de la fuerza bruta (salto ≈4× en ns por elemento, en NumPy); tiempo de E1a y E1c. Sin explicar: causa del salto de E3b.
- **Verificación:**
  - Experimenter (reportado al orquestador): `.venv/Scripts/python.exe -m pytest -q` → `437 passed, 1 xfailed in 27.58s`. Mientras medía podía haber otros agentes trabajando: posible ruido en los tiempos; los conteos no se afectan.
  - Scribe: sin pytest (orden del orquestador); solo `git status --short --untracked-files=all results/experimentos/` y la hora con `zoneinfo`.
  - Sin verificar: compilación en letX de 05 con las figuras E1d/E2d/E3b/E3c; factor M del voraz y de la fuerza bruta como conclusión firme; causa del salto de E3b.
- **Commit:** pendiente (hash en el reporte del scribe). Commit anterior (C-0028, docs): `7f42e40`.
- **Trabajo de otros agentes NO incluido en esta entrada (en curso, SIN REVISAR):** `informe/secciones/05_validacion_experimental.tex` (M) e `informe/figuras/E1d_*`, `E2d_*`, `E3b_*`, `E3c_*` (report-writer, R5b); `src/ada_g2/select.py` (M, implementer, H5); `src/ada_g2/related.py` (implementer, variante c); `tests/test_ejemplos_informe.py`, `tests/test_h5_razon.py` (M) y `tests/test_variante_a.py` (?) (implementer/verifier). No commitear hasta tener entrada propia.
- **Siguiente paso:** implementer (Opus 5.5) corrige H5 en `src/ada_g2/select.py` según D-46 (`alg:va-razon`), quita el xfail de `tests/test_h5_razon.py` y ejecuta `.venv/Scripts/python.exe -m pytest -q`.

### C-0030 · 2026-12-01 08:58 · claude-haiku-5.5 (scribe, por orden de Claude Code claude-opus-5-5); trabajo de report-writer (claude-sonnet-5.5) · tarea R5b
- **Tipo:** docs
- **Archivos:**
  - M `informe/secciones/05_validacion_experimental.tex` — sección 5 con E1d (conteo de comparaciones), E2c/E2d (M y N), E3b/E3c (fuerza bruta y V), rediagnóstico del paso del voraz y balance actualizado
  - A `informe/figuras/E1d_seed20261105_v0.1.0.png`, `E2d_seed20261105_v0.1.0.png`, `E3b_seed20261105_v0.1.0.png`, `E3c_seed20261105_v0.1.0.png` — figuras de la sección 5 (generadas por R5c)
  - M `agent/TASKS.md` — R5b ✅
  - M `agent/CONTEXT.md` — estado, testigo, siguiente paso
  - M `agent/CHANGELOG.md` — esta entrada (solo añadida)
  - M `agent/log/auto_changes.log` — traza cruda del hook
- **Qué y por qué:** cierra R5b (validación experimental en el informe) con las cifras de R5c (C-0029). Se respalda con `results/experimentos/`; LaTeX sin referencias rotas.
- **Verificación:**
  - Orquestador (script propio, fuera del repo): toda cifra decimal de la sección tiene respaldo en `results/experimentos/`; nueve constantes en notación científica cotejadas a mano; LaTeX sin referencias rotas.
  - Pendiente detectado: `results/experimentos/RESUMEN.md` y `experimentos/notas_interpretacion.md` citan R² 0.99727 y 0.99992 de un modelo ampliado que ya no está en los CSV. Lo corrige el experimenter. `informe/INFORME.md` §5 sigue con la versión anterior (R10).
  - Scribe: sin pytest (orden del orquestador); solo `git status`, `git diff --stat` y la hora con `zoneinfo`.
  - Sin verificar: compilación en letX de `05` (y de `informe/main.tex`, que aún no incluye 06–08).
- **Commit:** pendiente (hash en el reporte del scribe). Commit anterior (C-0029, feat): `c331808`.
- **Trabajo de otros agentes NO incluido en esta entrada (en curso, SIN REVISAR):** `src/ada_g2/related.py`, `related_exact.py`, `related_trace.py`, `cli.py`, `tests/test_variante_c.py`, `results/variantes/` (implementer, variante c); `src/ada_g2/select.py`, `tests/test_h5_razon.py`, `tests/test_variante_a.py`, `tests/test_ejemplos_informe.py`, y las líneas citadas en 03/06/INFORME (implementer, H5). No commitear hasta tener entrada propia.
- **Siguiente paso:** implementer (Opus 5.5) corrige H5 en `src/ada_g2/select.py` según D-46 (`alg:va-razon`), quita el xfail de `tests/test_h5_razon.py` y ejecuta `.venv/Scripts/python.exe -m pytest -q`.

### C-0031 · 2026-12-01 09:09 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5); trabajo de implementer (claude-opus-5-5) · tareas R8 (H5, ✅), R11 (i), T22 (variante c, implementación) y R6 (en curso)
- **Tipo:** feat + fix
- **Archivos:**
  - M `src/ada_g2/select.py` — voraz criterio `razon`: solo candidatos con ganancia > 0; costo 0 primero, por mayor ganancia; si no, ganancia/costo. Criterio `ganancia` sin cambios (D-46).
  - M `src/ada_g2/cli.py` — subcomando `relacionados` (variante c).
  - A `src/ada_g2/related.py` — variante (c), nodos relacionados (caso aditivo y competencia, D-45).
  - A `src/ada_g2/related_exact.py` — referencia exacta por enumeración para la variante (c).
  - A `src/ada_g2/related_trace.py` — traza por ronda de la variante (c).
  - M `tests/test_h5_razon.py` — xfail quitado (H5 corregido).
  - A `tests/test_variante_a.py` — 16 pruebas de la regla corregida (variante a).
  - A `tests/test_variante_c.py` — 74 pruebas de la variante (c).
  - M `tests/test_ejemplos_informe.py` — 3 líneas nuevas que respaldan ejemplos de H5 y de la variante.
  - A `results/variantes/variante_c_aditiva_entrada_G2_red_15_nodos/` — `LEEME.md`, `resultado.json`, `tiempo.csv`, `traza.md`.
  - A `results/variantes/variante_c_competencia_entrada_G2_red_15_nodos/` — `LEEME.md`, `resultado.json`, `tiempo.csv`, `traza.md`.
  - M `informe/main.tex` — incluye 06, 07 y 08; portada "Informe final" (fecha y etiqueta de la primera entrega, pendientes de R10).
  - M `informe/secciones/01_formalizacion.tex` — "Qué cubre este informe" al día.
  - M `informe/secciones/03_optimalidad_y_cota.tex` — `verificar_ronda` cuesta O(N) (antes O(|S|N)); en "Solución completa", Λ_t = Σ_j(1+log h_{t,j}) sustituye a J_t(1+log|S_t|); I_t ≤ 2k+1 en modo `ambos`.
  - M `informe/secciones/06_variante_costos.tex` — notas de implementación al día.
  - M `informe/secciones/08_variante_relacionados.tex` — notas de implementación al día.
  - M `informe/INFORME.md` — líneas de `rounds.py` al día (154, 165, 154–158).
  - M `agent/CHANGELOG.md`, `agent/CONTEXT.md`, `agent/TASKS.md`, `agent/log/auto_changes.log` — registro de este bloque.
  - Sin cambios en `agent/DECISIONS.md` (D-45 y D-46 ya cubren lo implementado).
- **Qué y por qué:** H5 era un fallo real del voraz por razón con costos 0 (N=15, L=12, modo `costo`: f = 4 frente a OPT = 14; cota 4.4248), que incumplía la garantía ½(1−1/e). Corregido según D-46. Razones mínimas medidas antes y después sin cambio: k 0.888455, costo 0.886401, ambos 0.814835. El caso docente da la misma salida. La variante (c) (D-45) queda implementada con el subcomando `relacionados`. El implementer se cortó por el límite de uso antes de entregar su reporte; el orquestador comprobó el trabajo.
- **Verificación:** ejecutada por el orquestador, no por el scribe (el scribe no ejecutó pytest).
  - `.venv/Scripts/python.exe -m pytest -q` → `535 passed in 45.37s` (sin xfail).
  - H5 recomprobado contra el código: N=15 da 14 = OPT.
  - `run` sobre el caso docente: idéntico al versionado.
  - Caso docente con competencia: la heurística da 54.6281 en cada ronda, igual al óptimo por enumeración del programa y por una enumeración independiente del orquestador (reparto 6/3/4/6/5).
  - Caso aditivo: suma U = 320.6104.
  - Ambos casos: exit 0, TODO CUMPLE.
  - Chequeo estático de LaTeX: sin referencias rotas.
  - Sin verificar: compilación en letX; lectura línea a línea de `src/ada_g2/related.py` por el orquestador; `informe/INFORME.md`, README y manual siguen describiendo H5 como pendiente y no describen las variantes (R12).
- **Commit:** pendiente (hash en el reporte del scribe). Commits previos: C-0028 (docs) `7f42e40`, C-0029 (feat) `c331808`, C-0030 (docs) `099e1db`.
- **Siguiente paso:** report-writer (Sonnet 5.5, R12) actualiza `informe/INFORME.md`, `README.md` y `manual/MANUAL_TECNICO.md` con H5 corregido y las variantes a, b y c; no tocar `experimentos/` mientras E6 esté en curso.

### C-0032 · 2026-12-01 09:19 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5); trabajo de experimenter (claude-sonnet-5.5) · tarea T21 / R6 (E6, políticas de gasto con fallas)
- **Tipo:** feat (experimento)
- **Archivos:**
  - A `experimentos/politicas.py` — políticas de gasto uniforme y concentrado con fallas (q), arnés E6.
  - M `experimentos/nucleo.py` — ajustes para E6.
  - M `experimentos/notas_interpretacion.md` — interpretación de E6; corrige la cita de R² (0.99727 ya no aparece en el archivo).
  - M `tests/test_experimentos.py` — pruebas de humo de E6.
  - M `results/experimentos/RESUMEN.md` — sección E6; R² corregido.
  - M `results/experimentos/metadatos_seed20261105_v0.1.0.json` — metadatos de E6.
  - A `results/experimentos/E6_G_diferencias_instancia_seed20261105_v0.1.0.csv`, `E6_G_medias_instancia_seed20261105_v0.1.0.csv`, `E6_P_corridas_seed20261105_v0.1.0.csv`, `E6_comprobaciones_seed20261105_v0.1.0.csv`, `E6_conjetura_seed20261105_v0.1.0.csv`, `E6_distribucion_DU_seed20261105_v0.1.0.png`, `E6_medias_seed20261105_v0.1.0.csv`, `E6_medias_seed20261105_v0.1.0.png`, `E6_resumen_seed20261105_v0.1.0.csv`, `E6_umbral_seed20261105_v0.1.0.csv` — salidas de E6.
  - M `agent/CHANGELOG.md`, `agent/CONTEXT.md`, `agent/TASKS.md`, `agent/log/auto_changes.log` — registro de este bloque.
  - Sin cambios en `agent/DECISIONS.md`.
- **Qué y por qué:** E6 compara la política uniforme frente a la concentrada en rondas con fallas (q), con 85 442 ejecuciones y 0 con `ok = False`. Resultado: ninguna política domina. Bloque P (instancia de la profesora, q > 0): el uniforme gana en U en media, pero solo q = 0.1 pasa Holm. Bloque G: en F gana el uniforme en todas las celdas (p Holm ≤ 0.0028); en U, con T = 6 gana claramente el concentrado; con T = 3 no es concluyente salvo densidad 1 con q = 0.3. Conjetura "E[D_U] decrece con q": se cumple en P, no concluyente con T = 3, contradicha con T = 6. Comprobaciones exactas cumplidas: con P y q = 0, D_F = 0 y U = 265.0330 (= 136.2·ln 7); umbral dentro de 4 errores estándar.
  - Política por defecto: el orquestador recomienda mantener `concentrado` (decisión pendiente del usuario, (h) de CONTEXT).
- **Verificación:**
  - Experimenter: `pytest` de la suite, 4 fallos en `tests/test_auditoria_variante_c.py` (archivo de la auditoría en curso, no de este bloque).
  - Orquestador: reprodujo dos celdas con el mismo resultado: G, T = 6, densidad 1, q = 0.2: D_F 10.8977, D_U −61.0715; G, T = 3, densidad 1, q = 0.3: D_F 0.3513, D_U −1.6276. Confirmó el mecanismo con q = 0: capacidad media 14.58 < B = 30 en 180 de 180 rondas; ocioso = B − capacidad.
  - Sin verificar: los demás análisis estadísticos y los supuestos de normalidad de los IC.
  - El scribe no ejecutó pytest.
- **EN CURSO, SIN REVISAR, sin commitear (no entra en C-0032):**
  - report-writer (R12 + E6): `README.md` (M), `manual/MANUAL_TECNICO.md` (M), `manual/manual_tecnico.tex` (M), `informe/INFORME.md` (M), `ui/README.md` (M), `ui/envoltura.py` (M); `informe/secciones/07` y `informe/figuras/` cuando aparezcan.
  - verifier (auditoría variante c): `tests/test_auditoria_variante_c.py` (?), con 4 fallos a la vista, pendientes de su reporte.
  - No revisar estos archivos como aceptados por el commit de C-0032.
- **Commit:** pendiente (hash en el reporte del scribe). Commit anterior (C-0031, feat + fix): `bea50d1`.
- **Siguiente paso:** orquestador decide la política por defecto (h); report-writer termina R12 (`informe/INFORME.md`, `README.md`, `manual/`) y la verifier reporta los 4 fallos de `tests/test_auditoria_variante_c.py`.

### C-0033 · 2026-12-01 09:20 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5) · tarea R12 / R6 (registro de trabajo en curso, sin commit de código)
- **Tipo:** docs
- **Archivos:**
  - M `agent/CHANGELOG.md` — esta entrada.
- **Qué y por qué:** nota de trabajo EN CURSO, SIN REVISAR y sin commitear, que no entra en C-0032 (`3f5aabb`). Del report-writer (R12 + E6): M `README.md`, M `manual/MANUAL_TECNICO.md`, M `manual/manual_tecnico.tex`, M `informe/INFORME.md`, M `ui/README.md`, M `ui/envoltura.py`, M `informe/secciones/07_variante_rondas.tex`, ?? `informe/figuras/E6_distribucion_DU_seed20261105_v0.1.0.png`, ?? `informe/figuras/E6_medias_seed20261105_v0.1.0.png`. Del verifier (auditoría de la variante c): ?? `tests/test_auditoria_variante_c.py`, con 4 fallos pendientes de su reporte. Ninguno de estos archivos está revisado ni aceptado por C-0032.
- **Verificación:** sin verificar (el scribe no ejecutó pytest ni compiló nada).
- **Commit:** pendiente (hash en el reporte del scribe). Commit anterior (C-0032, feat): `3f5aabb`.
- **Siguiente paso:** report-writer termina R12 y entrega su registro; verifier reporta los 4 fallos de `tests/test_auditoria_variante_c.py`.

### C-0034 · 2026-12-01 09:24 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5); trabajo de report-writer (claude-sonnet-5.5) · tarea R12 (sincronización de documentación) con E6 y variantes
- **Tipo:** docs
- **Archivos:**
  - M `README.md` — H5 corregido, variantes (a), (b) y (c), garantías por modo, experimentos nuevos y E6.
  - M `manual/MANUAL_TECNICO.md` — mismo contenido que el manual en LaTeX; cifra de pruebas y duración pendientes.
  - M `manual/manual_tecnico.tex` — espejo LaTeX del manual .md.
  - M `informe/INFORME.md` — espejo del informe; "Cubre este informe" corregido.
  - M `informe/secciones/07_variante_rondas.tex` — resultados de E6 (`sec:vb-res`) y dos figuras.
  - A `informe/figuras/E6_medias_seed20261105_v0.1.0.png` — figura de medias de E6.
  - A `informe/figuras/E6_distribucion_DU_seed20261105_v0.1.0.png` — figura de distribución de D_U de E6.
  - M `ui/README.md`, M `ui/envoltura.py` — H5 y variantes; "cuatro archivos" corregido a "cinco".
  - A `experimentos/capacidad_uniforme.py` — script que produce la cifra de capacidad del reparto uniforme (180 rondas, capacidad media 14.58, máximo 20; ocioso = B − capacidad).
  - A `results/experimentos/E6_capacidad_uniforme_v0.1.0.csv` — salida de `experimentos/capacidad_uniforme.py`.
  - M `agent/CHANGELOG.md`, M `agent/CONTEXT.md`, M `agent/TASKS.md`, M `agent/log/auto_changes.log` — registro de este bloque.
  - Sin cambios en `agent/DECISIONS.md` (sin decisión nueva).
  - No incluido (en curso, verifier): `tests/test_auditoria_variante_c.py` (?).
- **Qué y por qué:** R12 cerrado. La documentación pasa a describir H5 corregido (D-46), las variantes (a), (b) y (c), las garantías por modo y E6 (ninguna política domina; ver C-0032). Correcciones del orquestador aplicadas en 07: con T = 3 el IC incluye 0 en dos celdas con q = 0.3; tras Holm solo una se rechaza. La cifra de capacidad del uniforme ya tiene archivo de origen (`experimentos/capacidad_uniforme.py`).
  - Pendiente en README, manuales y 05: la cifra de pruebas `614 passed, 6 xfailed` se midió antes de terminar la auditoría de la variante c; hay que actualizarla al cierre. `duracion_total_s` de los metadatos (365 s) no coincide con "unos dos minutos" de README, manual y 05.
- **Verificación:** sin verificar. El scribe no ejecutó pytest (por orden) ni compiló en letX. Por indicación del orquestador: cifras de 07 frente a `results/experimentos/E6_resumen*` y referencias de LaTeX sin romper; no reproducido por el scribe.
- **Commit:** pendiente (hash en el reporte del scribe). Commits previos: C-0032 `3f5aabb`; C-0033 `b9aeae4`.
- **Siguiente paso:** verifier cierra la auditoría de la variante c (`tests/test_auditoria_variante_c.py`, 4 fallos) y, después, se actualiza la cifra de pruebas y la duración en README, `manual/` y 05.

---

### C-0035 · 2026-12-01 09:29 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5); auditoría por verifier (claude-sonnet-5.5) · tarea T22 (auditoría de la variante c)
- **Tipo:** fix + test
- **Archivos:**
  - A `tests/test_auditoria_variante_c.py` — 84 pruebas de auditoría independiente de la variante (c), incluidas mutaciones; comprueban AUD-01, AUD-02 y AUD-03.
  - M `src/ada_g2/related.py` — AUD-01: la condición de parada del voraz usa la tolerancia ε = 1e-12 (VC-6); por redondeo ya no agrega una unidad de ganancia exactamente 0.
  - M `src/ada_g2/cli.py` — AUD-03: `--out` que es un archivo y `--input` que es un directorio devuelven código 2 (en `run` y en `relacionados`) en vez de traceback.
  - M `informe/secciones/08_variante_relacionados.tex` — AUD-02: `aristas` recorre N(N−1)/2 pares (Θ(N²)); el texto aclara que Θ(N+m) es del algoritmo a partir de la lista de aristas y que el programa suma ese preproceso una vez.
  - M `agent/CHANGELOG.md`, M `agent/CONTEXT.md`, M `agent/TASKS.md`, M `agent/log/auto_changes.log` — registro de este bloque.
- **Qué y por qué:** la auditoría independiente de la variante (c) encontró tres hallazgos, corregidos por el orquestador: AUD-01 (baja), AUD-02 (texto) y AUD-03 (media). Ninguno cambia los resultados de las dos variantes del caso docente.
- **Verificación:** orquestador (Claude Code): `.venv/Scripts/python.exe -m pytest -q` → `620 passed in 42.74s`; resultados de las dos variantes del caso docente idénticos a los versionados; chequeo estático de 08 correcto. Scribe: no ejecutó pytest (por orden). Reporte del verifier: no llegó; qué no pudo comprobar, sin verificar.
- **Commit:** pendiente (hash en el reporte del scribe). Commit anterior (C-0034, docs): `f569b91`.
- **Siguiente paso:** R9 (dos theorist, 🔄) revisa 06, 07, 08 y `prop:vb-umbral`; después actualizar la cifra de pruebas y la duración en README y `manual/`.

### C-0036 · 2026-12-01 13:22 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5); revisión adversarial por dos theorist (claude-opus-5-5, esfuerzo muy alto, contexto nuevo) · tarea R9 (revisión adversarial) y corrección de compilación de la sección 5
- **Tipo:** fix + review
- **Archivos:**
  - M `informe/secciones/05_validacion_experimental.tex` — 42 filas de tabla que terminaban en `\` simple pasan a `\` (venían de C-0030 y bloqueaban la compilación). Corrección del orquestador; el chequeo estático se amplió para detectarlo.
  - M `agent/CHANGELOG.md`, M `agent/CONTEXT.md`, M `agent/TASKS.md`, M `agent/log/auto_changes.log` — registro de este bloque.
- **Qué y por qué:** R9 (solo reporte, sin cambios de los theorist en este commit). Veredicto: ninguna demostración principal cae. Verificadas sin fallo de fondo: `teo:equiv`, `prop:refuerzo`, `teo:optimo`, `teo:fb-correcto`, `prop:visitas`, `teo:tfb`, `teo:nwf`, `prop:dualidad`, `prop:posteriori`, `teo:va-garantia`, `ce:va-ambos`, `teo:vb-uniforme`, `prop:vb-umbral`, `vc:prop-np`, `vc:teo-garantia`, `vc:teo-heur`. Cifras y tablas de costeo de `sec:fb` y `prop:visitas` comprobadas a mano: correctas. Hallazgos: (1) en 03, una afirmación falsa en la observación de hipótesis: con f(∅) = c > 0 la cota sí vale; falla con c < 0 (comprobado por el orquestador); (2) contradicción entre secciones sobre la garantía del modo `costo`; (3) en 07, la afirmación falsa "con fallas I_t y J_t solo bajan" y lecturas de E6 que contradicen los datos ("el signo depende de T": las 12 medias de G son negativas) o el teorema (con q = 0 el mecanismo es la rotación de participantes, no la capacidad); (4) título refutable de `teo:vb-uniforme`; (5) más hallazgos medios y bajos (en el reporte de R9).
- **Lista de "preguntas más duras" con respuestas:** las dos revisiones dejaron una lista para la guía de estudio (R4). Está en los reportes de los theorist; no está versionada todavía.
- **EN CURSO, SIN REVISAR, sin commitear (no entra en C-0036):** dos theorist (Opus) corrigen los hallazgos. Uno en 01–06, `informe/referencias.tex`, portada de `informe/main.tex` e `informe/INFORME.md`; otro en 07–08. Ninguno de estos archivos está revisado ni aceptado por C-0036.
- **Verificación:** chequeo estático del orquestador: `grep -n '[^\]\\s*$' informe/secciones/05_validacion_experimental.tex` → 0 líneas tras la corrección. `pytest`: no ejecutado (por orden). Compilación en letX: sin verificar (sin TeX local, D-20). Correcciones de R9: sin verificar (en curso).
- **Commit:** pendiente (hash en el reporte del scribe). Commit anterior (C-0035, fix + test): `72306d3`.
- **Siguiente paso:** cuando los dos theorist terminen, revisar sus cambios (`git status --short`; `git diff` de 03 y 07 primero) y registrarlos en C-0037; después cerrar R9 (correcciones ✅) y entregar la lista de preguntas duras a R4.

### C-0037 · 2026-12-01 13:37 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5); correcciones de theorist (claude-opus-5-5, esfuerzo alto) · tarea R9 (correcciones de la revisión adversarial en 07 y 08) y R6 (variantes b y c)
- **Tipo:** fix (teoría)
- **Archivos:**
  - M `informe/secciones/07_variante_rondas.tex` — "con fallas I_t y J_t solo bajan" era falso: pueden subir o bajar, y las cotas valen para toda realización. Lectura de E6 corregida: las 16 medias de D_U del bloque G son negativas (también con T_r = 3); cambia la magnitud y la significancia, no el signo. Nuevo `cor:vb-rotacion` (demostrado): con q = 0 ningún plan con S fija supera a `uniforme`; si `concentrado` lo supera, rota participantes. En G con T_r = 6 se cumplen las hipótesis y `concentrado` rota en las 60 instancias. Título de `teo:vb-uniforme` pasa a "…con la selección S fija". Filas q = 0 del bloque G y del P añadidas. Correcciones medias y bajas M1–M7.
  - M `informe/secciones/08_variante_relacionados.tex` — `vc:prop-nosep` separado en ℕ^S y 𝒳 (con B = 1 es separable en lo factible). Nuevo `vc:ce-K2` (grafo completo de 2 nodos: voraz real 12.974, óptimo 9 ln 6 = 16.126; la búsqueda local lo corrige). Nueva `vc:obs-docente` con las cifras del caso docente. Nueva `vc:obs-tercer` (demostrada, NO implementada): con un tercer arranque la garantía sería max{ρ, 1/min(n,B)}. VC-4: el barrido de γ no se ejecutó. Discrepancia del theorist con el revisor en 08:260, explicada en el texto.
  - M `agent/CHANGELOG.md`, M `agent/CONTEXT.md`, M `agent/TASKS.md`, M `agent/log/auto_changes.log` — registro de este bloque.
  - Sin cambios en `agent/DECISIONS.md` (sin decisión nueva).
  - No incluido (en curso, theorist): `informe/secciones/01…06`, `informe/main.tex`, `informe/referencias.tex`, `informe/INFORME.md`. Sin revisar. Se registrarán en un bloque posterior.
- **Qué y por qué:** corrección de hallazgos de R9 en 07 y 08 (C-0036). En 07:222 la corrección es parcial: no hay contraejemplo corto al quitar la hipótesis Σ⌈R_i/T_r⌉ ≤ B.
- **Verificación:** orquestador (código propio, fuera de `tests/`): K₂ → H llega a 16.125835 = óptimo por enumeración. Corolario: en las 60 instancias se cumplen las hipótesis; `uniforme` mantiene S y gasta exactamente Σ R_i (medias 87.5 y 88.43); `concentrado` rota en las 60 (gasto 176.93 y 175.07). Tercer arranque: 0 violaciones en 1374 instancias. LaTeX de 07 y 08: sin referencias rotas ni filas mal terminadas (chequeo estático). Scribe: no ejecutó pytest (por orden). Sin verificar: compilación en letX; pruebas automáticas de K₂ y del tercer arranque (no están en `tests/`).
- **Commit:** pendiente (hash en el reporte del scribe). Commit anterior: C-0036 `73274e5`.
- **Siguiente paso:** cuando theorist termine 01–06, `git diff` de esos archivos, registrar en C-0038 y verificar 03 (observación de hipótesis con c < 0) y la garantía del modo `costo`.

### C-0038 · 2026-12-01 13:41 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5); correcciones de theorist (claude-opus-5-5, esfuerzo alto) · tarea R9 (correcciones de la revisión adversarial en 01–06) y R6 (variante a)
- **Tipo:** fix (teoría)
- **Archivos:**
  - M `informe/secciones/03_optimalidad_y_cota.tex` — observación de hipótesis de 1−1/e corregida: con f(∅) = c > 0 la cota sí vale; falla con c < 0 (contraejemplo). Añadido el caso sin monotonía (H2) con contraejemplo. (H4) usa `ce:va-ganancia` y dice que se rompe el paso (3). Water-filling demostrado por dualidad débil (sin el "T11" interno). T_prom de la solución completa en el modelo G: Θ(T_r k N²) cerrado. Testigos del mejor caso corregidos (r ≡ 0; reparto en una ronda Θ(|S| + m(1+log|S|))). Bajas B1–B19.
  - M `informe/secciones/02_np_dureza.tex` — NUEVA `prop:refuerzo-json` (demostrada): la dureza vale también para grafos completos con pesos en (0,1), como los del JSON (perturbación de ψ con δ = 1/(4N²(n+1))).
  - M `informe/secciones/01_formalizacion.tex`, `04_caso_profesora.tex`, `05_validacion_experimental.tex`, `06_variante_costos.tex` — garantías unificadas: modo `k` 1−(1−1/k)^k; modo `costo` ½(1−1/e) (prueba escrita por nosotros); modo `ambos` sin constante. En 06: "compatible con" en lugar de "como predice"; autoría de Wolsey 1982 y Tang et al. marcada con `\VER`.
  - M `informe/referencias.tex` — nuevas `tang2021`, `wolsey1982`, `sviridenko2004`, `leskovec2007`, `kst2009` (datos comprobados en web; textos completos sin consultar, `\VER`).
  - M `informe/main.tex` — portada: "Informe final", "Versión: entrega final", "Manizales, diciembre de 2026".
  - M `informe/INFORME.md` — refleja todo lo anterior.
  - M `agent/CHANGELOG.md`, M `agent/CONTEXT.md`, M `agent/TASKS.md`, M `agent/log/auto_changes.log` — registro de este bloque.
  - Sin cambios en `agent/DECISIONS.md` (sin decisión nueva). Sin cambios en `tests/` ni en código.
- **Qué y por qué:** corrección de los hallazgos de R9 en 01–06 (C-0036). El theorist no discrepó de ningún hallazgo. La demostración de `prop:refuerzo-json` se leyó paso a paso por el orquestador.
- **Verificación:** orquestador (Claude Code): chequeo estático de todo el informe (entornos, llaves, `$`, etiquetas, referencias, citas, filas de tabla) sin errores; lectura de la demostración de `prop:refuerzo-json`: correcta. Scribe: no ejecutó pytest (por orden). En curso: el verifier convierte en pruebas automáticas las afirmaciones nuevas de R9 (01–08); sin resultado registrado aquí. Sin verificar: compilación en letX; textos completos de las cinco fuentes nuevas.
- **Commit:** pendiente (hash en el reporte del scribe). Commit anterior (C-0037): `36a9a47`.
- **Siguiente paso:** R4 (guía de estudio con `agent/PREGUNTAS_SUSTENTACION.md`); después R10 (cierre, compilación en letX solo al final).

### C-0039 · 2026-12-01 15:12 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5); guía de estudio (report-writer, claude-opus-5-5, esfuerzo alto); pruebas de R9 (verifier, claude-sonnet-5.5) · tarea R4 (guía de estudio), R9 (pruebas automáticas) y R10 (cierre, salvo letX)
- **Tipo:** docs + test
- **Archivos:**
  - A `guia/GUIA_ESTUDIO.md` — guía de estudio para la sustentación, secciones 0–12: guion 1 (reducción NP), guion 2 (T(n) de los exactos), optimalidad, cota, variantes, experimentos, mapa del código, cifras con origen, preguntas duras, qué no afirmar, autoevaluación. El agente se cortó por el límite de uso al terminar; su reporte no llegó. La guía del Claude Doc (D-16) no se abrió ni se tocó.
  - A `tests/test_revision_r9.py` — 92 pruebas de las afirmaciones nuevas de la revisión R9 (01–08). El agente se cortó antes de reportar; el resultado se verifica con la ejecución del orquestador.
  - A `tests/test_variante_b.py` — 17 pruebas: contraejemplos de 07, caso docente con `uniforme`, `prop:vb-umbral` por enumeración de fallas. Antes la variante (b) no tenía pruebas propias.
  - M `informe/secciones/07_variante_rondas.tex` — "86.64" → 86.63 (resta de medias ya redondeadas; lo detectó una prueba).
  - M `informe/secciones/05_validacion_experimental.tex` — duración real de los experimentos: 365 s (162 s sin E6 y 203 s de E6), en lugar de "unos dos minutos"; cifra de pruebas actualizada.
  - M `README.md`, `manual/MANUAL_TECNICO.md`, `manual/manual_tecnico.tex`, `informe/INFORME.md` — duración (365 s), cifra de pruebas (729, sin xfail), lectura de E6 corregida (decía que "depende de T y de la capacidad de la ronda"), quitadas las menciones "sin compilar", "sin revisión adversarial" y "6 xfailed"; `cor:vb-rotacion` y `vc:ce-K2` añadidos al espejo.
  - M `agent/CHANGELOG.md`, M `agent/CONTEXT.md`, M `agent/TASKS.md`, M `agent/DECISIONS.md`, M `agent/log/auto_changes.log` — registro de este bloque (la traza es del hook, no se edita a mano).
- **Qué y por qué:** cierre de R4 (guía), R9 (pruebas de la revisión adversarial) y R10 (cierre de cifras). Decisión D-48: la guía de estudio de referencia es `guia/GUIA_ESTUDIO.md`; la del Claude Doc queda desactualizada hasta que el usuario la sincronice.
- **Verificación:** ejecutada por el orquestador (no por scribe): `.venv/Scripts/python.exe -m pytest -q` → `729 passed in 48.60s`, sin xfail. Lectura por el orquestador de los guiones 1 y 2, de la tabla de cifras y de la lista "qué no afirmar" de la guía, coherentes con el informe. Resto de la guía: sin lectura línea a línea. Chequeo estático de LaTeX (informe y manual): correcto. Scribe: no ejecutó pytest (por orden). Sin verificar: compilación en letX del informe y del manual.
- **Commit:** hash en el reporte del scribe. Commit anterior (C-0038): `ea5efa1`.
- **Siguiente paso:** el usuario compila `informe/main.tex` y `manual/manual_tecnico.tex` en letX (subir `informe/` completo con `figuras/`), revisa las citas [VERIFICAR] y decide etiqueta y push (ver `agent/CONTEXT.md`).

### C-0040 · 2026-12-01 15:42 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5); maquetación y citas (report-writer, claude-sonnet-5.5, espejos .md en curso) · tarea R10 (correcciones tras la compilación en letX del usuario)
- **Tipo:** fix (maquetación y citas)
- **Archivos:**
  - M `informe/main.tex` — paquete `float` para `[H]`; ajustes de cabeceras y destinos PDF (`pageanchor`, `\texorpdfstring`).
  - M `informe/referencias.tex` — nueva referencia `kss2021` (Kulik–Schwartz–Shachnai, arXiv:2102.12879); citas comprobadas en la fuente (ver Verificación); guion largo en lugar de `--` donde corresponde.
  - M `informe/secciones/01_formalizacion.tex`, `02_np_dureza.tex`, `03_optimalidad_y_cota.tex`, `04_caso_profesora.tex` — flotantes `[H]`; versalitas en cursiva; fórmulas con `\texorpdfstring`; barras invertidas literales en `\cod{}`.
  - M `informe/secciones/05_validacion_experimental.tex` — porcentaje fuera del modo matemático (error "Incompatible glue units", `\,\%` con babel-spanish); tablas y figura E6 en `[H]`; figura E6 de menor altura.
  - M `informe/secciones/06_variante_costos.tex` — fórmula `def:va` que desbordaba; columnas en raggedright; flotantes `[H]`.
  - M `informe/secciones/07_variante_rondas.tex` — porcentaje fuera del modo matemático; columnas en raggedright; texto de S_t vacío corregido; flotantes `[H]`.
  - M `informe/secciones/08_variante_relacionados.tex` — porcentaje fuera del modo matemático; fórmula T_ad y columnas de la tabla resumen que desbordaban; texto de pruebas de K2 y del tercer arranque corregido; flotantes `[H]`.
  - M `manual/manual_tecnico.tex` — portada ("Manual técnico"), "entrega final", tabla de complejidad, cabeceras solapadas, water-filling demostrado; cuadros 8 y 16 que desbordaban.
  - M `agent/CHANGELOG.md`, M `agent/CONTEXT.md`, M `agent/TASKS.md`, M `agent/DECISIONS.md`, M `agent/log/auto_changes.log` — registro de este bloque (la traza es del hook, no se edita a mano).
  - D `informe/informe.pdf`, D `manual/manual_tecnico.pdf` — existen en el árbol de trabajo como borrados (el usuario los movió y los reemplazará al recompilar). NO incluidos en este commit.
  - Pendientes de edición por report-writer (NO incluidos en este commit): `README.md`, `manual/MANUAL_TECNICO.md`, `informe/INFORME.md`, `guia/GUIA_ESTUDIO.md`, `agent/PREGUNTAS_SUSTENTACION.md`.
- **Qué y por qué:** el usuario compiló en letX (110 páginas) y entregó el log. Corregidos: 15 errores "Incompatible glue units"; tablas y figuras E6 que se acumulaban al final del PDF (págs. 98–109) por flotantes `[h]`/`[ht]` bloqueados, ahora `[H]`; desbordes (cuadros 8 y 16, fórmulas de 06 y 08, columnas de la tabla resumen de 08); avisos de versalitas, `pageanchor` y marcadores PDF; barras invertidas literales en `\cod{}`. Citas: ninguna marca [VERIFICAR] queda en el informe ni en el manual. Decisión D-49 (origen: usuario): las citas las verifica el agente o se citan a través de otra fuente.
- **Verificación:**
  - Chequeo estático de LaTeX (informe y manual): sin errores.
  - `pytest tests/test_ejemplos_informe.py tests/test_revision_r9.py` → 196 passed (ejecutado por el orquestador, no por scribe).
  - Fuentes leídas para las citas: Karp 1972 p. 94 (SET COVERING problema 6, CLIQUE problema 3); Tang et al. (resumen, introducción y sección 2); Kulik–Schwartz–Shachnai arXiv:2102.12879 (introducción); Leskovec et al. Teorema 3; resumen de Kulik–Shachnai–Tamir; índice de Garey–Johnson; registro de Khachiyan.
  - Citadas a través de otras fuentes: Khuller–Moss–Naor 1999, Wolsey y Sviridenko.
  - Tolerancia HiGHS 1e-7 leída en la documentación de SciPy instalada; umbral de underflow calculado (323).
  - Sin verificar: recompilación en letX (no hay TeX local; un intento con un compilador portátil fue bloqueado por los permisos y no se insistió).
- **Commit:** pendiente (hash en el reporte del scribe). Commit anterior (C-0039): `8557b11`.
- **Siguiente paso:** el usuario recompila `informe/main.tex` y `manual/manual_tecnico.tex` en letX (pdfLaTeX, 2 pasadas, con `informe/figuras/`) y pasa el log; después R10 se cierra.

### C-0041 · 2026-12-01 15:45 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5); alineación de espejos (report-writer, claude-sonnet-5.5) · tarea R10 (espejos .md tras las citas verificadas de C-0040)
- **Tipo:** docs
- **Archivos:**
  - M `README.md` — espejo alineado con el LaTeX de C-0040 (4 líneas).
  - M `manual/MANUAL_TECNICO.md` — título "Manual técnico", tabla de complejidad corregida, citas como en el informe.
  - M `informe/INFORME.md` — D-45 a D-47 (corrección del orquestador: VC-1 a VC-6 ya están registrados como D-45, no "deben registrarse"); citas como en el informe.
  - M `guia/GUIA_ESTUDIO.md` — pregunta "¿es suyo?" y citas como en el informe.
  - M `agent/PREGUNTAS_SUSTENTACION.md` — sin "falta en el texto"; citas como en el informe.
  - M `agent/CHANGELOG.md` — esta entrada (solo añadida).
  - M `agent/CONTEXT.md` — estado tras C-0041; sin agentes trabajando; espera del usuario (recompilación en letX, fecha de entrega).
  - M `agent/TASKS.md` — R10 🔄 con nota de C-0041.
  - M `agent/log/auto_changes.log` — traza del hook (no se edita a mano).
  - No incluidos: D `informe/informe.pdf` y D `manual/manual_tecnico.pdf` (borrados en el árbol de trabajo; el usuario los reemplazará al recompilar).
- **Qué y por qué:** los cinco Markdown espejo quedan con las mismas citas que el LaTeX de C-0040: Karp 1972 p. 94; Garey–Johnson sec. 4.2; Khuller–Moss–Naor 1999 y Wolsey vía Tang et al.; Sviridenko vía Kulik–Schwartz–Shachnai; Leskovec et al. Teorema 3. Sin marcas [VERIFICAR] en ningún espejo.
- **Verificación:** `grep -c VERIFICAR` sobre los cinco archivos → 0 en todos. Revisión por muestreo del orquestador, no línea a línea. Sin verificar: pytest (no ejecutado, por orden del orquestador); compilación en letX.
- **Commit:** hash en el reporte del scribe. Commit anterior (C-0040): `503eed5`.
- **Siguiente paso:** el usuario recompila `informe/main.tex` y `manual/manual_tecnico.tex` en letX (2 pasadas, con `informe/figuras/`) y pasa el log; después se cierra R10 y se fija la fecha de entrega (Q-07).

### C-0042 · 2026-12-01 16:01 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5) · tarea R10 (PDF recompilado, fecha de entrega, testigo)
- **Tipo:** docs
- **Archivos:**
  - M `informe/informe.pdf` — recompilado por el usuario en letX con los `.tex` de C-0040 (113 págs., 0 marcas [VERIFICAR] y 0 referencias "??" en el texto extraído; tablas y figuras en su sitio). El log de esa compilación no se recibió.
  - M `manual/manual_tecnico.pdf` — compilación anterior a C-0040 (24 págs., dice "solución base" y tiene 6 [VERIFICAR]). DESACTUALIZADO a propósito; se recompila al final, tras mejorar la interfaz.
  - M `agent/CHANGELOG.md` — esta entrada (solo añadida).
  - M `agent/CONTEXT.md` — estado, siguiente paso, bloqueos y testigo; corrige 2026-12-16 como fecha de entrega.
  - M `agent/TASKS.md` — R10 🔄 con subtareas (a–e).
  - M `agent/DECISIONS.md` — D-50 (entrega final 2026-12-08 a medianoche; cierra Q-07 en lo que toca a la entrega) y D-51 (push autorizado); Q-07 actualizada.
- **Qué y por qué:** el usuario compiló el informe en letX con los `.tex` de C-0040 y fijó la entrega final. Plan: 2–4 dic interfaz (preguntar al usuario antes de tocar); 5 dic manual, guía y pruebas; 6–7 dic compilación final del usuario; 8 dic etiqueta final y push si lo pide. Retoques pendientes del informe (requieren recompilar): (a) `es-tabla` en babel; (b) huecos por `[H]` en págs. 7, 12, 13, 21, 25, 53, 110; (c) jerga interna, a proponer al usuario; (d) pie del cuadro de supuestos (D-49 a D-51).
- **Verificación:** `pytest -q` → 729 passed in 59.49 s (ejecutado por el orquestador, no por scribe; no se volvió a ejecutar en este bloque). Sin verificar: compilación del manual (no recompilado); log de la compilación del informe (no recibido).
- **Commit:** hash en el reporte del scribe. Commit anterior (C-0041): `75eef81`. Sin `push` (lo hace el orquestador, autorizado por D-51).
- **Siguiente paso:** explicar `ui/` al usuario y preguntarle qué cambiar (`agent/CONTEXT.md`, "Siguiente paso inmediato").

### C-0043 · 2026-12-06 16:26 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5) · tarea S2 (segunda entrega, ver `agent/TASKS.md` Fase 5)
- **Tipo:** feat
- **Archivos:**
  - A `src/ada_g2/segunda.py` — V1 voraz por razón (regla de D-46) + mejor individual (Khuller–Moss–Naor); V2 rondas con las políticas de la guía (uniforme, concentrado, arrastre); V3 aditivo (voraz sobre tabla agrupada, comparado con DP) y competencia (voraz + heurística H, comparada con enumeración).
  - M `src/ada_g2/cli.py` — subcomando `segunda` (cmd_segunda); `run` y `relacionados` sin cambios.
  - A `tests/test_segunda.py` — 11 pruebas.
  - A `experimentos/segunda_tiempos.py` — medición de tiempos de la segunda entrega.
  - A `results/segunda_entrega/experimentos/tiempos.csv` y `RESUMEN.md` — pendientes reportadas: V1 1.930 (esp. 2), V2 1.004 (1), V3 aditivo 1.004 (1), V3 H 2.059 (2).
  - A `results/segunda_entrega/segunda_variante_1/`, `segunda_variante_2/`, `segunda_variante_3/`, `segunda_g2_control_competencia/` — resultado.json, traza.md, tiempo.csv, log.txt por caso.
  - A `casos_control/g2_control_competencia.json` — control de la guía.
  - A `data-segunda-entrega/LEEME.md`, `data-segunda-entrega/g2/variante_1.json`, `variante_2.json`, `variante_3.json` — datos de la profesora (se versionan porque las pruebas los usan).
  - A `guia/GUIA_SUSTENTACION_SEGUNDA.md` — guía de sustentación (comandos, variantes en llano, mapa del código, cambios probables, preguntas, checklist).
  - A `informe/secciones/09_segunda_entrega.tex`; M `informe/main.tex` (`\input` de la 09).
  - M `manual/manual_tecnico.tex` (subsección `sec:segunda`); M `manual/MANUAL_TECNICO.md` (sección 8b); M `README.md` (sección 13).
  - M `agent/CHANGELOG.md`, `agent/CONTEXT.md`, `agent/TASKS.md`, `agent/DECISIONS.md`; M `agent/log/auto_changes.log` (traza del hook, no se edita a mano).
  - A `project-docs/Guia_Segunda_Entrega_ADAG_2026B_Resumen.pdf` — guía de la profesora para la segunda entrega (solo lectura). Estaba en la raíz sin seguimiento; se movió por orden del coordinador (`mv`, no estaba versionado).
- **Qué y por qué:** la profesora entregó la guía de la segunda entrega y datos con formato nuevo (utilidad en tabla, f = |unión de cubre|, costo_participación, fallas fijadas). La primera entrega los rechazaba (salida 2). Se añade un módulo aparte y el subcomando `segunda`, sin tocar la lógica de la primera entrega (D-52). Supuestos nuestros: D-53 (residuo del redondeo en la última ronda de V2) y D-54 (costo de la heurística H). Cifras (salida del código, según el orquestador): V1 A = {N01, N08, N05, N02}, f = 12, costo 12 = óptimo por fuerza bruta; V2 uniforme 344, concentrado 326 (cupos 5, 5, 5 y 7, 5, 3); V3 aditivo U = 118 = DP; competencia: voraz {N10:2} U = 16, H {N09:2} U = 18 = óptimo; control de la guía: voraz (2,0) U = 7, H (0,2) U = 9 = óptimo. Caso base sin cambios: Σf 436.7386, Σu 262.7387, TODO CUMPLE.
- **Verificación:** `.venv/Scripts/python.exe -m pytest -q` → `740 passed in 45.19s` (ejecutado por el orquestador, no por el scribe). Sin verificar por el scribe: contenido de la guía de sustentación y de `09_segunda_entrega.tex`; compilación en letX de `informe/main.tex` y `manual/manual_tecnico.tex`; `tiempos.csv` y `RESUMEN.md` no releídos.
- **Commit:** hash en el reporte del scribe. Commit anterior (C-0042): `c7fc3fe`. Sin push.
- **Siguiente paso:** el usuario compila `informe/main.tex` en letX (2 pasadas, con `informe/figuras/`) antes de la entrega, y revisa `guia/GUIA_SUSTENTACION_SEGUNDA.md` (`agent/CONTEXT.md`).

### C-0044 · 2026-12-06 21:51 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5) · tarea S2 (interfaz de la segunda entrega y preparación de la sustentación)
- **Tipo:** feat
- **Archivos:**
  - A `ui/envoltura_segunda.py` — `es_formato_segunda` (detecta el formato de la segunda entrega) y `ejecutar_segunda` (corre `ada_g2 segunda` y lee sus cuatro archivos de salida).
  - M `ui/app.py` — vista de la segunda entrega: resumen por variante con explicaciones en llano, log, traza, tiempos y descargas; selector de casos de la segunda entrega en la barra lateral.
  - A `tests/test_ui_segunda.py` — 4 pruebas de la vista de la segunda entrega.
  - A `preparacion_sustentacion/00_LEEME.md`, `01_que_cambio_entre_entregas.md`, `02_guia_de_cambios.md`, `03_guia_interfaz.md`, `04_cumplimiento.md` — guía de la preparación para la sustentación. `02` recoge los cambios probables ensayados en una copia del código en el scratchpad (sin arrastre: uniforme 325, concentrado 272; política todo_al_inicio: 250; grafo dirigido: aditivo 87; desempate por mayor índice y V1 solo voraz sin cambio de cifras).
  - A `preparacion_sustentacion/correr_caso.bat` — prueba `segunda` y, si devuelve código 2, usa `run`; probado con ambos formatos (según el orquestador).
  - A `preparacion_sustentacion/correr_todo.bat` — escribe en `results\verificacion`; no sobrescribe los resultados entregados.
  - M `informe/secciones/01_formalizacion.tex` — filas D-52 y D-53 en el cuadro de supuestos; pie con "D-48 a D-51 y D-54"; mención de la sección 9 en "Qué cubre este informe".
  - M `informe/INFORME.md` — espejo de la sección 9.
  - M `guia/GUIA_SUSTENTACION_SEGUNDA.md` — campos correctos del formato de la primera entrega (`coeficiente_utilidad`, grafo con `peso_influencia`) y enlace a la guía de cambios.
  - M `agent/log/auto_changes.log` (traza del hook, no se edita a mano); M `agent/CHANGELOG.md`, `agent/CONTEXT.md`, `agent/TASKS.md`, `agent/DECISIONS.md` (esta entrada, estado y D-55).
- **Qué y por qué:** el usuario autorizó tocar la interfaz, que la sección de la segunda entrega quedara visible y tener una carpeta de preparación para la sustentación. La vista nueva no altera `src/ada_g2/`. `preparacion_sustentacion/` documenta lo que cambió entre entregas y cómo se ensayaron los cambios probables, en una copia del código y no en el código entregado.
- **Artefactos locales, NO versionados (no se añaden al commit):** `.playwright-mcp/` (capturas y YAML de la prueba en navegador) y `results/sustentacion/` (salida de prueba de `correr_caso.bat`).
- **Verificación:** `.venv/Scripts/python.exe -m pytest -q` → `744 passed in 60.61s` (ejecutado por el orquestador, no por el scribe). Verificación en navegador real (Playwright) con `variante_1`: TODO CUMPLE (orquestador). Sin verificar: carga de archivo por el uploader; doble clic de `correr_caso.bat` y `correr_todo.bat`; compilación en letX de `informe/secciones/01_formalizacion.tex` e `informe/INFORME.md` (pendiente del usuario).
- **Commit:** hash en el reporte del scribe. Commit anterior (C-0043): `6e96ae2`. Sin push.
- **Siguiente paso:** el usuario recompila `informe/main.tex` y `manual/manual_tecnico.tex` en letX y prueba una vez la carga de un JSON por el uploader de `ui/app.py` (`streamlit run ui/app.py`).

### C-0045 · 2026-12-06 22:03 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5) · tarea R10 (correcciones de LaTeX del manual e informe)
- **Tipo:** fix
- **Archivos:**
  - M `manual/manual_tecnico.tex` — tabla `tabularx` de `sec:segunda`: las tres filas terminaban en `\` en vez de `\` (causaba "Misplaced \noalign" y error fatal en la línea 749).
  - M `informe/secciones/01_formalizacion.tex` — cuadro de supuestos de `sec:supuestos`: `[H]` pasa a `[htbp]` para quitar la página 8 en blanco.
  - M `informe/secciones/09_segunda_entrega.tex` — cuadro de `sec:se-med`: `[htbp]` pasa a `[H]` para que no quede a mitad de frase en §9.4; `\cod{dp\_separable}` pasa a `\cod{dp_separable}`, porque `\cod` lee su argumento literal.
  - M `agent/CHANGELOG.md` — esta entrada (solo añadida).
  - No incluidos en el commit: `informe/informe.pdf` (M), `manual/manual_tecnico.pdf` (D), `agent/log/auto_changes.log` (M, traza del hook), `.playwright-mcp/` y `results/sustentacion/` (sin seguimiento).
- **Qué y por qué:** el manual no compilaba en letX por la tabla de `sec:segunda`. El informe tenía una página en blanco por el flotante de supuestos y una tabla cortada a mitad de frase en §9.4. El cambio en `\cod` evita que el guion bajo se interprete en modo matemático o se imprima mal.
- **Verificación:** `git diff` revisado por el scribe: los cambios coinciden con lo descrito. Sin verificar: compilación de `manual/manual_tecnico.tex` y de `informe/main.tex` (no se compiló LaTeX aquí; lo hace el usuario en letX con dos pasadas). `pytest` no ejecutado (no hay cambios de código).
- **Commit:** hash en el reporte del scribe. Commit anterior (C-0044): `604a075`. Sin push.
- **Siguiente paso:** el usuario recompila `informe/main.tex` y `manual/manual_tecnico.tex` en letX (2 pasadas) y pasa el log del error o del éxito a `agent/CONTEXT.md`.

### C-0046 · 2026-12-07 03:11 · claude-haiku-5.5 (scribe), por orden del orquestador (Claude Code, claude-opus-5-5) · tarea R10 (cierre: PDF de letX y README de entrega)
- **Tipo:** docs
- **Archivos:**
  - M `informe/informe.pdf` — recompilado por el usuario en letX con la sección 09 y las correcciones de C-0045 (binario, 2 557 916 bytes).
  - M `manual/manual_tecnico.pdf` — recompilado por el usuario en letX con la sección 8b y la tabla corregida de C-0045 (binario, 522 891 bytes).
  - M `README.md` — fila "Entrega final" = 2026-12-07, etiqueta `v1.0-entrega-final`; nueva sección "Documentos de entrega" con enlaces de GitHub (`blob/main`) a los dos PDF, a `informe/`, `guia/` y `results/`; nota de 744 pruebas. Se quita la línea "Pendiente de confirmar por el integrante: que el repositorio sea accesible para la profesora" (el orquestador no lo indicó; revisar).
  - M `agent/CHANGELOG.md` — esta entrada (solo añadida).
  - M `agent/CONTEXT.md` — estado, siguiente paso, pendientes del usuario, bloqueos y testigo.
  - M `agent/TASKS.md` — R10 y S2 con nota de C-0046.
  - M `agent/DECISIONS.md` — D-56 (fecha de entrega final en README, pendiente de confirmar; choca con D-50).
  - No incluidos en el commit: `agent/log/auto_changes.log` (M, traza del hook), `.playwright-mcp/` y `results/sustentacion/` (sin seguimiento, artefactos locales).
- **Qué y por qué:** el usuario recompiló los dos PDF en letX tras las correcciones de C-0045 y revisó: página 8 ya no en blanco, Tabla 28 en §9.4, `dp_separable` bien, tabla §5.7 del manual bien. El README pasa a reflejar la entrega final y enlaza los documentos. Commit, etiqueta `v1.0-entrega-final` y `push` a origin: pedidos por el usuario; los ejecuta el orquestador, no el scribe.
- **Verificación:** `git status --short` y `git diff --stat` revisados por el scribe (cuatro archivos M y dos sin seguimiento, fuera de la lista). `pytest` con `.venv`: 744 passed (reportado por el orquestador; no re-ejecutado por el scribe). Sin verificar por el scribe: los PDF (no abiertos ni contados aquí); los enlaces de GitHub del README (solo resuelven tras el push). Dato a revisar: `manual/MANUAL_TECNICO.md` y `manual/manual_tecnico.tex` dicen 729 pruebas (ejecutadas el 1-dic); el README lo explica con la nota de 744.
- **Commit:** pendiente (lo hace el orquestador; el scribe no hace commit). Commit anterior (C-0045): hash en el reporte del scribe; HEAD actual `4f645b0`.
- **Siguiente paso:** `git add README.md informe/informe.pdf manual/manual_tecnico.pdf agent/CHANGELOG.md agent/CONTEXT.md agent/TASKS.md agent/DECISIONS.md` (por nombre), commit en español, `git tag v1.0-entrega-final`, `git push origin main v1.0-entrega-final`.

## Conteo exacto de repartos en enumerar_competencia
- Se cuentan los repartos con programacion dinamica O(N B^2) antes de enumerar; si pasan el limite no se enumera. No cambia resultados.

## Regla 1 en grafo de competencia
- voraz_competencia: se pasa una unidad de un nodo a un vecino si sube la utilidad total. Salida en results/regla1_grafo_control, results/regla1_grafo_50 y results/regla1_grafo_10.
## Regla 1 en rondas con fallas
- seleccion_cobertura: se cambia un nodo que no fallo por otro que no fallo si sube la utilidad de la ronda. Salida en results/regla1_rondas y results/regla1_rondas_50.

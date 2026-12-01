# CONTEXT — estado vivo del proyecto

> Reescribir en cada checkpoint (no acumular; ≤ ~150 líneas). Historia detallada: `agent/CHANGELOG.md`.

**Última actualización:** 2026-12-01 08:57 (America/Bogota) · scribe (claude-haiku-5.5) registrando C-0029 (feat, experimentos): R5c ✅ (E1d, E2c, E2d, E3b, E3c; rediagnóstico; «N ≥ 800» corregido a N = 1600). Por orden del orquestador (Claude Code, claude-opus-5-5). Commits: C-0028 `7f42e40`; C-0029 hash en el reporte del scribe.
**Testigo:** Claude Code (orquestador, claude-opus-5-5) con scribe (claude-haiku-5.5). En curso, SIN REVISAR: implementer (H5 en src/ada_g2/select.py, tests/test_h5_razon.py; variante c en src/ada_g2/related.py, tests/test_variante_a.py y tests/test_variante_c.py), report-writer (R5b: informe/secciones/05_validacion_experimental.tex, informe/figuras/). Nada de esto está verificado salvo lo que indique su entrada en CHANGELOG.
**Cómo retomar si la sesión se cierra:** (1) implementer: corregir H5 en src/ada_g2/select.py según D-46 (alg:va-razon), quitar el xfail de tests/test_h5_razon.py y correr pytest; (2) implementer: variante (c) en src/ada_g2/related.py (subcomando relacionados, D-45); (3) experimenter: terminar R5c (E1d, E2c/E2d, E3b/E3c) con .venv/Scripts/python.exe -m experimentos, sin pytest mientras mide; (4) verifier: revisar las demostraciones de 06 y 07 (R9) y prop:vb-umbral; (5) añadir \input de 06–08 a informe/main.tex al aceptar cada sección; (6) corregir "cuatro archivos" a "cinco" en ui/README.md y en la interfaz.
Hora: `python -c "from datetime import datetime; from zoneinfo import ZoneInfo; print(datetime.now(ZoneInfo('America/Bogota')).strftime('%Y-%m-%d %H:%M'))"`. En Git Bash, `TZ=America/Bogota date` devuelve UTC: no usarlo.

## Qué es
Proyecto semestral ADA 2026-B (profesora Luz Enith Guerrero). **Grupo 2 · Subproyecto 2 "Reparto de presupuesto y selección de participantes"**: Parte 1 reparto óptimo (voraz por ganancia marginal, exacto, O(N+B log N)); Parte 2 selección de k nodos (NP-difícil por reducción desde Cobertura Máxima; voraz con garantía 1−(1−1/k)^k, ≥ 1−1/e). **Proyecto individual: Juan Esteban Guzmán Henao.** Repo: `C:\Users\danna\OneDrive\Documentos\ADA`, rama `main`, remoto `origin` = https://github.com/GuzGuz0208/ADA.git (público, según el usuario). Guía de estudio del usuario: https://claude.ai/artifact/1n9ukzYACjPEQGKqmvq8h1 (D-16).
**Primera entrega (2026-11-06): COMPLETA Y EVALUADA.** Etiqueta anotada `v0.1-primera-entrega` → commit `5beb850` (D-41). Los comentarios del evaluador describen criterios cumplidos; ninguno pide corrección (2026-12-01). Detalle en `agent/SPEC.md` §1 y §8.
**Fase 4 (2026-11-16 → entrega final): revisión y mejoras.** Plan en `agent/PLAN_REVISION.md`. Presentación final alrededor del 2026-12-16 (Q-07). Meta = solución pulida, sustentable y matemáticamente válida.

## Estado por producto
| Producto | Estado | Dónde |
|---|---|---|
| Informe (formalización, NP-dureza, optimalidad, caso) | 🔄 correcciones R1–R3 (C-0020) y ejemplos verificados (C-0021). **PDF DESACTUALIZADO**: recompilar en letX al final (decisión del usuario, 2026-12-01). Revisión adversarial R9 pendiente. Sincronización de `INFORME.md` en curso (R10) | `informe/main.tex`, `informe/informe.pdf` (viejo), `informe/secciones/01…04`, `informe/INFORME.md` |
| Variantes del informe | 🔄 Teoría de (a) 06 y (b) 07 ✅ (C-0028, D-46/D-47); (c) 08 ✅ (C-0027, D-45). Sin revisar línea a línea salvo lem:va-prefijo, lem:va-paso y teo:va-garantia (orquestador); prop:vb-umbral sin verificar; sin compilar en letX. Implementación pendiente: H5 (select.py, gravedad ALTA) y variante (c) (related.py, en curso). E6 (políticas) ⬜. main.tex sin \input de 06–08 | informe/secciones/06_variante_costos.tex, 07_variante_rondas.tex, 08_variante_relacionados.tex, src/ada_g2/related.py (en curso), src/ada_g2/select.py (H5) |
| Validación experimental (R5b) | 🔄 Sección 05 escrita (C-0026) y cifras contrastadas con los CSV por el orquestador; figuras en `informe/figuras/`. Se amplía con R5c (E1d, E2c/E2d, E3b/E3c). Sin compilar en letX | `informe/secciones/05_validacion_experimental.tex`, `informe/figuras/` |
| Sincronización de documentación (R11b) | ✅ C-0026: README, `manual/`, `informe/INFORME.md`, 01, 03 y 04 (tabla de tiempos regenerada) alineados con C-0024. Sin verificar en letX; pendiente "cuatro archivos" en `ui/README.md` | `README.md`, `manual/`, `informe/INFORME.md` |
| Análisis por casos (mejor, peor, promedio) | ✅ teórico (C-0014), PDF (C-0016), revisado con R2 (C-0020) y corregido en `prop:casos-voraz`(c) (C-0021) | `informe/secciones/03_optimalidad_y_cota.tex` (`sec:casos`), `tests/test_casos_complejidad.py` |
| Código base y pruebas | ✅ `pytest` 435 passed, 1 xfailed (C-0024, orquestador; H5). `src/ada_g2/rounds.py`, `trace.py`, `cli.py` con verificación de 11 condiciones y `procedencia` (C-0024). H5 pendiente (R11 i) | `src/ada_g2/`, `tests/`, `README.md` |
| Pruebas independientes (R-V) | ✅ verifier, dos rondas (C-0019, C-0021). H5 falla (R11) | `tests/test_reduccion_total.py`, `test_fuerza_bruta_conteo.py`, `test_certificados_adversarial.py`, `test_parada_temprana.py`, `test_conteos_pendientes.py`, `test_cli_codigo3.py`, `test_h5_razon.py`, `test_ejemplos_informe.py` |
| Interfaz (D-43) | ✅ R7 (C-0019): Streamlit en `ui/`, revisada en navegador. Sin verificar: doble clic en `.bat` y carga por uploader | `ui/`, `requirements-ui.txt`, `Iniciar_interfaz.bat`, `.streamlit/config.toml` |
| Caso de la profesora | ✅ exit 0, TODO CUMPLE; regenerado en C-0024 con `procedencia` y `LEEME.md`; ninguna cifra del algoritmo cambió. Tiempos de `tiempo.csv` nuevos: README, manual e `INFORME.md` aún con los anteriores (R11b). Cifras de la guía §5 PRELIMINARES (R-06). Certificados como cota inferior (C-0020) | `results/caso_entrada_G2_red_15_nodos/` |
| Manual técnico | ✅ PDF de primera entrega (C-0016). Pendiente de revisión tras R1–R3 y de la sincronización en curso (R10) | `manual/manual_tecnico.tex`, `manual/manual_tecnico.pdf`, `manual/MANUAL_TECNICO.md` |
| Experimentos (T13 = R5) | ✅ C-0029 (R5c): E1d (conteo de comparaciones; C y Python coinciden; cota 2⌊log₂ h⌋ sin violaciones), E2c, E2d (pendiente 1.003), E3b, E3c (pendiente 0.971); rediagnóstico: el producto matriz-vector domina desde N = 1600. Confirmado: T(n) en operaciones, evaluaciones = k, factores N y V, sobrecosto fijo de E2a. Parcial: factor M del voraz (0.79–1.30) y de la fuerza bruta; tiempos de E1a/E1c. Sin explicar: salto de E3b. Sin verificar: caché de E1a; hilos BLAS; E3 solo hasta N = 24; ruido de tiempos por otros agentes (C-0029). Pytest reportado por experimenter: 437 passed, 1 xfailed | `experimentos/`, `results/experimentos/RESUMEN.md`, `tests/test_experimentos.py` |
| Mejoras del evaluador | 🔄 R11: (i) verificación ampliada por ronda hecha (C-0024), H5 pendiente; (ii) garantía del modo `costo` (dentro de R6); (iii) procedencia de `results/` hecha (C-0024). R11b (report-writer): alinear README, manual e `INFORME.md` | `src/ada_g2/select.py` (H5), `src/ada_g2/rounds.py`, `results/caso_entrada_G2_red_15_nodos/` |
| Guía de estudio (sustentación 45 %) | ⬜ R4 = T14: tabla de casos, §8 con rutas reales, quitar PRELIMINAR | Claude Doc (D-16) |
| Memoria compartida, hooks y modelos | ✅ T00; D-42 (modelos por rol) parcialmente reemplazada por D-44 (2026-12-01: `theorist` y sesión principal en Opus 5.5) | `agent/`, `.claude/`, `agent/hooks/` |

## Entorno (comprobado en T00 y C-0006 a C-0024)
- Python 3.12.10; git 2.56. `.venv` con `requirements.txt`, `requirements-dev.txt` y `requirements-ui.txt`; `pip install -e .` (ada_g2 0.1.0).
- Pruebas: `.venv/Scripts/python.exe -m pytest -q` → `435 passed, 1 xfailed` (28.87 s; último resultado en C-0024, ejecutado por el orquestador). **Con `py` del sistema la recolección falla** (ModuleNotFoundError: ada_g2): usar el venv. **No correr pytest mientras se miden tiempos** (`python -m experimentos`).
- Experimentos: `.venv/Scripts/python.exe -m experimentos` desde la raíz (opciones en `experimentos/README.md`); semilla 20261105; barrido completo ≈ 114 s.
- Interfaz (opcional, Streamlit 1.67.0 en `.venv`): doble clic en `Iniciar_interfaz.bat`, o desde la raíz `.venv/Scripts/python.exe -m streamlit run ui/app.py`.
- Lectura de documentos: `python tools/leer_docs.py <archivo.pdf|.docx> --out <carpeta>` (D-31).
- `core.hooksPath = agent/hooks`; `agent/hooks/pre-commit` exige CHANGELOG si el commit toca fuera de `agent/` y `.claude/`; CHANGELOG solo-añadir.
- Hooks de Claude Code: PostToolUse escribe en `agent/log/auto_changes.log`; Stop (`check_logged.py`) bloquea cambios sin registrar.
- Permisos: `git tag -f` y `git push --force` están bloqueados para el agente (D-41); los ejecuta el usuario.
- pandoc y LaTeX **no** instalados localmente: los PDF se compilan en letX por el usuario (D-20).
- Modelos (D-42 + D-44): `theorist` y sesión principal Opus 5.5; `implementer` Opus 5.5; `verifier`, `experimenter`, `report-writer` Sonnet 5.5; `scribe` Haiku 5.5.

## Hecho hasta ahora (resumen; detalle en CHANGELOG)
- Modelo y supuestos: D-01 u_i = a_i·ln(1+x); D-02 f cobertura probabilística; D-03 cupo k=5 y costo ≤ 24 a la vez; D-14 certificados; D-15/D-32 instancia ajustada; D-20 PDF en letX; D-33 manual en LaTeX; D-36 caso promedio bajo el modelo del generador; D-37 voraz de selección en modo `costo` cuesta Θ(min(N,L+1)·N·M); D-38/D-39 macro `\cod` verificada en letX; D-42/D-44 modelos por rol; D-43 interfaz Streamlit.
- Reducción (C-0020): φ total con cuatro casos triviales y caso general G; universo explícito; costo O((n+1)(m+1)).
- Fuerza bruta (C-0020): T_fb ∈ Θ(M·V), V = Σ C(m,r) visitas; exponencial en k.
- Ejemplos del informe (C-0021): `tests/test_ejemplos_informe.py` respalda cada ejemplo y conteo de las secciones 2 y 3; corregida la cota de `prop:casos-voraz`(c) en modo `ambos` (min(k, ⌊L/7⌋)).
- Procedencia (C-0024): `results/caso_entrada_G2_red_15_nodos/` con `procedencia` en `resultado.json` (versión, SHA-256 de la entrada, comando sin rutas absolutas, semilla, modo, política, q) y `LEEME.md` (unidades en segundos, protocolo de cronometraje). Sin fecha en `resultado.json`.
- Experimentos (C-0023) [M] medido: reparto con B creciente, pendiente 0.977 (esperada 0.987); voraz con k creciente, 0.979 (esperada 1); voraz con N creciente, 1.710 en la mitad superior (esperada 2) y sobrecosto Θ(kN) de Python por debajo de N ≈ 1600; E4 razón mínima 0.847458 en 600 instancias, 0 bajo la cota; E5 diferencia máxima con DP 1.421e-14 en 500 instancias. [H] hipótesis de caché en E1a sin comprobar.
- Caso de la profesora: R1=R2 S={N09,N11,N13,N14,N15} f=145.5795, costo 23; Σf=436.7386, Σu=262.7387; razón certificada 0.9578 (cota inferior, depende de la tolerancia del solver).
- Instancia ajustada (`python -m ada_g2 ajustada`): k=2,3,5 → 3/4, 19/27, 2101/3125 (cota alcanzada exactamente).
- Razón mínima medida (C-0008, sin garantía en costo/ambos, R-01): modo k 0.8885; costo 0.8864; ambos 0.8148.
- Análisis por casos (C-0013/C-0014): reparto mejor Θ(N), peor Θ(N+B(1+log N)), espacio Θ(N+J). Voraz de selección: modos k/ambos Θ(kNM) en el peor caso; modo costo Θ(min(N,L+1)·N·M) (D-37); mejor caso del código Θ(NM). Caso promedio bajo el modelo del generador (D-36).
- Commits: C-0001…C-0004 `5054456`; C-0005 `35db17c`; C-0006 `5f98f59`; C-0007 `db0c194`; C-0008 `27b71f4`; C-0009 `4376f41`; C-0010 `730c8fa`; C-0011 `72cca80`; C-0012 `6a25d0f`; C-0013 + C-0014 `586beec`; C-0015 `fec0826`; C-0016 `5beb850`; C-0017 `a3ac204`; C-0018 `0c24517`; C-0019 `01148b6`; C-0020 `f4b2c60`; C-0021 `1313f5e`; C-0022 `dded4fd`; C-0023 `03747a6`; C-0024 `473401e`; C-0025 (wip) `66c7158`; C-0026 (docs) `1ca39e3`; C-0027 (docs) 25b4ce0; C-0028 (docs) 7f42e40; C-0029 (feat): hash en el reporte del scribe.

## Siguiente paso inmediato
**Una acción (implementer, Opus 5.5, H5):** en `src/ada_g2/select.py`, aplicar la regla de D-46 (`alg:va-razon`: solo ganancia > 0; costo 0 primero por mayor ganancia; si no, mayor ganancia/costo; empate por menor índice), quitar el xfail de `tests/test_h5_razon.py` y ejecutar `.venv/Scripts/python.exe -m pytest -q`. R5c queda hecha (C-0029).
**Encargos abiertos (C-0029):** H5 (implementer, Opus 5.5; con la regla de D-46); variante (c) (implementer); R5b (report-writer, en curso: 05 y figuras E1d/E2d/E3b/E3c; falta compilar en letX); E6 (experimenter, ⬜ tras H5); R9 (verifier) sobre 06 y 07; corrección de 03 (Σ_j(1+log h_{t,j}) e I_t ≤ 2k+1 en ambos; la hace el orquestador). Verificación real pendiente: .venv/Scripts/python.exe -m pytest -q (último reportado: 437 passed, 1 xfailed, C-0029).
**R11 (i) H5 (implementer, Opus 5.5):** gravedad ALTA (C-0028). Corregir src/ada_g2/select.py según D-46 y quitar el xfail de tests/test_h5_razon.py. La garantía de la variante (a) para nuestra f en modo costo está en teo:va-garantia (D-47). No empezar sin esa regla.
**Pendiente del usuario:** ninguna acción inmediata. Compilar `informe/main.tex` y `manual/manual_tecnico.tex` en letX solo al final, cuando todo esté terminado (decisión del 2026-12-01).

Orden del plan (`agent/PLAN_REVISION.md` §5, con cambios del 2026-12-01):
1. R5 (experimenter): **hecha (C-0023)**. Queda R5b (report-writer, sección de validación del informe).
2. R6 (theorist con Opus 5.5, en curso): variantes (a), (b) y (c); (ii) de R11 dentro de (a).
3. Sincronización (report-writer, en curso): README, `manual/` e `informe/INFORME.md` según H9 y los criterios del evaluador.
4. R11 (implementer, Opus 5.5, en curso): (i) H5 y verificación ampliada; (iii) procedencia de `results/`, regenerar el caso docente.
5. Verifier: contraejemplos de las variantes; report-writer: R5b (validación experimental con cifras de C-0023).
6. R4 (guía de estudio, report-writer); R9 (revisión adversarial, verifier); R10 (cierre: espejo `INFORME.md`, compilación final en letX por el usuario, etiqueta nueva según D-41).

Cada bloque de cambios: `scribe` registra antes de cerrar el turno (Regla 0).

## Pendiente del usuario
- **(a)** Compilar en letX `informe/main.tex` y `manual/manual_tecnico.tex` (pdfLaTeX, 2 pasadas) **solo al final**, cuando todo esté terminado (decisión del 2026-12-01). Incluye `tab:casosphi` (≈15,4 cm estimado) y fórmulas en display.
- **(b)** Q-02: ¿la profesora acepta trabajo individual y sustentación sin pareja?
- **(c)** Q-01: confirmar con la profesora qué se entrega exactamente.
- **(d)** Q-07: fecha exacta de la entrega final y de la sustentación (default: alrededor del 2026-12-16).
- **(e)** R-03: decidir si mover el repo fuera de OneDrive (advertencias CRLF; `.git` en OneDrive).
- **(f)** Probar el doble clic de `Iniciar_interfaz.bat` y la carga de archivo por el uploader.
- **(g)** Hecho en el PC (2026-12-01, sin efecto en el repo): la carpeta `Claude outputs/` (talleres de otras tareas) se movió fuera del repo a `C:\Users\danna\OneDrive\Documentos\Claude outputs`. Nunca estuvo versionada.

## Bloqueos
- Ninguno duro.
- **H5 pendiente (R11), gravedad ALTA:** con N=15, L=12, modo costo, el mejor-de-tres da f = 4 frente a OPT = 14 (cota 4.4248): incumple la garantía (agent/PLAN_REVISION.md §8). Caso docente no afectado. Código no tocado.
- **Sin verificar / no probado:** demostraciones de 06 y 07 salvo las tres indicadas (R9); prop:vb-umbral; citas \VER de la variante (Khuller–Moss–Naor 1999 original, Sviridenko 2004, Tang et al.); razones mínimas de costo y ambos tras corregir H5; compilación de C-0020 a C-0028 en letX (sin TeX local, D-20); paso 4 de sec:fb; demostraciones de prop:visitas no leídas línea a línea; formulación exacta de Karp 1972 (\VER); valor de la tolerancia HiGHS (\VER en obs:cert-limites); exit 3 de ajustada y de run (salvo test_cli_codigo3.py); instancias aleatorias N>9; hipótesis de caché de E1a; hilos reales de BLAS; E3 solo hasta N = 24; doble clic de Iniciar_interfaz.bat; carga por uploader; informe/secciones/03 con las dos correcciones pendientes (ver Encargos).
- No bloqueante: `io.py` — un id de nodo repetido genera cascada de "arista a nodo inexistente", y ese error enmascara el de peso. Sin asignar.
- Tolerancias del PL en instancias grandes, reducción solo por fuerza bruta en tamaños pequeños, longitud de codificación en bits (solo N, M ≤ 5), certificados con N > 9 y q > 0: no probados.

## Riesgos y citas
- **R-01 — Garantía con cupo + costo a la vez:** sin garantía demostrada por nosotros para la combinación. La cota ½(1−1/e) de Khuller et al. (1999) es para cobertura máxima con presupuesto. Vecinos (comprobados solo en resumen): Leskovec et al. KDD'07; Khuller–Moss–Naor 1999, IPL 70(1):39-45; Sviridenko 2004, ORL 32(1):41-43; Kulik–Shachnai–Tamir, SODA 2009, pp. 545-554; Sarpatwar–Schieber–Shachnai (falta confirmar la revista). Mitigación: certificado a posteriori D-14(b) + razón contra fuerza bruta + familia 0/1. **No afirmar garantía teórica para la combinación** (R11 ii la trata solo para el modo `costo` con nuestra f).
- **R-02 — Saturación:** con K15 y pesos ≥ 0.2, f se satura; la instancia de la profesora no discrimina. Añadir familias sintéticas para 1−1/e (SPEC §6-7). E4 (C-0023) usa familias sintéticas; sigue sin cubrir la saturación del caso de la profesora.
- **R-03 — OneDrive + git:** `.git` con muchos archivos pequeños y `.lock` puede sincronizar mal. Recomendado mover el repo fuera de OneDrive.
- **R-04 — Citas [VERIFICAR]:** Karp 1972; Garey–Johnson 1979 (número del problema Conjunto Dominante); Minoux 1978 (original); revista de Sarpatwar et al.; costo C_PL de HiGHS en el certificado; Khachiyan 1979 (`\VER` en `referencias.tex`); umbral de underflow. Comprobadas a nivel de resumen: Nemhauser–Wolsey–Fisher 1978 (MP 14(1):265-294), Feige 1998 (JACM 45(4):634-652), Fox 1966 (MS 13(3):210-216), Federgruen–Groenevelt 1986 (OR 34(6):909-918).
- **R-05 — Docx vs PDF:** difieren en detalles (semanas, T(N,B)); se usa el PDF. Q-07: `Proyecto_ADAG2.docx` §5 anuncia detalles del informe final que no están en `project-docs/`.
- **R-06 — Cifras PRELIMINARES de la guía de estudio:** la guía §5 (UB(λ*), razón 0.9578, 0.7037/0.67232) sale de un prototipo; R4 las reemplaza con el código final.
- **R-07 — Procedencia de `results/`:** resuelta para el caso docente (C-0024, `procedencia` + `LEEME.md`). `results/experimentos/` declara versión y entorno en `metadatos_seed20261105_v0.1.0.json`. Pendiente: que README, manual e `INFORME.md` describan 11 verificaciones y 5 archivos por caso (R11b).

## NO hacer
- No `git push` sin pedido explícito del usuario (D-18). D-35 (primera entrega), D-40 (`main`) y D-41 (etiqueta) son pedidos puntuales.
- No volver a mover `v0.1-primera-entrega` sin pedido del usuario (D-41). Ahora apunta a `5beb850`.
- No compilar en letX antes del final (decisión del usuario, 2026-12-01).
- No versionar `docs/`; no `--no-verify`; no `reset --hard`, `clean` ni force-push.
- No inventar citas ni números; no hardcodear el caso de la profesora; no reescribir entradas del CHANGELOG.
- No afirmar garantía teórica para cupo + costo a la vez (R-01).
- No presentar cifras de caso promedio fuera del modelo de D-36.
- No hacer `git add -A` ni `git add .`: añadir por nombre. No incluir `informe/secciones/06–08`, `README.md`, `manual/` ni `informe/INFORME.md` hasta que tengan entrada en CHANGELOG.

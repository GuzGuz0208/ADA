# CONTEXT — estado vivo del proyecto

> Reescribir en cada checkpoint (no acumular; ≤ ~150 líneas). Historia detallada: `agent/CHANGELOG.md`.

**Última actualización:** 2026-12-01 13:37 (America/Bogota) · scribe (claude-haiku-5.5) registrando C-0037 (correcciones de R9 en 07 y 08), por orden de Claude Code (claude-opus-5-5). Commits: C-0031 `bea50d1`; C-0032 `3f5aabb`; C-0033 `b9aeae4`; C-0034 `f569b91`; C-0035 `72306d3`; C-0036 `73274e5`; C-0037 hash en el reporte del scribe. Último commit previo al bloque: `bf7bd4c` (añade `agent/PREGUNTAS_SUSTENTACION.md`, preguntas difíciles de R9 con respuestas, insumo de R4).
**Testigo:** Claude Code (orquestador, claude-opus-5-5) con scribe (claude-haiku-5.5). En curso, SIN REVISAR: theorist (Opus 5.5) corrige 01–06, `referencias.tex`, portada de `main.tex` e `INFORME.md`. 07 y 08 ya corregidas (C-0037).
**Cómo retomar si la sesión se cierra:** (1) cuando el theorist termine, revisar 01–06 (`git diff` de 03 primero: observación de hipótesis con c < 0; garantía del modo `costo`), registrar en C-0038; (2) R4 (guía de estudio): incorporar `agent/PREGUNTAS_SUSTENTACION.md` en la guía; (3) orquestador: actualizar la cifra de pruebas (620 passed, C-0035; README y `manual/` dicen 614 passed, 6 xfailed) y la duración (42.74 s); (4) decidir la política por defecto (h); (5) corregir "cuatro archivos" a "cinco" en `ui/README.md` y `ui/envoltura.py`; (6) R10 y compilación final en letX por el usuario (solo al final).
Hora: `python -c "from datetime import datetime; from zoneinfo import ZoneInfo; print(datetime.now(ZoneInfo('America/Bogota')).strftime('%Y-%m-%d %H:%M'))"`. En Git Bash, `TZ=America/Bogota date` devuelve UTC (comprobado 2026-12-01: 18:21 UTC = 13:22 Bogotá): no usarlo.

## Qué es
Proyecto semestral ADA 2026-B (profesora Luz Enith Guerrero). **Grupo 2 · Subproyecto 2 "Reparto de presupuesto y selección de participantes"**: Parte 1 reparto óptimo (voraz por ganancia marginal, exacto, O(N+B log N)); Parte 2 selección de k nodos (NP-difícil por reducción desde Cobertura Máxima; voraz con garantía 1−(1−1/k)^k, ≥ 1−1/e). **Proyecto individual: Juan Esteban Guzmán Henao.** Repo: `C:\Users\danna\OneDrive\Documentos\ADA`, rama `main`, remoto `origin` = https://github.com/GuzGuz0208/ADA.git (sin push sin pedido). Guía de estudio del usuario: https://claude.ai/artifact/1n9ukzYACjPEQGKqmvq8h1 (D-16).
**Primera entrega (2026-11-06): COMPLETA Y EVALUADA.** Etiqueta `v0.1-primera-entrega` → `5beb850` (D-41). Los comentarios del evaluador describen criterios cumplidos. Detalle en `agent/SPEC.md` §1 y §8.
**Fase 4 (2026-11-16 → entrega final): revisión y mejoras.** Plan en `agent/PLAN_REVISION.md`. Presentación final alrededor del 2026-12-16 (Q-07).

## Estado por producto
| Producto | Estado | Dónde |
|---|---|---|
| Informe (formalización, NP-dureza, optimalidad, caso) | 🔄 R9 hecha (C-0036): ninguna demostración principal cae. Hallazgos en 03 (observación de hipótesis) y garantía del modo `costo` (contradicción entre secciones): correcciones de theorist en 01–06 en curso, SIN REVISAR. Portada y `main.tex` con 06–08 (C-0031). **PDF DESACTUALIZADO**: recompilar en letX al final | `informe/main.tex`, `informe/secciones/01…08`, `informe/referencias.tex`, `informe/INFORME.md` |
| Variantes del informe | 🔄 Teoría (a) 06, (b) 07, (c) 08 ✅. Correcciones de R9 en 07 y 08 hechas (C-0037): cor:vb-rotacion nuevo, `teo:vb-uniforme` con S fija, E6 releído; `vc:ce-K2`, `vc:obs-docente`, `vc:obs-tercer` nuevos. Pendiente: 07:222 solo parcial; VC-4 (barrido de γ) no ejecutado. (a) 06 pendiente de correcciones R9 (theorist, en curso, SIN REVISAR). Implementación: H5 ✅ (C-0031, D-46) y variante (c) ✅ | `informe/secciones/06…08`, `src/ada_g2/related*.py`, `src/ada_g2/select.py`, `results/variantes/` |
| Validación experimental (R5b, R5c) | ✅ R5c (C-0029) y R5b (C-0030). Sección 05 con E1d, E2c/E2d, E3b/E3c; 42 filas de tabla corregidas (`\\`, C-0036). R² corregido en `RESUMEN.md` y `notas_interpretacion.md` (C-0032). Sin explicar: salto de E3b | `informe/secciones/05_validacion_experimental.tex`, `results/experimentos/RESUMEN.md`, `experimentos/` |
| Políticas de rondas (E6, T21) | ✅ E6 (C-0032): 85 442 ejecuciones, 0 con ok = False. Ninguna política domina. G: el uniforme gana en F (Holm ≤ 0.0028); en U con T=6 gana el concentrado; T=3 no concluyente. Conjetura "E[D_U] decrece con q": cumple en P, no concluyente con T=3, contradicha con T=6. Lecturas de E6 en 07 corregidas (C-0037: signo negativo en G también con T=3; cambia magnitud y significancia). Política por defecto pendiente (h) | `experimentos/politicas.py`, `results/experimentos/E6_*`, `informe/secciones/07_variante_rondas.tex` |
| Sincronización de documentación (R11b, R12) | ✅ R11b (C-0026). R12 ✅ (C-0034). **Pendiente:** cifra de pruebas (`614 passed, 6 xfailed`, medida antes de la auditoría c) y duración (`duracion_total_s` = 365 s vs "unos dos minutos") | `README.md`, `manual/`, `informe/INFORME.md`, `ui/` |
| Análisis por casos (mejor, peor, promedio) | ✅ teórico (C-0014), revisado con R2 (C-0020), corregido en `prop:casos-voraz`(c) (C-0021) | `informe/secciones/03_optimalidad_y_cota.tex` (`sec:casos`), `tests/test_casos_complejidad.py` |
| Código base y pruebas | ✅ `pytest` **620 passed** (C-0035, orquestador, 42.74 s). H5 corregido (R8, R11 i). Variante (c) implementada (`relacionados`). C-0036 no toca código | `src/ada_g2/`, `tests/` |
| Pruebas independientes (R-V) | ✅ verifier, dos rondas (C-0019, C-0021). Auditoría de la variante c ✅ (C-0035): `tests/test_auditoria_variante_c.py` (84 pruebas) con AUD-01…03 corregidos; reporte del verifier no llegó (sin verificar) | `tests/test_*.py` |
| Interfaz (D-43) | ✅ R7 (C-0019): Streamlit en `ui/`. Sin verificar: doble clic en `.bat`; carga por uploader; "cuatro archivos" en `ui/README.md` y `ui/envoltura.py` (son cinco) | `ui/`, `requirements-ui.txt`, `Iniciar_interfaz.bat` |
| Caso de la profesora | ✅ exit 0, TODO CUMPLE (C-0031: idéntico al versionado). Cifras de la guía §5 PRELIMINARES (R-06) | `results/caso_entrada_G2_red_15_nodos/` |
| Manual técnico | ✅ PDF de primera entrega (C-0016). Pendiente: revisión tras R1–R3 y R12 | `manual/manual_tecnico.tex`, `manual/MANUAL_TECNICO.md` |
| Guía de estudio (sustentación 45 %) | ⬜ R4 = T14: tabla de casos, §8 con rutas reales, quitar PRELIMINAR, e incorporar las "preguntas más duras" de R9 con sus respuestas | Claude Doc (D-16) |
| Memoria compartida, hooks y modelos | ✅ T00; D-42 parcialmente reemplazada por D-44 (`theorist` y sesión principal en Opus 5.5) | `agent/`, `.claude/`, `agent/hooks/` |

## Entorno (comprobado en T00 y C-0006 a C-0035)
- Python 3.12.10; git 2.56. `.venv` con `requirements.txt`, `requirements-dev.txt` y `requirements-ui.txt`; `pip install -e .` (ada_g2 0.1.0).
- Pruebas: `.venv/Scripts/python.exe -m pytest -q` → `620 passed in 42.74s` (C-0035, orquestador). **Con `py` del sistema la recolección falla**: usar el venv. **No correr pytest mientras se miden tiempos** (`python -m experimentos`).
- Experimentos: `.venv/Scripts/python.exe -m experimentos` desde la raíz (opciones en `experimentos/README.md`); semilla 20261105; barrido completo ≈ 114 s. E6 (`experimentos/politicas.py`) ya está en el repo.
- Interfaz (opcional): `Iniciar_interfaz.bat`, o `.venv/Scripts/python.exe -m streamlit run ui/app.py`.
- Lectura de documentos: `python tools/leer_docs.py <archivo> --out <carpeta>` (D-31).
- `core.hooksPath = agent/hooks`; `agent/hooks/pre-commit` exige CHANGELOG si el commit toca fuera de `agent/` y `.claude/`; CHANGELOG solo-añadir.
- Hooks de Claude Code: PostToolUse escribe en `agent/log/auto_changes.log`; Stop (`check_logged.py`) bloquea cambios sin registrar.
- Permisos: `git tag -f` y `git push --force` bloqueados para el agente (D-41).
- pandoc y LaTeX **no** instalados localmente: los PDF se compilan en letX por el usuario (D-20).
- Chequeo estático de tablas LaTeX (C-0036): `grep -n '[^\\]\\\s*$' informe/secciones/05_validacion_experimental.tex` debe dar 0 líneas.
- Modelos (D-42 + D-44): `theorist`, sesión principal e `implementer` Opus 5.5; `verifier`, `experimenter`, `report-writer` Sonnet 5.5; `scribe` Haiku 5.5.

## Hecho hasta ahora (resumen; detalle en CHANGELOG)
- Modelo y supuestos: D-01 u_i = a_i·ln(1+x); D-02 f cobertura probabilística; D-03 cupo k=5 y costo ≤ 24 a la vez; D-14 certificados; D-15/D-32 instancia ajustada; D-20 PDF en letX; D-33 manual en LaTeX; D-36 caso promedio bajo el modelo del generador; D-37 voraz de selección modo `costo` Θ(min(N,L+1)·N·M); D-38/D-39 macro `\cod`; D-43 interfaz Streamlit; D-45 variante (c); D-46 regla corregida del voraz por razón (H5); D-47 versión de Khuller et al. elegida. E6 (C-0032): sin ID nuevo; sin política dominante.
- Reducción (C-0020): φ total con cuatro casos triviales y caso general G; costo O((n+1)(m+1)).
- Fuerza bruta (C-0020): T_fb ∈ Θ(M·V), V = Σ C(m,r); exponencial en k.
- Procedencia (C-0024): `results/caso_entrada_G2_red_15_nodos/` con `procedencia` y `LEEME.md`.
- Experimentos (C-0023, C-0029): reparto con B creciente, pendiente 0.977; voraz con k creciente, 0.979; voraz con N, 1.710 en la mitad superior; E4 razón mínima 0.847458 en 600 instancias; E5 diferencia máxima 1.421e-14 en 500 instancias; E3c pendiente 0.971; E2d pendiente 1.003.
- Caso de la profesora: R1=R2 S={N09,N11,N13,N14,N15} f=145.5795, costo 23; Σf=436.7386, Σu=262.7387; razón certificada 0.9578 (cota inferior, depende de la tolerancia del solver).
- Variante (c) (C-0031): caso aditivo U = 320.6104; caso competencia: heurística 54.6281 en cada ronda = óptimo por enumeración (reparto 6/3/4/6/5).
- Instancia ajustada: k=2,3,5 → 3/4, 19/27, 2101/3125 (cota alcanzada exactamente).
- Razón mínima medida (C-0031, tras H5 sin cambio frente a C-0008): modo k 0.888455; costo 0.886401; ambos 0.814835.
- Análisis por casos (C-0013/C-0014): reparto mejor Θ(N), peor Θ(N+B(1+log N)), espacio Θ(N+J). Voraz de selección: modos k/ambos Θ(kNM) peor caso; modo costo Θ(min(N,L+1)·N·M); mejor caso del código Θ(NM).
- R9 (C-0036): revisión adversarial; ninguna demostración principal cae (16 verificadas, lista en CHANGELOG).
- Commits: C-0001…C-0004 `5054456`; C-0005 `35db17c`; C-0006 `5f98f59`; C-0007 `db0c194`; C-0008 `27b71f4`; C-0009 `4376f41`; C-0010 `730c8fa`; C-0011 `72cca80`; C-0012 `6a25d0f`; C-0013 + C-0014 `586beec`; C-0015 `fec0826`; C-0016 `5beb850`; C-0017 `a3ac204`; C-0018 `0c24517`; C-0019 `01148b6`; C-0020 `f4b2c60`; C-0021 `1313f5e`; C-0022 `dded4fd`; C-0023 `03747a6`; C-0024 `473401e`; C-0025 (wip) `66c7158`; C-0026 `1ca39e3`; C-0027 `25b4ce0`; C-0028 `7f42e40`; C-0029 `c331808`; C-0030 `099e1db`; C-0031 `bea50d1`; C-0032 `3f5aabb`; C-0033 `b9aeae4`; C-0034 `f569b91`; C-0035 `72306d3`; C-0036 `73274e5`; C-0037: hash en el reporte del scribe.

## Siguiente paso inmediato
**Una acción (theorist, Opus 5.5, en curso):** corregir los hallazgos de R9 en `informe/secciones/03_optimalidad_y_cota.tex` (observación de hipótesis: la cota falla con c < 0) y la garantía del modo `costo`. **Acción del orquestador al terminar:** `git diff` de 01–06, `informe/main.tex`, `informe/referencias.tex` e `informe/INFORME.md`, y registrar en C-0038. Después, R4 con `agent/PREGUNTAS_SUSTENTACION.md`.
**Encargos abiertos:** R9 correcciones (theorist, en curso); R12 (cifra de pruebas y duración en README y `manual/`, orquestador); R4 (guía, report-writer, con las preguntas más duras de R9); R10 (cierre) al final.
**Orden del plan (`agent/PLAN_REVISION.md` §5):** R6 (variantes: a, b, c; correcciones de R9 en curso); R12 (cifras pendientes); R9 (correcciones); R4; R10.

Cada bloque de cambios: `scribe` registra antes de cerrar el turno (Regla 0).

## Pendiente del usuario
- **(a)** Compilar en letX `informe/main.tex` y `manual/manual_tecnico.tex` (pdfLaTeX, 2 pasadas) **solo al final**, cuando todo esté terminado (decisión del 2026-12-01).
- **(b)** Q-02: ¿la profesora acepta trabajo individual y sustentación sin pareja?
- **(c)** Q-01: confirmar con la profesora qué se entrega exactamente.
- **(d)** Q-07: fecha exacta de la entrega final y de la sustentación (default: alrededor del 2026-12-16).
- **(e)** R-03: decidir si mover el repo fuera de OneDrive (advertencias CRLF; `.git` en OneDrive).
- **(f)** Probar el doble clic de `Iniciar_interfaz.bat` y la carga de archivo por el uploader.
- **(g)** Hecho en el PC (2026-12-01): la carpeta `Claude outputs/` se movió fuera del repo.
- **(h)** Decidir la política por defecto de las rondas. E6 (C-0032) no da una política dominante; con T=6 el concentrado gana en U. Recomendación del orquestador: mantener `concentrado`.

## Bloqueos
- Ninguno duro.
- **Compilación de 05 (C-0036):** bloqueo por 42 filas con `\` simple corregido; compilación en letX sin verificar.
- **Hallazgos R9 (C-0036):** 07 y 08 corregidos (C-0037, revisados por el orquestador sobre código propio). Pendiente: 03 (observación de hipótesis), garantía del modo `costo` (contradicción entre secciones) y hallazgos medios y bajos de 01–06 (theorist, en curso, SIN REVISAR).
- **Discrepancia en 08:260:** el theorist discrepa del revisor; el texto la explica. Lectura pendiente del orquestador.
- **H5 corregido (C-0031):** cerrado en código y pruebas; documentación al día (R12).
- **Cifra de pruebas y duración:** README, `manual/` y 05 dicen `614 passed, 6 xfailed` y "unos dos minutos"; el run del orquestador (C-0035) da `620 passed` en 42.74 s. Actualizar al cierre (R12).
- **Sin verificar / no probado:** correcciones de R9 (en curso); `prop:vb-umbral` (verificada por R9 sin fallo, pero sin lectura del código); `related.py` línea a línea; citas \VER de la variante (Khuller–Moss–Naor 1999 original, Sviridenko 2004, Tang et al.); razones mínimas tras H5 en otras familias; compilación de C-0020 a C-0036 en letX (sin TeX local, D-20); formulación exacta de Karp 1972 (\VER); tolerancia HiGHS (\VER en obs:cert-limites); exit 3 de ajustada y de run (salvo test_cli_codigo3.py); instancias aleatorias N>9; hipótesis de caché de E1a; hilos reales de BLAS; E3 solo hasta N = 24; doble clic de Iniciar_interfaz.bat; carga por uploader; salto de E3b sin explicar.
- No bloqueante: `io.py` — un id de nodo repetido genera cascada de "arista a nodo inexistente" que enmascara el error de peso. Sin asignar.
- Tolerancias del PL en instancias grandes, reducción solo por fuerza bruta en tamaños pequeños, longitud de codificación en bits (solo N, M ≤ 5), certificados con N > 9 y q > 0: no probados.

## Riesgos y citas
- **R-01 — Garantía con cupo + costo a la vez:** sin garantía demostrada por nosotros para la combinación. La cota ½(1−1/e) de Khuller et al. (1999) es para cobertura máxima con presupuesto. Vecinos (comprobados solo en resumen): Leskovec et al. KDD'07; Khuller–Moss–Naor 1999, IPL 70(1):39-45; Sviridenko 2004, ORL 32(1):41-43; Kulik–Shachnai–Tamir, SODA 2009, pp. 545-554; Sarpatwar–Schieber–Shachnai (falta confirmar la revista). Mitigación: certificado a posteriori D-14(b) + razón contra fuerza bruta + familia 0/1. **No afirmar garantía teórica para la combinación** (R11 ii solo para el modo `costo` con nuestra f).
- **R-02 — Saturación:** con K15 y pesos ≥ 0.2, f se satura; la instancia de la profesora no discrimina. E4 usa familias sintéticas.
- **R-03 — OneDrive + git:** `.git` con muchos archivos pequeños y `.lock` puede sincronizar mal. Recomendado mover el repo fuera de OneDrive.
- **R-04 — Citas [VERIFICAR]:** Karp 1972; Garey–Johnson 1979 (número del problema Conjunto Dominante); Minoux 1978 (original); revista de Sarpatwar et al.; costo C_PL de HiGHS en el certificado; Khachiyan 1979 (`\VER` en `referencias.tex`); umbral de underflow. Comprobadas a nivel de resumen: Nemhauser–Wolsey–Fisher 1978 (MP 14(1):265-294), Feige 1998 (JACM 45(4):634-652), Fox 1966 (MS 13(3):210-216), Federgruen–Groenevelt 1986 (OR 34(6):909-918).
- **R-05 — Docx vs PDF:** difieren en detalles; se usa el PDF. Q-07: `Proyecto_ADAG2.docx` §5 anuncia detalles del informe final que no están en `project-docs/`.
- **R-06 — Cifras PRELIMINARES de la guía de estudio:** la guía §5 sale de un prototipo; R4 las reemplaza con el código final.
- **R-07 — Procedencia de `results/`:** resuelta para el caso docente (C-0024). Pendiente: que README, manual e `INFORME.md` describan 11 verificaciones y 5 archivos por caso, y las carpetas de `results/variantes/` (R12).

## NO hacer
- No `git push` sin pedido explícito del usuario (D-18). D-35, D-40 y D-41 son pedidos puntuales.
- No volver a mover `v0.1-primera-entrega` sin pedido del usuario (D-41). Apunta a `5beb850`.
- No compilar en letX antes del final (decisión del usuario, 2026-12-01).
- No versionar `docs/`; no `--no-verify`; no `reset --hard`, `clean` ni force-push.
- No inventar citas ni números; no hardcodear el caso de la profesora; no reescribir entradas del CHANGELOG.
- No afirmar garantía teórica para cupo + costo a la vez (R-01).
- No presentar cifras de caso promedio fuera del modelo de D-36.
- No hacer `git add -A` ni `git add .`: añadir por nombre.

# CONTEXT — estado vivo del proyecto

> Reescribir en cada checkpoint (no acumular; ≤ ~150 líneas). Historia detallada: `agent/CHANGELOG.md`.

**Última actualización:** 2026-12-01 16:01 (America/Bogota) · scribe (claude-haiku-5.5) registrando C-0042 (informe recompilado por el usuario, fecha de entrega y testigo), por orden de Claude Code (claude-opus-5-5). Commits: C-0031 `bea50d1`; C-0032 `3f5aabb`; C-0033 `b9aeae4`; C-0034 `f569b91`; C-0035 `72306d3`; C-0036 `73274e5`; C-0037 `36a9a47`; C-0038 `ea5efa1`; C-0039 `8557b11`; C-0040 `503eed5`; C-0041 `75eef81`; C-0042 hash en el reporte del scribe.
**Testigo:** Claude Code (sesión nueva, claude-opus-5-5) con scribe (claude-haiku-5.5). Último bloque: C-0042 (commit local; push autorizado por el usuario, D-51, lo hace el orquestador). Nadie trabajando: esperando al usuario.
**Hora:** `python -c "from datetime import datetime; from zoneinfo import ZoneInfo; print(datetime.now(ZoneInfo('America/Bogota')).strftime('%Y-%m-%d %H:%M'))"`. En Git Bash, `TZ=America/Bogota date` devuelve UTC (comprobado 2026-12-01): no usarlo.

## Qué es
Proyecto semestral ADA 2026-B (profesora Luz Enith Guerrero). **Grupo 2 · Subproyecto 2 "Reparto de presupuesto y selección de participantes"**: Parte 1 reparto óptimo (voraz por ganancia marginal, exacto, O(N+B log N)); Parte 2 selección de k nodos (NP-difícil por reducción desde Cobertura Máxima; voraz con garantía 1−(1−1/k)^k, ≥ 1−1/e). **Proyecto individual: Juan Esteban Guzmán Henao.** Repo: `C:\Users\danna\OneDrive\Documentos\ADA`, rama `main`, remoto `origin` = https://github.com/GuzGuz0208/ADA.git (sin push sin pedido).
**Guía de estudio de referencia (D-48): `guia/GUIA_ESTUDIO.md`.** La del Claude Doc (D-16) queda desactualizada hasta que el usuario la sincronice.
**Primera entrega (2026-11-06): COMPLETA Y EVALUADA.** Etiqueta `v0.1-primera-entrega` → `5beb850` (D-41). Detalle en `agent/SPEC.md` §1 y §8.
**Fase 4 (2026-11-16 → entrega final): revisión y mejoras.** Plan en `agent/PLAN_REVISION.md`. Entrega final: martes 2026-12-08 a medianoche (D-50). Sustentación: fecha abierta (Q-07).

## Estado por producto
| Producto | Estado | Dónde |
|---|---|---|
| Informe (formalización, NP-dureza, optimalidad, caso) | ✅ R9 aplicada en 01–08 (C-0037, C-0038); correcciones de letX (C-0040): `[H]` en flotantes, desbordes, avisos, citas sin [VERIFICAR] (D-49). Verificación estática ✅; 196 pruebas de ejemplos y R9 ✅. **PDF recompilado por el usuario en letX (C-0042): 113 págs., 0 [VERIFICAR], 0 “??”; log no recibido** | `informe/main.tex`, `informe/secciones/01…08`, `informe/referencias.tex`, `informe/INFORME.md` |
| Variantes del informe | ✅ Teoría (a) 06, (b) 07, (c) 08 con correcciones R9. Implementación: H5 ✅ (D-46), variante (c) ✅ (D-45). Pendiente menor: 07:222 solo parcial (sin contraejemplo corto); VC-4 (barrido de γ) no ejecutado | `informe/secciones/06…08`, `src/ada_g2/related*.py`, `src/ada_g2/select.py`, `results/variantes/` |
| Validación experimental (R5b, R5c) | ✅ Sección 05 con E1d, E2c/E2d, E3b/E3c; duración real 365 s (162 s sin E6 + 203 s E6). Sin explicar: salto de E3b | `informe/secciones/05_validacion_experimental.tex`, `results/experimentos/RESUMEN.md`, `experimentos/` |
| Políticas de rondas (E6, T21) | ✅ Datos (C-0032): 85 442 ejecuciones, 0 con ok = False. Ninguna política domina; lecturas en 07 corregidas (C-0037). **Política por defecto pendiente (h)** | `experimentos/politicas.py`, `results/experimentos/E6_*`, `informe/secciones/07_variante_rondas.tex` |
| Análisis por casos (mejor, peor, promedio) | ✅ (C-0013, C-0014, C-0020, C-0021) | `informe/secciones/03_optimalidad_y_cota.tex` (`sec:casos`), `tests/test_casos_complejidad.py` |
| Código base y pruebas | ✅ `pytest` **729 passed**, sin xfail (orquestador, C-0039, 48.60 s) | `src/ada_g2/`, `tests/` |
| Pruebas independientes (R-V) | ✅ verifier: dos rondas (C-0019, C-0021); auditoría de la variante c (C-0035, 84 pruebas). R9 automatizada (C-0039): `tests/test_revision_r9.py` (92) y `tests/test_variante_b.py` (17, orquestador) | `tests/test_*.py` |
| Guía de estudio (sustentación 45 %) | ✅ R4 (C-0039): `guia/GUIA_ESTUDIO.md`, secciones 0–12. Leídos por el orquestador: guiones 1 y 2, tabla de cifras, "qué no afirmar". Resto sin lectura línea a línea | `guia/GUIA_ESTUDIO.md` |
| Sincronización de documentación (R11b, R12) | ✅ Cifras de pruebas (729) y duración (365 s) en README, `manual/` e `informe/INFORME.md` (C-0039); lectura de E6 corregida en los espejos | `README.md`, `manual/`, `informe/INFORME.md`, `ui/` |
| Caso de la profesora | ✅ exit 0, TODO CUMPLE (C-0031). Cifras de la guía §5 de la salida del código | `results/caso_entrada_G2_red_15_nodos/` |
| Interfaz (D-43) | ✅ Streamlit en `ui/` (C-0019). Sin verificar: doble clic en `Iniciar_interfaz.bat`; carga por uploader; "cuatro archivos" en `ui/README.md` y `ui/envoltura.py` (son cinco) | `ui/`, `requirements-ui.txt`, `Iniciar_interfaz.bat` |
| Manual técnico | ✅ Contenido al día (C-0039); correcciones de letX (C-0040: portada, tabla de complejidad, cabeceras, cuadros 8 y 16). PDF de 24 págs. anterior a C-0040, desactualizado a propósito; se recompila al final | `manual/manual_tecnico.tex`, `manual/MANUAL_TECNICO.md` |
| Memoria compartida, hooks y modelos | ✅ T00; D-42 parcialmente reemplazada por D-44 (`theorist` y sesión principal en Opus 5.5) | `agent/`, `.claude/`, `agent/hooks/` |
| Cierre (R10) | 🔄 Faltan: retoques del informe (a–d) y de la interfaz y manual (e), recompilación final del usuario (6–7 dic), etiqueta y push solo si se piden (8 dic) | `agent/TASKS.md` R10 |

## Entorno (comprobado en T00 y C-0006 a C-0039)
- Python 3.12.10; git 2.56. `.venv` con `requirements.txt`, `requirements-dev.txt` y `requirements-ui.txt`; `pip install -e .` (ada_g2 0.1.0).
- Pruebas: `.venv/Scripts/python.exe -m pytest -q` → `729 passed in 48.60s` (C-0039, orquestador). **Con `py` del sistema la recolección falla**: usar el venv. **No correr pytest mientras se miden tiempos** (`python -m experimentos`).
- Experimentos: `.venv/Scripts/python.exe -m experimentos` desde la raíz (opciones en `experimentos/README.md`); semilla 20261105; duración total 365 s (E6 incluido).
- Interfaz (opcional): `Iniciar_interfaz.bat`, o `.venv/Scripts/python.exe -m streamlit run ui/app.py`.
- Lectura de documentos: `python tools/leer_docs.py <archivo> --out <carpeta>` (D-31).
- `core.hooksPath = agent/hooks`; `agent/hooks/pre-commit` exige CHANGELOG si el commit toca fuera de `agent/` y `.claude/`; CHANGELOG solo-añadir.
- Hooks de Claude Code: PostToolUse escribe en `agent/log/auto_changes.log`; Stop (`check_logged.py`) bloquea cambios sin registrar.
- Permisos: `git tag -f` y `git push --force` bloqueados para el agente (D-41).
- pandoc y LaTeX **no** instalados localmente: los PDF se compilan en letX por el usuario (D-20).
- Chequeo estático de tablas LaTeX (C-0036): `grep -n '[^\\]\\\s*$' informe/secciones/05_validacion_experimental.tex` debe dar 0 líneas.
- Modelos (D-42 + D-44): `theorist`, sesión principal e `implementer` Opus 5.5; `verifier`, `experimenter`, `report-writer` Sonnet 5.5; `scribe` Haiku 5.5.

## Hecho hasta ahora (resumen; detalle en CHANGELOG)
- Modelo y supuestos: D-01 u_i = a_i·ln(1+x); D-02 f cobertura probabilística; D-03 cupo k=5 y costo ≤ 24 a la vez; D-14 certificados; D-15/D-32 instancia ajustada; D-20 PDF en letX; D-33 manual en LaTeX; D-36 caso promedio bajo el modelo del generador; D-37 voraz de selección modo `costo` Θ(min(N,L+1)·N·M); D-38/D-39 macro `\cod`; D-43 interfaz Streamlit; D-45 variante (c); D-46 regla corregida del voraz por razón (H5); D-47 versión de Khuller et al. elegida; D-48 guía de referencia en `guia/`.
- Reducción (C-0020): φ total con cuatro casos triviales y caso general G; costo O((n+1)(m+1)). Fuerza bruta: T_fb ∈ Θ(M·V), V = Σ C(m,r).
- Caso de la profesora: R1=R2 S={N09,N11,N13,N14,N15} f=145.5795, costo 23; Σf=436.7386, Σu=262.7387; razón certificada 0.9578 (cota inferior, depende de la tolerancia del solver).
- Variante (c): caso aditivo U = 320.6104; caso competencia: heurística = óptimo por enumeración (54.6281).
- Instancia ajustada: k=2,3,5 → 3/4, 19/27, 2101/3125 (cota alcanzada exactamente).
- Razón mínima medida (tras H5): modo k 0.888455; costo 0.886401; ambos 0.814835.
- Experimentos: reparto con B creciente, pendiente 0.977; voraz con k creciente, 0.979; voraz con N, 1.710 en la mitad superior; E4 razón mínima 0.847458 en 600 instancias; E5 diferencia máxima 1.421e-14 en 500 instancias; E3c pendiente 0.971; E2d pendiente 1.003.
- Análisis por casos: reparto mejor Θ(N), peor Θ(N+B(1+log N)), espacio Θ(N+J). Voraz de selección: modos k/ambos Θ(kNM) peor caso; modo costo Θ(min(N,L+1)·N·M); mejor caso del código Θ(NM).
- R9 (C-0036): revisión adversarial; ninguna demostración principal cae (16 verificadas, lista en CHANGELOG).
- Commits: C-0001…C-0004 `5054456`; C-0005 `35db17c`; C-0006 `5f98f59`; C-0007 `db0c194`; C-0008 `27b71f4`; C-0009 `4376f41`; C-0010 `730c8fa`; C-0011 `72cca80`; C-0012 `6a25d0f`; C-0013 + C-0014 `586beec`; C-0015 `fec0826`; C-0016 `5beb850`; C-0017 `a3ac204`; C-0018 `0c24517`; C-0019 `01148b6`; C-0020 `f4b2c60`; C-0021 `1313f5e`; C-0022 `dded4fd`; C-0023 `03747a6`; C-0024 `473401e`; C-0025 `66c7158`; C-0026 `1ca39e3`; C-0027 `25b4ce0`; C-0028 `7f42e40`; C-0029 `c331808`; C-0030 `099e1db`; C-0031 `bea50d1`; C-0032 `3f5aabb`; C-0033 `b9aeae4`; C-0034 `f569b91`; C-0035 `72306d3`; C-0036 `73274e5`; C-0037 `36a9a47`; C-0038 `ea5efa1`; C-0039 `8557b11`; C-0040 hash en el reporte del scribe.

## Siguiente paso inmediato
**Acción 1 (con el usuario, 2–4 dic):** explicar la interfaz `ui/` (`ui/app.py`) y preguntarle qué quiere cambiar antes de tocar nada. Probar: `.venv/Scripts/python.exe -m streamlit run ui/app.py`.
**Acción 2 (retoques del informe; requieren recompilar en letX, en este orden):**
  a. Pies dicen "Cuadro N" y el texto "Tabla N": añadir `es-tabla` a babel en `informe/main.tex` (comprobar el manual).
  b. Huecos grandes por `[H]`: páginas impresas 7, 12, 13, 21, 25, 53 y 110 (peores: 7 y 13).
  c. Jerga interna (verifier, H5, R-01, R-02, T12, C-0008, C-0031, "hallazgo"): proponer al usuario limpiarla.
  d. Cuadro de supuestos (`informe/secciones/01_formalizacion.tex`): el pie lista D-38 a D-44 y D-48; faltan D-49 a D-51.
**Acción 3:** manual: actualizar la sección de la interfaz en `manual/manual_tecnico.tex` y recompilar.
Restricción: no se puede compilar LaTeX localmente; lo hace el usuario en letX (pdfLaTeX, 2 pasadas, con `informe/figuras/`).
**Encargos abiertos:** R10 (🔄, subtareas en `agent/TASKS.md`). Ningún agente en curso.

## Pendiente del usuario
- **(1)** Recompilar en letX el manual y el informe tras los retoques (6–7 dic, plan del usuario).
- **(2)** Probar el doble clic de `Iniciar_interfaz.bat` y la carga de archivo por el uploader.
- **(3)** Confirmar la política por defecto de las rondas (h): recomendación `concentrado` (E6: con T=6 gana en U; no hay política dominante).
- **(4)** Fecha de la sustentación (Q-07). Entrega final fijada: 2026-12-08 a medianoche (D-50).
- **(5)** Revisar las citas [VERIFICAR] (R-04) y los `\VER` de la variante.
- **(6)** Decidir etiqueta de la versión final (D-41) y push (solo si lo pide; D-18).
- **(b)** Q-02: ¿la profesora acepta trabajo individual y sustentación sin pareja?
- **(c)** Q-01: confirmar con la profesora qué se entrega exactamente.
- **(e)** R-03: decidir si mover el repo fuera de OneDrive (advertencias CRLF; `.git` en OneDrive).
- **(g)** Hecho en el PC (2026-12-01): la carpeta `Claude outputs/` se movió fuera del repo.

## Bloqueos
- Ninguno duro.
- **Recompilación en letX:** informe recompilado por el usuario (C-0042, sin log); manual pendiente de recompilar. 05 ya tiene las 42 filas de tabla corregidas (C-0036).
- **Parcial R9:** 07:222 (sin contraejemplo corto al quitar Σ⌈R_i/T_r⌉ ≤ B). Discrepancia de 08:260 explicada en el texto; lectura pendiente del orquestador.
- **Sin verificar / no probado:** `related.py` línea a línea; citas \VER de la variante (Khuller–Moss–Naor 1999 original, Sviridenko 2004, Tang et al.); textos completos de las fuentes nuevas; razones mínimas tras H5 en otras familias; compilación de C-0020 a C-0039 en letX (sin TeX local, D-20); formulación exacta de Karp 1972 (\VER); tolerancia HiGHS (\VER en obs:cert-limites); exit 3 de ajustada y de run (salvo test_cli_codigo3.py); instancias aleatorias N>9; hipótesis de caché de E1a; hilos reales de BLAS; E3 solo hasta N = 24; salto de E3b sin explicar; doble clic de `Iniciar_interfaz.bat`; carga por uploader; `prop:vb-umbral` por enumeración (`tests/test_variante_b.py`), sin lectura del código.
- No bloqueante: `io.py` — un id de nodo repetido genera cascada de "arista a nodo inexistente" que enmascara el error de peso. Sin asignar.
- Tolerancias del PL en instancias grandes, reducción solo por fuerza bruta en tamaños pequeños, longitud de codificación en bits (solo N, M ≤ 5), certificados con N > 9 y q > 0: no probados.

## Riesgos y citas
- **R-01 — Garantía con cupo + costo a la vez:** sin garantía demostrada por nosotros para la combinación. La cota ½(1−1/e) de Khuller et al. (1999) es para cobertura máxima con presupuesto. Vecinos (comprobados solo en resumen): Leskovec et al. KDD'07; Khuller–Moss–Naor 1999, IPL 70(1):39-45; Sviridenko 2004, ORL 32(1):41-43; Kulik–Shachnai–Tamir, SODA 2009, pp. 545-554; Sarpatwar–Schieber–Shachnai (falta confirmar la revista). Mitigación: certificado a posteriori D-14(b) + razón contra fuerza bruta + familia 0/1. **No afirmar garantía teórica para la combinación.**
- **R-02 — Saturación:** con K15 y pesos ≥ 0.2, f se satura; la instancia de la profesora no discrimina. E4 usa familias sintéticas.
- **R-03 — OneDrive + git:** `.git` con muchos archivos pequeños y `.lock` puede sincronizar mal. Recomendado mover el repo fuera de OneDrive.
- **R-04 — Citas [VERIFICAR]:** Karp 1972; Garey–Johnson 1979 (número del problema Conjunto Dominante); Minoux 1978 (original); revista de Sarpatwar et al.; costo C_PL de HiGHS en el certificado; Khachiyan 1979 (`\VER` en `referencias.tex`); umbral de underflow. Comprobadas a nivel de resumen: Nemhauser–Wolsey–Fisher 1978 (MP 14(1):265-294), Feige 1998 (JACM 45(4):634-652), Fox 1966 (MS 13(3):210-216), Federgruen–Groenevelt 1986 (OR 34(6):909-918).
- **R-05 — Docx vs PDF:** difieren en detalles; se usa el PDF. Q-07: `Proyecto_ADAG2.docx` §5 anuncia detalles del informe final que no están en `project-docs/`.
- **R-06 — Cifras de la guía:** las cifras de `guia/GUIA_ESTUDIO.md` deben seguir la salida del código final; si el código cambia, se regeneran.
- **R-07 — Procedencia de `results/`:** resuelta para el caso docente (C-0024). Pendiente: describir las carpetas de `results/variantes/` en README (R12).

## NO hacer
- No `git push` sin pedido explícito del usuario (D-18). D-35, D-40 y D-41 son pedidos puntuales.
- No volver a mover `v0.1-primera-entrega` sin pedido del usuario (D-41). Apunta a `5beb850`.
- No compilar en letX antes del final (decisión del usuario, 2026-12-01).
- No versionar `docs/`; no `--no-verify`; no `reset --hard`, `clean` ni force-push.
- No inventar citas ni números; no hardcodear el caso de la profesora; no reescribir entradas del CHANGELOG.
- No afirmar garantía teórica para cupo + costo a la vez (R-01).
- No presentar cifras de caso promedio fuera del modelo de D-36.
- No hacer `git add -A` ni `git add .`: añadir por nombre.

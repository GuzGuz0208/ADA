# CONTEXT — estado vivo del proyecto

> Reescribir en cada checkpoint (no acumular; ≤ ~150 líneas). Historia detallada: `agent/CHANGELOG.md`.

**Última actualización:** 2026-12-07 03:11 (America/Bogota) · scribe (claude-haiku-5.5) registrando C-0046, por orden de Claude Code (claude-opus-5-5). Commits recientes: C-0043 `6e96ae2`; C-0044 `604a075`; C-0045 y `4f645b0` (docs de agent). Detalle: `git log --oneline`.
**Testigo:** Claude Code (claude-opus-5-5) con scribe (claude-haiku-5.5). Último bloque: C-0046 (README y PDF de letX; sin commit). Commit, etiqueta `v1.0-entrega-final` y push: pedidos por el usuario, pendientes de ejecutar por el orquestador.
**Hora:** `python -c "from datetime import datetime; from zoneinfo import ZoneInfo; print(datetime.now(ZoneInfo('America/Bogota')).strftime('%Y-%m-%d %H:%M'))"`. En Git Bash, `TZ=America/Bogota date` devuelve UTC: no usarlo.

## Qué es
Proyecto semestral ADA 2026-B (profesora Luz Enith Guerrero). **Grupo 2 · Subproyecto 2 "Reparto de presupuesto y selección de participantes"**: Parte 1 reparto óptimo (voraz por ganancia marginal, exacto, O(N+B log N)); Parte 2 selección de k nodos (NP-difícil por reducción desde Cobertura Máxima; voraz con garantía 1−(1−1/k)^k, ≥ 1−1/e). **Proyecto individual: Juan Esteban Guzmán Henao.** Repo: `C:\Users\danna\OneDrive\Documentos\ADA`, rama `main`, remoto `origin` = https://github.com/GuzGuz0208/ADA.git (sin push sin pedido, salvo D-51 ya usado).
**Guía de estudio de referencia (D-48): `guia/GUIA_ESTUDIO.md`.** La del Claude Doc (D-16) queda desactualizada hasta que el usuario la sincronice.
**Primera entrega (2026-11-06): COMPLETA Y EVALUADA.** Etiqueta `v0.1-primera-entrega` → `5beb850` (D-41). Detalle en `agent/SPEC.md` §1 y §8.
**Segunda entrega (G2, datos y guía nuevos de la profesora): código, pruebas, interfaz y preparación de la sustentación listos (C-0043, C-0044); falta compilar y revisar.** Según el monitor (D-55, sin confirmar): entrega antes de las 8 a. m. del 2026-12-07; sustentación 2026-12-07 a las 8 a. m. D-50 dice entrega final 2026-12-08 a medianoche. Guía de la profesora: `project-docs/Guia_Segunda_Entrega_ADAG_2026B_Resumen.pdf` (solo lectura).
**Fase 4 (revisión y entrega final): `agent/PLAN_REVISION.md`.** Entrega final: martes 2026-12-08 a medianoche (D-50); el README (C-0046) dice 2026-12-07 con etiqueta `v1.0-entrega-final` (D-56, sin confirmar). Confirmar la fecha y si la sustentación del 12-07 es la misma que la entrega final (Q-07).
**Entrega de documentos (C-0046):** `informe/informe.pdf` y `manual/manual_tecnico.pdf` recompilados por el usuario en letX tras C-0045 y revisados (página 8 sin blanco; Tabla 28 en §9.4; `dp_separable`; tabla §5.7 del manual). README con enlaces de GitHub a los PDF (válidos tras el push).

## Estado por producto
| Producto | Estado | Dónde |
|---|---|---|
| **Segunda entrega (S2, C-0043, C-0044)** | ✅ Código y pruebas: `segunda.py` (V1–V3), subcomando `segunda`, 11 pruebas. ✅ Interfaz de la segunda entrega (C-0044, verificada en navegador con variante_1: TODO CUMPLE; uploader sin probar). ✅ `preparacion_sustentacion/` (cambios probables ensayados en copia). `pytest` **744 passed** (orquestador, 60.61 s). 🔄 Informe (sección 09, cuadro de supuestos) y manual (8b) sin compilar; guía de sustentación revisada solo en campos | `src/ada_g2/segunda.py`, `src/ada_g2/cli.py`, `tests/test_segunda.py`, `ui/app.py`, `ui/envoltura_segunda.py`, `tests/test_ui_segunda.py`, `preparacion_sustentacion/`, `results/segunda_entrega/`, `casos_control/`, `data-segunda-entrega/`, `guia/GUIA_SUSTENTACION_SEGUNDA.md`, `informe/secciones/09_segunda_entrega.tex` |
| Informe (formalización, NP-dureza, optimalidad, caso) | ✅ R9 aplicada en 01–09; correcciones de letX (C-0040, C-0045). PDF recompilado por el usuario en letX con la 09 y C-0045, revisado (C-0046; `informe.pdf` anterior: 113 págs., sin log). Sin log de compilación del usuario | `informe/main.tex`, `informe/secciones/01…09`, `informe/referencias.tex`, `informe/INFORME.md` |
| Variantes del informe | ✅ Teoría (a) 06, (b) 07, (c) 08 con R9. Implementación: H5 ✅ (D-46), variante (c) ✅ (D-45). Pendiente menor: 07:222 solo parcial; VC-4 (barrido de γ) no ejecutado | `informe/secciones/06…08`, `src/ada_g2/related*.py`, `src/ada_g2/select.py`, `results/variantes/` |
| Validación experimental (R5b, R5c) | ✅ Sección 05 con E1d, E2c/E2d, E3b/E3c; duración real 365 s. Sin explicar: salto de E3b | `informe/secciones/05_validacion_experimental.tex`, `results/experimentos/RESUMEN.md`, `experimentos/` |
| Políticas de rondas (E6, T21) | ✅ 85 442 ejecuciones, 0 con ok = False. Ninguna política domina. **Política por defecto pendiente (h)** | `experimentos/politicas.py`, `results/experimentos/E6_*`, `informe/secciones/07_variante_rondas.tex` |
| Análisis por casos (mejor, peor, promedio) | ✅ | `informe/secciones/03_optimalidad_y_cota.tex` (`sec:casos`), `tests/test_casos_complejidad.py` |
| Código base y pruebas | ✅ `pytest` **740 passed**, sin xfail (orquestador, C-0043) | `src/ada_g2/`, `tests/` |
| Pruebas independientes (R-V) | ✅ verifier (C-0019, C-0021, C-0035). R9 automatizada: `tests/test_revision_r9.py` (92), `tests/test_variante_b.py` (17) | `tests/test_*.py` |
| Guía de estudio primera entrega (sustentación 45 %) | ✅ R4 (C-0039): `guia/GUIA_ESTUDIO.md`, secciones 0–12 | `guia/GUIA_ESTUDIO.md` |
| Sincronización de documentación | ✅ Cifras de la primera entrega en README, `manual/`, `informe/INFORME.md`. Sección 13 (README) y 8b (manual) de la segunda: C-0043, sin compilar | `README.md`, `manual/`, `informe/INFORME.md`, `ui/` |
| Caso de la profesora (G2 primera) | ✅ exit 0, TODO CUMPLE (C-0031). Σf 436.7386, Σu 262.7387 | `results/caso_entrada_G2_red_15_nodos/` |
| Interfaz (D-43) | ✅ Streamlit en `ui/` (C-0019). Sin verificar: doble clic en `Iniciar_interfaz.bat`; carga por uploader; "cuatro archivos" en `ui/README.md` y `ui/envoltura.py` (son cinco). **Pospuesta por la segunda entrega; no tocada** | `ui/`, `requirements-ui.txt`, `Iniciar_interfaz.bat` |
| Manual técnico | ✅ PDF recompilado en letX con la 8b y C-0045 (C-0046, revisado por el usuario). Cifras de pruebas: 729 (manual, 1-dic) frente a 744 (README) | `manual/manual_tecnico.tex`, `manual/MANUAL_TECNICO.md`, `manual/manual_tecnico.pdf` |
| Memoria compartida, hooks y modelos | ✅ T00; D-42 parcialmente reemplazada por D-44 | `agent/`, `.claude/`, `agent/hooks/` |
| Cierre (R10) | 🔄 PDF de informe y manual listos (C-0046). Falta: commit (lo hace el orquestador), etiqueta `v1.0-entrega-final` y push, pedidos por el usuario. Confirmar fecha de entrega (D-50 frente a D-56) | `agent/TASKS.md` R10, S2 |

## Entorno (comprobado en T00 y C-0006 a C-0043)
- Python 3.12.10; git 2.56. `.venv` con `requirements.txt`, `requirements-dev.txt` y `requirements-ui.txt`; `pip install -e .` (ada_g2 0.1.0).
- Pruebas: `.venv/Scripts/python.exe -m pytest -q` → `744 passed in 60.61s` (C-0044, orquestador). **Con `py` del sistema la recolección falla**: usar el venv. **No correr pytest mientras se miden tiempos** (`python -m experimentos`).
- Experimentos: `.venv/Scripts/python.exe -m experimentos` desde la raíz; semilla 20261105; duración total 365 s (E6 incluido). Tiempos de la segunda entrega: `experimentos/segunda_tiempos.py`.
- Segunda entrega: subcomando `segunda`; comandos y mapa del código en `guia/GUIA_SUSTENTACION_SEGUNDA.md` (no inventar la sintaxis: leer la guía).
- Interfaz (opcional): `Iniciar_interfaz.bat`, o `.venv/Scripts/python.exe -m streamlit run ui/app.py`.
- Lectura de documentos: `python tools/leer_docs.py <archivo> --out <carpeta>` (D-31).
- `core.hooksPath = agent/hooks`; `agent/hooks/pre-commit` exige CHANGELOG si el commit toca fuera de `agent/` y `.claude/`; CHANGELOG solo-añadir.
- Hooks de Claude Code: PostToolUse escribe en `agent/log/auto_changes.log`; Stop (`check_logged.py`) bloquea cambios sin registrar.
- Permisos: `git tag -f` y `git push --force` bloqueados para el agente (D-41).
- pandoc y LaTeX **no** instalados localmente: los PDF se compilan en letX por el usuario (D-20).
- Modelos (D-42 + D-44): `theorist`, sesión principal e `implementer` Opus 5.5; `verifier`, `experimenter`, `report-writer` Sonnet 5.5; `scribe` Haiku 5.5.

## Hecho hasta ahora (resumen; detalle en CHANGELOG)
- Modelo y supuestos: D-01 u_i = a_i·ln(1+x); D-02 f cobertura probabilística; D-03 cupo k=5 y costo ≤ 24 a la vez; D-14 certificados; D-15/D-32 instancia ajustada; D-20 PDF en letX; D-33 manual en LaTeX; D-36 caso promedio bajo el modelo del generador; D-38/D-39 macro `\cod`; D-43 interfaz Streamlit; D-45 variante (c); D-46 regla corregida del voraz por razón (H5); D-47 versión de Khuller et al.; D-48 guía de referencia en `guia/`; D-49 citas sin [VERIFICAR]; D-50 entrega final 2026-12-08; D-51 push autorizado.
- Segunda entrega (C-0043): D-52 módulo aparte `segunda.py`; D-53 residuo del redondeo en la última ronda de V2 (S2-1, supuesto nuestro); D-54 costo de la heurística H, T = O(B²N(N+m)).
- Cifras de la segunda entrega (salida del código, C-0043): V1 A = {N01, N08, N05, N02}, f = 12 = óptimo por fuerza bruta; V2 uniforme 344, concentrado 326 (cupos 5,5,5 y 7,5,3); V3 aditivo U = 118 = DP; competencia voraz {N10:2} U = 16, H {N09:2} U = 18 = óptimo; control de la guía voraz (2,0) U = 7, H (0,2) U = 9 = óptimo.
- Reducción (C-0020): φ total con cuatro casos triviales y caso general G; costo O((n+1)(m+1)). Fuerza bruta: T_fb ∈ Θ(M·V), V = Σ C(m,r).
- Caso de la profesora (primera): R1=R2 S={N09,N11,N13,N14,N15} f=145.5795, costo 23; razón certificada 0.9578 (cota inferior, depende de la tolerancia del solver).
- Instancia ajustada: k=2,3,5 → 3/4, 19/27, 2101/3125 (cota alcanzada exactamente).
- Razón mínima medida (tras H5): modo k 0.888455; costo 0.886401; ambos 0.814835.
- Experimentos: reparto con B creciente, pendiente 0.977; voraz con k creciente, 0.979; E4 razón mínima 0.847458 en 600 instancias; E5 diferencia máxima 1.421e-14 en 500 instancias.
- Análisis por casos: reparto mejor Θ(N), peor Θ(N+B(1+log N)), espacio Θ(N+J). Voraz de selección: modos k/ambos Θ(kNM) peor caso; modo costo Θ(min(N,L+1)·N·M).
- Commits: detalle en `agent/CHANGELOG.md` (C-0001 a C-0042 con hash) y `git log --oneline`.

## Siguiente paso inmediato
**Acción 1 (orquestador, pedida por el usuario en C-0046):** `git add README.md informe/informe.pdf manual/manual_tecnico.pdf agent/CHANGELOG.md agent/CONTEXT.md agent/TASKS.md agent/DECISIONS.md` (por nombre; sin `.playwright-mcp/` ni `results/sustentacion/`), commit en español, `git tag v1.0-entrega-final`, `git push origin main v1.0-entrega-final`. Antes del push, confirmar la fecha de D-56 (README 12-07) frente a D-50 (12-08); si el usuario mantiene D-50, corregir la fila "Entrega final" del README en el mismo commit.
Después (no bloquean la entrega): probar una vez la carga de un JSON por el uploader (`.venv/Scripts/python.exe -m streamlit run ui/app.py`); revisar `preparacion_sustentacion/00_LEEME.md`; confirmar que 09 usa el T de D-54; alinear a 729 o 744 las cifras de pruebas del manual.
**Encargos abiertos:** S2 y R10 (🔄, `agent/TASKS.md`). Ningún agente en curso.
Restricción: no se puede compilar LaTeX localmente; lo hace el usuario en letX.

## Pendiente del usuario
- **(1)** Hecho (C-0046): PDF de informe y manual recompilados en letX y revisados.
- **(2)** Revisar la guía de sustentación de la segunda entrega y `preparacion_sustentacion/`.
- **(3)** Probar el doble clic de `Iniciar_interfaz.bat`, `correr_caso.bat` y la carga de archivo por el uploader.
- **(8)** Confirmar fechas del monitor (D-55: entrega y sustentación 12-07 8 a. m.) frente a D-50 (12-08 medianoche).
- **(9)** Co-Authored-By: C-0045 lleva Opus 5.5 (orden del orquestador); el sistema pedía Haiku 5.5 (C-0044). Confirmar cuál se quiere en commits futuros.
- **(4)** Confirmar la política por defecto de las rondas (h): recomendación `concentrado` (E6: con T=6 gana en U).
- **(5)** Confirmar fechas: sustentación 2026-12-07 8 a. m. y si coincide con la entrega final (D-50, 2026-12-08); Q-07.
- **(6)** Revisar las citas (R-04) y los `\VER` de la variante.
- **(7)** Pedido por el usuario (C-0046): commit, etiqueta `v1.0-entrega-final` y push a origin. Confirmar la fecha de entrega (D-56 frente a D-50).
- **(10)** README (C-0046) quitó la línea "Pendiente de confirmar por el integrante: que el repositorio sea accesible para la profesora". Confirmar si el repo es público (Q-02 dice que sí).
- **(b)** Q-02: ¿la profesora acepta trabajo individual y sustentación sin pareja?
- **(c)** Q-01: confirmar con la profesora qué se entrega exactamente.
- **(e)** R-03: decidir si mover el repo fuera de OneDrive (advertencias CRLF; `.git` en OneDrive).

## Bloqueos
- Ninguno duro.
- **Sin verificar (C-0046):** los PDF no se abrieron en el escriba; los enlaces de GitHub del README solo resuelven tras el push. El commit lo bloquearía el pre-commit solo si faltara CHANGELOG (está añadido).
- **Sin verificar (interfaz segunda, C-0044):** carga por uploader; doble clic de `correr_caso.bat` y `correr_todo.bat` (el orquestador dice que `correr_caso.bat` se probó con ambos formatos).
- **Artefactos locales, no versionados:** `.playwright-mcp/`, `results/sustentacion/`.
- **Sin verificar (segunda entrega, C-0043):** compilación en letX de la 09 y de la 8b; contenido de la guía de sustentación (no leído por el scribe); `tiempos.csv` y `RESUMEN.md` no releídos; si 09 usa el T de D-54 (§8 usa Θ(n²)).
- **Parcial R9:** 07:222 (sin contraejemplo corto). Discrepancia de 08:260 explicada en el texto.
- **Sin verificar / no probado (primera entrega):** `related.py` línea a línea; citas `\VER` de la variante; compilación en letX de C-0020 a C-0042 (sin log de la compilación de C-0042); instancias aleatorias N>9; hipótesis de caché de E1a; hilos reales de BLAS; salto de E3b sin explicar; doble clic de `Iniciar_interfaz.bat`; carga por uploader.
- Nota: el "contraejemplo (A1,B1)" de una conversación con el monitor es del G1; no aplica a G2.
- No bloqueante: `io.py` — un id de nodo repetido genera cascada de "arista a nodo inexistente" que enmascara el error de peso. Sin asignar.

## Riesgos y citas
- **R-01 — Garantía con cupo + costo a la vez:** sin garantía demostrada por nosotros para la combinación. Vecinos (comprobados solo en resumen): Leskovec et al. KDD'07; Khuller–Moss–Naor 1999, IPL 70(1):39-45; Sviridenko 2004, ORL 32(1):41-43; Kulik–Shachnai–Tamir, SODA 2009; Sarpatwar–Schieber–Shachnai (falta confirmar la revista). Demostrado: el mejor-de-tres no tiene garantía constante en `ambos` (`ce:va-ambos`). Mitigación: certificado a posteriori D-14(b) + razón contra fuerza bruta. **No afirmar garantía teórica para la combinación.**
- **R-02 — Saturación:** con K15 y pesos ≥ 0.2, f se satura; la instancia de la profesora no discrimina. E4 usa familias sintéticas.
- **R-03 — OneDrive + git:** `.git` con muchos archivos pequeños y `.lock` puede sincronizar mal. Recomendado mover el repo fuera de OneDrive.
- **R-04 — Citas [VERIFICAR]:** ya no quedan en `informe/` ni `manual/` (D-49). Pendiente de confirmar fuente completa: Karp 1972 (\VER); Garey–Johnson 1979; Minoux 1978; revista de Sarpatwar et al.; Khachiyan 1979 (`\VER` en `referencias.tex`); tolerancia HiGHS (\VER).
- **R-05 — Docx vs PDF:** difieren en detalles; se usa el PDF. Q-07: `Proyecto_ADAG2.docx` §5 anuncia detalles del informe final que no están en `project-docs/`.
- **R-06 — Cifras de las guías de estudio:** deben seguir la salida del código final; si el código cambia, se regeneran.
- **R-07 — Procedencia de `results/`:** resuelta para el caso docente (C-0024). `results/segunda_entrega/` descrita en C-0043.

## NO hacer
- No `git push` sin pedido explícito del usuario (D-18). D-35, D-40, D-41 y D-51 son pedidos puntuales ya usados.
- No volver a mover `v0.1-primera-entrega` sin pedido del usuario (D-41). Apunta a `5beb850`.
- No compilar en letX por cuenta propia (el usuario compila).
- No versionar `docs/`; no `--no-verify`; no `reset --hard`, `clean` ni force-push.
- No inventar citas ni números; no hardcodear el caso de la profesora; no reescribir entradas del CHANGELOG.
- No afirmar garantía teórica para cupo + costo a la vez (R-01).
- No hacer `git add -A` ni `git add .`: añadir por nombre.
- No editar `project-docs/` (solo lectura).

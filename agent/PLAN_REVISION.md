# PLAN_REVISION — auditoría de punta a punta y plan de corrección

> Aprobado por el usuario el 2026-11-16. Autor: orquestador (Claude Code, claude-fable-5-2).
> Meta del usuario: pulir la solución, poder sustentarla sin notas, y que todo lo que se afirma sea válido matemáticamente y esté fundamentado en los documentos de `project-docs/`.
> Plazo: la presentación final es aproximadamente el 2026-12-16 (el usuario dijo "aún tengo un mes"; la fecha exacta no está en `project-docs/`). No hay afán: se prioriza el rigor sobre la velocidad.
> Este archivo es el plan; el avance real se lleva en `agent/TASKS.md` y `agent/CHANGELOG.md`.

## 1. Qué se comprobó y cómo

**Ejecutado el 2026-11-16 (sin modificar el repo; salidas en una carpeta temporal):**
- `.venv/Scripts/python.exe -m pytest -q` → 273 passed (20.45 s).
- `python -m ada_g2 run --input project-docs/entrada_G2_red_15_nodos.json` en modo `ambos` y en modo `k`: exit 0, TODO CUMPLE. El `resultado.json` nuevo es idéntico al versionado en `results/caso_entrada_G2_red_15_nodos/`.
- Todas las cifras de `informe/secciones/04_caso_profesora.tex` coinciden con esa salida (rondas, traza, verificación, certificados, exacto 3 893 de 4 944, modo `k`: óptimo 145.9072 y razón 0.99775) y con `tiempo.csv`.
- `python -m ada_g2 ajustada` → 3/4, 19/27, 2101/3125.
- Razones mínimas 0.8885 / 0.8864 / 0.8148 reproducidas con `pytest -s tests/test_seleccion.py -k razon_y_certificado`.
- Líneas de código citadas en el informe: correctas en `select.py`, `allocate.py`, `exact.py` y `heapq.py` de Python 3.12.10; desfasadas en `rounds.py` (hallazgo H6).
- Caso borde del voraz por razón con costos 0 (hallazgo H5).

**Solo leído (no ejecutado):** las demostraciones (optimalidad por intercambio, 1−1/e, contraejemplos, casos mejor/peor/promedio) se sostienen. No se abrió la guía de estudio (Claude Doc, D-16). No se auditó línea a línea `informe/INFORME.md` ni el manual. No se compiló LaTeX (D-20).

## 2. Hallazgos (texto frente a código)

| ID | Dónde | Qué afirma el texto | Qué hace el código / qué falta | Gravedad |
|---|---|---|---|---|
| H1 | `informe/secciones/02_np_dureza.tex:11`, `:28`, `:47`, `:179` | Cobertura Máxima admite k ≥ 0; Sel-Dec exige N ≥ 2, M ≥ 1, 1 ≤ k < N; el caso general es "k < n" | Con k = 0 o universo vacío, φ produce algo que no es instancia de Sel-Dec. Lo mismo en el refuerzo. Ninguna prueba lo cubre | Media |
| H2 | `informe/secciones/03_optimalidad_y_cota.tex:186`, `:275` | Costo de la fuerza bruta en un párrafo y una proposición | Falta pseudocódigo con firma, costeo línea a línea y recurrencia (enunciado §1.2; T10 abierta) | Media |
| H3 | `informe/secciones/04_caso_profesora.tex:118` | Los certificados prueban la optimalidad "sin conocer el óptimo" | `src/ada_g2/certificates.py` los calcula bien, pero el informe no enuncia ni demuestra la dualidad débil ni la cota a posteriori | Media |
| H4 | `informe/secciones/03_optimalidad_y_cota.tex:369` | El voraz "hace exactamente k pasos" | `src/ada_g2/select.py:86` para antes si la ganancia es ≤ 0. La cota sigue valiendo, pero el texto no lo dice | Baja |
| H5 | `informe/secciones/03_optimalidad_y_cota.tex:269`, D-29 | El voraz por razón sale solo si nadie cabe o la ganancia es ≤ 0 | `src/ada_g2/select.py:83` da puntaje ∞ a todo costo 0 y puede cortar con candidatos útiles. Ejecutado (W con w_12 = 1, a = (5,4,3), c = (0,0,1)): razón devuelve f = 9, ganancia f = 12; el mejor-de-3 lo tapa | Baja |
| H6 | `informe/secciones/03_optimalidad_y_cota.tex:237`, `:288` | `rounds.py` l. 128 y l. 117 | Son las líneas 129 y 118 | Baja |
| H7 | `informe/secciones/01_formalizacion.tex:125`, `:139` | Con q = 0 los candidatos son todos | `src/ada_g2/rounds.py:118` excluye también los nodos agotados (D-21). La tabla de supuestos omite D-21, D-22, D-23, D-27, D-28, D-29 | Baja |
| H8 | `informe/secciones/02_np_dureza.tex:37`, `:198` | Longitud en bits acotada; todos los números acotados por max(n, m) | Falta acotar la suma de M racionales; t no está acotado sin el preproceso t > m | Baja |
| H9 | `README.md:150`, `manual/manual_tecnico.tex:133`, `:503`, `manual/MANUAL_TECNICO.md:33`, `:214` | 240 pruebas | Son 273 | Baja |

## 3. Lo que falta respecto al enunciado y las guías

- **T13 (validación experimental, 10 %):** no existe ni script, ni `results/experimentos/`, ni sección en el informe. El enunciado (§1.2 y §5.1) exige ≥ 5 tamaños, gráfica de tiempo contra n y contraste con T(n).
- **T14 (guía de estudio, sustentación 45 %):** pendiente. Las cifras marcadas PRELIMINAR (0.9578, 0.7037, 0.67232) coinciden con el código final.
- **T10:** costeo de la fuerza bruta (H2). **T11:** water-filling sigue en esbozo.
- **Variante (a), costos:** el modo `costo` ya implementa el mejor-de-3 y su T(n) (D-37). Falta enunciar la garantía con la cita correcta: Khuller et al. (1999) la prueban para cobertura con presupuesto, no para nuestra f (R-01).
- **Variante (b), rondas con fallas:** el código ya tiene `--q` y `--politica`. Falta derivar el costo contra la fórmula del enunciado, O(T·(N·k·τ + N + B log N)), y comparar las dos políticas con ≥ 100 semillas.
- **Variante (c), nodos relacionados:** nada hecho (caso aditivo: teorema; caso competencia: contraejemplo y heurística con su T).
- **Entrega final:** `Proyecto_ADAG2.docx` §5 dice que los detalles del informe "se darán más adelante"; no hay guía de entrega final en `project-docs/`. Si llega, manda sobre este plan.
- **Sin probar:** exit 3 del CLI; instancias aleatorias con N > 9; cascada de errores de `io.py` con id repetido.

## 4. Interfaz (decisión D-43)

**Streamlit**, en `ui/`, con lanzador de doble clic. La interfaz guarda el JSON subido en una carpeta temporal, llama en el mismo proceso a `ada_g2.cli.main(["run", ...])` y muestra los cuatro archivos que el CLI escribe. Así la interfaz es igual al CLI por construcción y no toca `src/ada_g2/`. Dependencia opcional en `requirements-ui.txt`. Plan B si la profesora no puede instalar nada: informe HTML estático (W4).

## 5. Plan por prioridad

Modelos (D-42): Fable 5.2 solo para demostraciones y revisión; Opus 5.5 para implementar; Sonnet 5.5 para interfaz, pruebas, experimentos y redacción; Haiku 5.5 para el registro. `scribe` registra tras cada bloque (Regla 0).

| Paso | Tarea | Subagente · modelo · esfuerzo | Criterio de cierre |
|---|---|---|---|
| 0 | Fijar modelos en `.claude/agents/` y `agent/ROLES.md` | orquestador | Frontmatter cambiado; D-42 |
| 1 | Corregir la reducción (H1, H8) | `theorist` · Fable · alto | φ total; prueba nueva del `verifier` (Sonnet, alto) con k = 0, m = 0, t > m, k ≥ n |
| 2 | T10: pseudocódigo, costeo y recurrencia de la fuerza bruta (H2) | `theorist` · Fable · alto | Sumatorias iguales al contador `visitados` (prueba del `verifier`) |
| 3 | Proposiciones de los certificados (H3) y H4, H6, H7 | `theorist` · Fable · alto | Sección 3 con las dos proposiciones; 04 las referencia |
| 4 | T14: guía de estudio con guion de la reducción y del T(n) | `report-writer` · Sonnet · medio | Sin cifras PRELIMINAR; mapa del código real |
| 5 | T13: experimentos E1–E5, CSV y PNG, sección nueva del informe | `experimenter` · Sonnet · medio | ≥ 5 tamaños, pendiente log-log, cociente tiempo/T(n) |
| 6 | Variantes: (c), luego (a) y (b) | `theorist` · Fable · alto; `implementer` · Opus · medio; `experimenter` · Sonnet | Contraejemplo verificado por fuerza bruta; gráfica de políticas |
| 7 | Interfaz (en paralelo desde el paso 1) | `implementer` con Sonnet · medio | Interfaz = CLI en el caso de la profesora |
| 8 | T11 (water-filling) y H5 (con prueba; el caso de la profesora no cambia) | `theorist` · Fable · alto; `implementer` · Opus · bajo | Todas las pruebas pasan |
| 9 | Revisión adversarial de las secciones 2 y 3 en contexto nuevo | `theorist` · Fable · muy alto | Reporta, no arregla |
| 10 | Cierre: H9, espejo `INFORME.md`, PDF en letX, consistencia, etiqueta | `report-writer` y `verifier` · Sonnet | Sin push salvo pedido del usuario |

## 6. Anexo: especificación matemática de las correcciones (para `theorist` y `verifier`)

**A. φ total (H1, H8).** Sea X = (U = [m], S_1..S_n, k, t) con n, m, k ≥ 0 y t entero. Casos triviales, decididos en O(nm), que devuelven la instancia fija positiva Y_0 o negativa N_0 de Sel-Dec:
1. t ≤ 0 → positiva (I = ∅).
2. si no, k = 0 → negativa. 3. si no, m = 0 → negativa. 4. si no, t > m → negativa.
5. si no, k ≥ n → positiva si y solo si |S_1 ∪ … ∪ S_n| ≥ t.
6. Caso general: 1 ≤ k < n (luego n ≥ 2), m ≥ 1, 1 ≤ t ≤ m. La construcción actual da una instancia válida de Sel-Dec, y todos sus números quedan acotados por max(n, m), que es lo que necesita la dureza en sentido fuerte.
Pertenencia a NP: cada término a_j(1 − Π(1 − w_ij)) ocupa O((|A|+1)ℓ) bits y la suma de M términos tiene denominador de a lo sumo M(|A|+1)ℓ bits: polinomial.

**B. Conteo de la fuerza bruta (H2).** Sin poda por costo, con n candidatos restantes y k cupos: V(n, 0) = 1; V(n, k) = 1 + Σ_{p=1..n} V(n − p, k − 1). Por inducción y la identidad Σ_{p=1..n} C(n − p, r) = C(n, r + 1): V(n, k) = Σ_{r=0..min(k,n)} C(n, r). Costo: Θ(M) por visita más Θ(1) por iteración podada.

**C. Certificados (H3).**
- Dualidad débil: para todo λ ≥ 0 y todo reparto factible x, U(x) ≤ U(x) + λ(B − Σx_i) = λB + Σ_i [u_i(x_i) − λx_i] ≤ UB(λ). Brecha 0: la secuencia de ganancias extraídas por el voraz es no creciente; con λ = última ganancia, cada x_i maximiza u_i(z) − λz en [0, r_i] (unidades tomadas con g ≥ λ, no tomadas con g ≤ λ), y Σx_i = B. Si los topes se agotan antes de B: λ = 0 y u creciente. Si B = 0: λ = máx g_i(0).
- Cota a posteriori: para todo S y todo T factible, f(T) ≤ f(S ∪ T) ≤ f(S) + Σ_{e ∈ T∖S} Δ(e | S), y el vector indicador de T∖S es factible para el programa lineal. La cota depende de la tolerancia numérica del solver; hay que decirlo.

**D. Parada temprana (H4).** Si en el paso t + 1 la mayor ganancia es ≤ 0, de los pasos (1)–(2) de la prueba de NWF sale OPT ≤ f(S_t): el voraz ya es óptimo y la cota vale.

## 7. Reglas que siguen vigentes
No inventar enunciado; citas no verificadas con `\VER` / `[VERIFICAR]`; todo número sale de código ejecutado; no cambiar la lógica de `src/ada_g2/` para correr otro caso; sin `git push` salvo pedido; sin garantía teórica para cupo + costo (R-01).

## 8. Correcciones posteriores al plan

**H5 sube de gravedad Baja a ALTA (2026-12-01, C-0028).** El plan lo calificó Baja por error. Comprobado por el orquestador con el código actual: N=15, L=12, modo `costo`, el mejor-de-tres da f = 4 frente a OPT = 14; la cota ½(1−1/e)·14 ≈ 4.4248 se incumple. El caso docente no se afecta (costos de 2 a 7), pero el esquema admite costo 0. La corrección es la regla de D-46 (voraz por razón corregido) y la garantía de D-47, ambas en `informe/secciones/06_variante_costos.tex`. La tabla de hallazgos de arriba no se edita.

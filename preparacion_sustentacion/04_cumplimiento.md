# Cumplimiento de las dos guías (estado del 6 dic, noche)

## Guía de la primera entrega

Entregada y evaluada el 2026-11-06 (etiqueta `v0.1-primera-entrega`). Después se mejoró sin cambiar sus resultados:
- Formalización, NP-dureza (reducción desde Cobertura Máxima), optimalidad del voraz de reparto, T(n) línea a línea, cota 1 − 1/e, caso de la profesora: informe, secciones 1 a 5.
- Caso de la profesora: `python -m ada_g2 run --input project-docs/entrada_G2_red_15_nodos.json --out results/` → TODO CUMPLE, Σf = 436.7386, Σu = 262.7387 (comprobado de nuevo hoy).
- Variantes (a), (b) y (c) con el modelo ln: informe, secciones 6 a 8.

## Guía de la segunda entrega (G2 · Red)

| Requisito de la guía | ¿Cumple? | Evidencia |
|---|---|---|
| Informe: una sección por pieza con tamaño de entrada, T(n), garantía o contraejemplo y medición | ✅ | `informe/secciones/09_segunda_entrega.tex` (§9.1 a §9.4) |
| Repositorio: la solución base sigue corriendo | ✅ | mismas cifras; 740 pruebas + 4 de la interfaz pasan |
| Dependencias | ✅ | `requirements.txt`, `requirements-ui.txt`, `pyproject.toml` (sin dependencias nuevas) |
| README con el comando de cada caso de control | ✅ | `README.md` §13 |
| Manual técnico actualizado en los formatos y módulos nuevos | ✅ en el texto | `manual/MANUAL_TECNICO.md` §8b y `manual/manual_tecnico.tex` (sec:segunda). **Falta recompilar el PDF** |
| Evidencia: resultado, tiempo y traza de cada caso, con semilla fija | ✅ | `results/segunda_entrega/segunda_*/` (resultado.json, traza.md, tiempo.csv, log.txt) |
| Tiempo de cada pieza en ≥ 5 tamaños, contrastado con T(n) | ✅ | `results/segunda_entrega/experimentos/` (pendientes 1.93 / 1.00 / 1.00 / 2.06 frente a 2 / 1 / 1 / 2) |
| V1: mejor entre el voraz utilidad/costo y el mejor nodo, garantía ½(1 − 1/e) (KMN 1999) | ✅ | `segunda.py::variante_1`; prueba de la garantía frente a fuerza bruta en 150 instancias |
| V2: uniforme ⌊B/T⌋ frente a concentrado ∝ T − t + 1, con arrastre; O(T(Nkτ + N + B log N)) | ✅ | `segunda.py::cupos_por_ronda`, `variante_2`; informe §9.2 |
| V3 aditivo: demostrar que el voraz sigue siendo óptimo | ✅ | informe §9.3 y teorema `vc:teo-aditivo` (§8); comprobado frente a programación dinámica |
| V3 competencia: control con voraz (2, 0) = 7 y óptimo (0, 2) = 9; la heurística llega a 9 | ✅ | `casos_control/g2_control_competencia.json` → voraz 7, H 9 |
| Controles: el desempate no se cambió para forzar el número | ✅ | desempate único del módulo: mayor valor y luego menor índice |
| Consistencia: informe, repositorio, manual y evidencias de la misma versión | ⚠️ | **solo falta recompilar en letX** informe y manual, y luego subir (push) |

## Lo que pidió el monitor por WhatsApp

| Pedido | Dónde |
|---|---|
| La solución de las 3 variantes | `src/ada_g2/segunda.py` |
| Código documentado | comentarios en cada función de `segunda.py` (qué hace, Pre/Pos, T(n)) y mapa al inicio del archivo |
| Historial de ejecución con los datos de prueba | `results/segunda_entrega/segunda_variante_1..3/log.txt` y `traza.md` |
| README | `README.md` §13 |

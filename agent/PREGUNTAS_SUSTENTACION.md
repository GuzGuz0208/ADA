# Preguntas difíciles para la sustentación (insumo de la guía de estudio, R4)

> Origen: revisión adversarial R9 del 2026-12-01 (dos `theorist`, Opus, contexto nuevo), registrada en C-0036.
> Las etiquetas (`teo:equiv`, etc.) son las del LaTeX de `informe/secciones/`. Los números de línea cambian con cada edición: busca por etiqueta.
> Todas las respuestas ya están escritas en el informe (comprobado el 2026-12-01 contra las etiquetas citadas en cada una).

## Reducción y NP-dureza (sección 2)

1. **"Su JSON es un grafo completo con pesos en (0,1) y su reducción produce pesos 0/1. ¿Quién dice que su instancia es difícil?"**
   - La reducción prueba la dureza del **esquema**, no de la instancia de 15 nodos (que es finita y se resuelve exactamente). `prop:refuerzo` llega a la subfamilia simétrica 0/1 con w_ii = 1; la observación siguiente aclara el alcance, y `prop:refuerzo-json` prueba la dureza para grafo completo con pesos en (0,1).
   - `prop:refuerzo-json` usa una perturbación de ψ: fuera de la diagonal 1 → 1−δ y 0 → δ, con δ = 1/(4n'²(n+1)), y umbral t − 1/(2(n+1)). Como |Π − Π'| ≤ Σ|w − w'| y a ≤ 1, f cambia a lo sumo n'²δ = 1/(4(n+1)), y f es múltiplo de 1/(n+1) (en el texto, N en lugar de n').
2. **"φ decide algunas instancias ella misma. ¿No está resolviendo el problema NP-difícil?"**
   - No: solo decide casos triviales (T1–T4) con comparaciones y una unión, en O((n+1)(m+1)); el caso general 1 ≤ k < n, 1 ≤ t ≤ m se transforma, no se decide. Ver `tab:casosphi` y `teo:equiv`.
3. **"¿Por qué exige universo explícito?"**
   - Si U se diera solo por el número m en binario, la tabla n × m podría ser exponencial en la longitud de la entrada y la reducción no sería polinomial. Ver el párrafo de codificación junto a `def:cobmax`.
4. **"El enunciado dice 'k subconjuntos' y ustedes usan |I| ≤ k."**
   - Dan la misma respuesta si k ≤ n (se rellena con conjuntos y la cobertura no baja); con k > n la lectura "exactamente k" responde no, y la reducción vale anteponiendo ese caso. Ver `obs:lecturask` y `obs:exactared`.

## Algoritmos exactos y T(n) (sección 3)

5. **"¿Por qué el exacto cuesta Θ(M·Σ_{r≤k} C(N,r)) y no C(N,k)? ¿Y por qué Θ y no solo O?"**
   - El DFS visita cada prefijo una vez (`teo:fb-correcto`), así que pasa también por los subconjuntos de tamaño menor que k. La recurrencia V(m,q) = 1 + Σ_t V(m−t, q−1) se resuelve con la identidad de Pascal (`lem:hockey`, `prop:visitas`). Cota inferior: la línea 13 se ejecuta (V−1)·M veces, más el caso V = 1 (`teo:tfb`). Relación con C(N,k) y por qué es exponencial: `obs:fb-exp`.
6. **"¿Es pseudo-polinomial el problema o el algoritmo?"**
   - El algoritmo: su costo es lineal en el valor de B y exponencial en su número de bits. El informe no afirma nada sobre la dureza del reparto en bits. Si existe un exacto polinomial en log B, el informe no lo afirma y no lo usa.
7. **"¿En qué paso exacto se rompe la prueba de 1 − 1/e cuando hay costos?"**
   - En el paso (3) de `teo:nwf`: "cada o_m era candidato". Con costos, o_m puede no caber y entonces no compite con el elegido. Contraejemplo para el mismo voraz por ganancia: `ce:va-ganancia`. El informe dice qué pasa al fallar cada hipótesis en `obs:nwf-hipotesis`.
8. **"¿Qué pasa si f(∅) ≠ 0?"**
   - Si f(∅) = c > 0, la cota sigue valiendo para f: f(S_k) ≥ β·OPT + (1−β)·c ≥ β·OPT. Si c < 0, falla: la cobertura del contraejemplo de la sección 3 menos 6 da voraz −1 frente a OPT 0. (Está en `obs:nwf-hipotesis`.)

## Variante (a): costos (sección 6)

9. **"¿Por qué vale ½(1−1/e) si el algoritmo salta nodos que no caben? ¿Es suya la prueba? ¿Por qué no vale en `ambos`?"**
   - Saltar no estropea la cota porque el conjunto final contiene el prefijo G_l (`lem:va-prefijo`) y f es monótona. El primer elemento que no cabe tiene costo ≤ L, así que lo cubre el mejor nodo individual (`teo:va-garantia`, pasos 6 y 7).
   - La prueba está escrita por nosotros; el método es el de Khuller et al. para cobertura. El voraz modificado y una constante mejor (≈0.357) se atribuyen a Wolsey (1982), según Tang et al. (2021); no leímos el original de Wolsey. Leskovec et al. 2007 (Teorema 3, leído) ya enuncian la cota ½(1−1/e) para el mejor de los dos voraces (`cor:va-dos`): la prueba la escribimos nosotros, el resultado ya se conocía.
   - En `ambos` el cupo corta antes de recorrer G_l; `ce:va-ambos` da razón → 0.
10. **"¿Por qué no implementaron la enumeración parcial con 1 − 1/e?"**
    - Cuesta Θ(N⁵M) en el peor caso (`prop:va-enum`) frente a Θ(min(N, L+1)·N·M); el enunciado pide implementar una de las dos y derivar su T(n).

## Variante (b): rondas con fallas (sección 7)

11. **"Su teorema dice que `uniforme` es óptima y su experimento con q = 0 y T = 6 dice que pierde por más de 100. ¿Cuál está mal?"**
    - Ninguno. `teo:vb-uniforme` compara solo planes con la misma selección S. Con T = 6, k = 5 y R_i ≤ 24 sus hipótesis se cumplen (Σ⌈R_i/6⌉ ≤ 20 ≤ 30), y D_U < 0 obliga, por el contrarrecíproco de la parte (b) de `cor:vb-rotacion`, a que `concentrado` rote participantes. `uniforme` gasta exactamente Σ_S R_i (unos 87.5) y `concentrado` cerca de 177. Ver `cor:vb-rotacion`.
12. **"Con las selecciones fijas, ¿el problema conjunto de las T rondas es NP-difícil?"**
    - No: es un flujo bipartito rondas–nodos con capacidades B y R_i y utilidades cóncavas separables (flujo de costo convexo). El informe lo menciona pero no lo estudia por esa vía (no demuestra, no implementa ni afirma tiempo); no afirmar que existan algoritmos exactos. Lo difícil del proceso real es que la selección depende del reparto y, con q > 0, la incertidumbre.
13. **"¿Las fallas abaratan el algoritmo?"**
    - No necesariamente: I_t y J_t pueden subir o bajar (si falla el mejor nodo, otro recibe más unidades). Las cotas de `prop:vb-costo` valen para toda realización porque I_t ≤ 2k+1 y J_t ≤ B. (Ver `obs:vb-costo`.)

## Variante (c): nodos relacionados (sección 8)

14. **"Mi grafo es completo. ¿Falla el voraz ahí, y qué tan bien queda su heurística en mi JSON?"**
    - Sí falla: K₂ con a = (10, 9), r = (1, 5), B = 5, γ = 1. El voraz real da (1, 4) con U = 12.974; el óptimo es (0, 5) con 9 ln 6 = 16.126. La búsqueda local lo corrige. Ver `vc:ce-K2`.
    - En el JSON (γ = 0.5): el reparto de la Parte 1 da 53.357 y H da 54.628, que es el óptimo (comprobado por enumeración y por la DP de grafo completo); ρ = 0.5167, razón certificada 0.6168, razón real 1.0.
    - El óptimo en grafo completo lo da la DP O(nB³) (`vc:obs-enum`). El contraejemplo está en `vc:ce-K2` y las cifras del JSON, en `vc:obs-docente`.
15. **"Explique la reducción desde Clique: ¿por qué el complemento, por qué t = k, dónde usa γ > 0 y r = 1?"**
    - Un clique de F es un conjunto independiente en el complemento, así que e(X) = 0. Con t = k = B: k ≤ |X| − (2γ/k)·e(X) ≤ |X| ≤ k, todo igualdad, y γ > 0 fuerza e(X) = 0. r = 1 convierte repartos en conjuntos. Como B = k ≤ n, la dureza persiste con B pequeño. Ver `vc:prop-np`.
16. **"Con γ = 1 y B = 30 su garantía es 1/30. ¿Eso es una garantía? ¿Es ajustada? ¿Se mejora fácil?"**
    - Es ajustada para x^A (`vc:obs-ajustada`). Para H no se sabe: con γ = 1 y B = 3 la peor razón está entre 1/3 y 20/27. Por eso se reporta la razón certificada U/OPT_0.
    - Un tercer arranque "todo a un solo nodo" daría garantía max{ρ, 1/n}. No implementado; está demostrado en `vc:obs-tercer`.

# Informe técnico — ADA 2026-B — Subproyecto 2 (espejo Markdown de `informe/main.tex`)

> Espejo de lectura del LaTeX (`main.tex` + `secciones/01…08` + `referencias.tex`; `main.tex` incluirá las secciones 6 a 8 al aceptarlas). **Si difieren, manda el LaTeX.** Este espejo resume: las demostraciones completas (todos los pasos) están en el PDF (`informe/informe.pdf`, que se recompila en letX a partir de `main.tex`). Aquí los resultados se citan **por nombre** y no por número, porque la numeración la asigna LaTeX al compilar y cambió con la reescritura de las secciones 2 y 3.
> Universidad de Caldas · Análisis y Diseño de Algoritmos 2026-B · Profesora Luz Enith Guerrero · Subproyecto 2 — Reparto de presupuesto y selección de participantes · Integrante: Juan Esteban Guzmán Henao · Repositorio: https://github.com/GuzGuz0208/ADA · Versión: entrega final (Manizales, diciembre de 2026; sin etiqueta todavía). La primera entrega es la etiqueta `v0.1-primera-entrega` (6 de noviembre de 2026).
> Estado de este espejo: sincronizado con `secciones/01` a `08` (la Sección 5 es la validación experimental; las Secciones 6, 7 y 8 son las variantes del enunciado, resumidas aquí). Las secciones 2, 3 y 6 a 8 pasaron una revisión adversarial independiente (2026-12-01). El experimento de políticas de la variante (b) (E6) está resumido en la Sección 7 y sus datos en `results/experimentos/`.

**Convenciones.** "Demostrado por nosotros" = prueba completa en el informe; "citado" = tomado de la bibliografía. Cada cita dice qué se leyó y qué se cita a través de otra fuente. Las cifras del caso de la profesora vienen de `results/caso_entrada_G2_red_15_nodos/` (semilla 20261105) y la Sección 4 cita el archivo de origen de cada una; ninguna se escribió a mano. D-xx = decisiones de `agent/DECISIONS.md`. $\mathbb N=\{0,1,\dots\}$, $[n]=\{1,\dots,n\}$, $\ln$ natural, $\log$ en base 2 en los costos. El símbolo ■ marca el fin de una demostración.

---

## 1. Formalización del problema

### 1.1 Contexto general
Una red de $N$ nodos entrena colaborativamente un modelo durante $T$ rondas sin compartir datos crudos; cada actualización lleva ruido calibrado (más ruido = más protección, menos utilidad). Cada nodo tiene un presupuesto total de "ruido tolerable" para todo el proyecto. En cada ronda se decide (a) **qué nodos participan** (Parte 2) y (b) **cuánto presupuesto recibe cada uno** (Parte 1). Se resuelven en cadena por ronda: primero $S_t$, luego el reparto sobre $S_t$ (Figura 3.1 del enunciado; D-08). Cada parte es un problema distinto, con su propio tamaño de entrada, y se formaliza por separado.

### 1.2 Datos comunes y esquema
JSON con: `parametros` ($N$, $T$, $k$, $B$, $L$), `nodos` ($a_i>0$ = `coeficiente_utilidad`, $R_i$ = `presupuesto_total_nodo`, $c_i$ = `costo_participacion`), `grafo` (aristas $\{u,v\}$ con `peso_influencia` $w_{uv}\in[0,1]$). La profesora puede ejecutar **otros** JSON con este esquema: nada se fija en el código. Instancia de la profesora: $N=15$, $T=3$, $k=5$, $B=30$, $L=24$, $105=\binom{15}{2}$ aristas (cada par una vez). Resultados: Sección 4 (producidos por el código con la semilla 20261105).
Lo que el enunciado **no** fija: forma de $u_i$, de $f$, y $q$ → D-01, D-02, D-07. La función adoptada se **declara** como elección de modelado; no se presenta como fórmula oficial.

### 1.3 Parte 1 — Reparto óptimo del presupuesto
**Decisión:** cuántas unidades enteras de presupuesto recibe cada participante.

**Utilidad (D-01):** $u_i(x)=a_i\ln(1+x)$, $x\in\mathbb N$, $a_i>0$. Ganancia marginal
$$g_i(x)=u_i(x+1)-u_i(x)=a_i\ln\frac{x+2}{x+1}=a_i\ln\Bigl(1+\frac1{x+1}\Bigr).$$

**Lema ($u_i$ creciente y cóncava; demostrado por nosotros).** Si $a_i>0$: $g_i(x)>0$ y $g_i$ estrictamente decreciente; $u_i(0)=0$.
*Demostración.* (1) $z(x)=1/(x+1)\in(0,1]$ es estrictamente decreciente. (2) $\ln(1+z)$ es estrictamente creciente y vale 0 en $z=0$, luego $\ln(1+z(x))>0$ y decrece en $x$. (3) Multiplicar por $a_i>0$ conserva signo y orden. (4) $g>0$ ⇒ creciente; $g$ decreciente = concavidad discreta del enunciado; $u_i(0)=a_i\ln1=0$. ■
*Observación.* Si $a_i=0$, $g\equiv0$ y el teorema de optimalidad sigue valiendo (ver "dónde se usa cada hipótesis" en 3.1); si $a_i<0$ el programa rechaza la entrada.

**Definición (Reparto).**
- **Entrada:** conjunto $S$ de $N$ participantes (en la cadena $S=S_t$, $N=|S_t|\le k$); $a_i>0$; topes $r_i\in\mathbb N$ (D-06: $r_i=R_i$ en la ronda 1; $r_i=R_i-\sum_{s<t}x_{i,s}$ en la ronda $t$); $B\in\mathbb N$.
- **Salida:** $x\in\mathbb N^{N}$.
- **Restricciones:** $\sum_i x_i\le B$, $0\le x_i\le r_i$.
- **Objetivo:** maximizar $U(x)=\sum_i u_i(x_i)$.

*Relación con la Def. 3.2.1 del enunciado:* no trae topes; con $r_i\ge B$ se recupera exactamente. Se añaden porque el JSON trae `presupuesto_total_nodo`, total para las $T$ rondas; en la instancia de la profesora sí llegan a ser activos: en la ronda 3 los topes restantes (4, 8, 8, 4, 6) coinciden con el reparto y suman $B=30$ (Sección 4, tabla de resultado por ronda; origen: `results/caso_entrada_G2_red_15_nodos/resultado.json`).

**Tamaño de la entrada: $(N,B)$.** $N$ = nodos a repartir (números leídos, tamaño del montículo); $B$ = unidades a repartir (decisiones unitarias del voraz). No se reduce a una variable porque el costo es $O(N+B\log N)$. En bits la entrada mide $\Theta(N\beta+\log B)$; un costo lineal en $B$ es **pseudo-polinomial** (polinomial en el valor, exponencial en la longitud: $B=2^{\log B}$), como la mochila 0/1 por PD.

**Supuestos:** unidades enteras (D-13); utilidad separable (el grafo es variante P2); aritmética real de costo unitario incl. $\ln$ (modelo de cómputo D-26; en el código `float64`, tolerancia $10^{-9}$ en pruebas, D-13); desempate por menor índice (D-12).
**Alcance:** voraz exacto (algoritmo *Reparto*), teorema de optimalidad, costo; sin fuerza bruta ni metaheurísticas (la PD exacta solo se usa en pruebas); caso continuo como observación (*water-filling*, en 3.1).

### 1.4 Parte 2 — Selección de participantes
**Decisión:** qué subconjunto participa, con aportes que se **solapan**.

**Utilidad conjunta (D-02).** Familia general: $N$ candidatos, $M$ objetivos con $a_j\ge0$, $W\in[0,1]^{N\times M}$:
$$f(S)=\sum_{j=1}^M a_j\Bigl[1-\prod_{i\in S}(1-w_{ij})\Bigr],\qquad f(\emptyset)=0.$$
$w_{ij}$ = probabilidad (independiente) de que $i$ cubra al objetivo $j$; $f$ = peso esperado cubierto. **En el JSON:** $M=N$, $a_j$ = `coeficiente_utilidad`, $w_{ij}=w_{ji}$ = `peso_influencia` (D-10), $w_{ii}=1$, pares ausentes $w=0$.

**Ganancia marginal.** Con $R_j(S)=\prod_{l\in S}(1-w_{lj})\in[0,1]$ y $i\notin S$:
$$\Delta(i\mid S)=f(S\cup\{i\})-f(S)=\sum_j a_j\,w_{ij}\,R_j(S).\tag{1}$$
**Cuidado:** (1) solo vale para $i\notin S$ (si $i\in S$, $\Delta=0$ pero la fórmula da $\sum_j a_jw_{ij}(1-w_{ij})\prod_{l\in S\setminus\{i\}}(1-w_{lj})\neq0$ en general). El código debe excluir a los ya elegidos.

**Lema (propiedades de $f$; demostrado por nosotros).** Si $a_j\ge0$ y $w_{ij}\in[0,1]$: (i) $f(\emptyset)=0$; (ii) monótona; (iii) submodular: $S\subseteq T$, $i\notin T$ ⇒ $\Delta(i\mid S)\ge\Delta(i\mid T)$.
*Demostración.* (1) Producto vacío = 1 ⇒ cada término es 0. (2) En (1) todos los factores son $\ge0$ ⇒ $\Delta\ge0$; agregando $T\setminus S$ uno a uno, $f$ no baja. (3) $R_j(T)=R_j(S)\prod_{l\in T\setminus S}(1-w_{lj})\le R_j(S)$ (producto extra en $[0,1]$, $R_j(S)\ge0$); multiplicar por $a_jw_{ij}\ge0$ y sumar, usando (1) (válida porque $i\notin T\supseteq S$). ■
*Observación.* Si $w_{ij}>1$ o $a_j<0$ se pierden (ii)/(iii): el programa valida ambas.

**Definición (Selección).**
- **Entrada:** $N$, $M$ (=N en el JSON), $a\in\mathbb R_{\ge0}^M$, $W\in[0,1]^{N\times M}$, $1\le k<N$, $c_i\in\mathbb N$, $L\in\mathbb N$.
- **Salida:** $S\subseteq V$.
- **Restricciones (D-03):** modo `k`: $|S|\le k$; modo `costo`: $\sum_{i\in S}c_i\le L$; modo `ambos` (base): las dos.
- **Objetivo:** maximizar $f(S)$.

*"Tamaño $k$" frente a "a lo sumo $k$":* en el modo `k` tienen el mismo óptimo (completar hasta $k$ no baja $f$ por monotonía; posible porque $k<N$). Con costos **no** son equivalentes (completar puede violar $L$); se usa "a lo sumo" (D-27).

**Tamaño: $(N,k)$, además $M$ y $L$.** $N$ candidatos; $k$ = pasos del voraz y $\binom Nk$ de la fuerza bruta; $M$ = costo $\tau$ de una ganancia marginal; $L$ en modos con costo. En el JSON $M=N$. Leer $W$ ya cuesta $\Theta(NM)$.

**$\tau$.** Manteniendo $R_j$ (inicio 1; tras elegir $i$: $R_j\leftarrow R_j(1-w_{ij})$, $O(M)$), (1) da $\tau=\Theta(M)$ y el voraz cuesta $\Theta(kNM)$ = $\Theta(kN^2)$ con $M=N$. Evaluar $f$ desde cero ($O(|S|M)$) daría $O(Nk^2M)$.

**Supuestos:** grafo no dirigido (D-10, Q-04); influencias independientes (D-02); $q=0$ en el caso de la profesora (D-07); desempate por menor índice (D-12). **Candidatos de la ronda (D-21):** en la ronda $t$ son los nodos que cumplen dos condiciones: les queda presupuesto al empezar la ronda ($r_i>0$; un nodo agotado no puede recibir más, así que no se selecciona) y no fallaron en esa ronda. Con $q=0$ nadie falla y los candidatos son exactamente los nodos no agotados (`rounds.py`, l. 154); solo si además ninguno está agotado son todos. Si quedan $k$ candidatos o menos, la definición se aplica con el conjunto de candidatos y sin exigir $k<N$; el voraz sigue funcionando y, en el modo `k`, conserva su garantía (observación de parada temprana, en 3.5).
**Alcance:** NP-difícil (Sección 2). Modo `k`: voraz con garantía $1-1/e$ (Sección 3.5). Modos `costo` y `ambos`: mejor de tres candidatos factibles (voraz por ganancia, voraz por razón ganancia/costo, mejor nodo individual). Garantía: `costo`, ½(1−1/e) (`teo:va-garantia`, Sección 6); `ambos`, **demostrado que no hay garantía constante** (`ce:va-ambos`), solo $f\ge\mathrm{OPT}/k$ (`prop:va-unok`). Razón contra el exacto en instancias pequeñas: con $N=15$, $k=5$ hay a lo sumo $\sum_{r=0}^{5}\binom{15}{r}=4\,944$ subconjuntos de tamaño $\le5$, contando el vacío; en el caso de la profesora, $f(S)/f(S^\ast)=1.0000$ en el modo `ambos`, con 3 893 subconjuntos factibles visitados, también contando el vacío (origen: `resultado.json`, `comparacion_exacto`; Sección 4).

### 1.5 Supuestos de modelado (tabla)
No se listan las decisiones que solo fijan formato, herramientas, verificación, análisis de costo o entrega (D-09, D-14 a D-20, D-24, D-25, D-30 a D-35, D-38 a D-44 y D-48); la validez de los certificados de D-14 se demuestra en 3.6.

| ID | Supuesto | Dónde |
|---|---|---|
| D-01 | $u_i(x)=a_i\ln(1+x)$, $a_i$ = `coeficiente_utilidad` | Parte 1, lema de concavidad |
| D-02 | $f$ de cobertura probabilística, $w_{ii}=1$, familia $N\times M$ | Parte 2, lema de $f$, reducción |
| D-03 | Base con cupo **y** costo; modos `k`, `costo` por bandera | Definición de Selección |
| D-04 | Alcance por prioridades (P0→P1→P2): solución base, rigor y variantes; se entregan las tres | Toda la entrega |
| D-05 | Python ≥3.10; numpy, scipy, matplotlib; pytest + hypothesis | Implementación |
| D-06 | Topes $r_i=R_i-$ gastado en rondas previas | Definición de Reparto |
| D-07 | $q=0$ en el caso de la profesora; barrido de $q$ como extra | Rondas |
| D-08 | Cadena Parte 2 → Parte 1 por ronda | Contexto |
| D-10 | Grafo no dirigido y simétrico | $W$ |
| D-11 | `perf_counter`, mediana de ≥5, semilla 20261105 | Validación |
| D-12 | Desempate por menor índice | Ambos voraces |
| D-13 | $\ln$ natural, enteros, `float64` con tolerancia $10^{-9}$ en pruebas | Ambas |
| D-21 | Nodo con tope restante 0 deja de ser candidato; el criterio de selección no cambia entre rondas | Candidatos de cada ronda |
| D-22 | Política de gasto: `concentrado` (tope = restante; la del caso) o `uniforme` (tope = ⌈restante/(T−t+1)⌉) | Topes del reparto en rondas |
| D-23 | Empates: entre heurísticas gana la primera en el orden ganancia, razón, nodo individual; en el exacto, el primer conjunto del recorrido con mejora $>10^{-12}$ | Selección; correctitud de la fuerza bruta |
| D-26 | Modelo de cómputo: aritmética real de costo unitario (incl. $\ln$); racionales solo para la pertenencia a NP | Costeos de $T(n)$; Sección 2 |
| D-27 | El cupo es una desigualdad, $\lvert S\rvert\le k$; con costos las dos lecturas no equivalen | Definición de Selección |
| D-28 | Si los topes se agotan antes que $B$, el reparto para tras $J=\min(B,\sum_ir_i)$ unidades; no es un error | Teorema de optimalidad |
| D-29 | Voraz con costos: elige el mejor candidato **que cabe** (salta los que no caben); para si ninguno cabe, si $\lvert S\rvert=k$ o si la mayor ganancia es $\le0$ | Modos `costo` y `ambos` |
| D-36 | Caso promedio bajo un modelo declarado: la distribución del generador (pesos en $[0.1,0.9]$, $a_i\ge5$); toda cifra promedio se etiqueta con ese modelo | 3.4 |
| D-37 | Voraz en modo `costo`: $k_{\max}=\lvert\text{candidatos}\rvert$, luego cuesta $\Theta(\min(N,L+1)NM)$ si todo $c_i\ge1$ | 3.4 |
| D-45 | Variante (c): vecinos = pares con $w_{ij}>0$; $h(x)=\ln(1+x)$ y $\gamma=0.5$ por defecto; se cuenta la utilidad de los participantes (VC-1 a VC-6) | Sección 8 |
| D-46 | Voraz por razón: solo compiten candidatos con ganancia $>0$; primero los de costo $0$ | Sección 6 |
| D-47 | Variante (a): mejor entre el voraz por razón y el mejor nodo individual | Sección 6 |

**Cubre este informe:** formalización, NP-dureza de la Parte 2, optimalidad del voraz de la Parte 1, cota $1-1/e$ aplicada a nuestra $f$, ejecución de la base sobre el caso de la profesora (Sección 4). **Validación experimental:** Sección 5. **Variantes** (costos de participación con Khuller et al. 1999, $T$ rondas con fallas, nodos relacionados): Secciones 6, 7 y 8. Los supuestos propios de la variante (c), VC-1 a VC-6, están en la Sección 8; están registrados como D-45 en `agent/DECISIONS.md`.

---

## 2. NP-dureza de la selección de participantes

**Plan:** (1) problema de origen, Cobertura Máxima, con su dominio exacto (incluidos los valores degenerados); (2) versión de decisión Sel-Dec y pertenencia a NP; (3) transformación $\varphi$ **definida para toda instancia** y su costo; (4) $\varphi$ siempre entrega una instancia válida y las respuestas coinciden en **ambos** sentidos; (5) ejemplo; (6) refuerzo para la subfamilia del JSON; (7) conclusión.

### 2.1 Problema de origen
**CobMax-Dec.** Instancia: $n,m\ge0$; $U=[m]$ (si $m=0$, $U=\emptyset$); $S_1..S_n\subseteq U$; enteros $k\ge0$ y $t$ (de cualquier signo). ¿Existe $I\subseteq[n]$, $|I|\le k$, $|\bigcup_{i\in I}S_i|\ge t$? Se abrevia $\mathrm{cob}(I)=|\bigcup_{i\in I}S_i|$ (y $\mathrm{cob}(\emptyset)=0$).
**CobConj-Dec.** $U$, $S_1..S_n$, $k\ge0$: ¿existe $I$, $|I|\le k$, $\bigcup_{i\in I}S_i=U$?

**Codificación y longitud.** El universo se entrega **explícitamente** (la lista de sus $m$ elementos); cada $S_i$ es una lista sin repeticiones (posiblemente vacía); $k$ y $t$ en binario. Entonces $|X|\ge n+m$. Importa: si el universo se diera solo como el número $m$ en binario, una tabla de $n\times m$ entradas sería exponencial en la longitud de la entrada; con universo explícito, todo costo polinomial en $n$ y $m$ es polinomial en $|X|$.

**Por qué se admiten los valores degenerados.** Una reducción debe estar definida para **todas** las instancias del problema de origen. En vez de excluir $n=0$, $m=0$, $k=0$, $t\le0$, $k\ge n$ o $t>m$ (lo que obligaría a justificar de nuevo la dureza del problema recortado), se admiten y la transformación los resuelve uno por uno.

**Dos hechos sobre la cobertura (demostrados en una línea).** (C1) monotonía: $I\subseteq J\Rightarrow\mathrm{cob}(I)\le\mathrm{cob}(J)$. (C2) $0\le\mathrm{cob}(I)\le m$.

**"Exactamente $k$" frente a "a lo sumo $k$" (observación).** El enunciado (Prop. 3.3.1) pregunta por "$k$ subconjuntos"; aquí se usa $|I|\le k$. Con $k\le n$ las dos lecturas dan la misma respuesta (si $|I|<k\le n$, se completa con otros índices y, por C1, la cobertura no baja). Solo difieren si $k>n$ (no hay $k$ subconjuntos distintos). Se adopta "a lo sumo" porque se conecta directamente con Cobertura de Conjuntos; otra observación muestra que toda la reducción vale igual con la lectura "exactamente $k$" (basta anteponer un caso T0: si $k>n$, devolver $N_0$).

**Lema (CobMax-Dec es NP-completo; dureza citada, reducción demostrada por nosotros).** (1) En NP: certificado $I$, $O(n\log n)$ bits; la unión se calcula con $m$ banderas en $O(m+\sum_{i\in I}|S_i|)\subseteq O(m+nm)$, polinomial en $|X|$ por el universo explícito. (2) NP-difícil: CobConj-Dec es NP-completo, uno de los 21 problemas de Karp 1972 (*Set Covering*) y el enunciado lo usa como conocido (Prop. 4.3.1). **Citado, no demostrado por nosotros.** Karp 1972, p. 94 (leído en copia del original): *Set Covering* es el problema 6 (dada una familia finita de conjuntos y un entero positivo $k$, ¿hay una subfamilia con $\le k$ conjuntos y la misma unión?); es el caso particular $U=\bigcup_iS_i$, $k\ge1$. (3) $(U,\{S_i\},k)\mapsto(U,\{S_i\},k,t=m)$ en tiempo lineal. (4) Como toda unión está en $U$ y $|U|=m$: $\mathrm{cob}(I)\ge m\iff\bigcup_{i\in I}S_i=U$; cada $I$ es testigo en un problema sii lo es en el otro. ■

### 2.2 Sel-Dec y pertenencia a NP
**Sel-Dec.** Instancia: $N\ge2$, $M\ge1$, $a_j\ge0$ racionales, $W\in([0,1]\cap\mathbb Q)^{N\times M}$, $1\le k<N$, $t$ racional. ¿Existe $A\subseteq[N]$, $|A|\le k$, $f(A)\ge t$? (Versión de decisión del modo `k`; la condición $N\ge2$ se sigue de $1\le k<N$; datos racionales para que la entrada tenga longitud finita en bits; el JSON trae decimales finitos.)

**Proposición (Sel-Dec ∈ NP; demostrado por nosotros).** (1) Certificado: $A$, $O(N\log N)$ bits. (2) El verificador comprueba $|A|\le k$ en $O(N)$ y calcula $f(A)$ con aritmética racional exacta en $O(NM)$ operaciones. (3) **Cota de bits** (el punto delicado): sea $\ell$ la mayor longitud en bits entre numeradores y denominadores de los datos y $r=|A|\ge1$. Un factor $1-w_{ij}$ tiene numerador y denominador $<2^\ell$; el producto de $r$ factores, denominador $Q_j<2^{r\ell}$; un término $a_j(1-P_j)$, denominador $D_j<2^{(r+1)\ell}$ y numerador $<2^{(r+1)\ell}$; la **suma de los $M$ términos** tiene denominador común $D=\prod_jD_j<2^{M(r+1)\ell}$ y numerador $<M\cdot2^{M(r+1)\ell}$. La longitud crece como **suma** (lineal en $M$), no exponencialmente. Como la instancia $Y$ tiene al menos $NM$ bits y $\ell\le|Y|$ (longitud de la instancia), todo número intermedio ocupa $O(|Y|^2)$ bits. (4) Son $O(NM)$ operaciones sobre enteros de $O(|Y|^2)$ bits; la comparación final con $t=t_1/t_2$ ($t_2>0$) se hace sin dividir ($\text{num}\cdot t_2\ge t_1\cdot D$). (5) El verificador acepta $A$ sii es testigo. ■

### 2.3 Transformación $\varphi$ y su costo
**Por qué hay casos triviales.** Sel-Dec exige $N\ge2$, $M\ge1$, $1\le k<N$ (Def. 3.3.1 del enunciado), pero CobMax-Dec admite $k=0$, $k\ge n$, universo vacío y umbrales fuera de $1..m$. Copiar $k$ y $m$ tal cual produciría algo que no es instancia de Sel-Dec. Por eso $\varphi$ decide primero, en tiempo polinomial, esas instancias y devuelve una de dos instancias **fijas** de Sel-Dec:
- $Y_0$ (**positiva**): $N=2$, $M=1$, $a_1=1$, $w_{11}=w_{21}=0$, $k=1$, $t=0$ (sí con $A=\emptyset$, pues $f(\emptyset)=0\ge0$).
- $N_0$ (**negativa**): los mismos datos con $t=1$ (todo $w=0$ ⇒ $f\equiv0<1$).
Ambas son válidas ($N=2$, $M=1$, $1\le k=1<2$). Esto es legítimo: una reducción es **cualquier** función calculable en tiempo polinomial que conserve la respuesta; los casos decididos son los fáciles (comparaciones y una unión); el caso difícil no se decide, se transforma.

**Tabla de casos de $\varphi$** (se evalúan **en este orden**; se aplica el primero cuya condición se cumple):

| Caso | Condición | $X$ es | $\varphi(X)$ | Justificación |
|---|---|---|---|---|
| T1 | $t\le0$ | positiva | $Y_0$ | $I=\emptyset$ sirve: $\mathrm{cob}(\emptyset)=0\ge t$ |
| T2 | $k=0$ (y $t\ge1$) | negativa | $N_0$ | el único $I$ es $\emptyset$ y $0<1\le t$ |
| T3 | $t>m$ (y $t\ge1$, $k\ge1$) | negativa | $N_0$ | por (C2), $\mathrm{cob}(I)\le m<t$; incluye el universo vacío |
| T4 | $k\ge n$ (y $1\le t\le m$, $k\ge1$) | positiva ⇔ $\mathrm{cob}([n])\ge t$ | $Y_0$ o $N_0$ | $I=[n]$ es admisible y, por (C1), tiene la mayor cobertura; incluye $n=0$ |
| G | ninguna de las anteriores | se transforma | instancia nueva | queda $1\le k<n$ y $1\le t\le m$; luego $n\ge2$ y $m\ge1$ |

**Caso general G.** Un candidato por conjunto ($N:=n$); un objetivo por elemento ($M:=m$) con $a_j:=1$; $w_{ij}:=1$ si $j\in S_i$, si no $0$; mismos $k$ y $t$; sin costos (modo `k`).

**Algoritmo $\varphi$** (E: $n$, $m$, listas $S_1..S_n$, $k$, $t$; S: instancia de Sel-Dec. Pre: $n,m,k\ge0$, $t$ entero, $S_i\subseteq[m]$ sin repetidos. Pos: instancia válida, positiva sii la de entrada lo es).
```
 1 si t <= 0:  devolver Y0                          // T1
 2 si k = 0 o t > m:  devolver N0                   // T2, T3
 3 si k >= n:                                       // T4
 4    visto[1..m] <- 0 ; u <- 0
 5    para i = 1..n: para cada e en S_i:
 6        si visto[e] = 0: visto[e] <- 1 ; u <- u + 1
 7    si u >= t devolver Y0, si no devolver N0
 8 para i = 1..n                                    // G
 9    para j = 1..m: w[i][j] <- 0
10    para cada e en S_i: w[i][e] <- 1
11 para j = 1..m: a[j] <- 1
12 devolver (n, m, a, w, k, t)
```
(La numeración del PDF es de 21 líneas porque cuenta cada ciclo por separado; el pseudocódigo del PDF es el que manda.)

**Costeo** (resumen de la tabla de costeo del PDF; $\sigma=\sum_i|S_i|\le nm$, $0\le\sigma\le nm$). Salida por T1, T2 o T3: $\Theta(1)$. Rama T4: $T_{\text{T4}}\le(c_{10}+c_{11}+c_{12})\sigma+(c_9+c_{10})n+(c_6+c_7)m+\delta_1\in O(nm+n+m+1)$. Caso G: $T_G=(c_{15}+c_{16})nm+(c_{17}+c_{18})\sigma+(c_{14}+c_{15}+c_{17})n+(c_{19}+c_{20})m+\text{cte}$, acotado entre $(c_{15}+c_{16})nm$ y $\alpha nm+\beta n+\gamma m+\delta$; como en G $n\ge2$ y $m\ge1$, $T_G\in\Theta(nm)=\Theta(N\cdot|U|)$.
**Total:** en cualquier rama $T_\varphi\in O((n+1)(m+1))$, y como $n,m\le|X|$ (universo explícito), $T_\varphi\in O((|X|+1)^2)$: **polinomial.** La instancia producida es de tamaño polinomial ($nm+m$ números de un bit más $k$ y $t$ en G; constante en los casos triviales). Espacio: $\Theta(nm)$ en G; $O(m)$ en T4.

### 2.4 Equivalencia
**Lema (la utilidad construida es la cobertura; demostrado por nosotros).** En $\varphi(X)$ del caso G, $\forall A\subseteq[n]$: $f(A)=|\bigcup_{i\in A}S_i|=\mathrm{cob}(A)$.
*Dem.* (1) $1-w_{ij}=0$ si $j\in S_i$ y $=1$ si no. (2) Un producto de factores en $\{0,1\}$ es 0 sii algún factor es 0: $\prod_{i\in A}(1-w_{ij})=0\iff j\in\bigcup_{i\in A}S_i$ ($A=\emptyset$: producto 1, unión vacía; coincide). (3) El corchete es el indicador de $j\in\bigcup$. (4) Con $a_j=1$, $f(A)=|\bigcup|$. ■

**Teorema de equivalencia (demostrado por nosotros).** Para **toda** instancia $X$ de CobMax-Dec (incluidos los valores degenerados): (i) $\varphi(X)$ es una instancia válida de Sel-Dec; (ii) $X$ positiva ⇔ $\varphi(X)$ positiva.
*Casos triviales.* T1, T2 y T3: la respuesta de $X$ es la que justifica la tabla de casos (arriba). T4: $I=[n]$ es admisible y maximiza la cobertura, así que $X$ es positiva sii $\mathrm{cob}([n])\ge t$; el ciclo de las líneas 5–6 del algoritmo calcula $u=\mathrm{cob}([n])$ por un invariante (tras la iteración $i$, `visto[e]=1` exactamente para $e\in S_1\cup\dots\cup S_i$ y $u=|S_1\cup\dots\cup S_i|$) y devuelve $Y_0$ sii $u\ge t$. Si $n=0$, $u=0<t$ y se devuelve $N_0$.
*Caso G, parte (i).* Se llega aquí solo si $t\ge1$, $k\ge1$, $t\le m$ y $k<n$: $N=n\ge k+1\ge2$; $M=m\ge t\ge1$; $1\le k<N$; $a_j=1$; $w_{ij}\in\{0,1\}$; $t$ entero.
*Caso G, parte (ii)* (candidato $i$ ↔ conjunto $S_i$), **las dos direcciones por separado**:
(⇒) $\exists I$, $|I|\le k$, $|\bigcup_{i\in I}S_i|\ge t$. (1) $A:=I$, luego $|A|\le k$. (2) Por el lema, $f(A)=|\bigcup_{i\in I}S_i|\ge t$. (3) $A$ es testigo de que $\varphi(X)$ es positiva.
(⇐) $\exists A$, $|A|\le k$, $f(A)\ge t$. (1) $I:=A$, $|I|\le k$. (2) Por el lema, $|\bigcup_{i\in I}S_i|=f(A)\ge t$. (3) $I$ es testigo de que $X$ es positiva.
Misma correspondencia y mismo lema en ambos sentidos: el valor objetivo es idéntico para cada subconjunto, y $k$ y $t$ son los mismos. ■

**Dónde se usa cada hipótesis (observación).** $k\ge0$ en el origen: T1 (para que $\emptyset$ sea admisible). **Orden T1 antes de T2:** con $k=0$ y $t\le0$ la instancia es positiva; evaluando T2 primero se respondería mal. T2 garantiza $k\ge1$ en G (sin T2, $n=1$, $m=1$, $S_1=\{1\}$, $k=0$, $t=1$ produciría $N=1$, $k=0$, que no es instancia válida). T3 garantiza $M\ge1$ y $t\le m$ (sin T3, $m=0$, $n=2$, $k=1$, $t=1$ produciría $M=0$). T4 garantiza $k<N$. $a_j=1$ y $w_{ij}\in\{0,1\}$: lema de cobertura. Universo explícito: costo polinomial en la longitud. $t$ entero: en la equivalencia solo sirve para pasar de $t>0$ a $t\ge1$ (con $t$ racional basta escribir $0<t$); sí lo exigen los dos refuerzos.

**Corolario (Sel-Dec es NP-completo; demostrado por nosotros a partir del lema de CobMax-Dec).** $\varphi$ está definida para toda instancia, se calcula en $O((n+1)(m+1))$, entrega siempre una instancia válida y conserva la respuesta: CobMax-Dec $\le_p$ Sel-Dec. Con la pertenencia a NP, Sel-Dec es NP-completo. ■

*Relación con la Prop. 3.3.1 del enunciado.* El enunciado construye "un nodo por subconjunto" y toma directamente $f=|\bigcup|$. Aquí se completan cuatro puntos: (1) la cobertura se obtiene como miembro de la familia concreta de utilidades que implementamos, así que la dureza vale para **nuestra** $f$; (2) $\varphi$ está definida para toda instancia, incluidas las que chocan con $k<N$; (3) se calcula el costo de $\varphi$; (4) se prueba la pertenencia a NP con datos racionales.

### 2.5 Ejemplo a mano
$U=\{1,..,5\}$, $S_1=\{1,2,3\}$, $S_2=\{3,4\}$, $S_3=\{4,5\}$, $S_4=\{1,5\}$, $k=2$, $t=5$ ($n=4$, $m=5$). Recorrido de la tabla de casos: $t=5>0$ (no T1); $k=2\neq0$ (no T2); $t\le m$ (no T3); $k<n$ (no T4) ⇒ caso G: $N=4$, $M=5$, $a=(1,1,1,1,1)$,
$$W=\begin{pmatrix}1&1&1&0&0\\0&0&1&1&0\\0&0&0&1&1\\1&0&0&0&1\end{pmatrix}.$$
$A=\{1,3\}$: productos por columna $(1-1)(1-0)=0$, $(0)(1)=0$, $(0)(1)=0$, $(1)(0)=0$, $(1)(0)=0$ ⇒ $f=5$. $A=\{1,2\}$: la columna 5 da $(1)(1)=1$ ⇒ $f=4$.

| $A$ | $\bigcup$ | $\lvert\bigcup\rvert$ | $f(A)$ |
|---|---|---|---|
| {1,2} | {1,2,3,4} | 4 | 4 |
| {1,3} | {1,2,3,4,5} | 5 | 5 |
| {1,4} | {1,2,3,5} | 4 | 4 |
| {2,3} | {3,4,5} | 3 | 3 |
| {2,4} | {1,3,4,5} | 4 | 4 |
| {3,4} | {1,4,5} | 3 | 3 |

(⇒) $I=\{1,3\}$ cubre $U$ y $f(\{1,3\})=5\ge5$. (⇐) el único $A$ con $|A|\le2$ y $f\ge5$ es $\{1,3\}$ (los de tamaño 1 valen $|S_i|\le3$) ↔ $I=\{1,3\}$. Ambas positivas.
**Negativa:** mismos conjuntos, $k=1$, $t=4$ (ningún caso trivial aplica): $|S_i|\le3<4$ y $f(\{i\})=|S_i|\le3$. Ambas negativas.
**Casos triviales con los mismos conjuntos** ($\mathrm{cob}([4])=5$): $(k,t)=(2,0)$ → T1, $Y_0$; $(0,1)$ → T2, $N_0$; $(2,6)$ → T3, $N_0$; $(4,5)$ y $(9,5)$ → T4, $Y_0$ (con todos se cubren $5\ge5$). Un T4 negativo: solo $S_1,S_2$ ($n=2$, $m=5$), $k=2$, $t=5$: $\mathrm{cob}([2])=4<5$ ⇒ $N_0$.
(Estos ejemplos y conteos están respaldados por código en `tests/test_ejemplos_informe.py` y `tests/test_reduccion_total.py`.)

### 2.6 Refuerzo: la subfamilia del JSON también es dura
La reducción anterior produce $W$ rectangular y no simétrica; alguien podría objetar que la subfamilia que realmente resolvemos ($M=N$, $W$ simétrica, $w_{ii}=1$, $a_j>0$) sea fácil. No lo es.

**Proposición (demostrado por nosotros).** Sel-Dec sigue NP-completo con $M=N$, $W$ simétrica 0/1, $w_{ii}=1$, $a_j>0$.
*Dem. (resumen; todos los pasos en el PDF).* Transformación $\psi$ desde CobMax-Dec:
(0) *Casos triviales:* los mismos T1–T4, pero devolviendo instancias fijas **de la subfamilia**: $Y_0'$ ($N=M=2$, $W=I_2$, $a=(1,1)$, $k=1$, $t=0$) y $N_0'$ (iguales con $t=3$). $W=I_2$ es simétrica, 0/1, diagonal 1; $f\le2<3$ en $N_0'$.
(1) *Limpieza:* $U'=\bigcup_iS_i$, $m'=\mathrm{cob}([n])$; quitar los elementos de $U\setminus U'$ no cambia ninguna unión. Si $t>m'$ ⇒ $N_0'$. Costo $O(nm)$.
(2) *Construcción:* bipartito $s_1..s_n$, $e_1..e_{m'}$; $N=M=n+m'$; diagonal 1; $w_{s_ie_j}=w_{e_js_i}=1$ sii $j\in S_i$; $a(e_j)=1$, $a(s_i)=\varepsilon=1/(n+1)$; mismos $k,t$. Costo $O((n+m)^2)$.
(3) Un vértice queda cubierto sii está en $A$ o tiene un vecino en $A$. $f(A)=C(A)+\varepsilon D(A)$ ($C$ = elementos cubiertos, $D$ = conjuntos cubiertos), $0\le\varepsilon D<1$.
(4) (⇒) $A=\{s_i:i\in I\}$ cubre cada $e_j$ con $j\in\bigcup_{i\in I}S_i$ ⇒ $f(A)\ge C(A)\ge t$.
(5) (⇐) $f(A)\ge t$ ⇒ $C(A)>t-1$ ⇒ $C(A)\ge t$ (enteros). $I$: cada $s_i\in A$ aporta $i$; cada $e_j\in A$ aporta un $i(j)$ con $j\in S_{i(j)}$ (existe por la limpieza). $|I|\le|A|\le k$ y todo $e_j$ cubierto está en $\bigcup_{i\in I}S_i$ ⇒ $|\bigcup|\ge t$.
(6) NP por la proposición de pertenencia. ■

**Para qué sirve cada pieza (observación).** $\varepsilon<1/n$: la subfamilia exige $a_j>0$, y con $\varepsilon$ pequeño el aporte total de los $s_i$ no sube el umbral entero $t$ (usa que $t$ es entero). **La limpieza es necesaria:** sin ella, $U=\{1,2\}$, $S_1=S_2=S_3=\{1\}$, $k=2$, $t=2$ es negativa en origen, pero en el grafo $A=\{s_1,e_2\}$ daría $f\ge2$ (el vértice aislado $e_2$ se cubre a sí mismo por $w_{e_2e_2}=1$). La diagonal permite elegir un $e_j$, que el paso (5) cambia por un conjunto que lo contiene. La lectura "exactamente $k$" también vale. Con **pesos enteros**: multiplicar pesos y umbral por $n+1$ ($a(e_j)=n+1$, $a(s_i)=1$, umbral $(n+1)t$).
**Proposición (grafo completo con pesos en $(0,1)$; demostrado por nosotros, `prop:refuerzo-json`).** Sel-Dec sigue NP-completo con $M=N$, $W$ simétrica, $w_{ii}=1$, $w_{ij}\in(0,1)$ para todo $i\ne j$ y $a_j>0$ (la forma del JSON de la profesora).
*Dem. (resumen).* Se perturba la salida de $\psi$: fuera de la diagonal, $1\to1-\delta$ y $0\to\delta$, con $\delta=1/(4N^2(n+1))$; umbral $t'=t-\frac1{2(n+1)}$; mismos $a$ y $k$; las salidas fijas pasan a tener $w_{12}=\frac12$. (1) Para números en $[0,1]$, $|\prod x_u-\prod y_u|\le\sum|x_u-y_u|$ (telescópica). (2) Como $a_v\le1$, $|f(A)-f'(A)|\le N^2\delta=\frac1{4(n+1)}$. (3) $f(A)=C(A)+D(A)/(n+1)$ y $t$ son múltiplos de $\frac1{n+1}$. (4) Si $f(A)\ge t$, $f'(A)\ge t-\frac1{4(n+1)}>t'$; si $f(A)<t$, $f(A)\le t-\frac1{n+1}$ y $f'(A)\le t-\frac3{4(n+1)}<t'$: mismos testigos. (5) Los pesos tienen $O(\log(n+m))$ bits: polinomial. ■
*Alcance:* los dos refuerzos prueban la dureza de **familias** del esquema, no la de la instancia concreta de 15 nodos, que es finita y se resuelve por fuerza bruta. Los pesos de la perturbación tienen denominadores que crecen con $N$; si el esquema limitara los decimales (no encontramos ese límite en el enunciado), el argumento no aplicaría tal cual.

### 2.7 Consecuencias y conclusión
**Corolario (demostrado por nosotros).** (a) La optimización (modo `k`) es NP-difícil, en el sentido de reducciones de Turing polinomiales (no es un problema de decisión, así que no se usa $\le_p$): un algoritmo polinomial que entregara $S^\ast$ decidiría Sel-Dec comparando $f(S^\ast)$ (calculado exactamente) con $t$. (b) Modos `costo` ($c_i=1$, $L=k$) y `ambos` ($c_i=0$, $L=0$) contienen al modo `k` ⇒ NP-difíciles. (c) NP-difícil **en sentido fuerte**: en $\varphi(X)$ todos los números son pequeños (en G: $a_j=1$, $w_{ij}\in\{0,1\}$, $1\le k<n$, $1\le t\le m$ —esta última cota la garantiza T3—; en los casos triviales, números en $\{0,1,2\}$); el mayor es a lo sumo $\max(n,m,2)\le|X|+2$. Un algoritmo pseudo-polinomial para Sel-Dec decidiría CobMax-Dec en tiempo polinomial ⇒ P=NP. El argumento es nuestro; el nombre y la definición de dureza fuerte son de Garey–Johnson 1979, sec. 4.2.

**Conclusión.** **Componente NP-difícil: la Parte 2** (los tres modos, incluidas las subfamilias del esquema JSON, también con grafo completo y pesos en $(0,1)$) ⇒ voraz con garantía $1-1/e$ (modo `k`), mejor de tres con ½(1−1/e) (modo `costo`), sin garantía constante en `ambos`, y fuerza bruta solo en instancias pequeñas. **Parte 1:** exacta en $O(N+B\log N)$, polinomial en $N$ y pseudo-polinomial en $B$; no se afirma nada sobre su dureza en bits. No hay contradicción: la dificultad está en *a quién elegir*, no en *cuánto dar*.

---

## 3. Algoritmos base: optimalidad, costo y garantía

Subsecciones: 3.1 Parte 1 (optimalidad y costo) · 3.2 Parte 2 (voraz y su costo) · 3.3 Algoritmo exacto de la Parte 2 (fuerza bruta y su $T(n)$) · 3.4 Mejor caso, peor caso y caso promedio · 3.5 Cota $1-1/e$ · 3.6 Validez de los certificados.

### 3.1 Parte 1: el voraz por ganancia marginal es óptimo
**Algoritmo *Reparto*.** E: $N$; E: $a[1..N]$ real; E: $r[1..N]$ entero; E: $B$; S: $x[1..N]$. Pre: $N\ge1$, $a_i>0$, $r_i,B\in\mathbb N$. Pos: $\sum x_i\le B$, $0\le x_i\le r_i$, $U(x)$ máxima.
```
 1 para i = 1 hasta N
 2   x[i] <- 0
 3 H <- arreglo vacío
 4 para i = 1 hasta N
 5   si r[i] > 0
 6     agregar (g_i(0), i) al final de H
 7 ConstruirMontículoMáx(H)        // mayor g; empate, menor i (D-12)
 8 b <- 0
 9 mientras b < B y H no vacío
10   (g, i) <- ExtraerMáx(H)
11   x[i] <- x[i] + 1 ; b <- b + 1
12   si x[i] < r[i]
13     Insertar(H, (g_i(x[i]), i))
14 devolver x
```
Notación: $x^{(j)}$ tras $j$ iteraciones; $U(y)=\sum_i\sum_{s<y_i}g_i(s)$ (porque $u_i(0)=0$); $e_p$ vector unitario.

**Teorema de optimalidad con topes (demostrado por nosotros).** Si $u_i(0)=0$ y $g_i$ es positiva y no creciente, el algoritmo termina tras $J=\min(B,\sum_ir_i)$ iteraciones y devuelve un óptimo.
*Dem.* Invariante de lazo + intercambio. Existe óptimo (conjunto factible finito y no vacío).
**Invariante $\mathcal I(j)$:** (a) $x^{(j)}$ factible y $b=\sum x^{(j)}=j$; (b) $H$ = exactamente los $i$ con $x_i^{(j)}<r_i$, una vez cada uno, con clave $g_i(x_i^{(j)})$; (c) existe un óptimo $y\ge x^{(j)}$.
**Inicialización:** $x=0$, $b=0$; las líneas 4–6 insertan los $i$ con $r_i>0$ y la 7 solo reordena; todo óptimo es $\ge0$.
**Mantenimiento** ($x=x^{(j-1)}$, $p$ extraído):
1. Por (b), $x_p<r_p$ y $g_p(x_p)=\max\{g_i(x_i):x_i<r_i\}$. $x^{(j)}=x+e_p$ es factible; $p$ se reinserta con $g_p(x_p+1)$ si $x_p+1<r_p$ ⇒ (a), (b).
2. Caso A: $y_p>x_p$ ⇒ $y\ge x^{(j)}$.
3. Caso B: $y_p=x_p$. Si $\sum y<B$, $y+e_p$ es factible y mejora en $g_p(x_p)>0$: contradicción. Luego $\sum y=B$.
4. $\sum y=B\ge j>j-1=\sum x$ e $y\ge x$ ⇒ $\exists q$, $y_q>x_q$; $q\ne p$.
5. **$q$ era candidato:** $x_q<y_q\le r_q$ ⇒ $q\in H$ ⇒ $g_q(x_q)\le g_p(x_p)$.
6. $y'=y-e_q+e_p$ es factible: misma suma; $y'_p=x_p+1\le r_p$; $y'_q=y_q-1\ge x_q\ge0$.
7. $U(y')-U(y)=g_p(x_p)-g_q(y_q-1)\ge0$ porque $g_q(y_q-1)\le g_q(x_q)\le g_p(x_p)$ (concavidad y paso 5) ⇒ $y'$ óptimo.
8. $y'\ge x^{(j)}$ ⇒ (c).
**Terminación:** cada iteración sube $b$ y baja $\sum(r_i-x_i)\ge0$; sale con $b=B$ o $H=\emptyset$ (todos $x_i=r_i$) ⇒ $J=\min(B,\sum r_i)$. Si $b=B$: $\sum y\le B=\sum x$ e $y\ge x$ ⇒ $y=x$. Si $H=\emptyset$: $r_i\ge y_i\ge x_i=r_i$ ⇒ $y=x$. ■

**Dónde se usa cada hipótesis (observación).** Concavidad: paso 7. $g>0$: solo paso 3 (con $g\ge0$, $y+e_p$ también es óptimo ⇒ sigue valiendo). Topes: paso 5 (que $q$ siga en el montículo lo garantiza $y_q\le r_q$). Desempates: no se usan.
**Contraejemplo (sin concavidad).** $B=2$, $g_1=(1,10)$, $g_2=(2,1)$. Voraz: nodo 2 (2>1), luego empate 1 vs 1 → nodo 1: utilidad 3. Óptimo $(2,0)$: 11. Falla el paso 7. (Un voraz se demuestra óptimo o se refuta con contraejemplo.)
**Prueba alternativa.** Todo reparto toma prefijos de las listas decrecientes $g_i(0)\ge g_i(1)\ge\dots$, a lo sumo $B$ elementos del multiconjunto $G$; con todo positivo, $U\le$ suma de los $\min(B,|G|)$ mayores; el voraz siempre toma la cabeza mayor, que es el máximo de lo no tomado ⇒ alcanza la cota.

**Costo.** $N'=|\{i:r_i>0\}|$, $J=\min(B,\sum r_i)\le B$, $|H|\le N$ siempre (invariante (b)). Montículo binario (Notas §3.1; CLRS cap. 6): construir $O(|H|)$; extraer/insertar $O(1+\log|H|)$. Aritmética (incl. $\ln$) de costo unitario (D-26).

| Línea | Instrucción | Ejecuciones | Costo c/u |
|---|---|---|---|
| 1 | para i (cabeza) | $N+1$ | $c_1$ |
| 2 | $x\gets0$ | $N$ | $c_2$ |
| 3 | $H\gets\emptyset$ | 1 | $c_3$ |
| 4 | para i (cabeza) | $N+1$ | $c_4$ |
| 5 | si $r_i>0$ | $N$ | $c_5$ |
| 6 | agregar | $N'$ | $c_6$ |
| 7 | ConstruirMontículoMáx | 1 | $\le c_7(1+N')$ |
| 8 | $b\gets0$ | 1 | $c_8$ |
| 9 | mientras (cabeza) | $J+1$ | $c_9$ |
| 10 | ExtraerMáx | $J$ | $\le c_{10}(1+\log N)$ |
| 11 | incrementos | $J$ | $c_{11}$ |
| 12 | si $x_i<r_i$ | $J$ | $c_{12}$ |
| 13 | Insertar | $J-Z\le J$ | $\le c_{13}(1+\log N)$ |
| 14 | devolver | 1 | $c_{14}$ |

($Z$ = iteraciones en las que el nodo extraído alcanza su tope.) La precondición admite $N\ge0$ (en las rondas puede ser $S_t=\emptyset$; entonces $T=\Theta(1)$). Para $N\ge1$: $T(N,B)\le\alpha N+\beta B(1+\log N)+\gamma$ ⇒ $T(N,B)\in O(N+B(1+\log N))$, que es $O(N+B\log N)$ solo si $N\ge2$ (con $N=1$, $\log1=0$ pero hay hasta $B$ iteraciones). Mejor caso: $\Theta(1+N)$, testigo $r\equiv0$ (sirve para todo $B$; $B=0$ no es testigo porque $B$ es variable del tamaño). Peor caso **del código**: $\Theta(N+B(1+\log N))$; se alcanza con topes holgados ($r_i>B$): $J=B$, el montículo conserva sus $N$ elementos y cada extracción de `heapq` de CPython baja siempre hasta una hoja, así que cuesta $\Omega(1+\log N)$ (lema de `heapq`, en 3.4). Espacio: $\Theta(N)$ en el pseudocódigo y $\Theta(N+J)$ en el código, por la traza.
*Fidelidad al código:* `allocate.py::asignar` hace una sola operación de montículo por iteración (`heapreplace` si el nodo sigue bajo su tope, `heappop` si lo alcanzó), no una extracción y una inserción; la clase no cambia.
**Pseudo-polinomial:** la entrada mide $\Theta(N\beta+\log B)$ bits pero hay hasta $B=2^{\log B}$ iteraciones; duplicar los bits de $B$ eleva $B$ al cuadrado.
**Observación (*water-filling*; demostrado por nosotros, no implementado).** Con $y_i\in[0,r_i]$ reales y $x_i(\lambda)=\min\{r_i,\max\{0,a_i/\lambda-1\}\}$: si $\sum r_i\le B$, el óptimo es $r$ ($u_i$ crecientes); si no, $X(\lambda)=\sum x_i(\lambda)$ es continua y no creciente, vale $\sum r_i>B$ para $\lambda\le\min a_i/(1+r_i)$ y $0$ para $\lambda\ge\max a_i$, así que existe $\lambda^\ast>0$ con $X(\lambda^\ast)=B$. *Dualidad débil (sin KKT):* $x_i(\lambda)$ maximiza la cóncava $u_i(z)-\lambda z$ en $[0,r_i]$ (proyección de $z^\ast=a_i/\lambda-1$), luego para todo $y$ factible $U(y)\le\lambda^\ast B+\sum[u_i(y_i)-\lambda^\ast y_i]\le\lambda^\ast B+\sum[u_i(x_i(\lambda^\ast))-\lambda^\ast x_i(\lambda^\ast)]=U(x(\lambda^\ast))$. ■ *Costo:* $2N$ quiebres ($a_i/(1+r_i)$ y $a_i$); entre quiebres $X=p+q/\lambda$; ordenar $O(N\log N)$, recorrer actualizando $p,q$ en $O(1)$ por quiebre, despejar $\lambda^\ast$ en $O(1)$ y calcular $x$ en $O(N)$: $O(N\log N)$, **independiente de $B$**.

### 3.2 Parte 2: voraz y su costo
**Algoritmo *VorazSelección* (modo `k`).** E: $N,M,k$, $a[1..M]$, $w[1..N][1..M]$; S: $S$. Pre: $1\le k<N$, $a\ge0$, $w\in[0,1]$. Pos: $|S|=k$, salida del voraz (desempate menor índice).
```
 1 para j = 1 hasta M
 2   R[j] <- 1
 3 S <- {} ; enS[1..N] <- falso
 4 para t = 1 hasta k
 5   gmax <- -inf ; mejor <- 0
 6   para i = 1 hasta N
 7     si no enS[i]
 8       d <- 0
 9       para j = 1 hasta M
10         d <- d + a[j]*w[i][j]*R[j]
11       si d > gmax
12         gmax <- d ; mejor <- i
13   S <- S ∪ {mejor} ; enS[mejor] <- verdadero
14   para j = 1 hasta M
15     R[j] <- R[j]*(1 - w[mejor][j])
16 devolver S
```
**Invariante** (antes de la iteración $t$ de la línea 4): $|S|=t-1$, $R_j=\prod_{l\in S}(1-w_{lj})$. Inicialización: producto vacío. Mantenimiento: líneas 6–12 calculan $d=\Delta(i\mid S)$ por (1) para $i\notin S$ y guardan el primero máximo (">" estricto); siempre hay candidato ($N-t+1\ge2$, $d\ge0>-\infty$); 13–15 restablecen el invariante. Terminación: $|S|=k$.
**Costo de adentro hacia afuera.** $P$ = ejecuciones de la línea 8 $=\sum_{t=1}^k(N-t+1)=kN-\frac{k(k-1)}2$; con $k\le N-1$: $\frac{kN}2<P\le kN$.

| Líneas | Instrucción | Ejecuciones | Subtotal |
|---|---|---|---|
| 1–2 | inicializar $R$ | $(M+1)+M$ | $\Theta(M)$ |
| 3 | inicializar $S$, enS | 1 | $\Theta(N)$ |
| 4 | para t (cabeza) | $k+1$ | $\Theta(k)$ |
| 5 | gmax, mejor | $k$ | $\Theta(k)$ |
| 6–7 | para i (cabeza), si no enS | $k(N+1)+kN$ | $\Theta(kN)$ |
| 8 | $d\gets0$ | $P$ | $\Theta(kN)$ |
| 9–10 | para j (cabeza) y acumulación | $P(M+1)+PM$ | $\Theta(kNM)$ |
| 11–12 | comparar/actualizar | $\le2P$ | $O(kN)$ |
| 13 | agregar | $k$ | $\Theta(k)$ |
| 14–15 | actualizar $R$ | $k(M+1)+kM$ | $\Theta(kM)$ |

Dominante: línea 10, exactamente $P\cdot M$ veces ⇒ $T(N,k,M)\in\Theta(kNM)$. Vale siempre para el **pseudocódigo**, que no tiene parada temprana. El **código** (`select.py::voraz`) sale antes si nada factible cabe o si la ganancia es $\le0$: su mejor caso es $\Theta(NM)$ y su peor caso $\Theta(kNM)$ (ver 3.4); la garantía $1-1/e$ no se pierde por parar antes (ver 3.5). $\tau=\Theta(M)$ (líneas 8–10), de acuerdo con la forma $O(N\cdot k\cdot\tau)$ del enunciado. **JSON ($M=N$): $\Theta(kN^2)$.** Espacio $\Theta(NM)$ (entrada) + $\Theta(N+M)$.

**Nota de fidelidad al código (hallazgo del verifier, C-0008).** El pseudocódigo omite los ya elegidos (línea 7): evaluaciones útiles $P=kN-k(k-1)/2$. La implementación calcula en cada paso las ganancias de *todos* los candidatos con $W(a\odot R)$ y luego enmascara a los ya elegidos: el producto hace literalmente $k\cdot N\cdot M$ multiplicaciones, no $P\cdot M$; contando las $M$ de formar $a\odot R$ y las $M$ de actualizar $R$ en cada paso, son $kNM+2kM$. Como $P>kN/2$, la diferencia es un factor $<2$ y la clase $\Theta(kNM)$ se mantiene. La prueba `test_conteo_evaluaciones_P_por_M` (`tests/test_seleccion.py`) comprueba los $k$ productos $N\times M$ y los $P$ candidatos evaluados.

### 3.3 Algoritmo exacto de la Parte 2: fuerza bruta y su $T(n)$
El enunciado (§1.2) exige deducir $T(n)$ del algoritmo exacto contando operaciones o con una recurrencia. El exacto de la Parte 1 es *Reparto* (ya costeado en 3.1); el de la Parte 2 es `exact.py::fuerza_bruta`. La deducción va en cinco pasos: pseudocódigo, correctitud, recurrencia de visitas, costeo línea a línea y $T_{\text{fb}}$. Los casos mejor/peor/promedio con poda por costo están en 3.4.

**Notación.** $cand[1..n]$ son los candidatos, $n\le N$. $k_{\max}$ y $L$ son los límites efectivos de `select.py::limites`: $k_{\max}=k$ en los modos `k` y `ambos`, $k_{\max}=n$ en el modo `costo`; $L$ es el del JSON en `costo` y `ambos`, y $L=+\infty$ en el modo `k`. $c(Y)=\sum_{i\in Y}c_i$, $\kappa=\min(k_{\max},n)$. Un conjunto $Y$ es **factible** si $|Y|\le k_{\max}$ y $c(Y)\le L$. Tolerancia de mejora $\varepsilon=10^{-12}$ (D-23).

**Paso 1: pseudocódigo.** Cada subconjunto $\{i_1<\dots<i_r\}$ se construye agregando sus elementos **en orden creciente de posición**: desde $S$ solo se intenta agregar candidatos posteriores al último agregado. Así cada subconjunto tiene un único camino (la cadena de sus prefijos) y no se repite. $f$, $R$ y el costo se actualizan de forma incremental, así que crear un subconjunto nuevo cuesta $\Theta(M)$ y no $\Theta(|S|M)$.

*Algoritmo FuerzaBruta (programa principal).* Pre: $cand$ estrictamente creciente, $a\ge0$, $w\in[0,1]$, $c\ge0$, $L\ge0$. Pos: `mejorS` es factible, `mejorF = f(mejorS)` y `mejorF` $\ge f(Y)-\varepsilon$ para todo $Y$ factible; `vis` = número de subconjuntos factibles.
```
1 mejorS <- {} ; mejorF <- 0 ; vis <- 0 ; S <- pila vacía
2 para j = 1..M: R[j] <- 1
3 Explorar(1, R, 0, 0)
4 devolver (mejorS, mejorF, vis)
```
*Algoritmo Explorar(ini, R, f, costo).* Pre: (P1) los elementos de $S$ ocupan posiciones $<ini$; (P2) $|S|\le k_{\max}$; (P3) $costo=c(S)\le L$; (P4) $f=f(S)$ y $R[j]=\prod_{l\in S}(1-w_{lj})$. Pos: se visitó exactamente una vez cada conjunto factible $S\cup T$ con $T\subseteq\{cand[ini..n]\}$ y ningún otro; la pila queda como al entrar.
```
 1 vis <- vis + 1                              // se visita S
 2 si f > mejorF + eps:
 3     mejorF <- f ; mejorS <- copia de S
 4 si |S| >= kmax: devolver                     // cupo lleno
 5 para j = 1..M: aR[j] <- a[j]*R[j]
 6 para p = ini..n:
 7     i <- cand[p]
 8     si costo + c[i] <= L:                    // si no cabe, se poda la rama
 9         g <- 0
10         para j = 1..M: g <- g + w[i][j]*aR[j] ; R'[j] <- R[j]*(1-w[i][j])
11         apilar i en S
12         Explorar(p+1, R', f+g, costo+c[i])
13         desapilar i de S
```
(El PDF numera 16 líneas porque cuenta la cabecera de cada ciclo y el `para j` por separado; la correspondencia línea a línea con `exact.py` está allí. Diferencias que no cambian el análisis: NumPy hace los ciclos sobre $j$ como operaciones vectoriales; el código indexa desde 0; el preámbulo reordena `cand` y copia $a$ y $c$ en $\Theta(n)+\Theta(M)+\Theta(N)$; y el código aborta con `ExactoDemasiadoGrande` si `vis` supera `max_visitas`$=3\cdot10^6$, tope que el análisis supone inactivo.)

*Ejemplo ($n=3$, $k_{\max}=2$, sin costos).* Orden de visita: $\emptyset$, $\{1\}$, $\{1,2\}$, $\{1,3\}$, $\{2\}$, $\{2,3\}$, $\{3\}$: $7=\binom30+\binom31+\binom32$ visitas; nunca aparece $\{2,1\}$.

**Paso 2: correctitud.** *Teorema (correctitud de la fuerza bruta; demostrado por nosotros).* En aritmética exacta: (a) el algoritmo termina, y la línea 1 de Explorar se ejecuta **exactamente una vez** por cada subconjunto factible y **ninguna** por uno no factible; (b) al terminar, `mejorS` es factible, `mejorF = f(mejorS)` y $\OPT-\varepsilon\le$ `mejorF` $\le\OPT$; con $\varepsilon=0$, `mejorS` es el primer óptimo en el orden de visita.
*Dem. (resumen).* Se define $\mathcal F(S,ini)=\{S\cup T:T\subseteq\{cand[ini..n]\},|S\cup T|\le k_{\max},c(S\cup T)\le L\}$ y se prueba por inducción fuerte sobre $m=n-ini+1$ que una llamada bajo (P1)–(P4) visita cada miembro de $\mathcal F(S,ini)$ exactamente una vez, ningún otro, y deja la pila intacta. Base $m=0$: solo $S$. Paso con cupo lleno: $T\ne\emptyset$ rebasaría $k_{\max}$, solo se visita $S$. Paso con cupo libre: cada $Y\ne S$ se escribe de forma única como $S\cup T$ con un elemento mínimo $cand[p]$ de $T$; así $\mathcal F(S,ini)$ es la unión **disjunta** de $\{S\}$ y de las familias $\mathcal F_p$. La iteración $p$ podada ($costo+c_i>L$) corresponde a $\mathcal F_p=\emptyset$ porque, con $c\ge0$, todo $Y\in\mathcal F_p$ cuesta más que $L$. La iteración no podada cumple (P1)–(P4) para la llamada interna (por la fórmula (1) $g=\Delta(i\mid S)$) y $\mathcal F_p=\mathcal F(S\cup\{i\},p+1)$; la hipótesis de inducción cierra. Para (b): invariante de las líneas 2–3 (`mejorS` factible, `mejorF = f(mejorS)` y `mejorF` $\ge f(Y)-\varepsilon$ para todo $Y$ ya visitado), y por (a) se visitaron todos los factibles, entre ellos un óptimo. ■
*Dónde se usa cada hipótesis.* $c_i\ge0$ (solo en la poda): sin ella la poda es incorrecta (con $c=(5,-5)$ y $L=0$, $\{1,2\}$ cuesta 0 y es factible, pero se corta en $\{1\}$); el validador exige $c_i\ge0$. El orden creciente de `cand` solo fija qué óptimo se devuelve con empates (D-12, D-23). La monotonía de $f$ no se usa: por eso se revisan todos los tamaños $\le k_{\max}$.

**Paso 3: recurrencia del número de visitas.** *Lema (suma de una columna del triángulo de Pascal).* $\sum_{t=1}^{m}\binom{m-t}{r}=\binom m{r+1}$ (por conteo, clasificando los subconjuntos de $r+1$ elementos por su mínimo; comprobado por inducción con la regla de Pascal).
*Proposición (visitas sin poda; demostrado por nosotros).* Con $L\ge\sum_pc_{cand[p]}$ (incluye $L=+\infty$, el modo `k`), sea $V(m,q)$ el número de visitas de una llamada con $m=n-ini+1$ candidatos por mirar y $q=k_{\max}-|S|$ cupos libres. (a) **Recurrencia:** $V(m,0)=1$ y, para $q\ge1$, $V(m,q)=1+\sum_{t=1}^{m}V(m-t,q-1)$. (b) **Solución:** $V(m,q)=\sum_{r=0}^{\min(q,m)}\binom mr$ (inducción sobre $q$, con el lema de Pascal en el paso). (c) **Consecuencias:** $V=V(n,k_{\max})=\sum_{r=0}^{\kappa}\binom nr$; hay exactamente $\binom nr$ visitas con $|S|=r$; las visitas con $|S|<k_{\max}$ son $A=V(n,k_{\max}-1)$ y $V-A=\binom n{k_{\max}}$; el cuerpo del ciclo de la línea 6 se ejecuta $X=V-1$ veces. ■
*Comprobación cruzada.* Por la correctitud (a), las visitas son los subconjuntos de tamaño $\le k_{\max}$, y hay $\sum_{r\le\kappa}\binom nr$: otra deducción de (b). En el ejemplo, $V(3,2)=1+V(2,1)+V(1,1)+V(0,1)=1+3+2+1=7$. (Verifier: el contador `visitados` del código coincide con la recurrencia y con la suma de binomiales para todo $n\le12$ y todo $k_{\max}$ probado, y con poda coincide con el conteo por enumeración independiente: `tests/test_fuerza_bruta_conteo.py`. Las pruebas acompañan a la demostración y no la reemplazan.)

**Paso 4: costeo línea a línea** (todas las llamadas; $V$ visitas, $A$ visitas con $|S|<k_{\max}$, $X$ iteraciones del ciclo de la línea 8 del PDF, $U\le V$ mejoras; las cuentas valen con o sin poda). Numeración del PDF:

| Línea | Instrucción | Ejecuciones | Subtotal |
|---|---|---|---|
| 1 | $vis\gets vis+1$ | $V$ | $c_1V$ |
| 2 | si $f>mejorF+\varepsilon$ | $V$ | $c_2V$ |
| 3 | mejorar y copiar $S$ | $U\le V$ | $\le c_3(1+\kappa)V$ |
| 4 | si $\lvert S\rvert\ge k_{\max}$ | $V$ | $c_4V$ |
| 5 | devolver | $V-A$ | $c_5(V-A)$ |
| 6 | para j (cabeza) | $A(M+1)$ | $c_6A(M+1)$ |
| 7 | $aR[j]\gets a[j]R[j]$ | $AM$ | $c_7AM$ |
| 8 | para p (cabeza) | $X+A$ | $c_8(X+A)$ |
| 9 | $i\gets cand[p]$ | $X$ | $c_9X$ |
| 10 | si $costo+c[i]\le L$ | $X$ | $c_{10}X$ |
| 11 | $g\gets0$ | $V-1$ | $c_{11}(V-1)$ |
| 12 | para j (cabeza) | $(V-1)(M+1)$ | $c_{12}(V-1)(M+1)$ |
| 13 | acumular $g$; calcular $R'[j]$ | $(V-1)M$ | $c_{13}(V-1)M$ |
| 14 | apilar $i$ | $V-1$ | $c_{14}(V-1)$ |
| 15 | llamada recursiva | $V-1$ | $c_{15}(V-1)$ |
| 16 | desapilar $i$ | $V-1$ | $c_{16}(V-1)$ |

Hay $V-1$ llamadas recursivas porque cada visita distinta de la inicial la crea exactamente una ejecución de la línea 15. El programa principal cuesta $T_{\text{pp}}=d_1+d_2(M+1)+d_3M+d_4+d_5$.

**Paso 5: la función de eficiencia.** *Teorema ($T_{\text{fb}}$; demostrado por nosotros).* En el modelo de costo unitario, sumando los subtotales,
$$T_{\text{fb}}=T_{\text{pp}}+\alpha_1MA+\alpha_2M(V-1)+\beta_1V+\beta_2A+\beta_3X+\beta_4(V-1)+c_5(V-A)+E_3,$$
con $\alpha_1=c_6+c_7$, $\alpha_2=c_{12}+c_{13}$ y $0\le E_3\le c_3(1+\kappa)V$. Si además no hay poda y $\kappa\le M$, entonces $X=V-1$, $V=\sum_{r=0}^{\kappa}\binom nr$ y
$$T_{\text{fb}}(n,k_{\max},M)\in\Theta(M\cdot V)=\Theta\Bigl(M\sum_{r=0}^{\min(k_{\max},n)}\binom nr\Bigr).$$
En el modo `k` con todos los nodos candidatos: $\Theta(M\sum_{r=0}^{k}\binom Nr)$, y en el JSON ($M=N$) $\Theta(N\sum_{r=0}^{k}\binom Nr)$; el preámbulo del código añade $\Theta(N)$ (da $\Theta(N+MV)$).
*Dem. (resumen).* La fórmula es la suma de la columna "Subtotal". Cota superior: $A\le V$, $X\le V$, $E_3\le c_3(1+M)V$ (aquí se usa $\kappa\le M$, siempre cierto en el JSON porque $\kappa\le N=M$). Cota inferior: $T_{\text{fb}}\ge d_3M+\alpha_2M(V-1)\ge C'MV$ (si $V\ge2$, $V-1\ge V/2$; si $V=1$, $T\ge d_3M$). ■
*Misma cuenta como recurrencia del tiempo.* Con $T(m,q)$ el costo de una llamada sin poda: $T(m,0)=b_0$ y $T(m,q)=b_1+b_2M+\sum_{t=1}^{m}[b_3+b_4M+T(m-t,q-1)]$, cuya solución es $b_0\binom mq+(b_1+b_2M)V(m,q-1)+(b_3+b_4M)(V(m,q)-1)$: la suma de costos locales sobre todas las llamadas; coincide con la fórmula de arriba.
*Atajo.* Las dos operaciones más ejecutadas son la línea 13, con $(V-1)M$, y la línea 7, con $AM\le VM$ (si $k_{\max}>n$, $A=V$ y la 7 supera a la 13); el máximo da $\Theta(MV)$ sin hacer la tabla, y la tabla confirma que ningún otro término crece más.

**Relación con $\binom Nk$ y por qué es exponencial (demostrado por nosotros).** Sea $V(N,k)=\sum_{r=0}^{k}\binom Nr$, $1\le k\le N$. (1) $V(N,k)=\binom Nk+V(N,k-1)\ge\binom Nk$ (el recorrido pasa por los prefijos); si $3k\le N+1$, $V(N,k)\le2\binom Nk$; si solo $k\le N/2$, $V(N,k)\le(k+1)\binom Nk$. (2) Evaluar cada subconjunto de tamaño $k$ desde cero costaría $\Theta(kM\binom Nk)$; el recorrido incremental cuesta $\Theta(MV(N,k))$, que para $3k\le N+1$ es a lo sumo $2M\binom Nk$ salvo constantes; el cociente es $\Theta(k)$, así que es más barato cuando $k$ crece (para $k$ fijo depende de las constantes). (3) $(N/k)^k\le V(N,k)\le(N+1)^k$: el exponente es $k$. (4) Con $k=\lfloor N/2\rfloor$, $V\ge\binom N{\lfloor N/2\rfloor}\ge2^N/(N+1)$, no acotado por ningún polinomio; en el modo `costo` sin poda, $V=2^n$. (5) Si $k$ fuera constante, $T_{\text{fb}}\in O(M(N+1)^k)$ sería polinomial en $N$; no lo es como algoritmo para el problema porque $k$ es parte de la entrada. El voraz cuesta $\Theta(kNM)$. Para el caso de la profesora ($N=15$, $k=5$, modo `k`): $V(15,5)=1+15+105+455+1\,365+3\,003=4\,944$ (campo `subconjuntos_teoricos` del código; respaldado en `tests/test_ejemplos_informe.py`), y $3\,003\le4\,944\le2\cdot3\,003$.
**Con poda por costo** (modos `costo` y `ambos`) la recurrencia deja de depender solo de $(m,q)$; la fórmula de $T_{\text{fb}}$ sigue valiendo con los valores reales de $V$, $A$, $X$, que cumplen $V\le V(n,k_{\max})$ y $V-1\le X\le V(n,k_{\max})-1$. **Espacio:** profundidad de recursión $\le\kappa+1$ y dos arreglos de $M$ reales por marco: $\Theta(n+(\kappa+1)M)$ auxiliar.

### 3.4 Mejor caso, peor caso y caso promedio (implementación real)
Convenciones: $\log=\log_2$; se escribe $1+\log$ para cubrir $N=1$. El producto denso `W @ v` cuesta $\Theta(NM)$ sin importar los valores. $|E|$ = número de aristas del JSON. **Modelo A** (Parte 1): los $a_i$ son independientes, con distribución continua en $[\alpha,\beta]$, $\alpha>0$; $N$, $B$ y $r$ son fijos. **Modelo G** (generador, `generator.py::generar`): pesos $\mathrm{round}(U(0.1,0.9),2)\in[0.1,0.9]$, $a=\mathrm{round}(U(5,15),1)\ge5$, $c\in\{2..7\}$, topes enteros en $\{10..24\}$ y, por defecto, $L=\mathrm{round}(3.6k)$. Las cifras de conteo están comprobadas en `tests/test_casos_complejidad.py` (y en `tests/test_conteos_pendientes.py`). Demostraciones completas: PDF, Sección 3.4. El caso promedio exige fijar una distribución; se declara en cada caso (D-36).

**Lema (`heapq` de CPython; leído en `Lib/heapq.py` y en `Modules/_heapqmodule.c`, 3.12).** `heappop` y `heapreplace` llaman a `_siftup(heap,0)`, cuyo ciclo de descenso sube el hijo menor *hasta llegar a una hoja* y solo después vuelve a subir el elemento. Sobre $h$ elementos, el descenso hace entre $\lfloor\log h\rfloor-1$ y $\lfloor\log h\rfloor$ pasos ⇒ $\Theta(1+\log h)$ para cualquier valor de las claves. (Verifier: `heappop` con $n\ge2$ elementos hizo al menos $\lfloor\log(n-1)\rfloor$ comparaciones en los casos probados; es evidencia empírica.)

- **Reparto** (`asignar`): $T=\Theta(1+N+\sum_{j\le J}(1+\log h_j))$, con $h_j\le N$ el tamaño del montículo en la extracción $j$ (sumando 1 si $h_j=0$). Mejor caso $\Theta(1+N)$ (testigo $r\equiv0$, para todo $B$). Peor caso $\Theta(N+B(1+\log N))$ (testigo: $r_i>B$, que obliga a usar siempre `heapreplace` con $h_j=N$). Caso promedio en el modelo A con $r_i>B$: igual al peor, porque $J$ y los $h_j$ no dependen de $a$. Con topes que se agotan, `heappop` encoge el montículo: con $r\equiv1$ y $B\ge N$ el costo es $\Theta(N\log N)$ aunque $B$ sea enorme; por eso el peor caso en $(N,B)$ exige topes holgados. En las rondas el reparto se hace sobre $S$ (`rounds.py`, l. 165): peor caso $\Theta(k+B(1+\log k))$. **El mejor caso en una ronda no es $\Theta(1+|S|)$:** todo $i\in S$ tiene tope $\ge1$ (D-21, D-22), así que $J\ge m=\min(B,|S|)$ y las primeras $\lceil m/2\rceil$ extracciones operan sobre $\ge\lfloor|S|/2\rfloor$ elementos: $T_{\text{mejor}}=\Theta(|S|+m(1+\log|S|))$, que con $B\ge|S|$ es $\Theta(|S|\log|S|)$; testigo, topes $\equiv1$.
- **DP del reparto** (`exact.py::dp_reparto`, referencia): $\Theta(N(B+1)+B\sum_i\min(B,r_i))$; mejor $\Theta(N(B+1))$ ($r\equiv0$), peor $\Theta(N(B+1)^2)$ ($r_i\ge B$); no depende de $a$.
- **Voraz** (`voraz`/`seleccionar`): sea $I$ el número de llamadas a `ganancias_todas` y $p=|S|$ al salir. Entonces $p\le I\le\min(k_{\max},p+1)$ y $T=\Theta(N+M+I\cdot NM)$. Mejor caso $\Theta(NM)$ (testigos: $c_i>L$ para todo $i$, con $I=1$ y $S=\emptyset$; o un nodo estrella con $w=1$ hacia todos en el modo `k`, con $I=2$ y $|S|=1$). Peor caso $\Theta(kNM)$ en los modos `k` y `ambos` (testigo para todo $(N,M)$: $w\equiv\frac12$ con algún $a_j>0$; si $M=N$, también $w_{ij}<1$ fuera de la diagonal; en `ambos`, además $L\ge\sum c$); en el modo `costo`, $\Theta(\min(N,L+1)NM)$ si $c\ge1$ y $\Theta(N^2M)$ si hay costos $0$ (D-37). **Caso promedio en el modelo G** (corregido en C-0021 tras una discrepancia hallada por el verifier): como $1-w\ge0.1$ y $a\ge5$, para $i\notin S$ se tiene $\Delta(i\mid S)\ge5\cdot0.1^{|S|}>0$. *Modo `k`:* $I=k$ para toda instancia de G, luego $\Theta(kNM)$. *Modo `ambos`:* si el costo restante es $\ge7\ge\max c$, todo candidato cabe; luego $I\ge\max(1,\min(k,\lfloor L/7\rfloor))$. **El mínimo con $k$ es necesario** (con $k=2$ y $L=100$, $I=2$, no $14$; `tests/test_ejemplos_informe.py`). Con el $L$ por defecto, $\lfloor L/7\rfloor<k$ y la cota es $\ge k/4$, es decir $\Theta(k)$; como $I\le k$, resulta $\Theta(kNM)$. *Modo `costo`:* $\min(N,\lfloor L/7\rfloor)\le p\le\min(N,\lfloor L/2\rfloor)$ y $T_{\text{prom}}=\Theta(\min(N,L+1)NM)$ para $L\ge7$. En los modos con costo, `seleccionar` suma 2 voraces y 1 singleton: las mismas clases. Límite de punto flotante: $5\cdot0.1^{|S|}$ es representable mientras $|S|$ no sea del orden de 320 (calculado en la máquina, $5\cdot0.1^{s}$ es positivo hasta $s=323$ y vale $0$ desde $s=324$, por *underflow*; irrelevante para los tamaños del proyecto).
- **Fuerza bruta** (con poda por costo): $S$ se visita sii $|S|\le k_{\max}$ y $c(S)\le L$; $T=\Theta(N+M\cdot V+X)$ con $V-1\le X\le V_{\max}-1$ y $V_{\max}=\sum_{r\le k_{\max}}\binom nr$. Mejor caso $\Theta(N+M)$ en `costo`/`ambos` ($c_i>L$, $V=1$). Peor caso $\Theta(N+M\,V_{\max})$ ($L\ge\sum c$); en el modo `costo`, $V_{\max}=2^n$. En el modo `k` el costo es **invariante**. Caso promedio: $\mathbb E[V]=\sum_{|S|\le k_{\max}}\Pr[c(S)\le L]$; en el modelo G, $\sum_{r\le\min(k,\lfloor L/7\rfloor)}\binom Nr\le V\le\sum_{r\le\min(k,\lfloor L/2\rfloor)}\binom Nr$. No damos fórmula cerrada y tampoco lo medimos: la validación experimental (Sección 5, E3) mide la fuerza bruta en el modo `k`, donde no hay poda y $V$ es determinista.
- **Certificados** (solo costo; su validez está en 3.6): el del reparto es $\Theta(|S|)$, invariante y sin depender de $B$ (`_max_entero` prueba a lo sumo 4 candidatos enteros). El de la selección cuesta $\Theta(NM+|S|M)+C_{\text{PL}}$; `linprog(method="highs")` elige entre símplex dual y punto interior (documentación de SciPy) y **no acotamos $C_{\text{PL}}$** (la PL es resoluble en tiempo polinomial en general, Khachiyan 1979, fuera de la bibliografía del enunciado; eso no acota el método que elija HiGHS). El certificado es una verificación, no parte del algoritmo.
- **Solución completa** ($T_r$ rondas, $M=N$, sin certificados): $T=\Theta(N^2+|E|+\sum_t(I_tN^2+\Lambda_t))$, con $\Lambda_t=\sum_j(1+\log h_{t,j})\le J_t(1+\log|S_t|)$. Con $1\le I_t\le k$ (o $\le2k+1$ en `ambos`) y $J_t\le B$ salen las filas de la tabla. Mejor caso, testigos para **todo** $B$: $c_i>L$ (`ambos`: $S_t=\emptyset$, $J_t=0$), o todas las aristas con peso 1 y $R\equiv1$ (`k`: $I_t=2$, $|S_t|=1$, $J_t\le1$). **Promedio en el modelo G** (`k`, o `ambos` con el $L$ por defecto; $q=0$; $N\ge T_rk$): $I_t=\Theta(k)$, y como en G $R_i\le24$, $J_t\le24k$ y $\Lambda_t\le24k(1+\log k)\le24kN$; con $|E|\le N(N-1)/2$, $T_{\text{prom}}=\Theta(T_rkN^2)$, sin depender de $B$. `run` llama además a `comparar_exacto` (exponencial), que solo se ejecuta si $N\le20$.

| Algoritmo | $T_{\text{mejor}}$ | $T_{\text{peor}}$ | $T_{\text{prom}}$ | $S(n)$ | Instancia testigo |
|---|---|---|---|---|---|
| Reparto `asignar` | $\Theta(1+N)$ | $\Theta(N+B(1+\log N))$ ($N\ge1$) | $=T_{\text{peor}}$ (A, $r_i>B$) | $\Theta(N+J)$ | $r\equiv0$ / $r_i>B$ |
| Reparto en ronda (sobre $S\ne\emptyset$) | $\Theta(\lvert S\rvert+m(1+\log\lvert S\rvert))$, $m=\min(B,\lvert S\rvert)$ | $\Theta(k+B(1+\log k))$ | $=T_{\text{peor}}$ (A, topes $>B$) | $\Theta(k+B)$ | topes $\equiv1$ / $\lvert S\rvert=k$, topes $>B$ |
| DP del reparto | $\Theta(N(B+1))$ | $\Theta(N(B+1)^2)$ | invariante en $a$ | $\Theta(N(B+1))$ | $r\equiv0$ / $r_i\ge B$ |
| Voraz, `k`/`ambos` | $\Theta(NM)$ | $\Theta(kNM)$ | $\Theta(kNM)$ (G) | $\Theta(NM)+\Theta(N+M+kN)$ | estrella o $c_i>L$ / $w\equiv\frac12$ (o $w_{ij}<1$ si $M=N$), $L\ge\sum c$ |
| Voraz, `costo` | $\Theta(NM)$ | $\Theta(\min(N,L+1)NM)$; $\Theta(N^2M)$ con $c_i=0$ | $\Theta(\min(N,L+1)NM)$ (G, $L\ge7$) | $\Theta(NM)+\Theta(N^2)$ | $c_i>L$ / $c\equiv1$, $w\equiv\frac12$ |
| Fuerza bruta `k` | invariante | $\Theta(N+M\sum_{r\le k}\binom Nr)$ | invariante | $\Theta(N+kM)$ | cualquiera |
| Fuerza bruta `costo`/`ambos` | $\Theta(N+M)$ | $\Theta(N+M\,V_{\max})$ | entre las cotas de G (sin fórmula cerrada) | $\Theta(N+k_{\max}M)$ | $c_i>L$ / $L\ge\sum c$ |
| Certificado del reparto | $\Theta(\lvert S\rvert)$ | $\Theta(\lvert S\rvert)$ | $\Theta(\lvert S\rvert)$ | $\Theta(\lvert S\rvert)$ | cualquiera |
| Certificado de la selección | $\Theta(NM)+C_{\text{PL}}$ | $\Theta(NM)+C_{\text{PL}}$ | — | $\Theta(N+M)$+PL | $C_{\text{PL}}$ no acotado |
| Solución completa (`k`/`ambos`, $M=N$) | $\Theta(N^2+\lvert E\rvert+T_rN^2)$ | $\Theta(N^2+\lvert E\rvert+T_r(kN^2+B(1+\log k)))$ | $\Theta(T_rkN^2)$ (G, $N\ge T_rk$) | $\Theta(N^2+T_r(kN+B))$ | $c_i>L$ (`ambos`) o pesos 1 y $R\equiv1$ (`k`), todo $B$ / $w_{ij}<1$, $R_i>T_rB$ |

La columna $S(n)$ es la del **peor** caso (en el mejor caso puede ser menor; p. ej., la fuerza bruta con $c_i>L$ usa $\Theta(N+M)$).

### 3.5 Cota $1-1/e$ del voraz (modo `k`)
**Teorema (Nemhauser, Wolsey y Fisher 1978, citado; prueba estándar escrita por nosotros).** (H1) $f(\emptyset)=0$; (H2) monótona; (H3) submodular; (H4) solo $|S|\le k$, $1\le k\le N$. El voraz de $k$ pasos (cualquier desempate) cumple $f(S_k)\ge[1-(1-\frac1k)^k]\,\mathrm{OPT}\ge(1-\frac1e)\mathrm{OPT}\approx0.632\,\mathrm{OPT}$.
*Dem.* $O$ óptimo, $\delta_t=\mathrm{OPT}-f(S_t)$. (1) $\mathrm{OPT}=f(O)\le f(O\cup S_t)$ (H2). (2) $O\setminus S_t=\{o_1..o_r\}$, $r\le k$: $f(O\cup S_t)-f(S_t)=\sum_m\Delta(o_m\mid S_t\cup\{o_1..o_{m-1}\})\le\sum_m\Delta(o_m\mid S_t)$ (H3). (3) Cada $o_m\notin S_t$ era candidato: $\Delta(o_m\mid S_t)\le f(S_{t+1})-f(S_t)$, que es $\ge0$ (H2) ⇒ $r\cdot(\cdot)\le k\cdot(\cdot)$. (4) $\mathrm{OPT}\le f(S_t)+k[f(S_{t+1})-f(S_t)]$ ⇔ $\delta_{t+1}\le(1-\frac1k)\delta_t$. (5) $\delta_0=\mathrm{OPT}$ (H1) ⇒ $\delta_k\le(1-\frac1k)^k\mathrm{OPT}$. (6) $1-z\le e^{-z}$ ⇒ $(1-\frac1k)^k\le e^{-1}$; multiplicar por $\mathrm{OPT}$ conserva la desigualdad porque $\mathrm{OPT}\ge f(\emptyset)=0$ (H1, H2). ■

**Aplicación a nuestra $f$:** (H1)–(H3) = lema de propiedades de $f$ ($a>0$, $w\in[0,1]$, validados); (H4) = modo `k`; el algoritmo *VorazSelección* da $k$ pasos de máxima ganancia ($k<N$) ⇒ **garantía $1-1/e$ en el modo `k`**. El código no siempre hace $k$ pasos y, en las rondas, trabaja sobre los candidatos disponibles; la observación siguiente demuestra que la garantía se conserva.

**Parada temprana y universo de candidatos: la cota se conserva (demostrado por nosotros).** El código difiere del pseudocódigo en dos puntos: (i) en una ronda el universo no es $V$ sino el conjunto $C\subseteq V$ de candidatos disponibles (máscara `cand`, `rounds.py` l. 154–158); (ii) `select.py::voraz` puede terminar con menos de $k$ elementos. Sea $\OPT_C=\max\{f(T):T\subseteq C,|T|\le k\}$. En el modo `k` (criterio de ganancia, sin costo) el ciclo termina por una de tres causas y en las tres $f(S)\ge[1-(1-1/k)^k]\OPT_C$:
1. $|S|=k$: se hicieron $k$ pasos de máxima ganancia entre $C\setminus S$; (H1)–(H3) valen en todo subconjunto de $V$, luego en $C$; $k\le|C|$ da (H4); se aplica el teorema con $C$ como universo.
2. No quedan candidatos ($S=C$, ocurre si $|C|<k$): por (H2), $f(S)=f(C)=\OPT_C$.
3. La mayor ganancia es $\le0$ con $|S_t|=t<k$: los pasos (1) y (2) del teorema (que no usan la elección voraz) dan $\OPT_C\le f(S_t)+\sum_{o\in O\setminus S_t}\Delta(o\mid S_t)\le f(S_t)$; luego $f(S_t)=\OPT_C$: el voraz se detiene porque **ya es óptimo**.
En (2) y (3) la razón es 1; solo en (1) hace falta el teorema. La garantía es respecto a $\OPT_C$, el óptimo sobre los candidatos de la ronda (D-21); no se afirma nada respecto al óptimo sobre todo $V$ cuando hay nodos no disponibles. En aritmética exacta las ganancias son $\ge0$, así que "$\le0$" significa "$=0$"; el código compara en `float64`. (Verifier: en `tests/test_parada_temprana.py`, cuando el voraz para antes de $k$ pasos su valor coincide con el óptimo de la fuerza bruta; acompaña a la demostración, no la reemplaza.)

**Verificación empírica de la cota (medida por el verifier; origen: `tests/test_seleccion.py`, T12).** Sobre 3 familias sintéticas de 250 instancias ($3\times250$), modo `k`: razón mínima voraz/exacto $0.8885$ (familia rala; cifra registrada en `agent/CHANGELOG.md`, C-0008), ninguna por debajo de $1-(1-1/k)^k$ (`test_restricciones_razon_y_certificado`). Instancia ajustada D-15 (`instancia_ajustada` en `src/ada_g2/generator.py`; `python -m ada_g2 ajustada`; `test_instancia_ajustada_razon_exacta`): razones exactas $3/4$, $19/27$, $2101/3125$ para $k=2,3,5$ = $1-(1-1/k)^k$: la cota es ajustada para este voraz. Modos `costo` y `ambos`: razones mínimas medidas $0.8864$ y $0.8148$ (misma fuente), **solo medición**; se repitieron después de corregir H5 con el mismo resultado (entrada C-0031 de `agent/CHANGELOG.md`; no hay archivo en `results/`). La garantía demostrada de cada modo (½(1−1/e) en `costo`; ninguna constante en `ambos`, solo $\mathrm{OPT}/k$) está en la Sección 6.

**Si falla una hipótesis (observación, `obs:nwf-hipotesis`; demostrado por nosotros).** Sea $\beta_k=1-(1-\frac1k)^k$. (H1): solo la usa el paso (5); con $f(\emptyset)=c$ se obtiene $f(S_k)\ge\beta_k\mathrm{OPT}+(1-\beta_k)c$, así que **con $c>0$ la cota vale para $f$ misma**; lo que falla es $c<0$: la cobertura del contraejemplo siguiente menos 6 (monótona y submodular, mismas elecciones) da voraz $-1$ frente a $\mathrm{OPT}=0$. (H2): $k\ge2$, $N\ge k+1$, $0<\varepsilon<\frac14$, $f(S)=|S|$ si $1\notin S$ y $1+\varepsilon$ si $1\in S$: $f(\emptyset)=0$, submodular, no monótona; el voraz toma 1 y se queda en $1+\varepsilon$ frente a $\mathrm{OPT}=k$, razón $\to0$; se rompe el paso (1). (H3): $V=\{1,2,3\}$, $f(S)=10\cdot\mathbf 1[\{1,2\}\subseteq S]+\mathbf 1[3\in S]$, $k=2$: voraz elige 3 y luego 1 → $f=1$; $\mathrm{OPT}=10$; razón $0.1$. (H4): presupuesto de costos en lugar del cupo; es `ce:va-ganancia` (Sección 6): $L+1$ nodos sin aristas, $a=(2,1,\dots,1)$, $c=(L,1,\dots,1)$; el voraz del teorema toma el nodo 1 y agota $L$: $2$ frente a $L$. Se rompe el paso (3) ("cada $o_m$ era candidato": con costos puede no caber). Por eso la variante usa el mejor entre el voraz por razón y el mejor nodo individual (Khuller et al. 1999): ½(1−1/e) en `costo`; ninguna constante en `ambos` (Sección 6).
**Contraejemplo (el voraz de la Parte 2 no es óptimo).** $U=\{1..6\}$, $S_1=\{1,2,3,4\}$, $S_2=\{1,2,5\}$, $S_3=\{3,4,6\}$, $k=2$: voraz $S_1$ (4), luego empate 1–1 → $S_2$: $f=5$. Óptimo $S_2\cup S_3$: 6. Razón $5/6\ge1-(1/2)^2=0.75$.
**No se puede mejorar en general.** Feige 1998: para Cobertura Máxima ninguna razón $1-1/e+\varepsilon$ en tiempo polinomial salvo P=NP (verificado a nivel de resumen). Como Cobertura Máxima es caso particular (lema de cobertura), la cota es la mejor posible en general.

### 3.6 Validez de los certificados por ejecución (D-14)
Un **certificado** es una cantidad que el programa calcula junto con la solución y que permite acotar su calidad sin resolver el problema por otro método. Hay dos por ronda (`certificates.py`). Se distinguen la **solidez** (si la comprobación pasa, la conclusión es cierta, sin importar qué algoritmo produjo la solución) y, en el reparto, la **completitud** (con la salida del voraz la comprobación siempre pasa). Las dos proposiciones están demostradas por nosotros; son argumentos estándar de dualidad y submodularidad que no atribuimos a ninguna fuente, porque no verificamos estos enunciados en la bibliografía.

**Reparto: dualidad débil y brecha cero.** Para $\lambda\ge0$: $\omega_i^{\lambda}(z)=u_i(z)-\lambda z$, $m_i(\lambda)=\max_{z\in\{0..r_i\}}\omega_i^{\lambda}(z)$, $\mathrm{UB}(\lambda)=\lambda B+\sum_im_i(\lambda)$.
- *Lema (las ganancias que extrae el voraz no crecen).* $\gamma_1\ge\gamma_2\ge\dots\ge\gamma_J$: la única clave nueva en cada iteración es $g_p(x_p+1)\le g_p(x_p)=\gamma_j$ por concavidad, y las demás ya eran $\le\gamma_j$.
- *Proposición (certificado del reparto).* (a) **Dualidad débil (solidez):** para todo $\lambda\ge0$ y todo reparto factible $x$, $U(x)\le\mathrm{UB}(\lambda)$; en particular $\OPT_1\le\mathrm{UB}(\lambda)$. Vale para $u_i$ cualesquiera (sin concavidad). Prueba: como $\lambda\ge0$ y $B-\sum x_i\ge0$, $U(x)\le U(x)+\lambda(B-\sum x_i)=\lambda B+\sum_i\omega_i^\lambda(x_i)\le\mathrm{UB}(\lambda)$. (b) **Brecha cero (completitud):** con $u_i(0)=0$ y $g_i\ge0$ no creciente, y $x$ la salida del voraz, $\mathrm{UB}(\lambda^\ast)=U(x)$ para el $\lambda^\ast$ que elige `certificar_reparto`: caso 1 ($J=B\ge1$) $\lambda^\ast=\gamma_B$, la ganancia de la última unidad; caso 2 ($J<B$, topes agotados) $\lambda^\ast=0$; caso 3 ($B=0$) $\lambda^\ast=\max\{g_i(0):r_i>0\}$ o $0$. La idea del caso 1: las unidades tomadas valen $\ge\lambda^\ast$ y la primera no tomada de cada nodo vale $\le\lambda^\ast$, así que cada $x_i$ maximiza $\omega_i$ y además $\lambda^\ast(B-\sum x_i)=0$ (holgura complementaria). (c) **Consecuencias:** la salida del voraz cumple $U(x)=\OPT_1$; y para **cualquier** reparto factible $x$, si para algún $\lambda\ge0$ se comprueba $\mathrm{UB}(\lambda)-U(x)\le\mathrm{tol}$, entonces $U(x)\ge\OPT_1-\mathrm{tol}$ (tolerancia $\mathrm{tol}$, para no confundirla con $\tau$). ■
- *Lectura.* El código calcula $\mathrm{UB}(\lambda^\ast)$ (l. 41–47) y exige $|\mathrm{UB}-U|\le10^{-9}\max(1,|\mathrm{UB}|)$ (l. 48–49). Si la comprobación pasa, el reparto es óptimo salvo esa tolerancia, **sin confiar en el voraz**. Es también una segunda demostración de la optimalidad. Sin concavidad vale (a) pero falla (b): en el contraejemplo de 3.1 ($g_1=(1,10)$, $g_2=(2,1)$, $B=2$) el voraz da $U=3$ con $\lambda=1$, $\mathrm{UB}(1)=2+9+1=12\ge11=\OPT_1$ y brecha $9>0$: la comprobación falla, como corresponde. En el caso de la profesora, las rondas 1 y 2 son el caso 1 con topes holgados y la ronda 3 el caso 1 con $\sum r_i=B$. (Evidencia empírica: `tests/test_certificados_adversarial.py`; acompaña, no reemplaza.)
- *Lema (`_max_entero`).* Con $\omega(z)=a\ln(1+z)-\lambda z$ y $z^\ast=a/\lambda-1$, el máximo sobre $\{0..r\}$ se alcanza en $D=\{0,r,\mathrm{rec}(\lfloor z^\ast\rfloor),\mathrm{rec}(\lceil z^\ast\rceil)\}$ ($\mathrm{rec}$ = recorte a $[0,r]$), $|D|\le4$, porque $\omega$ crece hasta $z^\ast$ y decrece después.

**Selección: cota a posteriori por programación lineal.** Sea $C$ el conjunto de candidatos, $k_{\max}$ y $L$ los límites efectivos; $T\subseteq C$ es factible si $|T|\le k_{\max}$ y $c(T)\le L$. Para $S\subseteq C$ y $\Delta_e=\Delta(e\mid S)$, sea $P(S)=\max\{\sum_{e\in C\setminus S}\Delta_ez_e:\sum z_e\le k_{\max},\sum c_ez_e\le L,0\le z_e\le1\}$ (sin la restricción de costo si $L=+\infty$).
- *Proposición (certificado de la selección).* Con $f$ monótona y submodular y $c_e\ge0$, para todo $S\subseteq C$, factible o no: (a) $f(T)\le f(S)+P(S)$ para todo $T$ factible; en particular $\OPT\le f(S)+P(S)$. (Prueba: monotonía, suma telescópica con submodularidad, y el indicador de $T\setminus S$ es factible para el PL.) (b) Si $S$ es factible, la **razón certificada** $\rho=f(S)/(f(S)+P(S))$ cumple $0\le\rho\le1$ y $f(S)\ge\rho\cdot\OPT$; si $P(S)=0$, $S$ es óptimo. (c) $P(S)$ no cambia con las simplificaciones del código: usar solo las variables con $\Delta_e>0$, omitir el cupo si $k_{\max}\ge$ número de variables, omitir el costo si $L=+\infty$. ■
- *Lectura y límites.* No se usa que $S$ venga del voraz; por eso el certificado vale en los tres modos, **también en `ambos`, donde no hay garantía constante a priori** (`ce:va-ambos`). $\rho$ es una cota **inferior** de la razón real, no la razón: en el caso de la profesora la razón certificada es $0.9578$ y la real, contra la fuerza bruta, es $1.0000$.
- ***Límite numérico, dicho con claridad.*** La proposición habla del valor exacto $P(S)$. El código usa el que devuelve HiGHS, calculado en punto flotante y óptimo solo hasta las tolerancias del solver (las tolerancias de factibilidad primal y dual valen $10^{-7}$ por defecto, según la documentación de la versión instalada, SciPy 1.18.1). Por lo tanto la cota $f(S)+P(S)$ y la razón $\rho$ reportadas son válidas **hasta esa tolerancia** y **no** son un certificado en aritmética exacta. Lo mismo vale, en menor medida, para el certificado del reparto (tolerancia relativa $10^{-9}$).
- *Cómo se podría independizar del solver (no implementado).* Para $\mu,\nu\ge0$: $P(S)\le\mu\,k_{\max}+\nu L+\sum_e\max(0,\Delta_e-\mu-\nu c_e)$ (se suman al objetivo cantidades no negativas y se reordena); el lado derecho acota a $P(S)$ con cualquier par $(\mu,\nu)$, por ejemplo los multiplicadores del solver, y se evalúa en $O(N)$. En el modo `k`, tomando como $\mu$ la $(k_{\max}+1)$-ésima mayor $\Delta_e$, vale la suma de las $k_{\max}$ mayores: ahí $P(S)$ se obtiene ordenando, sin solver. (Evidencia empírica: `tests/test_certificados_adversarial.py`.)

---

## 4. Ejecución del caso de la profesora

Salida de `python -m ada_g2 run` sobre `project-docs/entrada_G2_red_15_nodos.json`. Cada cifra sale de `results/caso_entrada_G2_red_15_nodos/` (`resultado.json`, `tiempo.csv`, `traza.md`, `traza.csv`); nada se calculó a mano. Esos archivos son los **versionados**, generados por la versión 0.1.0 del código (campo `version` de `resultado.json`); al ejecutar el comando se sobrescriben con los de la máquina de quien ejecuta (los tiempos cambian; las selecciones y repartos no). Parámetros (`resultado.json`, `parametros`): $N=15$, $T=3$, $k=5$, $B=30$, $L=24$, 105 aristas, modo `ambos` (D-03), $q=0$ (D-07), política `concentrado` (D-22), semilla 20261105. Entorno: Python 3.12.10, Windows-11-10.0.26300-SP0. `avisos` vacío; `todo_cumple = true`.

### 4.1 Resultado por ronda (origen: `resultado.json`)
| Ronda | Selección $S_t$ | $f(S_t)$ | $\sum c_i$ | Reparto N09/N11/N13/N14/N15 | Topes efectivos | $\sum u_i$ |
|---|---|---|---|---|---|---|
| 1 | N09, N11, N13, N14, N15 | 145.5795 | 23 | 7 / 5 / 5 / 7 / 6 | 18 / 18 / 18 / 18 / 18 | 88.5640 |
| 2 | N09, N11, N13, N14, N15 | 145.5795 | 23 | 7 / 5 / 5 / 7 / 6 | 11 / 13 / 13 / 11 / 12 | 88.5640 |
| 3 | N09, N11, N13, N14, N15 | 145.5795 | 23 | 4 / 8 / 8 / 4 / 6 | 4 / 8 / 8 / 4 / 6 | 85.6108 |
| Totales | | $\sum_t f=436.7386$ | | | | $\sum_t u=262.7387$ |

Lectura: (i) con $q=0$ y ningún nodo agotado, $S_1=S_2=S_3$ (D-21); solo cambia el reparto porque los topes restantes bajan (D-06). (ii) Los topes **sí** son activos en la ronda 3: restan $4,8,8,4,6$ (suman $30=B$) y el reparto coincide con ellos. (iii) Cada participante termina con gasto total 18 = `presupuesto_total_nodo` (`totales.gasto_por_nodo`).

### 4.2 Traza resumida de la ronda 1 (origen: `traza.md`, 6 decimales)
Selección (`voraz_ganancia`, elegida; "mejor competidor" = segunda mayor ganancia entre los candidatos factibles):
| Paso | Elegido | Ganancia marginal | Costo acum. | $f$ acum. | Mejor competidor |
|---|---|---|---|---|---|
| 1 | N11 | 103.490000 | 4 | 103.490000 | N09 (95.7000) |
| 2 | N14 | 24.278250 | 7 | 127.768250 | N09 (23.3850) |
| 3 | N09 | 9.932737 | 10 | 137.700987 | N07 (9.3122) |
| 4 | N15 | 5.530613 | 16 | 143.231600 | N13 (4.1325) |
| 5 | N13 | 2.347920 | 23 | 145.579520 | N12 (2.2442) |

Las ganancias decrecen paso a paso (submodularidad) y su suma es $f(S)$. Alternativas (`rondas[0].detalle_seleccion`): `voraz_razon` $S=\{$N05, N09, N14, N11, N15$\}$, $f=145.1056$, costo 18; `singleton` $S=\{$N11$\}$, $f=103.4900$, costo 4. Se elige la de mayor $f$ (D-23).

Reparto unidad a unidad (tope 18 cada uno):
| Unidad | Nodo | $x$ antes | Ganancia marginal | Utilidad acum. |
|---|---|---|---|---|
| 1 | N14 | 0 | 7.000787 | 7.000787 |
| 2 | N09 | 0 | 6.862157 | 13.862944 |
| 3 | N15 | 0 | 6.584898 | 20.447842 |
| 4 | N13 | 0 | 5.753122 | 26.200963 |
| 5 | N11 | 0 | 5.267919 | 31.468882 |
| … | | | | |
| 30 | N09 | 6 | 1.321961 | 88.563953 |

Reparto final N09=7, N11=5, N13=5, N14=7, N15=6, utilidad 88.563953. La última ganancia (1.3220) es el $\lambda$ del certificado de dualidad.

### 4.3 Verificación de restricciones (origen: `resultado.json`, `verificacion_restricciones`; valores de la ronda 1)
El código comprueba por ronda las once condiciones de `rounds.py::verificar_ronda` más la coherencia numérica $f$ incremental = $f$ directa (que `ejecutar` añade), y al final la restricción global del presupuesto total por nodo. Cada fila es un cálculo sobre los datos de la ronda; si una falla, la ejecución termina con código 3 (D-25). Las cuatro filas del bloque inferior (tipo entero, nodos distintos, índices válidos, coherencia con la traza) se añadieron para la entrega final.

| Restricción | Valor | Límite | Cumple |
|---|---|---|---|
| $\lvert S\rvert\le k$ | 5 | 5 | sí |
| $\sum c\le L$ | 23 | 24 | sí |
| $\sum x\le B$ | 30 | 30 | sí |
| $x_i\le$ tope$_i$ (valor = máx. $x_i-$tope$_i$) | −11 | 0 | sí |
| $x_i\le$ restante$_i$ | sin violaciones | — | sí |
| $x_i\ge0$ entero (no negativo y entero; mín. de $x$) | 5 | 0 | sí |
| $S\subseteq$ disponibles | sin violaciones | — | sí |
| $x_i$ entero (tipo) | sin violaciones | — | sí |
| $S$ sin repetidos | sin violaciones | — | sí |
| $S$ índices válidos | sin violaciones | — | sí |
| $\sum x=$ unidades de la traza | 30 | 30 | sí |
| $f$ incremental = $f$ directa | $2.8422\times10^{-14}$ | $10^{-9}$ | sí |

Rondas 2 y 3 también cumplen (en la 3 el valor del tope es 0: tope activo, y el mínimo de $x$ es 4). Global $\sum_t x_{i,t}\le R_i$: sin violaciones.

### 4.4 Certificados y comparación con el exacto
El código **calcula y comprueba** los dos certificados en cada ejecución (`certificates.py`); no los demuestra. Su validez matemática es la de las proposiciones de 3.6 y vale hasta la precisión numérica allí indicada.
- **Parte 1 (dualidad de Lagrange; `certificado_reparto`).** $\lambda=1.3220$ (rondas 1-2) y $0.8952$ (ronda 3); cota = utilidad en las tres; **brecha 0** (tolerancia $10^{-9}$). Por dualidad débil, un reparto cuya utilidad iguala la cota es óptimo.
- **Parte 2 (LP; `certificado_seleccion`).** $f(S)=145.5795$; extra $6.4076$; **cota superior 151.9871**; **razón certificada 0.9578**: $f(S)\ge0.9578\cdot\OPT$, con cupo y costo a la vez. Vale aunque no haya garantía constante a priori (`ce:va-ambos`) porque su demostración no usa cómo se obtuvo $S$. Advertencias: la cota vale hasta la tolerancia del solver HiGHS, y la razón certificada es una cota inferior de la real (aquí $1.0000$).
- **Exacto, modo `ambos` (`comparacion_exacto`).** 3 893 subconjuntos factibles evaluados de 4 944 posibles de tamaño $\le5$ (con el vacío; 4 943 no vacíos). $S^\ast=\{$N09, N11, N13, N14, N15$\}$, $f^\ast=145.5795$, **razón 1.0000**. Reparto = DP en las tres rondas (88.5640, 88.5640, 85.6108; diferencia $1.4211\times10^{-14}$, `reparto_optimo = true`).
- **Exacto, modo `k` (origen: `tests/test_caso_profesora.py`; reproducible con `--modo k`; no está en `results/`).** $S^\ast=\{$N09, N11, N12, N13, N15$\}$, $f^\ast=145.9072$, 4 944 subconjuntos; razón del voraz **0.99775**. Garantía teórica en este modo: $2101/3125=0.67232\ge1-1/e$.
Una razón de 1.0000 en un caso es una medición, no una garantía. Garantías a priori por modo: $1-(1-1/k)^k$ en `k`; ½(1−1/e) en `costo`; en `ambos` (el de esta ejecución) ninguna constante, solo $f\ge\mathrm{OPT}/k$.

### 4.5 Tiempos (origen: `tiempo.csv`, mediana de 5 repeticiones, ms)
Medición con `time.perf_counter` (D-11); mediana. Protocolo de `cli.py`: `carga_json` se mide 5 veces sin calentamiento; luego una corrida completa de calentamiento sin medir y 5 corridas medidas fase por fase; `referencia_exacta` se mide una sola vez. `pipeline_total` es la llamada completa a `rounds.ejecutar` e incluye la comprobación de $f$ incremental = $f$ directa, que no tiene fase propia: las medianas de las fases no suman el total. El archivo guarda segundos; aquí se convierten a ms con cuatro decimales.
| Fase | ms | Fase | ms |
|---|---|---|---|
| carga_json | 0.5003 | seleccion_r1 | 0.3740 |
| seleccion (3 rondas) | 1.1350 | reparto_r1 | 0.0353 |
| reparto (3 rondas) | 0.1074 | seleccion_r2 | 0.3749 |
| verificacion | 0.0726 | reparto_r2 | 0.0346 |
| certificados | 4.7776 | seleccion_r3 | 0.3840 |
| pipeline_total | 6.2548 | reparto_r3 | 0.0364 |
| referencia_exacta (1 corrida) | 48.8397 | | |

Los certificados (programa lineal incluido) dominan el pipeline; selección y reparto sin certificados cuestan $1.1350+0.1074=1.2424$ ms. Con una sola instancia ($N=15$) estos tiempos no permiten estimar la curva $T(n)$; esa estimación es el objeto de la validación experimental (Sección 5). Los tiempos dependen de la máquina.

### 4.6 Advertencia de saturación (R-02)
Grafo completo con pesos $\ge0.2$: $f$ se satura. $f(V)=\sum a_j=147.8$ (JSON de entrada) y la ronda 1 alcanza $145.5795/147.8=0.9850$. Las tres heurísticas dan valores cercanos (`voraz_razon` 145.1056, diferencia 0.4740) y el óptimo coincide con el voraz: el caso **discrimina poco**. La verificación de $1-1/e$ se hace en familias sintéticas y en la instancia ajustada D-15, no en este grafo.

---

## 5. Validación experimental

Resumen de `informe/secciones/05_validacion_experimental.tex` (las tablas completas y las figuras están allí). Fuente: `results/experimentos/` (`RESUMEN.md`, CSV, metadatos). **[M]** = medido; **[H]** = hipótesis no comprobada. Se valida la **clase** de crecimiento, no las constantes (CPython, una máquina). Dos clases de evidencia que no se mezclan: **conteos deterministas** de operaciones (E1d, `visitados`, llamadas a `ganancias_todas`), que no dependen de la máquina, y **tiempos** de CPython, que dependen de la caché y del intérprete.

**Protocolo.** Semilla 20261105, versión 0.1.0; `time.perf_counter`, un calentamiento, mediana de ≥5 repeticiones (7 en E1, E2, E2c y E2d; 5 en E3, E3b y E3c; E1d no mide tiempo); solo se cronometra la llamada al algoritmo; `gc.collect()` fuera del cronómetro; 1 hilo de BLAS (con varios, el producto matriz-vector, limitado por memoria, depende de la carga del sistema; los hilos reales no se consultaron, solo las variables de entorno). Entorno (`metadatos_seed20261105_v0.1.0.json`): Python 3.12.10, NumPy 2.5.4, SciPy 1.18.1, Windows-11-10.0.26300-SP0, 8 CPU lógicas. Reproducir: `.venv/Scripts/python.exe -m experimentos`; `--exp E1d` (o una lista de experimentos) repite solo esos; `--solo-resumen` regenera `RESUMEN.md`.

| Exp. | T(n) contrastado | Pend. medida (todos; mitad sup.) | Pend. modelo (todos; mitad sup.) | R² | Error rel. máx. |
|---|---|---|---|---|---|
| E1a | $c_1N+c_2B(1+\log_2N)$, B=2000 | 0.511; 0.812 | 0.289; 0.451 | 0.98826 | 25.82 % |
| E1c | ídem, B=20000 | 0.276; 0.424 | 0.147; 0.162 | 0.98942 | 14.08 % |
| E1b | ídem, N=1000, B creciente | 0.977; 0.976 | 0.987; 0.998 | 0.99852 | 9.53 % |
| E2a | $c\,kNM$, M=N, k=10 | 1.401; 1.710 | 2.000; 2.000 | 0.90654 | 90.01 % |
| E2b | $c\,kNM$, N=M=800, k creciente | 0.979; 0.963 | 1.000; 1.000 | 0.99697 | 9.81 % |
| E2c | $c\,kNM$, N=50, k=10, M creciente (500×) | 1.010; 1.092 | 1.000; 1.000 | 0.95688 | 39.95 % |
| E2d | $c\,kNM$, M=50 000, k=10, N creciente (160×) | 0.960; 1.003 | 1.000; 1.000 | 0.99772 | 18.41 % |
| E3 | $c\,MV$, $V=\sum_{r\le k}\binom Nr$ | 9.375; 13.039 | 10.314; 13.868 | 0.88813 | 49.72 % |
| E3b | $c\,MV$, N=12, k=4, V=794, M creciente (3000×) | 0.790; 1.506 | 1.000; 1.000 | 0.40539 | 94.39 % |
| E3c | $c\,MV$, M=5000, V creciente | 6.707; 10.816 | 6.943; 10.713 | 0.99881 | 23.67 % |

Origen: `results/experimentos/RESUMEN.md`, "Barridos de tiempo" (CSV `ajustes_seed20261105_v0.1.0.csv`). E1d no mide tiempo y no aparece aquí.

- **E1 (reparto).** [M] Lineal en B (E1b: pendiente 0.977 frente a 0.987). En N, el tiempo crece más que el modelo de dos constantes (E1a y E1c, mitad superior 0.812 y 0.424 frente a 0.451 y 0.162). **E1d (conteo, sin tiempos):** las comparaciones del montículo siguen $\Theta(N+B(1+\log N))$ en los 20 puntos: C y Python puro hacen exactamente las mismas, el reparto instrumentado es idéntico al original y 0 operaciones superan la cota $2\lfloor\log_2 h\rfloor$ del lema de `heapq`; contra $B(1+\log_2N)$ la pendiente es 0.9999 con B creciente (E1d_B) y 1.0951 con N creciente (E1d_N), por el "+1" del modelo, que no es una comparación; `heapify` cuesta entre 1.590 N y 1.657 N comparaciones (`E1d_resumen_seed20261105_v0.1.0.csv`). **T(n) en operaciones: confirmado.** El **tiempo** por iteración crece ×3.5 entre N=100 y N=102 400 (1129 a 3913 ns) y las comparaciones ×2.5 (6.81 a 16.98): el conteo explica ×2.5 de ×3.5; el factor restante (≈1.4 por comparación) **queda sin explicar**. [H] jerarquía de memoria, no comprobada con contadores.
- **E2 (voraz, modo `k`).** [M] Lineal en k (E2b, 0.979). **E2d (N con M=50 000 fijo): coincide** (pendiente 1.003 en la mitad superior; R² 0.99772); **E2c (M con N=50 fijo): parcial** (pendiente 1.010 y 1.092, pero el cociente va de 0.79 a 1.30; R² 0.95688). En ambos, las llamadas a `ganancias_todas` son exactamente k=10 (`conteo_ok=1` en los 17 tamaños). Con M=N (E2a) la pendiente de la mitad superior es 1.710 (no 2). **Rediagnóstico** (31 rondas intercaladas, `DIAG_seed20261105_v0.1.0.csv`): la lista `evaluados` cuesta 5.33, 4.76, 4.17 y 1.72 veces el producto con N=100, 200, 400 y 800, y 0.42 y 0.20 con N=1600 y 3200; **el producto domina desde N=1600** (producto/t_{k=1} = 0.64 y 0.78), y con N ≤ 800 pesa el sobrecosto Θ(kN) de Python. [H] ancho de banda de memoria con matrices grandes. **Sin explicar:** el costo por unidad de E2c (≈0.47 ns) es ≈25 % mayor que el de E2d (≈0.35 ns).
- **E3 (fuerza bruta).** [M] `visitados` = Σ C(N,r) en los 22 tamaños de E3, E3b y E3c (p. ej. 4 944 con N=15; 1 271 626 con N=24). **E3c (V creciente con M=5000): confirma el factor V** (pendiente 0.971; cociente máx/mín 1.41). **E3b (M creciente con V=794): parcial**: proporcional por tramos, con un salto ≈4× en el costo por elemento entre arreglos de ≈234 KB y ≈781 KB, localizado en las operaciones de NumPy por medición aislada; la causa **no está comprobada** y **el salto no se explica**. En E3 (M≤24) el cociente tiempo/(M·V) no se estabiliza: lo comprobado es la forma exponencial de V, no la proporcionalidad a M.
- **E4 (cota).** [M] 0 de 600 instancias bajo 1−(1−1/k)^k ni bajo 1−1/e; mínimo 0.847458, mediana 1.0. Instancia ajustada: razón = cota (k=2,3,4,5) hasta 1.1·10⁻¹⁶. Solo modo `k`.
- **E5 (reparto vs DP).** [M] 500 instancias; diferencia máxima 1.421·10⁻¹⁴; ninguna factibilidad violada.

**Qué se confirmó y qué no.** Confirmado: lineal en B (E1b), T(n) del reparto en operaciones (E1d), lineal en k (E2b), factor N del voraz (E2d), visitas = Σ C(N,r) (E3, E3b, E3c), factor V de la fuerza bruta (E3c), óptimo del reparto (E5), cota en modo `k` (E4). Parcial: reparto en N en tiempo (E1a, E1c: el conteo explica ×2.5 de ×3.5), factor M del voraz (E2c), voraz con M=N (E2a), factor M de la fuerza bruta (E3b). No evaluado en estos barridos: modos `costo` y `ambos`, E[V] con poda, políticas de gasto. El experimento de políticas de la variante (b) (E6): ver la Sección 7 y `results/experimentos/`. Figuras: `informe/figuras/` (copias de `results/experimentos/*.png`).

---

## 6. Variante (a): costos de participación distintos (modo `costo`)

Resumen de `informe/secciones/06_variante_costos.tex`. Evidencia por código: `tests/test_variante_a.py`.

**Qué pide el enunciado.** Cobertura máxima con presupuesto: cada nodo tiene costo $c_i$, hay un presupuesto $L$ y no hay cupo. El enunciado exige implementar y citar una de dos versiones de Khuller, Moss y Naor 1999: (i) el mejor entre el voraz por razón utilidad/costo y el mejor nodo individual, con garantía $\frac12(1-\frac1e)$; (ii) la versión con enumeración parcial, con garantía $1-\frac1e$. Se elige la (i). En el código es el modo `costo`.

**Qué se cita y qué se demuestra.** Khuller–Moss–Naor 1999 prueban sus garantías para cobertura con pesos aditivos; y se citan a través de Tang et al. (2021, arXiv:2008.05391; leídos el resumen, la introducción y la sec. 2), que atribuyen $\frac12(1-\frac1e)$ a Khuller–Moss–Naor 1999 y el voraz modificado y la constante $0.357$ a Wolsey 1982; los originales de Khuller–Moss–Naor y de Wolsey no se consultaron. Nuestra $f$ es cobertura *probabilística*, así que **escribimos la prueba** de la garantía para toda $f$ monótona, submodular y con $f(\emptyset)=0$ (que incluye la nuestra) con el método de Khuller et al. El método es de ellos; la prueba escrita aquí es nuestra (redactada y comprobada por nosotros), pero el resultado no es nuevo: según Tang et al. (2021), el voraz modificado con mochila se atribuye a Wolsey (1982), con constante $0.357$; la prueba de $1-1/\sqrt e$ de Khuller et al. tenía un vacío, y Tang et al. demuestran $0.405$ (Teorema 2.1). Además, Leskovec et al. 2007, Teorema 3 (leído), ya enuncian que el mejor entre el voraz por razón y el voraz por ganancia da $\frac12(1-\frac1e)$ para toda $f$ monótona y submodular con $f(\emptyset)=0$: es la cota de nuestro `cor:va-dos`; $\frac12(1-\frac1e)$ no es la mejor constante conocida. Por cada ejecución, el apartado (a) del teorema da una cota calculable del óptimo, $\mathrm{OPT}\le(f(S^{\mathrm r})+f(\{e^\ast\}))/(1-1/e)$. Referencias nuevas en `referencias.tex`: `tang2021`, `wolsey1982`, `sviridenko2004`, `leskovec2007`, `kst2009` (más `kss2021`; ver Referencias para qué se leyó de cada una).

**Voraz por razón corregido (H5).** Regla (`def:va-regla`, `alg:va-razon`): solo compiten los candidatos factibles con ganancia $>0$; primero los de costo 0, por mayor ganancia; si no hay, el de mayor ganancia/costo; empate por menor índice. La regla anterior daba puntaje infinito a todo costo 0 y podía cortar con candidatos útiles disponibles (el contraejemplo `ce:va-h5` con $N=15$, $L=12$ da $f=4$ frente a $\mathrm{OPT}=14$ con la regla anterior). Demostrado por nosotros: correctitud con invariante de lazo (`prop:va-correcto`).

**Resultados.**

| Resultado | Estado | Etiqueta |
|---|---|---|
| mejor de {razón corregido, nodo individual} $\ge\frac12(1-\frac1e)\,\mathrm{OPT}\approx0.316\,\mathrm{OPT}$, para $f$ monótona, submodular, $f(\emptyset)=0$ | prueba escrita por nosotros (método de Khuller et al.) | `teo:va-garantia` |
| mejor de {ganancia, razón} y mejor de tres: la misma cota | demostrado por nosotros | `cor:va-dos` |
| $T_{\text{peor}}=\Theta(\min(N,L+1)\,N\,M)$ si todo $c_i\ge1$; $T_{\text{mejor}}=\Theta(NM)$ | demostrado por nosotros | `prop:va-costo` |
| enumeración parcial: $\Theta(N^5M)$ en el peor caso; **no implementada** | costo demostrado por nosotros; garantía $1-\frac1e$ citada (Sviridenko 2004, a través de Kulik–Schwartz–Shachnai 2021: enumeración de subconjuntos de $\le3$ elementos y $O(n^5)$ llamadas al oráculo) | `prop:va-enum` |
| los voraces por razón y por ganancia, por separado, pueden ser arbitrariamente malos | contraejemplos nuestros | `ce:va-razon`, `ce:va-ganancia` |
| **modo `ambos`: no hay garantía constante** (familia con razón $\frac{4k+1}{4k^2}\to0$); solo $f\ge\mathrm{OPT}/k$ | demostrado por nosotros | `ce:va-ambos`, `prop:va-unok` |

En `ambos` no hay garantía constante a priori (solo $\mathrm{OPT}/k$), pero cada ejecución reporta la razón certificada a posteriori (`prop:posteriori`, cota inferior de la razón real). La razón medida contra la fuerza bruta (mínimo 0.8148 en `ambos`) es una medición. Evidencia por código: `tests/test_variante_a.py`. No hay carpeta de resultados propia en `results/variantes/` para (a).

---

## 7. Variante (b): T rondas con fallas y políticas de gasto

Resumen de `informe/secciones/07_variante_rondas.tex`. Evidencia por código: `tests/test_variante_b.py`.

**Qué pide el enunciado.** $T$ rondas; en cada una, cada nodo falla de forma independiente con probabilidad $q$; el presupuesto de cada nodo es total para las $T$ rondas. Se exige derivar el costo total $O(T(Nk\tau+N+B\log N))$ y comparar experimentalmente dos políticas: `uniforme` (tope $\lceil\text{restante}/(T-t+1)\rceil$) y `concentrado` (tope = todo lo restante). Se ejecutan con `--q` y `--politica`.

**Resultados demostrados por nosotros.**

| Resultado | Etiqueta |
|---|---|
| costo total $O(T_r(Nk\tau+N+B(1+\log k)))$, dentro de la cota del enunciado, para toda realización de fallas; $\Omega(T_rNM)$ siempre | `prop:vb-costo` |
| $\sum_tx_{i,t}\le R_i$ con cualquier política | `prop:vb-invariante` |
| `uniforme`: gasto acumulado $\le s\lceil R_i/T_r\rceil$; nadie con $R_i\ge T_r$ se agota antes de la última ronda | `lem:vb-techo`, `prop:vb-uniforme` |
| sin fallas, la selección solo cambia cuando alguien se agota | `prop:vb-q0` |
| con $q=0$, $R_i\ge T_r$ y $\sum_{i\in S}\lceil R_i/T_r\rceil\le B$, `uniforme` es óptima en utilidad para $S$ fija (incluye el caso de la profesora) | `teo:vb-uniforme` |
| ninguna política domina a la otra; por ronda óptimo no implica óptimo total | `ce:vb-unif`, `ce:vb-tension`, `ce:vb-conc` |
| con $q=0$ y las hipótesis de `teo:vb-uniforme`, `concentrado` solo supera a `uniforme` en utilidad si cambia de participantes | `cor:vb-rotacion` |
| en la instancia de `ce:vb-unif`, con fallas, `uniforme` gana en utilidad esperada sii $q<q^\ast=2-\log_23\approx0.415$ | `prop:vb-umbral` |

**No demostrado.** Qué política conviene *en promedio* en general: es la pregunta del experimento E6, cuyo diseño está fijado en el informe antes de medir. Resultados de E6 (políticas de gasto): `results/experimentos/` (`E6_*.csv`, `RESUMEN.md`); análisis en la Sección 7 del informe: ninguna política domina: en las instancias generadas `uniforme` gana en F, y `concentrado` tiene mejor media de U en las 16 celdas (significativo tras Holm con T = 6); en el caso de la profesora gana `uniforme` con q = 0. Con q = 0 la causa está demostrada: `concentrado` rota participantes (`cor:vb-rotacion`) (en las 60 instancias con T = 6, `uniforme` gasta Σ R_i, 87.50 y 88.43 de 180 unidades según la densidad, y `concentrado` 176.93 y 175.07). Para q > 0 el mecanismo es hipótesis.

---

## 8. Variante (c): nodos relacionados

Resumen de `informe/secciones/08_variante_relacionados.tex`. Todo está demostrado por nosotros salvo la NP-completitud de Clique (Karp 1972, p. 94, problema 3; leído en copia del original; citada). Los supuestos de modelado VC-1 a VC-6 están registrados como D-45 en `agent/DECISIONS.md`.

**Qué pide el enunciado.** Los nodos forman un grafo y el presupuesto de un nodo afecta a sus vecinos. Caso aditivo: $u_i(x_i)+\gamma\sum_{j\in N(i)}h(x_j)$ con $h$ cóncava y creciente; se pide mostrar que sigue siendo separable y cóncavo por nodo, y que el voraz sigue óptimo. Caso de competencia: $u_i(x_i)\bigl(1-\gamma\sum_{j\in N(i)}x_j/B\bigr)$; se pide analizar si el voraz sigue óptimo, dar contraejemplo y proponer una heurística con su eficiencia. La selección (Parte 2) no cambia: solo cambia el reparto dentro de cada ronda (`vc:obs-p2`).

**Supuestos (nuestros).** VC-1: vecinos = pares con $w_{ij}>0$. VC-2: por defecto se cuenta la utilidad de los participantes ($W=S$); `--beneficiarios V` cuenta la de todos. VC-3: $h(0)=0$ con incremento no negativo y no creciente; por defecto $h=\ln(1+x)$. VC-4: $\gamma\ge0$ en la aditiva y $\gamma\in[0,1]$ en la competencia; por defecto 0.5. VC-5: con $B=0$ el único reparto es $x=0$. VC-6: la búsqueda local hace a lo sumo $B$ movimientos con tolerancia $10^{-12}$.

**Resultados.**

| Caso | Resultado | Etiqueta |
|---|---|---|
| aditivo, $\gamma\ge0$ | utilidad separable y cóncava por nodo; el voraz de la Parte 1 es **exacto**; con $h=\ln(1+x)$ es el mismo algoritmo con $\tilde a_j=a_j+\gamma\,d_W(j)$, y valen su costo y su certificado de dualidad | `vc:teo-aditivo`, `vc:cor-ln` |
| aditivo, $\gamma<0$ | sigue separable; el voraz puede fallar (contraejemplo); con $h=\ln(1+x)$ basta filtrar los nodos con $\tilde a_j\le0$ | `vc:ce-gneg`, `vc:obs-gneg-ln` |
| competencia | no separable (en lo factible, si $B\ge2$ y los topes de una arista son $\ge1$); los dos voraces naturales fallan, también en grafo completo ($K_2$, $a=(10,9)$, $r=(1,5)$, $B=5$, $\gamma=1$: 12.9742 frente a $9\ln6=16.1258$; la búsqueda local lo corrige) | `vc:prop-nosep`, `vc:ce-comp`, `vc:ce-K2` |
| competencia | NP-difícil (reducción desde Clique, incluso con $a_i=1$, $r_i=1$); dureza de Clique **citada** | `vc:prop-np` |
| competencia | $\rho\,U^0\le U^{co}\le U^0$ con $\rho=1-\gamma\frac{B-1}{B}$; el voraz que ignora la competencia es una $\rho$-aproximación, ajustada para ese voraz | `vc:prop-cota`, `vc:teo-garantia`, `vc:obs-ajustada` |
| competencia | heurística $H$ (voraz con montículo indexado, búsqueda local de una unidad, desde dos arranques): factible, $\ge\rho\,\mathrm{OPT}$, razón certificada $U^{co}(x^H)/\mathrm{OPT}_0$, costo $O(N+m+n^2+B(\Delta+1)(1+\log n)+K_{\max}n^2)$; **no es óptima** | `vc:teo-heur`, `vc:ce-H` |

**No demostrado.** Que $\rho$ sea ajustada para $H$ (con $\gamma=1$ y $B=3$ solo se sabe que su peor razón está entre $\frac13$ y $\frac{20}{27}$); ninguna razón de aproximación para el voraz real por sí solo ($U^{co}$ no es monótona, así que no se aplica la cota $1-1/e$); nada sobre elegir $S$ pensando en el reparto; caso promedio de $H$.

**Ejecución sobre el caso de la profesora** (`results/variantes/`, $\gamma=0.5$, modo `ambos`, semilla 20261105; origen: `resultado.json` de cada carpeta). Su grafo es completo ($K_{15}$), así que $G[S]$ es completo para todo $S$.

| Corrida | $\sum U$ (3 rondas) |
|---|---|
| `variante_c_aditiva_entrada_G2_red_15_nodos/` | 320.6104 (107.9406; 107.9406; 104.7292) |
| `variante_c_competencia_entrada_G2_red_15_nodos/` | 163.8843 (54.6281 en cada ronda) |

En la competencia, ronda 1: el reparto de la Parte 1 evaluado con la utilidad de la variante vale 53.3567 y el de $H$ vale 54.6281; la enumeración de los 302 792 repartos factibles confirma que 54.6281 es el óptimo (razón real 1.0); $\rho=0.5167$ y la razón certificada con $\mathrm{OPT}_0=88.5640$ es 0.6168. En la aditiva, ronda 1: el óptimo por DP con los $\tilde a$ coincide con el del voraz (diferencia 0.0) y la brecha de dualidad es 0. Evidencia por código: `tests/test_variante_c.py` (74 pruebas). Código: `src/ada_g2/related.py`, `related_exact.py`, `related_trace.py`; subcomando `python -m ada_g2 relacionados`.

---

## Referencias
- [enunciado] L. E. Guerrero. *Proyecto Semestral ADA 2026-B*, cap. 3 (pp. 10–12) y Prop. 4.3.1 (p. 14). U. de Caldas, 2026.
- [notas] *ADA — Notas de clase 2024-A* (§2.1, §2.3, §3.1). U. de Caldas, 2024.
- [villegas2016] E. Villegas Jaramillo, L. Guerrero Mendieta. *Análisis y Diseño de Algoritmos: un enfoque práctico*. Ed. U. Nacional, 2016.
- [clrs] Cormen, Leiserson, Rivest, Stein. *Introduction to Algorithms*, 4.ª ed., MIT Press, 2022, cap. 6.
- [karp1972] R. M. Karp. Reducibility among combinatorial problems. En *Complexity of Computer Computations*, pp. 85–103, Plenum, 1972. (Leído en copia del original, p. 94: *Set Covering* es el problema 6 y *Clique* el 3.)
- [gj1979] M. R. Garey, D. S. Johnson. *Computers and Intractability*. W. H. Freeman, 1979. Sec. 4.2 (dureza fuerte).
- [nwf1978] G. L. Nemhauser, L. A. Wolsey, M. L. Fisher. An analysis of approximations for maximizing submodular set functions—I. *Math. Programming* 14(1):265–294, 1978. (Resumen comprobado.)
- [fnw1978] M. L. Fisher, G. L. Nemhauser, L. A. Wolsey. … —II. *Math. Programming Study* 8:73–87, 1978. (Citada para la extensión a otras restricciones.)
- [feige1998] U. Feige. A threshold of ln n for approximating set cover. *JACM* 45(4):634–652, 1998. (Resumen comprobado.)
- [kmn1999] S. Khuller, A. Moss, J. Naor. The budgeted maximum coverage problem. *IPL* 70(1):39–45, 1999. (Citada a través de Tang et al.; el original no se consultó.)
- [kss2021] A. Kulik, R. Schwartz, H. Shachnai. A refined analysis of submodular greedy. arXiv:2102.12879, 2021. (Leída la introducción; describe el algoritmo de Sviridenko 2004 y su costo, que se cita a través de ella.)
- [khachiyan1979] L. G. Khachiyan. A polynomial algorithm in linear programming. *Soviet Mathematics Doklady* 20:191–194, 1979. (Datos comprobados en el registro de Math-Net.Ru; fuera de la bibliografía del enunciado; solo para la observación sobre $C_{\text{PL}}$.)
- [cpython_heapq] Python Software Foundation. *CPython 3.12*: módulos `Lib/heapq.py` y `Modules/_heapqmodule.c` (https://github.com/python/cpython/tree/3.12; consultado el 6 de noviembre de 2026).
- [scipy_linprog] The SciPy community. `scipy.optimize.linprog`, documentación de referencia (consultada el 6 de noviembre de 2026).

## 9. Segunda entrega: las tres variantes con los datos de la profesora (espejo de `informe/secciones/09_segunda_entrega.tex`)

Formato nuevo: utilidad en tabla u_i(0..r_i) y f(A) = |∪ cubre_i|. Código: `src/ada_g2/segunda.py`, comando `python -m ada_g2 segunda --input <json> --out results/segunda_entrega`. Cifras en `results/segunda_entrega/` (semilla 20261105).

| Pieza | T(n) | Garantía o contraejemplo | Resultado con los datos |
|---|---|---|---|
| V1 costos | O(N²τ) | ½(1 − 1/e) (Khuller, Moss y Naor 1999) | {N01, N08, N05, N02}, f = 12 = óptimo |
| V2 rondas | O(T(Nkτ + N + B log N)) | ninguna política domina | uniforme 344, concentrado 326 |
| V3 aditivo | O(N + m + B log N) | el voraz es óptimo (separable y cóncava) | U = 118 = programación dinámica |
| V3 competencia | voraz O(B(N + m)); H O(B²N(N + m)) | control: voraz 7, óptimo 9, H = 9 | voraz 16, H 18 = óptimo |

Medición (5 tamaños, `python -m experimentos.segunda_tiempos`): pendientes 1.93, 1.00, 1.00 y 2.06 frente a 2, 1, 1 y 2.

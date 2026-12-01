# Guía de estudio para la sustentación — ADA 2026-B, Subproyecto 2

> **Para quién:** el integrante (proyecto individual), que debe exponer de 15 a 20 minutos **sin notas** y defender la reducción de NP-dureza y la deducción de $T(n)$ del algoritmo exacto (`project-docs/Proyecto-2026B.pdf`, entregables; `project-docs/Proyecto_ADAG2.docx`, §5). Además habrá una sustentación individual en la que "cada estudiante debe desarrollar lo que se le indique".
> **Peso:** la sustentación vale el 45 % de la nota (tabla de criterios de los dos documentos del enunciado).
> **Fuentes de esta guía:** `informe/secciones/01` a `08` (manda el LaTeX), `results/`, `src/ada_g2/`, `tests/`, `README.md`, `agent/PREGUNTAS_SUSTENTACION.md`, `agent/STYLE_PROFESORA.md`. Esta guía **no añade resultados**: si algo no está en esas fuentes, no está aquí.
> **Etiquetas:** cada resultado lleva su etiqueta LaTeX (`teo:equiv`, `prop:visitas`...) para buscarla en `informe/informe.pdf` o en los `.tex`. Los números del PDF pueden cambiar al recompilar; las etiquetas no.
> **Convenciones:** **[D]** = demostrado por nosotros (prueba completa en el informe). **[C]** = citado de la bibliografía. Toda cita se dice con lo que se leyó: "leído en copia del original" o "a través de otra fuente". **[M]** = medido. **[H]** = hipótesis no comprobada.

---

## 0. Cómo usar esta guía

### 0.1 Qué memorizar primero (orden de prioridad)

1. **Guion 1** (Sección 2): la reducción desde Cobertura Máxima. Es lo que más pregunta la profesora y lo que el enunciado exige "sin ayuda de notas".
2. **Guion 2** (Sección 3): $T(n)$ del reparto y de la fuerza bruta, con costeo línea a línea y la recurrencia $V(m,q)$.
3. La optimalidad del voraz del reparto (Sección 4) y la cota $1-1/e$ (Sección 5). Son las dos pruebas "cortas" que más se piden en la individual.
4. Las cifras de la Sección 9 y las respuestas de la Sección 10.
5. Las variantes (Sección 6): saber qué se demostró, qué se citó y qué no se sabe.

### 0.2 Plan de dos semanas (sugerencia; ajústelo a la fecha real)

| Días | Qué estudiar | Cómo saber que ya está |
|---|---|---|
| 1–3 | Guion 1 completo, más el ejemplo trabajado (`ej:reduccion`) | Lo escribe en una hoja en blanco en 6 minutos, con los casos T1–T4 en orden |
| 4–6 | Guion 2: reparto (costeo, pseudo-polinomial, mejor/peor caso) y fuerza bruta (recurrencia, Pascal, $\Theta(M\cdot V)$) | Deduce $V(m,q)=\sum_{r\le q}\binom mr$ sin mirar, con el lema de la columna de Pascal |
| 7–8 | Optimalidad del reparto (invariante + intercambio) y cota $1-1/e$ (6 pasos) | Dice dónde se usa cada hipótesis y da el contraejemplo de cada una |
| 9–10 | Variantes (a), (b), (c) | Responde "¿demostrado o citado?" para cada resultado de la Sección 6 |
| 11 | Validación experimental y cifras (Secciones 7 y 9) | Explica E1d y E3c sin exagerar |
| 12–13 | Preguntas duras (Sección 10) y "qué no afirmar" (Sección 11) | Contesta cada una en menos de 30 segundos |
| 14 | Simulacro cronometrado de 15–20 minutos y autoevaluación (Sección 12) | Termina a tiempo y acierta al menos 17 de 20 |

### 0.3 Estructura sugerida de la exposición grupal (15–20 min)

Es una sugerencia de reparto del tiempo, no un requisito del enunciado.

| Minutos | Bloque | Qué dibujar |
|---|---|---|
| 0–2 | El problema: escenario, Parte 1 y Parte 2, tamaños de entrada | Figura de la cadena: candidatos → Parte 2 → participantes → Parte 1 → reparto |
| 2–8 | Guion 1: reducción | Dos columnas (origen / destino), la tabla T1–T4 y el grafo conjunto–elemento |
| 8–14 | Guion 2: $T(n)$ del reparto y de la fuerza bruta | Pseudocódigo numerado y tabla de costeo; árbol de recursión con $n=3$, $k=2$ |
| 14–17 | Cota $1-1/e$ del voraz y por qué el voraz del reparto sí es óptimo | La recurrencia $\delta_{t+1}\le(1-\frac1k)\delta_t$ |
| 17–20 | Validación experimental y límites (qué no está demostrado) | Tabla "confirmado / parcial / no evaluado" |

---

## 1. El problema en 2 minutos

### 1.1 Escenario (`sec:formalizacion`)

- Una red de $N$ nodos entrena un modelo durante $T$ rondas sin compartir datos. Cada actualización lleva ruido: más ruido protege más pero aporta menos.
- Cada nodo tiene un presupuesto total de "ruido tolerable" para todo el proyecto ($R_i$).
- En cada ronda: **Parte 2** elige quién participa ($S_t$) y luego **Parte 1** reparte el presupuesto de la ronda ($B$) entre ellos. Es la cadena de la Figura 3.1 del enunciado (D-08).

### 1.2 Parte 1 — Reparto (`def:reparto`)

- **Entrada:** participantes $S$ con $|S|=N$; $a_i>0$; tope $r_i\in\mathbb N$ (lo que le queda al nodo, D-06); $B\in\mathbb N$.
- **Salida:** $x\in\mathbb N^N$ con $\sum_i x_i\le B$ y $0\le x_i\le r_i$.
- **Objetivo:** maximizar $U(x)=\sum_i a_i\ln(1+x_i)$.
- **Tamaño:** $(N,B)$. No se reduce a una variable porque el costo depende de las dos de forma distinta: $O(N+B(1+\log N))$.
- **Dificultad:** exacto por voraz con montículo; **polinomial en $N$ y pseudo-polinomial en $B$**.

### 1.3 Parte 2 — Selección (`def:seleccion`)

- **Entrada:** $N$ candidatos, $M$ objetivos (en el JSON, $M=N$), pesos $a_j\ge0$, matriz $W\in[0,1]^{N\times M}$, cupo $1\le k<N$, costos $c_i$ y presupuesto de participación $L$.
- **Utilidad (D-02):** $f(S)=\sum_j a_j\bigl[1-\prod_{i\in S}(1-w_{ij})\bigr]$, $f(\emptyset)=0$. Lectura: $w_{ij}$ es la probabilidad de que $i$ "cubra" al objetivo $j$, de forma independiente; $f$ es el peso esperado cubierto.
- **Modos (D-03):** `k` ($|S|\le k$), `costo` ($\sum c_i\le L$), `ambos` (las dos; es el del caso de la profesora).
- **Tamaño:** $(N,k)$, más $M$ (fija el costo $\tau$ de una evaluación) y $L$ en los modos con costo.
- **Dificultad:** NP-difícil (Sección 2). Se usa un voraz con garantía (Sección 5).

### 1.4 Ganancia marginal incremental (`eq:delta`)

$$\Delta(i\mid S)=\sum_j a_j\,w_{ij}\,R_j(S),\qquad R_j(S)=\prod_{l\in S}(1-w_{lj}).$$

- Manteniendo el vector $R$, una evaluación cuesta $\tau=\Theta(M)$.
- **Cuidado:** solo vale para $i\notin S$. Para $i\in S$ la fórmula no da $0$; el código excluye a los elegidos.

### 1.5 Propiedades que lo sostienen todo

- `lem:concava` **[D]**: con $a_i>0$, $g_i(x)=a_i\ln\frac{x+2}{x+1}$ es positiva y estrictamente decreciente; $u_i(0)=0$.
- `lem:submodular` **[D]**: con $a_j\ge0$ y $w_{ij}\in[0,1]$, $f(\emptyset)=0$, $f$ monótona y submodular. La clave: $R_j(T)=R_j(S)\cdot(\text{producto en }[0,1])\le R_j(S)$ si $S\subseteq T$.

### 1.6 Decisiones de modelado que hay que poder defender (Tabla `tab:supuestos`)

| ID | Decisión | Por qué se puede defender |
|---|---|---|
| D-01 | $u_i(x)=a_i\ln(1+x)$ | El enunciado no fija $u_i$; pide cóncava y creciente. Esta cumple $u_i(0)=0$, $g_i>0$ y $g_i$ decreciente (`lem:concava`). El teorema de optimalidad vale para **cualquier** $u_i$ con esas propiedades (`teo:optimo`), así que la elección no es la que hace funcionar la prueba. |
| D-02 | Cobertura probabilística con $w_{ii}=1$ | El enunciado no fija $f$; exige monótona y submodular, y esta lo es (`lem:submodular`). Con $w\in\{0,1\}$ y $a=1$ es exactamente Cobertura Máxima (`lem:cobertura`): la dureza vale para **nuestra** $f$, no para una $f$ abstracta. Usa el `peso_influencia` del JSON como probabilidad. |
| D-03 | Base con cupo **y** costo a la vez | Decisión del usuario; los modos `k` y `costo` se activan por bandera para reportar las otras lecturas. Consecuencia honesta: en `ambos` no hay garantía constante (`ce:va-ambos`). |
| D-06 | Topes $r_i=R_i-$ lo gastado | El JSON trae `presupuesto_total_nodo` y el escenario dice que es total para las $T$ rondas. Son activos en la ronda 3 del caso. |
| D-07 | $q=0$ en el caso de la profesora | $q$ no está en el JSON; el barrido de $q$ es la variante (b). |
| D-08 | Cadena Parte 2 → Parte 1 por ronda | Figura 3.1 del enunciado. |
| D-10 | Grafo no dirigido y simétrico | El JSON lista cada par una sola vez y no dice la dirección (Q-04). La reducción general no necesita simetría (produce $W$ rectangular); el refuerzo `prop:refuerzo` es el que muestra que la subfamilia simétrica también es difícil. |
| D-12 | Desempate por menor índice | Determinismo: mismas trazas en cualquier máquina. Ninguna prueba de optimalidad usa el desempate (`obs:gcero`). |
| D-13 | $\ln$ natural; $B$ y costos enteros; `float64` con tolerancia $10^{-9}$ en pruebas | Evita falsos fallos numéricos. |
| D-21 | Un nodo agotado deja de ser candidato | Si no le queda presupuesto no puede recibir más. |
| D-22 | Políticas `concentrado` (tope = restante) y `uniforme` (tope $=\lceil r/(T-t+1)\rceil$) | La variante (b) pide comparar dos políticas. |
| D-26 | Costo unitario para la aritmética real, incluido $\ln$; racionales solo para la pertenencia a NP | Es el modelo en el que se cuentan las operaciones de los $T(n)$. |
| D-27 | Cupo como desigualdad $|S|\le k$ | En el modo `k` da el mismo óptimo que "exactamente $k$" (`obs:exactok`); con costos no son equivalentes. |

---

## 2. GUION 1 (de memoria): NP-dureza por reducción desde Cobertura Máxima

**Qué se demuestra:** la versión de decisión de la Parte 2 en el modo `k` es NP-completa (`cor:npc`). Todo es **[D]** salvo la NP-completitud de Cobertura de Conjuntos, que es **[C]** (Karp 1972, p. 94, leído en copia del original: *Set Covering* es el problema 6 y *Clique* el 3).

**Regla de oro de la dirección:** se reduce **desde** el problema conocido difícil **hacia** el nuestro: CobMax-Dec $\le_p$ Sel-Dec. Si alguien pudiera resolver el nuestro rápido, resolvería CobMax rápido.

### Paso 1. Los dos problemas (escribir en dos columnas)

- **Origen, CobMax-Dec (`def:cobmax`).** Enteros $n,m\ge0$; universo $U=[m]$ dado **explícitamente**; conjuntos $S_1,\dots,S_n\subseteq U$; cupo $k\ge0$; umbral $t$ entero de cualquier signo. Pregunta: ¿existe $I\subseteq[n]$ con $|I|\le k$ y $|\bigcup_{i\in I}S_i|\ge t$? Abreviatura: $\mathrm{cob}(I)$.
- **Destino, Sel-Dec (`def:seldec`).** $N\ge2$, $M\ge1$, $a_j\ge0$ racionales, $W\in([0,1]\cap\mathbb Q)^{N\times M}$, $1\le k<N$, $t$ racional. Pregunta: ¿existe $A\subseteq[N]$ con $|A|\le k$ y $f(A)\ge t$?
- **Por qué universo explícito:** si $U$ viniera solo como el número $m$ en binario, una tabla $n\times m$ podría ser exponencial en la longitud de la entrada. Con $U$ explícito, $n,m\le|X|$ y todo costo polinomial en $n,m$ es polinomial en $|X|$.

### Paso 2. El origen es NP-difícil (`lem:cobmax`)

1. Cobertura de Conjuntos (¿cubren $U$ a lo sumo $k$ conjuntos?) es NP-completo: uno de los 21 problemas de Karp **[C]**; el enunciado lo usa como conocido. Karp (p. 94, leído en copia del original) lo enuncia como: subfamilia con $\le k$ conjuntos y la misma unión.
2. Reducción **[D]**: $(U,\{S_i\},k)\mapsto(U,\{S_i\},k,t:=m)$, en tiempo lineal.
3. Equivalencia: como toda unión está dentro de $U$, $\mathrm{cob}(I)\ge m\iff$ la unión es $U$.

### Paso 3. El destino está en NP (`prop:np`, [D])

1. Certificado: el conjunto $A$, $O(N\log N)$ bits.
2. Verificador: comprueba $|A|\le k$ y calcula $f(A)$ en aritmética racional exacta: $O(NM)$ operaciones.
3. **Punto delicado:** al sumar $M$ fracciones, el denominador común crece con $M$, pero **como suma de longitudes** (lineal en $M$), no exponencial: todo número intermedio ocupa $O(|Y|^2)$ bits.
4. La comparación con $t=t_1/t_2$ se hace multiplicando en cruz, sin dividir.

### Paso 4. Por qué hay casos triviales

Sel-Dec exige $N\ge2$, $M\ge1$ y $1\le k<N$ (Definición 3.3.1 del enunciado: $k<N$). CobMax admite $k=0$, $k\ge n$, universo vacío y umbrales fuera de $1..m$. Copiar los datos en esos casos daría algo que **no** es una instancia de Sel-Dec. Por eso $\varphi$ decide esos casos fáciles y devuelve una de dos instancias fijas:

- $Y_0$ (**positiva**): $N=2$, $M=1$, $a_1=1$, $w_{11}=w_{21}=0$, $k=1$, $t=0$. Sí, con $A=\emptyset$.
- $N_0$ (**negativa**): igual con $t=1$. Todos los $w$ son $0$, así que $f\equiv0<1$.

**Por qué es legítimo:** una reducción es cualquier función calculable en tiempo polinomial que conserve la respuesta. Los casos que se deciden son los fáciles (comparaciones y una unión). El caso difícil no se decide: se transforma.

### Paso 5. La tabla de casos, en este orden (`tab:casosphi`) — dibujarla

| Caso | Condición | $X$ es | $\varphi(X)$ | Por qué |
|---|---|---|---|---|
| T1 | $t\le0$ | positiva | $Y_0$ | $I=\emptyset$ sirve: $0\ge t$ |
| T2 | $k=0$ | negativa | $N_0$ | solo $I=\emptyset$, y $0<1\le t$ |
| T3 | $t>m$ | negativa | $N_0$ | $\mathrm{cob}(I)\le m<t$ (incluye $m=0$) |
| T4 | $k\ge n$ | positiva $\iff\mathrm{cob}([n])\ge t$ | $Y_0$ o $N_0$ | $I=[n]$ es admisible y tiene la mayor cobertura |
| G | ninguna | se transforma | instancia nueva | queda $1\le k<n$, $1\le t\le m$ |

**Por qué importa el orden** (`obs:hipotesisphi`): con $k=0$ y $t\le0$ la respuesta es sí; si T2 fuera antes que T1, se devolvería $N_0$ y se equivocaría. T2 garantiza $k\ge1$; T3 garantiza $M\ge1$ y $t\le m$; T4 garantiza $k<N$.

### Paso 6. Construcción del caso general G (dibujar la matriz)

- Un **candidato por conjunto**: $N:=n$.
- Un **objetivo por elemento**: $M:=m$, con $a_j:=1$.
- $w_{ij}:=1$ si $j\in S_i$, y $0$ si no.
- Mismo $k$, mismo $t$; sin costos (modo `k`).

### Paso 7. Costo de $\varphi$ (`alg:phi`, `tab:costophi`)

- Casos T1–T3: $\Theta(1)$. Rama T4: $O(nm+n+m+1)$ (marcar la unión con un arreglo de banderas).
- Caso G: llenar la matriz, $(c_{15}+c_{16})nm\le T_G\le\alpha nm+\beta n+\gamma m+\delta$, y como $n\ge2$, $m\ge1$: $T_G\in\Theta(nm)$.
- En cualquier rama $O((n+1)(m+1))$, polinomial porque $n,m\le|X|$. Salida de tamaño polinomial.

### Paso 8. El lema que lo hace funcionar (`lem:cobertura`, [D])

En la instancia de G, para todo $A$: $f(A)=|\bigcup_{i\in A}S_i|$.

1. Cada factor $1-w_{ij}$ vale $0$ si $j\in S_i$ y $1$ si no.
2. Un producto de ceros y unos vale $0$ si y solo si algún factor es $0$, es decir, si algún $S_i$ con $i\in A$ contiene a $j$.
3. Luego $1-\prod_{i\in A}(1-w_{ij})$ es el indicador de "$j$ está cubierto".
4. Con $a_j=1$, sumar sobre $j$ cuenta los elementos cubiertos.

### Paso 9. Equivalencia en ambos sentidos (`teo:equiv`, [D])

- **(i) Instancia válida:** en G, $N=n\ge k+1\ge2$, $M=m\ge t\ge1$, $1\le k<N$, datos racionales.
- **($\Rightarrow$)** Si $I$ es testigo de $X$ ($|I|\le k$, $\mathrm{cob}(I)\ge t$), entonces $A:=I$ cumple $|A|\le k$ y, por el lema, $f(A)=\mathrm{cob}(I)\ge t$.
- **($\Leftarrow$)** Si $A$ es testigo de $\varphi(X)$, entonces $I:=A$ cumple $|I|\le k$ y $\mathrm{cob}(I)=f(A)\ge t$.
- **Frase para cerrar:** "los dos sentidos usan la misma correspondencia $I\leftrightarrow A$ y el mismo lema; el valor es idéntico para cada subconjunto y $k$, $t$ son los mismos".
- Casos triviales: se verifican uno por uno (la justificación de la tabla). En T4, invariante del ciclo: al terminar la iteración $i$, $u=|S_1\cup\dots\cup S_i|$.

### Paso 10. Conclusión (`cor:npc`, `cor:opt`, [D])

1. CobMax es NP-difícil; $\varphi$ es polinomial, total y conserva la respuesta: CobMax $\le_p$ Sel-Dec. Con `prop:np`: **Sel-Dec es NP-completo**.
2. `cor:opt`(a): la **optimización** es NP-difícil (en el sentido de reducciones de Turing): si un algoritmo polinomial diera el óptimo $S^\ast$, bastaría comparar $f(S^\ast)$ con $t$.
3. `cor:opt`(b): los modos `costo` ($c_i=1$, $L=k$) y `ambos` ($c_i=0$, $L=0$) contienen al modo `k`: también NP-difíciles.
4. `cor:opt`(c): **NP-difícil en sentido fuerte**: en $\varphi(X)$ todos los números son $\le\max(n,m,2)$. No hay algoritmo pseudo-polinomial para la Parte 2 salvo P = NP. El argumento es nuestro; el nombre "dureza fuerte" es de Garey y Johnson **[C]** (1979, sec. 4.2).

### Paso 11. Ejemplo para la pizarra (`ej:reduccion`)

$U=\{1,\dots,5\}$; $S_1=\{1,2,3\}$, $S_2=\{3,4\}$, $S_3=\{4,5\}$, $S_4=\{1,5\}$; $k=2$, $t=5$. Ningún caso trivial aplica. La matriz $W$ tiene una fila por $S_i$. $A=\{1,3\}$: todas las columnas dan producto $0$, $f=5\ge t$, y $I=\{1,3\}$ cubre $U$. Es el único testigo. **Instancia negativa:** mismos conjuntos, $k=1$, $t=4$: todo $|S_i|\le3<4$.

### Paso 12. Refuerzo: la dureza alcanza a la forma del JSON

Objeción: "su JSON es simétrico, con $M=N$, $w_{ii}=1$, pesos en $(0,1)$; su reducción produce $W$ rectangular 0/1". Respuesta en dos pasos:

- `prop:refuerzo` **[D]** (simétrica, 0/1, $w_{ii}=1$, $a>0$):
  1. Casos triviales con instancias fijas de la subfamilia ($W=I_2$, $a=(1,1)$, $k=1$, $t=0$ o $t=3$).
  2. **Limpieza:** quitar los elementos que no están en ningún $S_i$ (si no, un vértice-elemento aislado se cubriría a sí mismo por $w_{vv}=1$).
  3. **Grafo bipartito** conjuntos–elementos; $a(e_j)=1$, $a(s_i)=\varepsilon=\frac1{n+1}$; mismos $k$, $t$.
  4. $f(A)=C(A)+\varepsilon D(A)$ con $\varepsilon D(A)<1$ ($C$ = elementos cubiertos, $D$ = conjuntos cubiertos).
  5. ($\Leftarrow$) Como $C(A)$ y $t$ son enteros y $C(A)>t-1$, $C(A)\ge t$. Si $A$ eligió un vértice-elemento $e_j$, se cambia por un conjunto que contenga a $j$, sin aumentar $|I|$.
- `prop:refuerzo-json` **[D]** (grafo completo, pesos en $(0,1)$):
  1. Se toma la salida de $\psi$ y se perturba: fuera de la diagonal, $1\to1-\delta$ y $0\to\delta$, con $\delta=\frac1{4N^2(n+1)}$, $N=n+m'$. Umbral $t'=t-\frac1{2(n+1)}$.
  2. Productos cercanos: $|\prod x_u-\prod y_u|\le\sum|x_u-y_u|$ (suma telescópica). Con $0<a_v\le1$: $|f-f'|\le N^2\delta=\frac1{4(n+1)}$.
  3. Granularidad: $f(A)$ es múltiplo de $\frac1{n+1}$, y $t$ también. Si $f(A)\ge t$, $f'(A)>t'$; si $f(A)<t$, $f(A)\le t-\frac1{n+1}$ y $f'(A)<t'$. Mismos testigos.
- **Alcance (observación final de la sección):** se prueba la dureza de **familias** del esquema, no de la instancia de 15 nodos, que es finita y se resuelve exactamente. Los pesos de $\psi'$ tienen denominadores que crecen con $N$; si el enunciado limitara los decimales, el argumento no aplicaría tal cual, y no se afirma nada para esa familia.

### Versión de 60 segundos

"Reduzco Cobertura Máxima, que es NP-difícil desde Cobertura de Conjuntos (Karp), a la versión de decisión de mi Parte 2. Los casos degenerados ($t\le0$, $k=0$, $t>m$, $k\ge n$) los decido en tiempo polinomial y devuelvo una instancia fija positiva o negativa, porque mi problema exige $1\le k<N$. En el caso general pongo un nodo por conjunto, un objetivo por elemento, $a_j=1$ y $w_{ij}=1$ si $j\in S_i$. Entonces cada producto es $0$ exactamente cuando el elemento está cubierto, y $f(A)$ es el tamaño de la unión. Con el mismo $k$ y el mismo $t$, un testigo de un lado es testigo del otro. Cuesta $\Theta(nm)$. Mi problema está en NP porque verifico $f(A)$ en aritmética racional con números de tamaño polinomial. Y la dureza alcanza también a la forma del JSON: simétrica y con pesos en $(0,1)$."

---

## 3. GUION 2 (de memoria): $T(n)$ de los algoritmos exactos

El enunciado pide "la función de eficiencia $T(n)$ del algoritmo exacto, obtenida contando operaciones o resolviendo una recurrencia, deducción explícita, paso a paso". Hay **dos** exactos: el reparto (Parte 1) y la fuerza bruta (Parte 2). Prepare los dos.

### 3(a). Reparto: voraz con montículo (`alg:reparto`, `sec:costoP1`)

**Pseudocódigo (14 líneas; escríbalo numerado):**

```
1  para i = 1 hasta N
2      x[i] ← 0
3  H ← arreglo vacío
4  para i = 1 hasta N
5      si r[i] > 0
6          agregar (g_i(0), i) al final de H
7  ConstruirMontículoMáx(H)          // mayor g; empate, menor i (D-12)
8  b ← 0
9  mientras b < B y H ≠ ∅
10     (g, i) ← ExtraerMáx(H)
11     x[i] ← x[i] + 1; b ← b + 1
12     si x[i] < r[i]
13         Insertar(H, (g_i(x[i]), i))
14 devolver x
```

Precondición: $a_i>0$, $r_i,B\in\mathbb N$. Poscondición: factible y óptimo (`teo:optimo`).

**Datos para el costeo:** $N'=|\{i:r_i>0\}|\le N$; $J=\min(B,\sum_i r_i)\le B$ iteraciones del ciclo (lo da el teorema); $|H|\le N$ siempre (invariante (b)); Heapify $O(|H|)$; extraer e insertar $O(1+\log|H|)$ (notas de clase §3.1, CLRS cap. 6).

**Tabla de costeo (cabeza de ciclo = cuerpo + 1):**

| Línea | Ejecuciones | Subtotal |
|---|---|---|
| 1 | $N+1$ | $c_1(N+1)$ |
| 2 | $N$ | $c_2N$ |
| 3 | $1$ | $c_3$ |
| 4 | $N+1$ | $c_4(N+1)$ |
| 5 | $N$ | $c_5N$ |
| 6 | $N'$ | $c_6N'$ |
| 7 | $1$ | $\le c_7(1+N')$ |
| 8 | $1$ | $c_8$ |
| 9 | $J+1$ | $c_9(J+1)$ |
| 10 | $J$ | $\le c_{10}J(1+\log N)$ |
| 11 | $J$ | $c_{11}J$ |
| 12 | $J$ | $c_{12}J$ |
| 13 | $J-Z\le J$ | $\le c_{13}J(1+\log N)$ |
| 14 | $1$ | $c_{14}$ |

($Z$ = iteraciones en que el nodo extraído llega a su tope.)

**Suma:** $T(N,B)\le\alpha N+\beta_1J+\beta_2J(1+\log N)+\gamma$. Con $J\le B$:
$$T(N,B)\le\alpha N+\beta B(1+\log N)+\gamma\ \Rightarrow\ T\in O\bigl(N+B(1+\log N)\bigr)=O(N+B\log N)\ \text{si }N\ge2.$$
El "$1+$" se deja por $N=1$: $\log 1=0$ pero el ciclo sigue haciendo hasta $B$ iteraciones.

**Mejor y peor caso** (`prop:casos-reparto`, [D]):
- **Mejor:** $\Theta(1+N)$. Testigo: $r\equiv0$ (da $J=0$ para **cualquier** $B$; $B=0$ solo sirve de testigo para los tamaños $(N,0)$, porque $B$ es variable del tamaño).
- **Peor:** $\Theta(N+B(1+\log N))$ para $N\ge1$. Testigo: $r_i>B$ para todo $i$. Entonces $J=B$ y el montículo conserva sus $N$ elementos. La cota inferior usa `lem:heapq` (leído en el código fuente de CPython): `heappop`/`heapreplace` **siempre bajan hasta una hoja**, sea cual sea el valor de las claves; por eso cada extracción cuesta $\Omega(1+\log N)$, no solo $O$.
- **Promedio:** igual al peor en el modelo A ($a_i$ con distribución continua en $[\alpha,\beta]$, $r_i>B$), porque $J$ y los tamaños del montículo no dependen de $a$.
- **Espacio:** $\Theta(N)$ el pseudocódigo; el código guarda además la traza, $\Theta(N+J)$.
- **Fidelidad al código:** `allocate.py::asignar` hace una sola operación de montículo por iteración (`heapreplace` o `heappop`), no extraer más insertar. La clase no cambia.

**Pseudo-polinomial (decirlo con estas palabras):** la entrada ocupa $\Theta(N\beta+\log B)$ bits; $B$ entra con $\log B$ bits, pero el algoritmo hace hasta $B=2^{\log B}$ iteraciones. Es polinomial en el **valor** de $B$ y exponencial en su **longitud**. Duplicar la longitud en bits de $B$ eleva $B$ al cuadrado. Es el mismo fenómeno que la mochila por programación dinámica. **Es el algoritmo el que es pseudo-polinomial; el informe no afirma nada sobre la dureza del reparto medida en bits.**

**Water-filling** (`obs:waterfilling`, [D], **no implementado**): con presupuesto real, $x_i(\lambda)=\min\{r_i,\max\{0,a_i/\lambda-1\}\}$; existe $\lambda^\ast$ con $\sum_i x_i(\lambda^\ast)=B$ (valor intermedio), y es óptimo por dualidad débil. Se calcula ordenando $2N$ quiebres: $O(N\log N)$, **independiente de $B$**. Imagen: llenar con agua recipientes de fondo $1/a_i$ hasta el nivel $1/\lambda$.

### 3(b). Fuerza bruta de la Parte 2 (`alg:fb`, `alg:explorar`, `sec:fb`)

**Idea:** construir cada subconjunto $\{i_1<\dots<i_r\}$ agregando elementos en orden creciente de posición; desde $S$ solo se prueba lo que viene después del último. Cada subconjunto tiene un único camino (sus prefijos) y no se repite. Se actualizan $f$, $R$ y el costo de forma incremental: crear un subconjunto cuesta $\Theta(M)$.

**Pseudocódigo de `Explorar(ini, R, f, costo)` (16 líneas):**

```
1  vis ← vis + 1                        // se visita S
2  si f > mejorF + ε
3      mejorF ← f; mejorS ← copia de S
4  si |S| ≥ kmax
5      devolver                         // cupo lleno
6  para j = 1 hasta M
7      aR[j] ← a[j]·R[j]
8  para p = ini hasta n
9      i ← cand[p]
10     si costo + c[i] ≤ L              // si no cabe, se poda
11         g ← 0
12         para j = 1 hasta M
13             g ← g + w[i][j]·aR[j];  R'[j] ← R[j]·(1 − w[i][j])
14         apilar i en S
15         Explorar(p+1, R', f+g, costo+c[i])
16         desapilar i
```

**Ejemplo para dibujar el árbol (`ej:fb`):** $n=3$, $k_{\max}=2$. Orden de visita: $\emptyset,\{1\},\{1,2\},\{1,3\},\{2\},\{2,3\},\{3\}$. Son $7=\binom30+\binom31+\binom32$. Nunca aparece $\{2,1\}$.

**Paso 1. Correctitud (`teo:fb-correcto`, [D]).** Inducción fuerte sobre $m=n-ini+1$ (candidatos por mirar). La llamada visita exactamente la familia $\mathcal F(S,ini)$ de conjuntos factibles $S\cup T$ con $T$ tomado de las posiciones $\ge ini$. Se parte por el elemento de **posición mínima** de $T$: la iteración $p$ visita exactamente los que tienen su mínimo en $p$. La poda es segura porque $c_i\ge0$: si un prefijo no cabe, ninguna extensión cabe. (Contraejemplo con costo negativo: $c=(5,-5)$, $L=0$.)

**Paso 2. Recurrencia de visitas (`prop:visitas`, [D]).** Sin poda ($L\ge\sum c$, que incluye el modo `k`). $V(m,q)$ = visitas de una llamada con $m$ candidatos por mirar y $q$ cupos libres:
$$V(m,0)=1,\qquad V(m,q)=1+\sum_{t=1}^{m}V(m-t,\,q-1)\quad(q\ge1).$$
Por qué: la llamada se visita a sí misma (el 1) y su iteración $t$ llama con $m-t$ candidatos y un cupo menos.

**Paso 3. Lema de la columna de Pascal (`lem:hockey`, [D]):**
$$\sum_{t=1}^{m}\binom{m-t}{r}=\binom m{r+1}.$$
Prueba por conteo: los subconjuntos de $r+1$ elementos de $[m]$ se clasifican por su mínimo $t$; los otros $r$ salen de los $m-t$ números mayores que $t$.

**Paso 4. Solución por inducción sobre $q$:**
$$V(m,q)=1+\sum_{t=1}^{m}\sum_{r=0}^{q-1}\binom{m-t}{r}=1+\sum_{r=0}^{q-1}\binom m{r+1}=\sum_{r=0}^{q}\binom mr,$$
(hipótesis de inducción; intercambio de sumas finitas; lema; cambio de índice). Los términos con $r>m$ valen 0, así que la suma llega a $\min(q,m)$.
**Comprobación cruzada (`obs:fb-cruzada`):** $V(3,2)=1+V(2,1)+V(1,1)+V(0,1)=1+3+2+1=7$. Además, las visitas son exactamente los subconjuntos de tamaño $\le k_{\max}$: las dos cuentas coinciden.

**Paso 5. Costeo línea a línea** (sumando sobre todo el árbol). $V$ = visitas; $A$ = visitas con $|S|<k_{\max}$; $X$ = iteraciones del ciclo de la línea 8 ($X=V-1$ sin poda).

| Línea | Ejecuciones |
|---|---|
| 1, 2, 4 | $V$ |
| 3 | $U\le V$ (copia $\le\kappa$) |
| 5 | $V-A$ |
| 6 | $A(M+1)$ |
| 7 | $AM$ |
| 8 | $X+A$ |
| 9, 10 | $X$ |
| 11, 14, 15, 16 | $V-1$ |
| 12 | $(V-1)(M+1)$ |
| 13 | $(V-1)M$ |

**Paso 6. Resultado (`teo:tfb`, [D]):**
$$T_{\text{fb}}\in\Theta(M\cdot V)=\Theta\Bigl(M\sum_{r=0}^{\min(k_{\max},n)}\binom nr\Bigr).$$
- **Cota superior:** cada término es una constante por $MV$ o por $V$ (usa $\kappa\le M$, que en el JSON siempre vale).
- **Cota inferior:** $T_{\text{fb}}\ge d_3M+\alpha_2M(V-1)$; si $V\ge2$, $V-1\ge V/2$; si $V=1$, queda $d_3M$. Por eso es $\Theta$ y no solo $O$.
- **En el modo `k` y el JSON** ($n=N$, $k_{\max}=k$, $M=N$): $\Theta\bigl(N\sum_{r\le k}\binom Nr\bigr)$. El costo es **invariante** en el modo `k` (`prop:casos-fb`(v)).
- **Atajo de verificación** (notas §2.3.3): las líneas más ejecutadas son la 13, $(V-1)M$, y la 7, $AM$. El máximo es $\Theta(MV)$.
- **Como recurrencia del tiempo (`obs:fb-rec-tiempo`):** $T(m,0)=b_0$, $T(m,q)=b_1+b_2M+\sum_{t=1}^{m}[b_3+b_4M+T(m-t,q-1)]$; su solución es la suma de los costos locales de todas las llamadas.

**Paso 7. Por qué $\sum_r\binom Nr$ y no $\binom Nk$, y por qué es exponencial (`obs:fb-exp`, [D]):**
1. El recorrido pasa por todos los prefijos, así que visita también los tamaños menores: $V(N,k)=\binom Nk+V(N,k-1)\ge\binom Nk$. Si $3k\le N+1$, $V\le2\binom Nk$.
2. $(N/k)^k\le V(N,k)\le(N+1)^k$: el exponente es $k$.
3. Con $k=\lfloor N/2\rfloor$: $V\ge\binom N{\lfloor N/2\rfloor}\ge\frac{2^N}{N+1}$, no acotado por ningún polinomio en $N$.
4. **Lectura correcta:** si $k$ fuera constante sería polinomial en $N$, pero $k$ es parte de la entrada y el grado crece con $k$. El voraz cuesta $\Theta(kNM)$.
5. **Caso de la profesora:** $V(15,5)=1+15+105+455+1365+3003=4944$ (campo `subconjuntos_teoricos` de `results/caso_entrada_G2_red_15_nodos/resultado.json`).

**Con poda por costo** (modos `costo` y `ambos`, `prop:casos-fb`): la fórmula general vale con los $V$, $A$, $X$ reales; mejor caso $\Theta(N+M)$ con $c_i>L$; peor $\Theta(N+M\,V_{\max})$ con $L\ge\sum c$; el promedio en el modelo G queda entre dos sumas de binomiales y **no se midió**.

### Versión de 60 segundos

"El reparto: inicializar cuesta $\Theta(N)$, construir el montículo $O(N)$, y el ciclo hace $J=\min(B,\sum r_i)\le B$ iteraciones, cada una con una extracción y a lo sumo una inserción de costo $O(1+\log N)$. Total $O(N+B\log N)$, y es $\Theta$ en el peor caso con topes holgados porque heapq siempre baja hasta una hoja. Es pseudo-polinomial porque $B$ aparece como valor. La fuerza bruta: un DFS que agrega en orden creciente visita cada subconjunto factible una vez; el número de visitas cumple $V(m,q)=1+\sum_t V(m-t,q-1)$, que por la columna de Pascal da $\sum_{r\le q}\binom mr$. Cada visita cuesta $\Theta(M)$, así que $T=\Theta(M\sum_{r\le k}\binom Nr)$, exponencial porque $k$ es parte de la entrada."

---

## 4. Optimalidad del voraz del reparto (`teo:optimo`, [D])

**Por qué importa:** la profesora dice "lo importante de un voraz no es diseñarlo, es demostrar que siempre consigue el óptimo o dar un contraejemplo" (`agent/STYLE_PROFESORA.md`).

**Hipótesis:** $u_i(0)=0$; $g_i$ positiva y no creciente. **Conclusión:** termina tras $J=\min(B,\sum r_i)$ iteraciones con un reparto óptimo.

**Invariante $\mathcal I(j)$, antes de la iteración $j+1$:**
- (a) $x^{(j)}$ factible y $b=j$;
- (b) $H$ contiene exactamente los $i$ con $x_i<r_i$, una vez, con clave $g_i(x_i)$;
- (c) **existe un óptimo $y\ge x^{(j)}$** componente a componente.

**Inicialización:** $x=0$; todo óptimo es $\ge0$.

**Mantenimiento** (sea $p$ el extraído; $g_p(x_p)$ es la mayor clave):
1. (a) y (b) se mantienen: $x_p+1\le r_p$; $p$ se reinserta si no llegó al tope.
2. **Caso A:** $y_p>x_p$. El mismo $y$ sirve.
3. **Caso B:** $y_p=x_p$. Primero $\sum y=B$: si no, $y+e_p$ sería factible y mejor ($g_p>0$).
4. Como $\sum y=B>j-1=\sum x$, existe $q\ne p$ con $y_q>x_q$.
5. $q$ era candidato: $x_q<y_q\le r_q$, así que $q\in H$ y $g_q(x_q)\le g_p(x_p)$.
6. **Intercambio:** $y'=y-e_q+e_p$ es factible.
7. $U(y')-U(y)=g_p(x_p)-g_q(y_q-1)\ge0$, porque **por concavidad** $g_q(y_q-1)\le g_q(x_q)\le g_p(x_p)$. Luego $y'$ también es óptimo.
8. $y'\ge x^{(j)}$: se mantiene (c).

**Terminación:** si $b=B$, $\sum y\le B=\sum x$ e $y\ge x$ obligan a $y=x$. Si $H=\emptyset$, $x=r\ge y\ge x$. En ambos casos $x$ es óptimo.

**Dónde se usa cada hipótesis (`obs:gcero`):** concavidad en el paso 7; $g>0$ solo en el paso 3 (con $g\ge0$ sigue valiendo); los topes solo en el paso 5; el desempate no se usa.

**Contraejemplo sin concavidad:** $B=2$, $g_1=(1,10)$ (convexa), $g_2=(2,1)$. Voraz: elige el nodo 2 (2 > 1), luego empate $1=1$ y elige el nodo 1: $U=3$. Óptimo $(2,0)$: $U=11$. Falla el paso 7.

**Prueba alternativa en una línea (`obs:mayores`):** $U(x)$ es la suma de prefijos de listas decrecientes; toda solución factible toma a lo sumo $B$ elementos del multiconjunto de ganancias; el voraz toma exactamente los $\min(B,|G|)$ mayores.

**Tercera vía (`prop:dualidad`(a)+(b)):** el certificado de dualidad con brecha cero da otra prueba de optimalidad, sin intercambio.

---

## 5. Parte 2 aproximada: voraz, $T(n)$ y cota

### 5.1 El voraz y su costo (`alg:voraz`, `sec:costoP2`, [D])

- En cada uno de $k$ pasos, calcula $\Delta(i\mid S)=\sum_ja_jw_{ij}R_j$ para cada $i\notin S$, elige el mayor (desempate: menor índice), y actualiza $R_j\leftarrow R_j(1-w_{\text{mejor},j})$ en $O(M)$.
- **Invariante:** antes del paso $t$, $|S|=t-1$ y $R_j=\prod_{l\in S}(1-w_{lj})$.
- **Conteo:** candidatos evaluados $P=\sum_{t=1}^{k}(N-t+1)=kN-\frac{k(k-1)}2$, con $\frac{kN}2<P\le kN$. La línea dominante (acumulación) se ejecuta $P\cdot M$ veces.
- **Resultado:** $T(N,k,M)\in\Theta(kNM)$; $\tau=\Theta(M)$; en el JSON ($M=N$), $\Theta(kN^2)$.
- **El enunciado dice $O(N\cdot k\cdot\tau)$ y pide precisar $\tau$:** aquí $\tau=\Theta(M)$ gracias al vector $R$ incremental. Recalcular $f(S)$ desde cero daría $O(Nk^2M)$.
- **Fidelidad al código:** `select.py::voraz` calcula todas las ganancias con el producto $W(a\odot R)$ y enmascara: hace $kNM+2kM$ multiplicaciones; la clase no cambia. Su mejor caso es $\Theta(NM)$ porque para antes (`prop:casos-voraz`).

### 5.2 La cota (`teo:nwf`): citada, con prueba estándar escrita por nosotros

**[C]** Nemhauser, Wolsey y Fisher (1978). La prueba que se expone es el argumento estándar, **redactado por nosotros**.

**Hipótesis:** (H1) $f(\emptyset)=0$; (H2) monótona; (H3) submodular; (H4) solo cardinalidad, $|S|\le k$.
**Conclusión:** $f(S_k)\ge\bigl[1-(1-\frac1k)^k\bigr]\mathrm{OPT}\ge(1-\frac1e)\mathrm{OPT}\approx0.632\,\mathrm{OPT}$.

Sea $O$ óptimo y $\delta_t=\mathrm{OPT}-f(S_t)$.

1. $\mathrm{OPT}=f(O)\le f(O\cup S_t)$ (H2).
2. Telescópica + (H3): $f(O\cup S_t)-f(S_t)\le\sum_{o\in O\setminus S_t}\Delta(o\mid S_t)$.
3. Cada $o\notin S_t$ **era candidato** en el paso $t+1$: $\Delta(o\mid S_t)\le f(S_{t+1})-f(S_t)$ (elección voraz). Hay a lo sumo $k$ términos.
4. Luego $\mathrm{OPT}\le f(S_t)+k[f(S_{t+1})-f(S_t)]$, es decir $\delta_{t+1}\le(1-\frac1k)\delta_t$.
5. $\delta_0=\mathrm{OPT}$ (H1). Iterando: $\delta_k\le(1-\frac1k)^k\mathrm{OPT}$.
6. $1-z\le e^{-z}$ da $(1-\frac1k)^k\le e^{-1}$; multiplicar por $\mathrm{OPT}\ge0$ conserva el sentido.

**Aplicación a nuestra $f$:** (H1)–(H3) son `lem:submodular`; (H4) es el modo `k`. El código a veces para antes de $k$ pasos y trabaja sobre los candidatos de la ronda: `obs:parada` **[D]** muestra que la cota se conserva (si para porque no quedan candidatos o porque la mayor ganancia es $0$, **ya es óptimo**). La garantía es respecto al óptimo sobre los candidatos de la ronda.

**Qué pasa sin cada hipótesis (`obs:nwf-hipotesis`, [D]):**
- **(H1)** Con $f(\emptyset)=c$: $f(S_k)\ge\beta_k\mathrm{OPT}+(1-\beta_k)c$. Si $c>0$, la cota vale igual. Falla con $c<0$: la cobertura del contraejemplo de 5.3 menos 6 da voraz $-1$ frente a óptimo $0$.
- **(H2)** Sin monotonía: $f(S)=|S|$ si $1\notin S$, $1+\varepsilon$ si $1\in S$. El voraz toma el nodo 1 y se queda en $1+\varepsilon$; $\mathrm{OPT}=k$. Se rompe el paso 1.
- **(H3)** Sin submodularidad: $f=10\cdot\mathbf 1[\{1,2\}\subseteq S]+\mathbf 1[3\in S]$, $k=2$: voraz $1$, óptimo $10$.
- **(H4)** Con costos en vez de cupo: `ce:va-ganancia` ($L+1$ nodos, $a=(2,1,\dots,1)$, $c=(L,1,\dots,1)$): razón $2/L\to0$. **Paso exacto que se rompe: el 3**, "cada $o$ era candidato": con costos, $o$ puede no caber y la elección voraz no lo acota. Además el óptimo puede tener más de $k$ elementos. **Por eso la cota no se traslada a costos.**

**La cota es ajustada para este voraz** (D-15, `generator.py::instancia_ajustada`): razones exactas $3/4$, $19/27$, $2101/3125$ para $k=2,3,5$ (`README.md` §6.1; `tests/test_seleccion.py::test_instancia_ajustada_razon_exacta`), y $0.68359375$ para $k=4$ (`results/experimentos/E4_ajustada_seed20261105_v0.1.0.csv`).

**No se puede mejorar en general:** Feige (1998) **[C]**, "verificado a nivel de resumen de la publicación": nada polinomial garantiza $1-1/e+\varepsilon$ para Cobertura Máxima salvo P = NP.

### 5.3 El voraz de la Parte 2 no es exacto

$U=\{1..6\}$, $S_1=\{1,2,3,4\}$, $S_2=\{1,2,5\}$, $S_3=\{3,4,6\}$, $k=2$. Voraz: $S_1$ y luego $S_2$ (empate): $f=5$. Óptimo $S_2\cup S_3$: $f=6$. Razón $5/6\ge0.75$, como garantiza el teorema.

### 5.4 Certificados por ejecución (D-14), en tres líneas cada uno

**Reparto: dualidad débil (`prop:dualidad`, [D]).**
1. Para todo $\lambda\ge0$: $U(x)\le\mathrm{UB}(\lambda)=\lambda B+\sum_i\max_{0\le z\le r_i}[u_i(z)-\lambda z]$ (se suma $\lambda(B-\sum x_i)\ge0$ y se maximiza término a término). Vale sin concavidad.
2. Con $\lambda^\ast$ = ganancia de la última unidad asignada, la salida del voraz da $\mathrm{UB}(\lambda^\ast)=U(x)$: **brecha cero** (usa que las ganancias extraídas no crecen, `lem:gnocrece`).
3. Si la comprobación pasa, el reparto es óptimo **sin confiar en el voraz**. Tolerancia relativa $10^{-9}$.

**Selección: cota a posteriori (`prop:posteriori`, [D]).**
1. Para todo $S$: $\mathrm{OPT}\le f(S)+P(S)$, donde $P(S)$ es el valor de un programa lineal con las ganancias $\Delta_e$ (monotonía + submodularidad + relajar el indicador de $T\setminus S$).
2. La razón certificada $\rho=f(S)/(f(S)+P(S))$ cumple $f(S)\ge\rho\cdot\mathrm{OPT}$. No usa cómo se obtuvo $S$: **vale también en el modo `ambos`**.
3. Límites: es una **cota inferior** de la razón real, no la razón; $P(S)$ lo calcula HiGHS en punto flotante, así que vale hasta la tolerancia del solver (no es un certificado en aritmética exacta). El costo del PL no lo acotamos (HiGHS elige entre símplex dual y punto interior; que la PL sea polinomial en general, Khachiyan 1979, no acota ese método). La tolerancia del solver es $10^{-7}$ (documentación de SciPy 1.18.1).

---

## 6. Variantes (todas obligatorias)

### 6(a) Costos de participación: modo `costo` (Sección 6 del informe)

**Qué se cita y qué se demuestra (decirlo así):**
- **[C]** Khuller, Moss y Naor (1999): garantías (i) $\frac12(1-\frac1e)$ con el mejor de {voraz por razón, mejor nodo individual}, y (ii) $1-\frac1e$ con enumeración parcial, para cobertura máxima con presupuesto. No leímos el original: se cita a través de Tang et al. (2021, arXiv:2008.05391; leídos resumen, introducción y sec. 2), que atribuyen $\frac12(1-\frac1e)$ a Khuller–Moss–Naor y el voraz modificado con la constante $0.357$ a Wolsey (1982); según ellos, la prueba de $1-1/\sqrt e$ de Khuller et al. tenía un vacío y ellos demuestran $0.405$ (Teorema 2.1).
- **[D]** La prueba de $\frac12(1-\frac1e)$ para **toda** $f$ monótona, submodular y con $f(\emptyset)=0$ (`teo:va-garantia`). "El método es de Khuller, Moss y Naor; el enunciado para nuestra $f$ y la prueba escrita son nuestros", en el sentido de redactada y comprobada por nosotros, **no** de resultado nuevo.
- **Por qué no basta citar:** nuestra $f$ es cobertura **probabilística**; vista como cobertura con pesos necesitaría $M\cdot2^N$ elementos (`obs:va-representacion`).

**El algoritmo (`alg:va-razon`) y el hallazgo H5:** solo compiten candidatos **útiles** ($\Delta>0$) que **caben**; primero los de costo 0 (por mayor ganancia), luego mayor razón ganancia/costo; empate por menor índice. La versión anterior daba puntaje $+\infty$ a todo costo 0 aunque su ganancia fuera 0, y cortaba con candidatos útiles disponibles. `ce:va-h5`: con la regla anterior el mejor de tres daba $f=4$ frente a $\mathrm{OPT}=14$, por debajo de $\frac12(1-\frac1e)\cdot14\approx4.42$. Ya está corregido (`tests/test_h5_razon.py`).

**La prueba en pasos (`def:va-referencia`, `lem:va-prefijo`, `lem:va-paso`, `teo:va-garantia`):**
1. **Corrida de referencia:** el mismo voraz por razón **sin** la prueba de "cabe", $G_0\subset G_1\subset\dots\subset G_p$ (solo nodos con $c_i\le L$). Sea $l$ el último índice con $c(G_l)\le L$; $g_{l+1}$ es el **primer elemento que no cabe**.
2. **El prefijo que cabe está en la salida** (`lem:va-prefijo`): el algoritmo real elige $g_1,\dots,g_l$ en ese orden, así que $G_l\subseteq S^{\mathrm r}$. Por eso saltar a los que no caben no estropea nada.
3. **Desigualdad por pasos** (`lem:va-paso`): $f(G_i)-f(G_{i-1})\ge\frac{c_{g_i}}L(\mathrm{OPT}-f(G_{i-1}))$ (telescópica + submodularidad + maximalidad de la razón; los de costo 0 van primero).
4. Encadenando: $\mathrm{OPT}-f(G_{l+1})\le\prod_{i\le l+1}(1-\frac{c_{g_i}}L)\mathrm{OPT}$.
5. Con $1-z\le e^{-z}$ y $c(G_{l+1})>L$: $f(G_{l+1})\ge(1-\frac1e)\mathrm{OPT}$.
6. Submodularidad: $f(G_{l+1})\le f(G_l)+f(\{g_{l+1}\})$.
7. $f(G_l)\le f(S^{\mathrm r})$ (prefijo + monotonía) y $f(\{g_{l+1}\})\le f(\{e^\ast\})$ (el primero que no cabe tiene costo $\le L$, así que es un unitario factible). Luego $f(S^{\mathrm r})+f(\{e^\ast\})\ge(1-\frac1e)\mathrm{OPT}$.
8. El máximo de dos números es al menos su promedio: $\ge\frac12(1-\frac1e)\mathrm{OPT}\approx0.316\,\mathrm{OPT}$.
Si la corrida cabe entera ($l=p$), el voraz por razón es óptimo.

**Contraejemplos clave:** `ce:va-razon` (solo razón: $a=(2,L)$, $c=(1,L)$, razón $2/L$); `ce:va-ganancia` (solo ganancia, razón $2/L$). `cor:va-dos`: el voraz por ganancia ya domina al mejor nodo individual, así que el mejor de tres del código tiene la misma garantía.

**$T(n)$ (`prop:va-costo`, [D]):** $\Theta(I\cdot N\cdot M)$ con $I\le\min(N,L+1)$ si todo $c_i\ge1$. Peor caso $\Theta(\min(N,L+1)NM)$; en el JSON $\Theta(\min(N,L+1)N^2)$. **No hay factor pseudo-polinomial en $L$** porque $\min(N,L+1)\le N$.

**Por qué no la enumeración parcial:** cuesta $\Theta(N^5M)$ en el peor caso (`prop:va-enum`, [D]; $\binom N3$ semillas × hasta $N-3$ pasos × $N$ evaluaciones de $\Theta(M)$), frente a $\Theta(N^2M)$ en el mismo testigo; el enunciado acepta cualquiera de las dos; tampoco cubriría el modo `ambos`. Su garantía $1-1/e$ solo se cita (Sviridenko 2004, a través de Kulik, Schwartz y Shachnai, arXiv:2102.12879: enumeración de subconjuntos de $\le3$ elementos y $O(n^5)$ llamadas al oráculo).

**Por qué falla en `ambos` (`obs:va-ambos`, `ce:va-ambos`, [D]):** el cupo puede cortar antes de recorrer $G_l$, y entonces `lem:va-prefijo` falla. La familia: $k\ge2$, $L=k(k+1)$, sin aristas; un nodo $X$ con $a=2k+\frac12$, $c=L$; $k$ baratos con $a=2$, $c=1$; $k$ buenos con $a=2k$, $c=k+1$. Voraz por ganancia: $\{X\}$. Voraz por razón: los $k$ baratos, $f=2k$. Mejor nodo: $X$. Óptimo: los $k$ buenos, $2k^2$. Razón $\frac{4k+1}{4k^2}\to0$; con $k=4$, $8.5/32=0.2656$. **Lo único a priori es $f\ge\mathrm{OPT}/k$** (`prop:va-unok`, trivial). Es un hecho sobre **este algoritmo**, no sobre el problema.

### 6(b) $T$ rondas con fallas y políticas de gasto (Sección 7)

**Costo total (`prop:vb-costo`, [D]):** $T_{\text{vb}}=\Theta\bigl(\sum_t(I_tNM+\Lambda_t)\bigr)$; en los modos `k` y `ambos`, $O(T_r(Nk\tau+N+B\log k))\subseteq O(T_r(Nk\tau+N+B\log N))$, la cota del enunciado. Es menor porque el montículo solo tiene a los participantes ($\le k$). Vale para **toda** realización de las fallas, porque solo usa $I_t\le2k+1$, $|S_t|\le k$ y $J_t\le B$. **Las fallas no abaratan necesariamente**: pueden subir o bajar $I_t$ y $J_t$ (`obs:vb-costo`).

**Lo demostrado sobre las políticas:**
- `prop:vb-invariante` **[D]**: con cualquier política, $\sum_tx_{i,t}\le R_i$.
- `prop:vb-uniforme` **[D]**: `uniforme` dosifica (gasto acumulado $\le s\lceil R_i/T_r\rceil$) y no agota antes de tiempo a nadie con $R_i\ge T_r$.
- `prop:vb-q0` **[D]**: con $q=0$ la selección solo cambia cuando alguien se agota.
- `lem:vb-parejo` **[D]**: para un nodo, repartir parejo entre rondas es lo mejor (es un reparto de la Parte 1 cuyos "nodos" son las rondas).
- **`teo:vb-uniforme` [D]:** con $q=0$, **la selección $S$ fija**, $R_i\ge T_r$ y $\sum_{i\in S}\lceil R_i/T_r\rceil\le B$: `uniforme` alcanza el óptimo de $U$ entre **los planes con esa misma $S$**; si `concentrado` mantiene $S$, pierde o empata en $U$ y empata en $F$.
- **Caso de la profesora (`ej:vb-profesora`):** se cumplen las hipótesis ($18\ge3$, $5\cdot6=30=B$). `uniforme` da 6 unidades a cada uno en cada ronda: $U=136.2\ln7\approx265.03$; `concentrado` da $262.7387$ (`results/caso_entrada_G2_red_15_nodos/resultado.json`, `totales.suma_utilidad`). `concentrado` gana la ronda 1 y paga en la 3.
- **Ninguna política domina** (contraejemplos **[D]**): `ce:vb-unif` (gana `uniforme` en $F$ y $U$), `ce:vb-tension` (las métricas tiran en sentidos opuestos), `ce:vb-conc` (gana `concentrado` en $F$ y $U$).
- `prop:vb-umbral` **[D]**: en la instancia de `ce:vb-unif`, `uniforme` gana en $U$ esperada si y solo si $q<q^\ast=2-\log_23\approx0.415$. **Solo en esa instancia.**
- `cor:vb-rotacion` **[D]**: con $q=0$ y las hipótesis del teorema, si `concentrado` gana en $U$, **tiene que haber cambiado de participantes** en alguna ronda (contrarrecíproco de `teo:vb-uniforme`(c)).
- **No resuelto:** el reparto óptimo conjunto de las $T$ rondas (`eq:vb-conjunto`). Con $S_t$ fijas se puede ver como un flujo en una red bipartita rondas–nodos con utilidades cóncavas separables; el informe no lo estudia por esa vía: no se demuestra, no se implementa y no se afirma su tiempo.

**E6: qué se midió y qué no** (`results/experimentos/E6_resumen_seed20261105_v0.1.0.csv`, `E6_medias_seed20261105_v0.1.0.csv`, `E6_comprobaciones_seed20261105_v0.1.0.csv`; Sección 7 del informe):
- Diseño fijado antes de medir: dos políticas, $q\in\{0,0.1,0.2,0.3\}$, modo `ambos`. Bloque P: instancia de la profesora, 200 semillas. Bloque G: generador, $N=15$, $k=5$, $B=30$, $T_r\in\{3,6\}$, densidad $\{1,0.3\}$, 30 instancias por celda, 100 semillas. Holm sobre seis pruebas por celda.
- **[M] Comprobaciones exactas, todas cumplidas:** `ok` en las 85 442 ejecuciones; bloque P con $q=0$: $D_U=2.2943$ (265.0330 frente a 262.7387).
- **[M] Bloque P:** `uniforme` gana en $U$ con $q=0.1$ tras Holm; con $q=0.2$ y $0.3$ no se rechaza (Holm $p=0.114$) y `uniforme` pierde en 115 y 131 de 200 semillas.
- **[M] Bloque G:** `uniforme` gana en $F$ en las cuatro celdas ($p_{\text{Holm}}\le0.0028$ con $q>0$). En $U$ las 16 medias son negativas (gana `concentrado`); significativas con $T_r=6$ (gana en las 30 instancias de cada celda, también con $q=0$).
- **[D]+[M] Mecanismo con $T_r=6$, $q=0$:** las hipótesis del teorema se cumplen en G, así que, por `cor:vb-rotacion`, `concentrado` **cambió de participantes** en las 60 instancias. `uniforme` gasta $\sum_{i\in S}R_i$ (87.50 y 88.43 de 180), `concentrado` 176.93 y 175.07.
- **No se puede afirmar:** una política mejor en general; la monotonía en $q$ (contradicha con $T_r=6$); ni que la capacidad de la ronda frente a $B$ decida el signo (los contraejemplos lo refutan).

### 6(c) Nodos relacionados (Sección 8)

**Supuestos propios (VC-1 a VC-6, registrados como D-45):** vecino = arista con $w>0$; por defecto la utilidad se cuenta en $W=S$; $h(x)=\ln(1+x)$; $\gamma=0.5$ por defecto (elección nuestra; el barrido de $\gamma$ **no se ejecutó**); en competencia $0\le\gamma\le1$; tope de la búsqueda local $K_{\max}=B$.

**Caso aditivo (`vc:teo-aditivo`, `vc:cor-ln`, [D]):** $U=\sum_{i\in W}[u_i(x_i)+\gamma\sum_{j\in N(i)}h(x_j)]$. Agrupando por nodo (grafo no dirigido): $U=\sum_{j\in S}[u_j(x_j)+\gamma d_W(j)h(x_j)]$: **separable**, cada término cóncavo y creciente. Con $h=\ln(1+x)$: es la Parte 1 con $\tilde a_j=a_j+\gamma d_W(j)$; mismo algoritmo, mismo costo, mismo certificado. Con $\gamma<0$ puede fallar (`vc:ce-gneg`), salvo con $h=\ln(1+x)$ filtrando $\tilde a_j\le0$.

**Caso de competencia:** $U=\sum_iu_i(x_i)\bigl(1-\frac\gamma B\sum_{j\in N_S(i)}x_j\bigr)$.
- **No separable** (`vc:prop-nosep`, [D]): la diferencia cruzada vale $-\frac\gamma B(a_p+a_q)\ln2<0$ en cada arista.
- **Los dos voraces fallan** (`vc:ce-comp`, [D]): camino $1-2-3$, $a=(9,10,9)$, $B=2$, $\gamma=\frac12$. Óptimo único $(1,0,1)$, $18\ln2=12.4766$. Voraz de la Parte 1: $(1,1,0)$, $9.8773$. Voraz real: $(0,2,0)$, $10.9861$. Los dos ponen la primera unidad en el nodo 2. **También en grafo completo** (`vc:ce-K2`): $K_2$, $a=(10,9)$, $r=(1,5)$, $B=5$, $\gamma=1$: voraces $(1,4)$ con $12.9742$; óptimo $(0,5)$ con $9\ln6=16.1258$. Ojo: este último **todavía no tiene prueba automática** (lo dice la propia sección).
- **NP-difícil desde Clique** (`vc:prop-np`; reducción [D], dureza de Clique [C]: Karp 1972, p. 94, problema 3, leído en copia del original): con $r=1$, un reparto es un conjunto $X$ y $U=\ln2\,(|X|-\frac{2\gamma}Be(X))$. Se toma el **complemento** de $F$ (un clique de $F$ es independiente en el complemento, $e(X)=0$), $a=r=1$, $B=t=k$. Si $U\ge k\ln2$ con $|X|\le k$: $k\le|X|-\frac{2\gamma}ke(X)\le|X|\le k$, todo igualdad, y $\gamma>0$ fuerza $e(X)=0$. Como $B\le n$, ni siquiera hay algoritmo pseudo-polinomial salvo P = NP.
- **Garantía (`vc:prop-cota`, `vc:teo-garantia`, [D]):** $\rho\,U^0(x)\le U^{\text{co}}(x)\le U^0(x)$ con $\rho=1-\gamma\frac{B-1}B$, porque el factor de competencia está en $[\rho,1]$ cuando $x_i\ge1$ (los vecinos tienen a lo sumo $B-1$ unidades). Luego el voraz que ignora la competencia es una $\rho$-aproximación, y $\mathrm{OPT}_0$ (sin competencia) es una **cota superior calculable**. Es **ajustada para ese voraz** (`vc:obs-ajustada`).
- **Heurística $H$ (`vc:alg-heur`, `vc:teo-heur`, [D]):** voraz real con montículo indexado + búsqueda local de una unidad (agregar, quitar, transferir) desde las dos salidas; devuelve la mejor. Garantía $\rho$ (hereda la del voraz de la Parte 1). Costo $O(N+m+n^2+B(\Delta+1)(1+\log n)+K_{\max}n^2)$; con $K_{\max}=B$, $O(N+m+(B+1)n^2)$.
- **No se sabe:** si $\rho$ es ajustada para $H$ (con $\gamma=1$, $B=3$ la peor razón está entre $1/3$ y $20/27$, `vc:ce-H`); ninguna razón para el voraz real solo. Un tercer arranque "todo a un nodo" daría $\max\{\rho,1/\min(n,B)\}$ (`vc:obs-tercer`, [D], **no implementado**).
- **Caso de la profesora, $\gamma=0.5$** (`results/variantes/variante_c_competencia_entrada_G2_red_15_nodos/resultado.json`, `rondas[0]`): Parte 1 evaluada con competencia $53.3567$; $H$ da $54.6281$; enumeración de 302 792 repartos y DP de grafo completo confirman $\mathrm{OPT}_\gamma=54.6281$ (razón real 1.0); $\rho=0.5167$; razón certificada $54.6281/88.5640=0.6168$. Una sola instancia y un solo $\gamma$: no generaliza.

---

## 7. Validación experimental: qué contrasta cada experimento y cómo contarlo sin exagerar

**Idea central (decirla así):** se validan dos cosas distintas que no se mezclan. Los **conteos deterministas** de operaciones verifican el $T(n)$ como número de operaciones y no dependen de la máquina. Los **tiempos** de CPython dependen de la caché y del intérprete. Se valida la **clase** de crecimiento, no las constantes. Una máquina, una semilla (20261105), un hilo de BLAS.

| Exp. | Contrasta | Qué se vio | Estado (`tab:exp-balance`) |
|---|---|---|---|
| E1b | Reparto lineal en $B$ | pendiente 0.977 frente a 0.987; cociente máx/mín 1.21 | Confirmado |
| E1d | Reparto en **operaciones**: $N+B(1+\log N)$ | 20 puntos; C y Python iguales; 0 violaciones de $2\lfloor\log_2h\rfloor$; pendiente 0.9999 (E1d_B) y 1.0951 (E1d_N, por el "+1" del modelo) | Confirmado (operaciones) |
| E1a, E1c | Reparto: **tiempo** en $N$ | tiempo por iteración ×3.5 frente a ×2.5 del conteo | Parcial; el resto sin explicar ([H] memoria) |
| E5 | Reparto óptimo | 500 instancias; diferencia máx $1.421\cdot10^{-14}$ | Confirmado |
| E2b | Voraz en $k$ | pendiente 0.979 frente a 1.000 | Confirmado |
| E2d | Voraz en $N$ ($M$ fijo) | pendiente 1.003 (mitad superior); llamadas $=k$ | Confirmado |
| E2c | Voraz en $M$ ($N$ fijo) | pendiente 1.010; cociente 0.79–1.30 | Parcial |
| E2a | Voraz con $M=N$ | pendiente 1.710 frente a 2; con $N\le800$ pesa el sobrecosto de Python | Parcial |
| E3, E3b, E3c | Fuerza bruta: visitas $=\sum_{r\le k}\binom Nr$ | coincide en los 22 tamaños | Confirmado |
| E3c | Fuerza bruta: factor $V$ | pendiente 0.971; máx/mín 1.41 ($M=5000$) | Confirmado |
| E3b | Fuerza bruta: factor $M$ | salto ≈4× en ns por elemento, localizado en NumPy | Parcial |
| E4 | Cota $1-(1-1/k)^k$, modo `k` | 0 de 600 bajo la cota; mínimo 0.847458; ajustada alcanzada hasta $1.1\cdot10^{-16}$ | Confirmado (solo modo `k`) |
| — | Modos `costo`/`ambos`, promedio con poda | no medidos | No evaluado |
| E6 | Políticas de gasto (variante b) | ver 6(b) | Medido; ninguna domina |

(Origen: `results/experimentos/RESUMEN.md` y `ajustes_seed20261105_v0.1.0.csv`, `E1d_resumen_seed20261105_v0.1.0.csv`, `E4_resumen_seed20261105_v0.1.0.csv`, `E5_optimalidad_seed20261105_v0.1.0.csv`.)

**Cómo explicar los "parciales" sin exagerar:**
- "El $T(n)$ es un conteo de operaciones en un modelo de costo unitario. E1d cuenta las comparaciones del montículo y sigue el modelo. El tiempo de CPython crece algo más porque cada comparación toca objetos dispersos en memoria: es una **hipótesis** que no comprobamos con contadores de hardware."
- "En E2a la pendiente es 1.71 y no 2 porque con $N$ pequeño domina el trabajo de Python por candidato, que es $\Theta(kN)$, no $\Theta(kNM)$; el producto matriz-vector domina desde $N=1600$ (medido)."
- "En E3 el rango en $N$ es corto (9 a 24) por el crecimiento exponencial; lo que se confirma es la forma de $V$, no la proporcionalidad a $M$. E3c, con $M$ grande, sí estabiliza el cociente."
- **Dos cifras de razón mínima distintas, no confundirlas:** en las pruebas (`tests/test_seleccion.py`, tarea T12) la mínima del modo `k` fue $0.8885$ y las de `costo` y `ambos` $0.8864$ y $0.8148$ (registradas en `agent/CHANGELOG.md`, C-0008 y C-0031); en el experimento E4 (600 instancias, modo `k`) la mínima fue $0.847458$. Son conjuntos de instancias distintos. Todas son **mediciones, no garantías**.

---

## 8. Mapa del código

### 8.1 Archivo → función → qué hace → resultado del informe → prueba

| Archivo (`src/ada_g2/`) | Función | Qué hace | Implementa | Prueba que lo respalda (`tests/`) |
|---|---|---|---|---|
| `io.py` | `cargar`, `desde_dict` | Lee y valida el JSON; arma $W$ simétrica con $w_{ii}=1$; rechaza esquemas inválidos (código 2) | D-02, D-10, D-25 | `test_cli_validacion.py` |
| `model.py` | `utilidad`, `ganancia_marginal` | $u_i$, $g_i$ | D-01, `lem:concava` | `test_reparto.py` |
| `model.py` | `ganancias_todas`, `actualizar_residual`, `f_directa` | $\Delta$ de todos con $W(a\odot R)$; actualizar $R$; $f$ desde cero | `eq:delta`, `lem:submodular` | `test_funcion_f.py` (`test_monotona_submodular_f0`, `test_ganancia_incremental_igual_directa`, `test_formula_delta_para_i_en_S_no_es_cero`) |
| `allocate.py` | `asignar` | Voraz con montículo y topes, con traza | `alg:reparto`, `teo:optimo`, `prop:casos-reparto` | `test_reparto.py::test_reparto_igual_a_dp_y_restricciones`; E5 |
| `select.py` | `limites`, `voraz` (criterio `ganancia` o `razon`), `mejor_singleton`, `seleccionar` | Voraz de la Parte 2; voraz por razón corregido (H5); mejor de tres en `costo`/`ambos` | `alg:voraz`, `teo:nwf`, `obs:parada`, `alg:va-razon`, `teo:va-garantia`, `cor:va-dos`, `prop:casos-voraz` | `test_seleccion.py` (`test_hypothesis_cota_modo_k`, `test_instancia_ajustada_razon_exacta`, `test_conteo_evaluaciones_P_por_M`); `test_parada_temprana.py`; `test_h5_razon.py`; `test_variante_a.py` |
| `exact.py` | `fuerza_bruta`, `num_subconjuntos` | DFS exacto de la Parte 2 con poda por costo; contador de visitas | `alg:fb`, `alg:explorar`, `teo:fb-correcto`, `prop:visitas`, `teo:tfb` | `test_fuerza_bruta_conteo.py` (`test_visitados_igual_recurrencia_y_suma_n_hasta_12`, `test_visitados_con_poda_por_costo_igual_numero_de_subconjuntos_factibles`) |
| `exact.py` | `dp_reparto` | Programación dinámica del reparto (solo referencia) | referencia de `teo:optimo` | `test_reparto.py` |
| `certificates.py` | `_max_entero`, `certificar_reparto` | Cota de dualidad con a lo sumo 4 candidatos enteros por nodo | `lem:maxentero`, `prop:dualidad` | `test_certificados_adversarial.py` (`test_max_entero_igual_enumeracion`, `test_dualidad_debil_muchos_lambda`) |
| `certificates.py` | `certificar_seleccion` | Cota a posteriori por PL (HiGHS) | `prop:posteriori` | `test_certificados_adversarial.py::test_cota_a_posteriori_es_cota_superior_del_optimo_con_S_arbitrario` |
| `rounds.py` | `ejecutar`, `verificar_ronda`, `comparar_exacto` | Cadena de $T$ rondas con fallas y políticas; 11 verificaciones por ronda + global; exacto si $N\le20$ | `alg:vb-rondas`, `prop:vb-costo`, `prop:vb-invariante` | `test_caso_profesora.py`, `test_verificacion_r11.py`, `test_cli_codigo3.py` |
| `generator.py` | `generar`, `instancia_ajustada` | Instancias sintéticas (modelo G, D-36); familia ajustada (D-15) | caso promedio; ajuste de `teo:nwf` | `test_smoke.py`, `test_seleccion.py::test_instancia_ajustada_razon_exacta` |
| `trace.py` | `escribir_json`, `escribir_traza`, `escribir_tiempos`, `escribir_leeme` | Escribe los cinco archivos de salida | — | `test_verificacion_r11.py` |
| `cli.py` | `cmd_run`, `cmd_generar`, `cmd_ajustada`, `cmd_relacionados` | Subcomandos y códigos de salida 0/2/3 | D-25 | `test_cli_validacion.py`, `test_cli_codigo3.py` |
| `related.py` | `aristas`, `grados`, `reparto_aditivo` | Caso aditivo con $\tilde a=a+\gamma d$ | `vc:alg-aditivo`, `vc:teo-aditivo` | `test_variante_c.py::test_aditivo_agrupada_igual_a_directa_y_optimo_por_enumeracion` |
| `related.py` | `MonticuloIndexado`, `voraz_competencia`, `busqueda_local`, `heuristica_competencia`, `rho_garantia` | Heurística $H$ de la competencia | `vc:alg-vc`, `vc:alg-bl`, `vc:alg-heur`, `vc:teo-heur` | `test_variante_c.py` (`test_ce_comp_tabla_voraces_y_heuristica`, `test_H_contra_enumeracion_en_instancias_aleatorias`, `test_ce_H_no_optima`) |
| `related_exact.py` | `enumerar_competencia`, `dp_competencia_completo` | Referencias exactas de la competencia | `vc:obs-enum` | `test_variante_c.py::test_dp_grafo_completo_igual_a_enumeracion` |
| — (en las pruebas) | `phi`, `phi_sim` de `tests/test_reduccion_total.py` | La reducción $\varphi$ y la simétrica $\psi$, comparadas con fuerza bruta | `alg:phi`, `teo:equiv`, `prop:refuerzo` | `test_reduccion_total.py` (exhaustivo $n,m\le3$ y aleatorio), `test_np_reduccion.py::test_ejemplo_4x5_tabla_del_informe` |

Notas:
- La reducción **no** está en `src/`: es una demostración, y su implementación de comprobación vive en las pruebas.
- `tests/test_revision_r9.py` es un archivo nuevo (comprueba `obs:nwf-hipotesis` y `prop:refuerzo-json`); cuando se escribió esta guía aún no estaba registrado en el CHANGELOG: confirme su estado antes de citarlo.
- Estado de las pruebas según `README.md` §8 (ejecutado el 2026-12-01): **729 passed**, ninguna marcada como fallo esperado. Los tres defectos que halló la auditoría de la variante (c) (AUD-01 a AUD-03), H5 y BUG-1 están corregidos y con prueba de regresión.

### 8.2 Cómo correr cada cosa (desde la raíz, con el entorno activado)

```
# Caso de la profesora (modo ambos, semilla 20261105). Use otra carpeta para no sobrescribir lo versionado:
python -m ada_g2 run --input project-docs/entrada_G2_red_15_nodos.json --out salida_demo/
# Otras lecturas de la selección y políticas:
python -m ada_g2 run --input project-docs/entrada_G2_red_15_nodos.json --out salida_demo/ --modo k
python -m ada_g2 run --input project-docs/entrada_G2_red_15_nodos.json --out salida_demo/ --politica uniforme
# Instancia ajustada de la cota (3/4, 19/27, 2101/3125):
python -m ada_g2 ajustada
# Variante (c):
python -m ada_g2 relacionados --input project-docs/entrada_G2_red_15_nodos.json --out salida_demo/ --relacion competencia
# Generar un JSON nuevo con el mismo esquema:
python -m ada_g2 generar --n 6 --rondas 2 --k 3 --B 10 --L 12 --seed 7 --out ejemplo_n6.json
# Pruebas:
.venv/Scripts/python.exe -m pytest -q
# Experimentos (unos seis minutos: 162 s sin E6 y 203 s de E6; sobrescriben results/experimentos/), o solo uno:
.venv/Scripts/python.exe -m experimentos
.venv/Scripts/python.exe -m experimentos --exp E1d
# Interfaz gráfica opcional (no calcula nada propio: llama al mismo CLI):
python -m streamlit run ui/app.py        # o doble clic en Iniciar_interfaz.bat
```

Códigos de salida: 0 todo cumple; 2 entrada inválida; 3 falla una restricción o un certificado. Si la profesora da **otro JSON** con el mismo esquema, nada está fijado en el código; la referencia exacta solo se calcula con $N\le20$ y se corta a $3\cdot10^6$ visitas.

**Qué mostrar si piden una demo:** `traza.md` de la ronda 1 (las cinco elecciones del voraz con sus ganancias decrecientes y el reparto unidad a unidad) y la tabla de verificación de restricciones.

---

## 9. Cifras que hay que saber

| Cifra | Valor | Origen |
|---|---|---|
| Parámetros del caso | $N=15$, $T=3$, $k=5$, $B=30$, $L=24$, 105 aristas, modo `ambos`, $q=0$, `concentrado` | `results/caso_entrada_G2_red_15_nodos/resultado.json` (`parametros`) |
| Selección (las 3 rondas) | N09, N11, N13, N14, N15; $f=145.5795$; costo 23 | `resultado.json` (`rondas[].seleccion`, `f`, `costo_participacion`) |
| Reparto rondas 1 y 2 / ronda 3 | 7/5/5/7/6 ($U=88.5640$) / 4/8/8/4/6 ($U=85.6108$; topes activos) | `resultado.json` (`reparto`, `utilidad`) |
| Totales | $\sum f=436.7386$; $\sum U=262.7387$; cada participante gasta 18 = su presupuesto total | `resultado.json` (`totales`) |
| Primer paso del voraz | N11, ganancia 103.490000 | `results/caso_entrada_G2_red_15_nodos/traza.md` |
| Certificado del reparto | $\lambda=1.3220$ (rondas 1–2), $0.8952$ (ronda 3); brecha 0 | `resultado.json` (`certificado_reparto`) |
| Certificado de la selección | cota superior 151.9871; razón certificada 0.9578 | `resultado.json` (`certificado_seleccion`) |
| Exacto, modo `ambos` | 3 893 factibles de 4 944; razón 1.0000; mismo conjunto | `resultado.json` (`comparacion_exacto`) |
| Exacto, modo `k` | óptimo {N09, N11, N12, N13, N15}, $f^\ast=145.9072$; razón 0.99775 | `tests/test_caso_profesora.py` (no está en `results/`) |
| Garantía modo `k`, $k=5$ | $2101/3125=0.67232\ge1-1/e\approx0.6321$ | `teo:nwf` |
| Saturación (R-02) | $f(V)=147.8$; $145.5795/147.8=0.9850$ | JSON de la profesora y `resultado.json` |
| Tiempos | pipeline 6.2548 ms; referencia exacta 48.8397 ms (dependen de la máquina) | `results/caso_entrada_G2_red_15_nodos/tiempo.csv` |
| Uniforme en el caso | $U=136.2\ln7\approx265.03$ (265.0330 medido); $D_U=2.2943$ | `ej:vb-profesora`; `E6_comprobaciones_seed20261105_v0.1.0.csv` |
| Instancia ajustada | 3/4, 19/27, 0.68359375, 2101/3125 ($k=2,3,4,5$) | `README.md` §6.1; `E4_ajustada_seed20261105_v0.1.0.csv` |
| E4 | 600 instancias, 0 bajo la cota, mínimo 0.847458 | `E4_resumen_seed20261105_v0.1.0.csv` |
| E5 | 500 instancias, diferencia máxima $1.421\cdot10^{-14}$ | `E5_optimalidad_seed20261105_v0.1.0.csv` |
| E3 | visitas = $\sum_{r\le k}\binom Nr$ en 22 tamaños; $N=24$, $k=8$: 1 271 626 visitas | `E3_seed20261105_v0.1.0.csv` |
| Variante (c), competencia | 53.3567 → 54.6281 (= óptimo, 302 792 repartos); $\rho=0.5167$; certificada 0.6168 | `results/variantes/variante_c_competencia_entrada_G2_red_15_nodos/resultado.json` |
| Variante (c), aditiva | $\sum U=320.6104$ | `results/variantes/variante_c_aditiva_entrada_G2_red_15_nodos/resultado.json` |
| Pruebas | 729 passed | `README.md` §8 |

---

## 10. Preguntas duras con respuesta corta

> Todas las de `agent/PREGUNTAS_SUSTENTACION.md` (P1–P16), con la respuesta **actualizada** según lo que el informe dice ahora; después, las añadidas (P17 en adelante).

### Reducción y NP-dureza

**P1. "Su JSON es un grafo completo con pesos en $(0,1)$ y su reducción produce pesos 0/1. ¿Quién dice que su instancia es difícil?"**
La reducción prueba la dureza del **esquema**, no de la instancia de 15 nodos, que es finita y se resuelve exactamente. `prop:refuerzo` llega a la subfamilia simétrica 0/1 con $w_{ii}=1$ y `prop:refuerzo-json` (**ya está en el texto**) al grafo completo con pesos en $(0,1)$: perturbación $1\to1-\delta$, $0\to\delta$ con $\delta=\frac1{4N^2(n+1)}$ y umbral $t-\frac1{2(n+1)}$. Si el enunciado limitara los decimales, no se afirma nada (observación de alcance, final de la Sección 2).

**P2. "$\varphi$ decide algunas instancias ella misma. ¿No está resolviendo el problema NP-difícil?"**
No: solo decide los casos triviales T1–T4 con comparaciones y una unión, en $O((n+1)(m+1))$. El caso general $1\le k<n$, $1\le t\le m$ se transforma, no se decide. Una reducción es cualquier función polinomial que conserve la respuesta (`tab:casosphi`, `teo:equiv`).

**P3. "¿Por qué exige universo explícito?"**
Si $U$ viniera solo como $m$ en binario, la tabla $n\times m$ podría ser exponencial en la longitud de la entrada y la reducción no sería polinomial. Con $U$ explícito, $n,m\le|X|$ (párrafo de codificación junto a `def:cobmax`).

**P4. "El enunciado dice '$k$ subconjuntos' y ustedes usan $|I|\le k$."**
Dan la misma respuesta si $k\le n$: se rellena hasta $k$ y la cobertura no baja. Con $k>n$, "exactamente $k$" responde no; la reducción vale anteponiendo un caso T0 que devuelve $N_0$ (`obs:lecturask`, `obs:exactared`).

### Algoritmos exactos y $T(n)$

**P5. "¿Por qué el exacto cuesta $\Theta(M\sum_{r\le k}\binom Nr)$ y no $\binom Nk$? ¿Y por qué $\Theta$ y no solo $O$?"**
El DFS visita cada prefijo una vez (`teo:fb-correcto`), así que pasa también por los tamaños menores que $k$. La recurrencia $V(m,q)=1+\sum_tV(m-t,q-1)$ se resuelve con Pascal (`lem:hockey`, `prop:visitas`). Cota inferior: la línea 13 se ejecuta $(V-1)M$ veces, más el caso $V=1$ (`teo:tfb`). Relación con $\binom Nk$: $V\le2\binom Nk$ si $3k\le N+1$ (`obs:fb-exp`).

**P6. "¿Es pseudo-polinomial el problema o el algoritmo?"**
El **algoritmo**: lineal en el valor de $B$, exponencial en su número de bits. El informe **no afirma nada** sobre la dureza del reparto medida en bits (conclusión de la Sección 2). Un algoritmo exacto polinomial en $\log B$ **no está en el informe**: no lo mencione como hecho. Lo que sí está: en el caso continuo, water-filling cuesta $O(N\log N)$, independiente de $B$ (`obs:waterfilling`).

**P7. "¿En qué paso exacto se rompe la prueba de $1-1/e$ cuando hay costos?"**
En el paso (3) de `teo:nwf`: "cada $o_m$ era candidato". Con costos, $o_m$ puede no caber y la elección voraz no lo acota; además el óptimo ya no tiene a lo sumo $k$ elementos. Contraejemplo: `ce:va-ganancia`, razón $2/L$. **Ya está en el texto** (`obs:nwf-hipotesis`, apartado (H4)).

**P8. "¿Qué pasa si $f(\emptyset)\ne0$?"**
Si $f(\emptyset)=c>0$, la cota vale para $f$: $f(S_k)\ge\beta_k\mathrm{OPT}+(1-\beta_k)c\ge\beta_k\mathrm{OPT}$. Si $c<0$, falla: la cobertura del contraejemplo de la Sección 3 menos 6 da voraz $-1$ frente a óptimo $0$. **El texto ya está corregido** (`obs:nwf-hipotesis`, (H1)).

### Variante (a)

**P9. "¿Por qué vale $\frac12(1-\frac1e)$ si el algoritmo salta nodos que no caben? ¿Es suya la prueba? ¿Por qué no vale en `ambos`?"**
Saltar no estropea la cota porque la salida contiene el prefijo $G_l$ (`lem:va-prefijo`) y $f$ es monótona; el primer elemento que no cabe tiene costo $\le L$ y lo cubre el mejor nodo individual (`teo:va-garantia`, pasos 6 y 7). La prueba está escrita por nosotros con el método de Khuller et al.; el voraz modificado y una constante mejor (0.357) se atribuyen a Wolsey (1982) según Tang et al. (no leímos el original de Wolsey). Además, Leskovec et al. (2007, Teorema 3, leído) ya enuncian que el mejor entre voraz por razón y voraz por ganancia da $\frac12(1-\frac1e)$ para toda $f$ monótona y submodular: es la cota de `cor:va-dos`. Si preguntan "¿es suyo?": la prueba la escribimos nosotros, el resultado ya se conocía. En `ambos` el cupo corta antes de recorrer $G_l$; `ce:va-ambos` da razón $\to0$.

**P10. "¿Por qué no implementaron la enumeración parcial con $1-1/e$?"**
Cuesta $\Theta(N^5M)$ en el peor caso (`prop:va-enum`) frente a $\Theta(\min(N,L+1)NM)$; el enunciado pide implementar una de las dos y derivar su $T(n)$; tampoco cubriría el modo `ambos`; y ya hay una cota a posteriori por ejecución.

### Variante (b)

**P11. "Su teorema dice que `uniforme` es óptima y su experimento con $q=0$ y $T=6$ dice que pierde por más de 100. ¿Cuál está mal?"**
Ninguno. `teo:vb-uniforme` compara solo planes con la **misma** selección $S$. Con $T_r=6$, $k=5$, $R_i\le24$ sus hipótesis se cumplen ($\sum\lceil R_i/6\rceil\le20\le30$), y $D_U<0$ obliga, por `cor:vb-rotacion`, a que `concentrado` rote participantes. `uniforme` gasta exactamente $\sum_SR_i$ (87.50) y `concentrado` 176.93 (`E6_medias_seed20261105_v0.1.0.csv`). **Ya está en el texto** (`obs:vb-hipotesis`, `cor:vb-rotacion`, párrafo "Mecanismo").

**P12. "Con las selecciones fijas, ¿el problema conjunto de las $T$ rondas es NP-difícil?"**
El informe dice que, con $S_t$ fijas, se puede ver como un flujo en una red bipartita rondas–nodos (capacidad $B$ por ronda, $R_i$ por nodo) con utilidades cóncavas separables, es decir, un flujo con costos convexos. **No lo estudia por esa vía**: no afirma que existan algoritmos, no lo demuestra, no lo implementa y no afirma su tiempo. Lo difícil del proceso real es que la selección depende del reparto y, con $q>0$, de fallas desconocidas.

**P13. "¿Las fallas abaratan el algoritmo?"**
No necesariamente: $I_t$ y $J_t$ pueden subir o bajar (si falla el mejor nodo, otro recibe más unidades). Las cotas de `prop:vb-costo` valen para toda realización porque solo usan $I_t\le2k+1$ y $J_t\le B$. **El texto ya está corregido** (`obs:vb-costo`).

### Variante (c)

**P14. "Mi grafo es completo. ¿Falla el voraz ahí, y qué tan bien queda su heurística en mi JSON?"**
Sí falla: $K_2$, $a=(10,9)$, $r=(1,5)$, $B=5$, $\gamma=1$: los voraces dan $(1,4)$ con 12.9742; el óptimo es $(0,5)$ con $9\ln6=16.1258$; la búsqueda local lo corrige (`vc:ce-K2`; prueba en `tests/test_revision_r9.py`). En el JSON con $\gamma=0.5$: Parte 1 da 53.3567, $H$ da 54.6281 = óptimo (enumeración y DP de grafo completo); $\rho=0.5167$, certificada 0.6168, real 1.0 (`vc:obs-docente`).

**P15. "Explique la reducción desde Clique: ¿por qué el complemento, por qué $t=k$, dónde usa $\gamma>0$ y $r=1$?"**
Un clique de $F$ es independiente en el complemento: $e(X)=0$. Con $t=k=B$: $k\le|X|-\frac{2\gamma}ke(X)\le|X|\le k$, todo igualdad, y $\gamma>0$ fuerza $e(X)=0$. $r=1$ convierte repartos en conjuntos. Como $B=k\le n$, la dureza persiste con $B$ pequeño (`vc:prop-np`).

**P16. "Con $\gamma=1$ y $B=30$ su garantía es $1/30$. ¿Eso es una garantía? ¿Es ajustada? ¿Se mejora fácil?"**
Es ajustada para $x^A$ (`vc:obs-ajustada`). Para $H$ no se sabe: con $\gamma=1$, $B=3$ la peor razón está entre $1/3$ y $20/27$ (`vc:ce-H`). Por eso se reporta la razón certificada $U/\mathrm{OPT}_0$. Un tercer arranque "todo a un nodo" daría $\max\{\rho,1/\min(n,B)\}$ (con $n=5$: de $1/30$ a $1/5$); **ya está como observación** (`vc:obs-tercer`), **no implementado**.

### Preguntas añadidas: modelado

**P17. "¿Por qué $\ln(1+x)$?"**
El enunciado no fija $u_i$; pide creciente y cóncava. $\ln(1+x)$ da $u_i(0)=0$, $g_i>0$ y $g_i$ estrictamente decreciente (`lem:concava`), y es una decisión declarada (D-01). Lo importante: `teo:optimo` vale para **cualquier** $u_i$ con $u_i(0)=0$ y $g_i$ positiva no creciente; la forma concreta solo se usa en el cálculo de $m_i(\lambda)$ del certificado (`lem:maxentero`) y en water-filling.

**P18. "¿Por qué cobertura probabilística y no otra $f$?"**
El enunciado no fija $f$; exige monótona y submodular. Esta lo es (`lem:submodular`), usa el `peso_influencia` del JSON como probabilidad de influencia independiente, y contiene exactamente a Cobertura Máxima cuando $w\in\{0,1\}$, $a=1$ (`lem:cobertura`): por eso la dureza vale para la $f$ que implementamos.

**P19. "¿Por qué grafo no dirigido?"**
El JSON lista cada par una vez y no dice la dirección (Q-04, D-10). La reducción general no usa simetría (produce $W$ rectangular); la simetría solo entra en el refuerzo, que muestra que la forma del JSON también es difícil. En la variante (c), con grafo dirigido el caso aditivo sigue siendo separable con el grado de entrada (`vc:obs-hip-ad`).

**P20. "¿Por qué $w_{ii}=1$?"**
"Un nodo elegido se cubre a sí mismo" (D-02). En el refuerzo es lo que permite que un vértice-elemento elegido se cambie por un conjunto que lo contiene, y también lo que obliga a la **limpieza** de elementos aislados (`obs:piezasrefuerzo`).

**P21. "¿Por qué el modo base es `ambos` si no tiene garantía constante?"**
Es una decisión del usuario (D-03) que lee el JSON completo (trae $k$ y $L$). Se dice con claridad que no hay garantía constante (`ce:va-ambos`), que lo único a priori es $\mathrm{OPT}/k$, y se compensa con el certificado a posteriori (0.9578 en el caso) y la comparación con el exacto (1.0000). Los modos `k` y `costo` existen por bandera.

**P22. "El enunciado dice $T(N,k)=O(N\cdot k)$ para el voraz. Ustedes dicen $\Theta(kN^2)$."**
El enunciado (PDF, §3.3) aclara que son $O(N\cdot k)$ **evaluaciones** de $f$, escribe $T(N,k)=O(N\cdot k\cdot\tau)$ y **pide precisar $\tau$**. Con nuestra $f$, $\tau=\Theta(M)$ gracias al vector $R$ incremental; con $M=N$ queda $\Theta(kN^2)$.

**P23. "El enunciado dice $O(B\log N)$. ¿Por qué ustedes $O(N+B(1+\log N))$?"**
El PDF dice $O(N+B\log N)$: construir el montículo cuesta $O(N)$. El "$1+$" solo cubre $N=1$, donde $\log N=0$ pero hay $B$ iteraciones.

**P24. "¿Cuál es $n$?"**
No hay un solo $n$: Parte 1, $(N,B)$; Parte 2, $(N,k)$ más $M$ (costo de una evaluación) y $L$ en los modos con costo. En el JSON $M=N$. Se usa notación asintótica en varias variables (notas, §1.1.8).

### Preguntas añadidas: algoritmos

**P25. "¿Por qué no programación dinámica para la Parte 2?"**
Porque es NP-difícil en sentido fuerte (`cor:opt`(c)): no hay algoritmo pseudo-polinomial salvo P = NP. La fuerza bruta es la referencia exacta para instancias pequeñas.

**P26. "¿Por qué no fuerza bruta o DP para la Parte 1?"**
Fuerza bruta: el enunciado dice que la Parte 1 "no se debe resolver por fuerza bruta ni por metaheurísticas", y exige demostrar que el voraz es óptimo. DP: el informe la usa solo en las pruebas como referencia independiente (`exact.py::dp_reparto`); cuesta $\Theta(N(B+1)^2)$ en el peor caso, frente a $\Theta(N+B(1+\log N))$ del voraz.

**P27. "¿Su $\Theta$ del reparto depende de Python?"**
La cota superior no. La **cota inferior** del peor caso sí usa cómo extrae `heapq` de CPython (siempre baja hasta una hoja; `lem:heapq`, leído en el código fuente de Python 3.12). Con otro montículo la cota superior se mantiene.

**P28. "¿Es exacto el voraz de la Parte 2?"**
No. Contraejemplo: $S_1=\{1,2,3,4\}$, $S_2=\{1,2,5\}$, $S_3=\{3,4,6\}$, $k=2$: voraz 5, óptimo 6. Es aproximado con garantía; el de la Parte 1 sí es exacto.

**P29. "¿Por qué la reducción va en esa dirección?"**
Para probar que **nuestro** problema es difícil hay que mostrar que uno conocido difícil se reduce **a** él: si el nuestro se resolviera rápido, CobMax también. Al revés no probaría nada.

**P30. "¿Por qué NP-completo y no solo NP-difícil?"**
Porque además está en NP (`prop:np`): el verificador calcula $f(A)$ en racionales con números de $O(|Y|^2)$ bits.

### Preguntas añadidas: honestidad

**P31. "¿Qué **no** está demostrado?"**
Ninguna garantía constante en `ambos` (está demostrado que no la hay para este algoritmo). Que $\frac12(1-\frac1e)$ sea la mejor constante. El reparto óptimo conjunto de las $T$ rondas. Qué política conviene en promedio en general. Si $\rho$ es ajustada para $H$. Ninguna razón para el voraz real de la competencia. El costo del PL del certificado. El caso promedio con poda por costo (no medido). Las causas de las desviaciones de tiempo marcadas [H]. Y los originales de Khuller–Moss–Naor, Wolsey, Sviridenko y Feige no se consultaron.

**P32. "Su razón 1.0000 en el caso de la profesora, ¿prueba algo?"**
No: es una medición en una instancia. Además el caso se satura (R-02): cualquier conjunto de cinco cubre casi todo ($0.9850$ del máximo), así que discrimina poco. La cota se verifica en familias sintéticas y en la instancia ajustada.

**P33. "¿Qué significa la razón certificada 0.9578?"**
Que $f(S)\ge0.9578\cdot\mathrm{OPT}$ con cupo y costo a la vez, sin conocer el óptimo (`prop:posteriori`). Es una cota inferior de la razón real (que es 1.0000) y vale hasta la tolerancia de HiGHS.

**P34. "¿Los tiempos confirman $T(n)$?"**
Confirman la **clase** en los barridos de un factor (E1b, E2b, E2d, E3c) y los **conteos** confirman el $T(n)$ en operaciones (E1d, visitas, llamadas). Hay desviaciones parciales (E1a/E1c, E2a, E2c, E3b) cuya explicación es hipótesis. Una máquina, una semilla.

**P35. "Si le doy otro JSON, ¿funciona?"**
Sí, con el mismo esquema: nada está fijado en el código; entradas inválidas salen con código 2 y mensaje. La referencia exacta solo corre con $N\le20$.

**P36. "¿Hay defectos conocidos?"**
Ninguno abierto que conozcamos. Los hallados están corregidos y con prueba de regresión: H5 (el voraz por razón con costos 0 incumplía $\frac12(1-\frac1e)$), BUG-1, y los tres de la auditoría de la variante (c), AUD-01 a AUD-03 (`README.md` §8). Que no conozcamos otros no demuestra que no los haya.

---

## 11. Qué NO afirmar nunca

1. Que el voraz de la Parte 2 es óptimo.
2. Que hay garantía constante en el modo `ambos` (hay un contraejemplo con razón $\to0$; solo $\mathrm{OPT}/k$).
3. Que la instancia de la profesora es "difícil" o "NP-difícil": la dureza es de familias, la instancia es finita.
4. Que 1.0000, 0.99775 o 0.9578 son garantías.
5. Cifras de caso promedio fuera de su modelo (A para el reparto, G para la selección; D-36).
6. Que los tiempos **prueban** $T(n)$; ni que las constantes valen en otra máquina.
7. Que el reparto es "polinomial" sin añadir "pseudo-polinomial en $B$"; ni que existe un exacto polinomial en $\log B$.
8. Que leímos los originales de Khuller–Moss–Naor, Wolsey, Sviridenko o Feige: no es cierto; se citan a través de otras fuentes o a nivel de resumen.
9. Que $\frac12(1-\frac1e)$ es la mejor constante, o que la prueba de la variante (a) es un resultado nuevo.
10. Que la secuencia de $T$ rondas es óptima, o que una política domina; que `uniforme` es óptima en general (solo con la misma $S$); que la capacidad de la ronda decide el signo.
11. Que $1-1/e$ vale con costos, o para la competencia de la variante (c) ($U^{\text{co}}$ no es monótona).
12. Que $\rho$ es ajustada para $H$, o que el tercer arranque está implementado.
13. Que el certificado por PL es exacto (vale hasta la tolerancia de HiGHS).
14. Que E4 midió los modos `costo` o `ambos`.

---

## 12. Autoevaluación (responder sin mirar; respuestas al final)

1. Escriba CobMax-Dec y Sel-Dec. ¿Qué exige Sel-Dec que CobMax no?
2. Diga los cuatro casos triviales en orden y por qué T1 va antes que T2.
3. ¿Qué son $Y_0$ y $N_0$, y por qué son instancias válidas?
4. Construya $\varphi$ en el caso general y pruebe $f(A)=\mathrm{cob}(A)$ en cuatro pasos.
5. ¿Cuál es el costo de $\varphi$ y por qué es polinomial en la longitud de la entrada?
6. ¿Por qué Sel-Dec está en NP? ¿Cuál es el punto delicado?
7. ¿Qué afirma `cor:opt`(c) y de dónde sale?
8. Escriba el costeo del reparto y deduzca $O(N+B\log N)$. ¿Por qué el "$1+$"?
9. Mejor y peor caso del reparto, con testigo. ¿Por qué el peor es $\Theta$?
10. ¿Qué significa "pseudo-polinomial" aquí, en una frase?
11. Escriba la recurrencia $V(m,q)$ y resuélvala. ¿Qué lema usa y cómo se prueba?
12. ¿Por qué $T_{\text{fb}}$ es $\Theta(M\cdot V)$ y no solo $O$?
13. Pruebe que el voraz del reparto es óptimo (invariante (c), caso B). ¿Dónde se usa la concavidad?
14. Dé el contraejemplo sin concavidad.
15. Pruebe la cota $1-(1-1/k)^k$ en seis pasos. ¿Qué paso falla con costos?
16. ¿Qué es la instancia ajustada y qué demuestra?
17. ¿Qué dicen los dos certificados y qué límite tiene cada uno?
18. ¿Por qué el mejor de dos vale $\frac12(1-\frac1e)$ en el modo `costo` y nada en `ambos`?
19. ¿Por qué `teo:vb-uniforme` no contradice que `concentrado` gane con $T_r=6$?
20. En la competencia de la variante (c): ¿por qué es NP-difícil y qué garantía tiene $H$?

### Respuestas

1. CobMax-Dec: $n,m\ge0$, $U=[m]$ explícito, $S_i\subseteq U$, $k\ge0$, $t$ entero; ¿$|I|\le k$ con $\mathrm{cob}(I)\ge t$? Sel-Dec: $N\ge2$, $M\ge1$, $a\ge0$, $W\in[0,1]$ racionales, $1\le k<N$, $t$ racional; ¿$|A|\le k$ con $f(A)\ge t$? Sel-Dec exige $1\le k<N$, $N\ge2$, $M\ge1$.
2. T1 $t\le0$ → $Y_0$; T2 $k=0$ → $N_0$; T3 $t>m$ → $N_0$; T4 $k\ge n$ → $Y_0$ o $N_0$ según $\mathrm{cob}([n])\ge t$. Con $k=0$ y $t\le0$ la respuesta es sí ($I=\emptyset$); si T2 fuera primero, daría $N_0$.
3. $Y_0$: $N=2$, $M=1$, $a_1=1$, $w=0$, $k=1$, $t=0$ (positiva con $\emptyset$). $N_0$: igual con $t=1$ ($f\equiv0<1$). Válidas: $N=2\ge2$, $M=1$, $1\le k=1<2$.
4. $N=n$, $M=m$, $a_j=1$, $w_{ij}=\mathbf 1[j\in S_i]$, mismos $k,t$. (1) factor 0 si $j\in S_i$, 1 si no; (2) producto 0 sii algún $S_i$ de $A$ contiene a $j$; (3) $1-$producto es el indicador de cubierto; (4) con $a_j=1$ la suma cuenta los cubiertos.
5. $\Theta(nm)$ en G; $O((n+1)(m+1))$ en general; polinomial porque $n,m\le|X|$ (universo explícito).
6. Certificado $A$; se calcula $f(A)$ en racionales en $O(NM)$ operaciones. Punto delicado: los denominadores crecen con $M$, pero linealmente: $O(|Y|^2)$ bits.
7. Dureza en sentido fuerte: en $\varphi(X)$ todos los números son $\le\max(n,m,2)$; un pseudo-polinomial resolvería CobMax en tiempo polinomial. Por eso no hay DP pseudo-polinomial para la Parte 2.
8. Ver la tabla de 3(a): $T\le\alpha N+\beta B(1+\log N)+\gamma$. El "$1+$" cubre $N=1$ ($\log1=0$ pero hay $B$ iteraciones).
9. Mejor $\Theta(1+N)$ con $r\equiv0$; peor $\Theta(N+B(1+\log N))$ con $r_i>B$. Es $\Theta$ porque `heapq` siempre baja hasta una hoja (`lem:heapq`).
10. Polinomial en el **valor** de $B$, exponencial en su **longitud** en bits ($B=2^{\log B}$).
11. $V(m,0)=1$; $V(m,q)=1+\sum_{t=1}^mV(m-t,q-1)$; $V(m,q)=\sum_{r\le\min(q,m)}\binom mr$ por inducción sobre $q$ usando $\sum_{t=1}^m\binom{m-t}r=\binom m{r+1}$, probado contando subconjuntos de $r+1$ elementos por su mínimo.
12. La línea 13 se ejecuta $(V-1)M$ veces: $T\ge\alpha_2M(V-1)\ge\frac{\alpha_2}2MV$ si $V\ge2$, y $T\ge d_3M$ si $V=1$.
13. Ver Sección 4. Concavidad en el paso 7: $g_q(y_q-1)\le g_q(x_q)\le g_p(x_p)$.
14. $B=2$, $g_1=(1,10)$, $g_2=(2,1)$: voraz 3, óptimo 11.
15. Ver 5.2. Falla el paso 3 ("cada $o$ era candidato"): con costos puede no caber.
16. Familia de D-15 donde el voraz obtiene **exactamente** $1-(1-1/k)^k$ del óptimo (3/4, 19/27, 2101/3125): la cota no se puede mejorar para este voraz.
17. Reparto: $U(x)\le\mathrm{UB}(\lambda)$ para todo $\lambda\ge0$ y brecha cero con la última ganancia; límite: tolerancia $10^{-9}$ en `float64`. Selección: $\mathrm{OPT}\le f(S)+P(S)$ por PL, razón $\rho$; límite: cota inferior de la razón real y válida hasta la tolerancia de HiGHS.
18. En `costo` la salida contiene el prefijo $G_l$ y el primer elemento que no cabe lo cubre el mejor nodo individual: $f(S^r)+f(\{e^\ast\})\ge(1-\frac1e)\mathrm{OPT}$. En `ambos` el cupo corta antes de $G_l$; `ce:va-ambos` da razón $\frac{4k+1}{4k^2}\to0$.
19. El teorema solo compara planes con la misma $S$. Con $T_r=6$ las hipótesis se cumplen y, por `cor:vb-rotacion`, `concentrado` solo puede ganar en $U$ cambiando de participantes: es lo que hizo en las 60 instancias.
20. Reducción desde Clique sobre el complemento con $a=r=1$, $B=t=k$ (`vc:prop-np`). $H$ garantiza $\rho=1-\gamma\frac{B-1}B$ del óptimo (`vc:teo-heur`), heredada del voraz que ignora la competencia; si es ajustada para $H$ no se sabe.

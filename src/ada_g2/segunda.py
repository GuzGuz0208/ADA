"""Segunda entrega (G2 . Red): las tres variantes sobre el formato de datos de ``data-segunda-entrega/g2``.

MAPA DEL ARCHIVO (busque el titulo en mayusculas para saltar a cada parte)
--------------------------------------------------------------------------
  0. UTILIDADES COMUNES        ganancia marginal de una tabla, cobertura, concavidad, cronometro
  1. VARIANTE 1 - COSTOS       voraz por razon cobertura/costo + mejor nodo individual (Khuller-Moss-Naor 1999)
  2. VARIANTE 2 - RONDAS       T rondas, fallas fijadas (o con probabilidad q), politicas uniforme y concentrada
  3. VARIANTE 3 - GRAFO        caso aditivo (voraz exacto) y caso competencia (voraz + heuristica H)
  4. REFERENCIAS EXACTAS       fuerza bruta / programacion dinamica, solo para comparar en instancias pequenas
  5. CARGA DEL JSON            detecta la variante y valida los campos
  6. ESCRITURA DE RESULTADOS   resultado.json, traza.md, tiempo.csv y log.txt

Formato de entrada (el de la profesora, ver data-segunda-entrega/LEEME.md):
  - Cada nodo trae ``id`` y, segun la variante, ``costo_participacion``, ``cubre`` (lista de elementos),
    ``presupuesto_total_nodo`` (tope r_i) y ``utilidad`` (tabla: utilidad[x] = u_i(x), con utilidad[0] = 0).
  - f(A) = numero de elementos distintos en la union de ``cubre`` de los nodos de A.

Este modulo NO cambia la solucion de la primera entrega (``python -m ada_g2 run``): es un camino aparte que se
llama con ``python -m ada_g2 segunda --input <json> --out <carpeta>``.

Si en la sustentacion piden un cambio, los puntos tipicos son:
  * desempate de los voraces ............ funciones ``_mejor`` (todas usan: mayor valor, luego menor indice)
  * regla del voraz por razon (V1) ...... ``voraz_razon``
  * cupo de cada ronda (V2) ............. ``cupos_por_ronda``  (agregar una politica nueva aqui)
  * quien participa en cada ronda (V2) .. ``seleccion_cobertura``
  * formula de la competencia (V3) ...... ``utilidad_competencia`` y ``ganancia_agregar``
  * formula del caso aditivo (V3) ....... ``variante_3_aditivo`` (peso de cada nodo = u_i + gamma*grado*h)
"""
from __future__ import annotations

import csv
import heapq
import itertools
import json
import random
import statistics
import time
from pathlib import Path

EPS = 1e-12            # una mejora menor que esto se considera cero (evita ciclos por redondeo)
MAX_EXACTO_V1 = 20     # fuerza bruta de V1 solo si N <= 20 (2^20 ~ 1 millon de subconjuntos)
MAX_REPARTOS = 2_000_000  # enumeracion exacta de la competencia solo si hay a lo sumo estos repartos
POLITICAS = ("uniforme", "concentrado")
SEMILLA = 20261105     # la misma semilla de todo el proyecto


# =====================================================================================================
# 0. UTILIDADES COMUNES
# =====================================================================================================

def ganancia(tabla: list, x: int) -> float:
    """g(x) = u(x+1) - u(x): lo que se gana al dar UNA unidad mas a un nodo que ya tiene x.

    Pre: 0 <= x < len(tabla) - 1.  T = O(1).
    """
    return tabla[x + 1] - tabla[x]


def es_concava(tabla: list) -> bool:
    """True si las ganancias no crecen: g(0) >= g(1) >= ...  (lo que necesita el voraz para ser exacto).

    T = O(len(tabla)).
    """
    g = [ganancia(tabla, x) for x in range(len(tabla) - 1)]
    return all(g[i] >= g[i + 1] - EPS for i in range(len(g) - 1))


def cobertura(nodos: list, A) -> int:
    """f(A) = |union de cubre_i para i en A|. T = O(sum de |cubre_i|)."""
    U = set()
    for i in A:
        U.update(nodos[i]["cubre"])
    return len(U)


def _mejor(candidatos):
    """Elige el mejor de una lista de tuplas (valor, desempate..., indice).

    Convencion de TODO el modulo: gana el mayor valor; si empatan, el siguiente criterio; al final el MENOR
    indice. Por eso se guarda -indice en la tupla y se toma el maximo. T = O(len(candidatos)).
    """
    return max(candidatos) if candidatos else None


class Cronometro:
    """Acumula tiempos por fase con time.perf_counter (segundos)."""

    def __init__(self):
        self.t = {}

    def medir(self, fase: str, funcion, *args, **kw):
        t0 = time.perf_counter()
        r = funcion(*args, **kw)
        self.t[fase] = self.t.get(fase, 0.0) + time.perf_counter() - t0
        return r


# =====================================================================================================
# 1. VARIANTE 1 - COSTOS DE PARTICIPACION DISTINTOS
#    Problema: elegir A con  sum_{i en A} c_i <= W  que maximice f(A) = |union de cubre|.
#    Es Cobertura Maxima con presupuesto (NP-dificil). Algoritmo de Khuller, Moss y Naor (1999):
#    devolver el mejor entre (a) el voraz por razon ganancia/costo y (b) el mejor nodo individual.
#    Garantia: f(salida) >= (1/2)(1 - 1/e) * OPT  ~ 0.316 * OPT.
# =====================================================================================================

def voraz_razon(nodos: list, W: int) -> tuple:
    """Voraz por razon, MISMA regla que el Algoritmo VorazRazon del informe (seccion 6, D-46):
    en cada paso, entre los nodos que (1) no estan en A, (2) CABEN en lo que queda de W y (3) aportan algo
    (delta_i > 0 elementos nuevos), toma el de mayor prioridad:
        primero los de costo 0 (por mayor delta); si no hay, el de mayor razon delta_i / c_i.
    Empate: menor indice. Se detiene cuando ningun nodo util cabe.

    Pre: c_i >= 0 enteros, W >= 0. Pos: (A, f(A), costo, traza) con costo <= W.
    Invariante: 'cubiertos' = union de cubre de A; costo = sum c_i de A <= W.
    T(N, tau) = O(N^2 * tau): hasta N pasos, cada uno recalcula delta de <= N nodos en O(tau).
    """
    cubiertos, A, costo, traza = set(), [], 0, []
    en_A = set()                                                 # pertenencia en O(1) (una lista costaria O(|A|))
    while True:
        cands = []
        for i, nd in enumerate(nodos):
            c = nd["costo_participacion"]
            if i in en_A or costo + c > W:
                continue                                         # ya elegido o no cabe
            delta = len(set(nd["cubre"]) - cubiertos)
            if delta > 0:                                        # solo candidatos utiles
                clase, prioridad = (1, delta) if c == 0 else (0, delta / c)
                cands.append((clase, prioridad, -i, delta))
        if not cands:
            break                                                # nadie util cabe: parar
        clase, prioridad, menos_i, delta = max(cands)            # max: mayor clase, mayor razon, menor indice
        i = -menos_i
        A.append(i)
        en_A.add(i)
        costo += nodos[i]["costo_participacion"]
        cubiertos.update(nodos[i]["cubre"])
        traza.append({"paso": len(traza) + 1, "nodo": nodos[i]["id"],
                      "razon": "costo 0" if clase else round(prioridad, 6), "delta": delta,
                      "candidatos": len(cands), "costo_acum": costo, "f": len(cubiertos)})
    return A, len(cubiertos), costo, traza


def mejor_individual(nodos: list, W: int) -> tuple:
    """Mejor nodo solo que cabe en W (mayor |cubre|; empate: menor costo, luego menor indice). T = O(N tau)."""
    cands = [(len(set(n["cubre"])), -n["costo_participacion"], -i) for i, n in enumerate(nodos)
             if n["costo_participacion"] <= W]
    if not cands:
        return [], 0, 0
    f, menos_c, menos_i = _mejor(cands)
    return [-menos_i], f, -menos_c


def variante_1(datos: dict, crono: Cronometro) -> dict:
    """Corre V1 completa: voraz por razon, mejor individual, la salida (el mejor de los dos) y, si N <= 20,
    el optimo por fuerza bruta para medir la razon real. T = O(N^2 tau) (+ O(2^N N tau) de la referencia).
    """
    nodos, W = datos["nodos"], datos["W"]
    ids = [n["id"] for n in nodos]
    A, fA, cA, traza = crono.medir("voraz_razon", voraz_razon, nodos, W)
    S1, f1, c1 = crono.medir("mejor_individual", mejor_individual, nodos, W)
    gana = "voraz_razon" if fA >= f1 else "mejor_individual"      # empate: el voraz
    sel, f, c = (A, fA, cA) if gana == "voraz_razon" else (S1, f1, c1)
    res = {"variante": 1, "W": W,
           "voraz_razon": {"A": [ids[i] for i in A], "f": fA, "costo": cA},
           "mejor_individual": {"A": [ids[i] for i in S1], "f": f1, "costo": c1},
           "salida": {"origen": gana, "A": [ids[i] for i in sel], "f": f, "costo": c},
           "garantia": "f(salida) >= (1/2)(1-1/e) OPT = 0.3161 OPT (Khuller, Moss y Naor 1999)",
           "traza_voraz": traza}
    if len(nodos) <= MAX_EXACTO_V1:
        Aopt, fopt, copt = crono.medir("referencia_exacta", exacto_v1, nodos, W)
        res["optimo_fuerza_bruta"] = {"A": [ids[i] for i in Aopt], "f": fopt, "costo": copt}
        res["razon_salida_sobre_optimo"] = (f / fopt) if fopt else 1.0
    res["cumple"] = {"costo<=W": c <= W,
                     "garantia": ("razon_salida_sobre_optimo" not in res
                                  or res["razon_salida_sobre_optimo"] >= 0.5 * (1 - 1 / 2.718281828459045) - 1e-9)}
    return res


# =====================================================================================================
# 2. VARIANTE 2 - T RONDAS CON FALLAS
#    En cada ronda t: (1) quitar los nodos que fallan; (2) elegir hasta k nodos por cobertura (voraz);
#    (3) repartir el cupo de la ronda SOLO entre los elegidos (voraz con monticulo, exacto si u es concava);
#    (4) lo que no se gasto pasa a la ronda siguiente. El tope r_i de cada nodo es TOTAL para las T rondas.
#    T(n) = O(T (N k tau + N + B log N)).
# =====================================================================================================

def cupos_por_ronda(B: int, T: int, politica: str) -> list:
    """Cupo BASE de cada ronda (sin contar lo que sobra de rondas anteriores).

    - uniforme:    floor(B/T) en cada ronda.
    - concentrado: proporcional a (T - t + 1), t = 1..T: floor(B (T-t+1) / (T(T+1)/2)).
    En ambas, la ULTIMA ronda recibe ademas el residuo del redondeo, para que la suma de cupos sea B
    exactamente (supuesto nuestro, S2-1). Para agregar una politica nueva, agregue un 'elif' aqui y su nombre
    en POLITICAS. T = O(T).
    """
    if politica == "uniforme":
        base = [B // T] * T
    elif politica == "concentrado":
        suma = T * (T + 1) // 2
        base = [B * (T - t + 1) // suma for t in range(1, T + 1)]
    else:
        raise ValueError(f"politica desconocida: {politica}; use {POLITICAS}")
    base[-1] += B - sum(base)
    return base


def seleccion_cobertura(nodos: list, disponibles: list, k: int,
                         tablas=None, topes=None, cupo=0) -> tuple:
    """Voraz de la Parte 2 con f = cobertura: hasta k veces, toma el disponible que mas elementos nuevos cubre
    (empate: menor indice); se detiene si nadie aporta. Garantia 1 - (1-1/k)^k >= 1 - 1/e (Nemhauser,
    Wolsey y Fisher 1978). T = O(k N tau).
    """
    S, cubiertos, pasos = [], set(), []
    libres = list(disponibles)
    while len(S) < k and libres:
        delta, menos_i = _mejor([(len(set(nodos[i]["cubre"]) - cubiertos), -i) for i in libres])
        if delta == 0:
            break
        i = -menos_i
        S.append(i)
        libres.remove(i)
        cubiertos.update(nodos[i]["cubre"])
        pasos.append({"nodo": nodos[i]["id"], "delta": delta, "f": len(cubiertos)})
    # Regla 1
    if tablas is not None:
        u_ronda = lambda C: reparto_tabla(tablas, topes, C, cupo)[1]
        u = u_ronda(S)
        mejora = True
        while mejora:
            mejora = False
            for sale in list(S):
                for entra in disponibles:
                    if entra in S:
                        continue
                    S2 = [entra if i == sale else i for i in S]
                    u2 = u_ronda(S2)
                    if u2 > u + EPS:
                        d_u, S, u = u2 - u, S2, u2
                        cubiertos = set().union(*(nodos[i]["cubre"] for i in S))
                        pasos.append({"nodo": nodos[entra]["id"], "sale": nodos[sale]["id"],
                                      "delta": d_u, "f": len(cubiertos), "utilidad": u})
                        mejora = True
                        break
                if mejora:
                    break
    return S, len(cubiertos), pasos


def reparto_tabla(tablas: list, topes: list, S: list, cupo: int) -> tuple:
    """Voraz de la Parte 1 con monticulo: reparte hasta 'cupo' unidades entre los nodos de S, una a una, siempre
    al de mayor ganancia g_i(x_i) (empate: menor indice). Para si la mejor ganancia es <= 0.
    Exacto si cada tabla es concava (las ganancias no crecen): mismo teorema de la Parte 1 del informe.
    Pre: topes[i] <= len(tablas[i]) - 1. Pos: (x, utilidad, gastado, pasos), x_i <= topes[i], sum x <= cupo.
    T = O(|S| + cupo log |S|).
    """
    x = {i: 0 for i in S}
    Q = [(-ganancia(tablas[i], 0), i) for i in S if topes[i] > 0]   # heapq es de minimo: se guarda -ganancia
    heapq.heapify(Q)
    gastado, u, pasos = 0, 0.0, []
    while gastado < cupo and Q:
        menos_g, i = heapq.heappop(Q)
        if -menos_g <= EPS:
            break
        x[i] += 1
        gastado += 1
        u += -menos_g
        pasos.append({"unidad": gastado, "nodo": i, "ganancia": -menos_g})
        if x[i] < topes[i]:
            heapq.heappush(Q, (-ganancia(tablas[i], x[i]), i))
    return x, u, gastado, pasos


def fallas_de_ronda(datos: dict, t: int, rng: random.Random) -> set:
    """Indices de los nodos que fallan en la ronda t (0-based). Modo 'fijadas': las del JSON. Modo
    probabilidad: cada nodo falla con probabilidad q, independiente (semilla fija). T = O(N).
    """
    if datos["fallas_fijadas"] is not None:
        return set(datos["fallas_fijadas"][t])
    return {i for i in range(len(datos["nodos"])) if rng.random() < datos["q"]}


def variante_2(datos: dict, politica: str, crono: Cronometro) -> dict:
    """Corre las T rondas con una politica. Pos: dict con cada ronda, utilidad total y cobertura total.
    Invariantes: rem[i] = r_i - (lo ya dado a i); arrastre = cupo no gastado hasta ahora (>= 0).
    """
    nodos, T, k, B = datos["nodos"], datos["T"], datos["k"], datos["B"]
    ids = [n["id"] for n in nodos]
    tablas = [n["utilidad"] for n in nodos]
    rem = [n["presupuesto_total_nodo"] for n in nodos]
    rng = random.Random(datos["semilla"])
    base = cupos_por_ronda(B, T, politica)
    arrastre, U, F, rondas = 0, 0.0, 0, []
    for t in range(T):
        caen = fallas_de_ronda(datos, t, rng)
        disp = [i for i in range(len(nodos)) if i not in caen and rem[i] > 0]   # tope agotado => no participa
        cupo = base[t] + arrastre
        S, f, psel = crono.medir("seleccion", seleccion_cobertura, nodos, disp, k, tablas, rem, cupo)
        x, u, gast, prep = crono.medir("reparto", reparto_tabla, tablas, rem, S, cupo)
        for i in S:
            rem[i] -= x[i]
        arrastre = cupo - gast
        U += u
        F += f
        rondas.append({"ronda": t + 1, "fallan": sorted(ids[i] for i in caen), "S": [ids[i] for i in S],
                       "f": f, "cupo_base": base[t], "cupo": cupo, "gastado": gast, "pasa_a_siguiente": arrastre,
                       "x": {ids[i]: x[i] for i in S}, "utilidad": u,
                       "pasos_seleccion": psel,
                       "pasos_reparto": [dict(p, nodo=ids[p["nodo"]]) for p in prep]})
    return {"politica": politica, "utilidad_total": U, "cobertura_total": F, "no_gastado_al_final": arrastre,
            "rondas": rondas}


def variante_2_comparar(datos: dict, crono: Cronometro) -> dict:
    """Corre las dos politicas sobre los mismos datos y dice cual da mas utilidad total."""
    res = {p: variante_2(datos, p, crono) for p in POLITICAS}
    uu, uc = res["uniforme"]["utilidad_total"], res["concentrado"]["utilidad_total"]
    mejor = "empate" if abs(uu - uc) <= EPS else ("uniforme" if uu > uc else "concentrado")
    ok = all(r["gastado"] <= r["cupo"] for p in POLITICAS for r in res[p]["rondas"])
    return {"variante": 2, "T": datos["T"], "k": datos["k"], "B": datos["B"], "politicas": res,
            "comparacion": {"uniforme": uu, "concentrado": uc, "mejor": mejor},
            "complejidad": "O(T (N k tau + N + B log N))",
            "cumple": {"gasto<=cupo en cada ronda": ok,
                       "tablas concavas (reparto exacto)": all(es_concava(n["utilidad"]) for n in datos["nodos"])}}


# =====================================================================================================
# 3. VARIANTE 3 - NODOS UNIDOS POR UN GRAFO (no dirigido)
#    Aditivo:     U(x) = sum_i [ u_i(x_i) + gamma * sum_{j vecino de i} h(x_j) ]
#                 Agrupando por nodo: U(x) = sum_j [ u_j(x_j) + gamma * grado(j) * h(x_j) ]  -> separable y
#                 concava por nodo si u_j y h lo son => el voraz de la Parte 1 sigue siendo OPTIMO.
#    Competencia: U(x) = sum_i u_i(x_i) * (1 - (gamma/B) * sum_{j vecino de i} x_j)
#                 Ya no es separable: el voraz puede fallar (control: da 7, el optimo es 9).
#                 Heuristica H: busqueda local desde dos arranques (voraz sin competencia y voraz real).
# =====================================================================================================

def vecinos(n: int, aristas: list) -> list:
    """Lista de adyacencia (conjuntos, sin lazos ni repetidos). T = O(N + m)."""
    ady = [set() for _ in range(n)]
    for u, v in aristas:
        if u != v:
            ady[u].add(v)
            ady[v].add(u)
    return ady


def variante_3_aditivo(datos: dict, crono: Cronometro) -> dict:
    """Caso aditivo: construye la tabla agrupada w_j(x) = u_j(x) + gamma*grado(j)*h(x) y aplica el MISMO voraz
    de la Parte 1 (reparto_tabla). Compara con la programacion dinamica exacta. T = O(N + m + B log N).
    """
    nodos, B, gamma, h = datos["nodos"], datos["B"], datos["gamma"], datos["h"]
    n, ids = len(nodos), [nd["id"] for nd in nodos]
    ady = vecinos(n, datos["aristas"])
    grado = [len(a) for a in ady]
    topes = [min(nd["presupuesto_total_nodo"], len(nd["utilidad"]) - 1, len(h) - 1) for nd in nodos]
    w = [[nodos[j]["utilidad"][x] + gamma * grado[j] * h[x] for x in range(topes[j] + 1)] for j in range(n)]
    x, U, gast, pasos = crono.medir("voraz_aditivo", reparto_tabla, w, topes, list(range(n)), B)
    U_directa = utilidad_aditiva(nodos, h, gamma, ady, [x[j] for j in range(n)])     # comprobacion sin agrupar
    xdp, Udp = crono.medir("referencia_exacta", dp_separable, w, topes, B)
    return {"modelo": "aditivo", "B": B, "gamma": gamma, "grado": dict(zip(ids, grado)),
            "x": {ids[j]: x[j] for j in range(n)}, "utilidad": U, "utilidad_formula_directa": U_directa,
            "gastado": gast, "optimo_dp": {"x": dict(zip(ids, xdp)), "utilidad": Udp},
            "pasos": [dict(p, nodo=ids[p["nodo"]]) for p in pasos],
            "cumple": {"voraz = optimo (DP)": abs(U - Udp) <= 1e-9 * max(1, abs(Udp)),
                       "agrupada = directa": abs(U - U_directa) <= 1e-9 * max(1, abs(U)),
                       "tablas concavas": all(es_concava(t) for t in w)}}


def utilidad_aditiva(nodos, h, gamma, ady, x) -> float:
    """U del caso aditivo, por la formula original (sin agrupar). T = O(N + m)."""
    return sum(nodos[i]["utilidad"][x[i]] + gamma * sum(h[x[j]] for j in ady[i]) for i in range(len(nodos)))


def utilidad_competencia(tablas: list, x: list, B: int, gamma: float, ady: list) -> float:
    """U^co(x) = sum_i u_i(x_i) (1 - (gamma/B) sum_{j en N(i)} x_j). Con B = 0 vale 0. T = O(N + m)."""
    if B == 0:
        return 0.0
    c = gamma / B
    return sum(tablas[i][x[i]] * (1 - c * sum(x[j] for j in ady[i])) for i in range(len(tablas)))


def ganancia_agregar(tablas, x, ady, c, p) -> float:
    """Cambio exacto de U^co si se da una unidad mas a p:
        g_p(x_p) (1 - c s_p)  -  c V_p,   s_p = sum_{j~p} x_j,  V_p = sum_{j~p} u_j(x_j)
    (p gana su ganancia reducida por sus vecinos y cada vecino pierde c*u_j). T = O(1 + grado(p)).
    """
    s = sum(x[j] for j in ady[p])
    V = sum(tablas[j][x[j]] for j in ady[p])
    return ganancia(tablas[p], x[p]) * (1 - c * s) - c * V


def voraz_competencia(tablas, topes, B, gamma, ady) -> tuple:
    """Voraz por ganancia TOTAL real (incluye la perdida de los vecinos): B veces, la unidad que mas sube U^co.
    Empate: menor indice. Para si ninguna unidad mejora. T = O(B (N + m)).
    """
    n = len(tablas)
    x, pasos = [0] * n, []
    if B == 0:
        return x, pasos
    c = gamma / B
    for b in range(B):
        cands = [(ganancia_agregar(tablas, x, ady, c, p), -p) for p in range(n) if x[p] < topes[p]]
        if not cands:
            break
        g, menos_p = _mejor(cands)
        if g <= EPS:
            break
        x[-menos_p] += 1
        pasos.append({"unidad": b + 1, "nodo": -menos_p, "ganancia": g})
    u = utilidad_competencia(tablas, x, B, gamma, ady)
    mejora = True
    while mejora:
        mejora = False
        for p in range(n):
            if x[p] == 0:
                continue
            for q in sorted(ady[p]):
                if x[q] >= topes[q]:
                    continue
                y = list(x)
                y[p] -= 1
                y[q] += 1
                u2 = utilidad_competencia(tablas, y, B, gamma, ady)
                if u2 > u + EPS:
                    pasos.append({"unidad": len(pasos) + 1, "nodo": q, "ganancia": u2 - u})
                    x, u = y, u2
                    mejora = True
                    break
            if mejora:
                break
    return x, pasos


def busqueda_local(tablas, topes, B, gamma, ady, x0, kmax=None) -> tuple:
    """Desde x0, aplica el MEJOR movimiento de una unidad mientras mejore mas que EPS (como el Algoritmo de
    busqueda local del informe, seccion 8): agregar una unidad a q, quitar una a p, o pasar una de p a q.
    Cada movimiento se evalua recalculando U^co (claro y seguro; N pequeno).
    Pos: x factible con U^co(x) >= U^co(x0). Para tras kmax movimientos (por defecto B, como VC-6).
    Por pasada hay a lo sumo N 'agregar', B 'quitar' y B*N 'pasar' (solo los <= B nodos con x_p > 0 ceden),
    cada uno evaluado en O(N + m): T = O(kmax * B * N * (N + m)) = O(B^2 N (N + m)) con kmax = B.
    """
    n, x = len(tablas), list(x0)
    kmax = B if kmax is None else kmax
    u = utilidad_competencia(tablas, x, B, gamma, ady)
    movs = []
    while len(movs) < kmax:
        mejor = (EPS, None)
        opciones = []
        for q in range(n):
            if x[q] < topes[q] and sum(x) < B:
                opciones.append(("agregar", None, q))
            if x[q] > 0:
                opciones.append(("quitar", q, None))
        for p in range(n):
            for q in range(n):
                if p != q and x[p] > 0 and x[q] < topes[q]:
                    opciones.append(("pasar", p, q))
        for tipo, p, q in opciones:
            y = list(x)
            if p is not None:
                y[p] -= 1
            if q is not None:
                y[q] += 1
            d = utilidad_competencia(tablas, y, B, gamma, ady) - u
            if d > mejor[0]:                      # '>' estricto: ante empate se queda el primero (orden fijo)
                mejor = (d, (tipo, p, q, y))
        if mejor[1] is None:
            break
        tipo, p, q, x = mejor[1]
        u += mejor[0]
        movs.append({"mov": len(movs) + 1, "tipo": tipo, "de": p, "a": q, "ganancia": mejor[0], "utilidad": u})
    return x, movs


def variante_3_competencia(datos: dict, crono: Cronometro) -> dict:
    """Caso competencia: (A) voraz sin competencia (Parte 1), (B) voraz real, H = mejor busqueda local desde A
    o desde B, y el optimo por enumeracion si hay pocos repartos.
    T(H) = O(N + B log N) + O(B (N + m)) + O(B^2 N (N + m))  (la busqueda local domina).
    """
    nodos, B, gamma = datos["nodos"], datos["B"], datos["gamma"]
    n, ids = len(nodos), [nd["id"] for nd in nodos]
    tablas = [nd["utilidad"] for nd in nodos]
    topes = [min(nd["presupuesto_total_nodo"], len(nd["utilidad"]) - 1) for nd in nodos]
    ady = vecinos(n, datos["aristas"])
    xa_d, _, _, _ = crono.medir("voraz_sin_competencia", reparto_tabla, tablas, topes, list(range(n)), B)
    xA = [xa_d[i] for i in range(n)]
    xB, pasosB = crono.medir("voraz_real", voraz_competencia, tablas, topes, B, gamma, ady)
    yA, movA = crono.medir("busqueda_local", busqueda_local, tablas, topes, B, gamma, ady, xA)
    yB, movB = crono.medir("busqueda_local", busqueda_local, tablas, topes, B, gamma, ady, xB)
    U = lambda z: utilidad_competencia(tablas, z, B, gamma, ady)
    gana_A = U(yA) > U(yB)                          # empate exacto: gana el arranque B
    xH = yA if gana_A else yB
    nombre = lambda z: {ids[i]: z[i] for i in range(n) if z[i] > 0}
    res = {"modelo": "competencia", "B": B, "gamma": gamma,
           "voraz_sin_competencia": {"x": nombre(xA), "utilidad": U(xA)},
           "voraz_real": {"x": nombre(xB), "utilidad": U(xB),
                          "pasos": [dict(p, nodo=ids[p["nodo"]]) for p in pasosB]},
           "busqueda_desde_sin_competencia": {"x": nombre(yA), "utilidad": U(yA), "movimientos": _mov_ids(movA, ids)},
           "busqueda_desde_voraz_real": {"x": nombre(yB), "utilidad": U(yB), "movimientos": _mov_ids(movB, ids)},
           "heuristica_H": {"x": nombre(xH), "utilidad": U(xH),
                            "arranque": "voraz_sin_competencia" if gana_A else "voraz_real"}}
    exacto = crono.medir("referencia_exacta", enumerar_competencia, tablas, topes, B, gamma, ady)
    if exacto is not None:
        xo, Uo = exacto
        res["optimo_enumeracion"] = {"x": nombre(xo), "utilidad": Uo}
        res["voraz_es_optimo"] = abs(U(xB) - Uo) <= 1e-9
        res["heuristica_es_optima"] = abs(U(xH) - Uo) <= 1e-9
    res["cumple"] = {"factible": sum(xH) <= B and all(0 <= xH[i] <= topes[i] for i in range(n)),
                     "H >= voraz real": U(xH) >= U(xB) - 1e-9}
    return res


def _mov_ids(movs, ids):
    """Cambia indices por ids en la traza de la busqueda local."""
    return [dict(m, de=None if m["de"] is None else ids[m["de"]], a=None if m["a"] is None else ids[m["a"]])
            for m in movs]


# =====================================================================================================
# 4. REFERENCIAS EXACTAS (solo para comparar; exponenciales o pseudo-polinomiales)
# =====================================================================================================

def exacto_v1(nodos: list, W: int) -> tuple:
    """Prueba los 2^N subconjuntos y devuelve el de mayor f con costo <= W (empate: menor costo, luego el primero
    en orden de enumeracion). T = O(2^N N tau).
    """
    mejor = ((-1, 0), [])
    for r in range(len(nodos) + 1):
        for A in itertools.combinations(range(len(nodos)), r):
            c = sum(nodos[i]["costo_participacion"] for i in A)
            if c <= W:
                clave = (cobertura(nodos, A), -c)
                if clave > mejor[0]:
                    mejor = (clave, list(A))
    (f, menos_c), A = mejor
    return A, f, -menos_c


def dp_separable(w: list, topes: list, B: int) -> tuple:
    """Programacion dinamica para max sum_j w_j(x_j), sum x_j <= B, x_j <= topes_j (tablas cualesquiera).
    D[j][b] = mejor valor con los primeros j nodos y b unidades a lo sumo. T = O(N B r_max).
    """
    n = len(w)
    D = [[0.0] * (B + 1) for _ in range(n + 1)]
    elige = [[0] * (B + 1) for _ in range(n + 1)]
    for j in range(1, n + 1):
        for b in range(B + 1):
            mejor, mx = -float("inf"), 0
            for xj in range(min(topes[j - 1], b) + 1):
                v = D[j - 1][b - xj] + w[j - 1][xj] - w[j - 1][0]
                if v > mejor + EPS:
                    mejor, mx = v, xj
            D[j][b], elige[j][b] = mejor, mx
    x, b = [0] * n, B
    for j in range(n, 0, -1):
        x[j - 1] = elige[j][b]
        b -= x[j - 1]
    return x, D[n][B] + sum(t[0] for t in w)


def enumerar_competencia(tablas, topes, B, gamma, ady):
    """Optimo de la competencia probando todos los repartos con sum x <= B (None si son mas de MAX_REPARTOS).
    T = O(#repartos * (N + m)).
    """
    n = len(tablas)
    lim = [min(t, B) for t in topes]
    cuenta = [1] + [0] * B
    # Cuenta exacta de repartos con sum x <= B (DP de conteo, O(N B^2)); si pasa el limite, no se enumera.
    cuenta = [1] + [0] * B                       # cuenta[b] = repartos de los nodos vistos que suman b
    for l in lim:
        nueva = [0] * (B + 1)
        for b, c in enumerate(cuenta):
            if c:
                for v in range(min(l, B - b) + 1):
                    nueva[b + v] += c
        cuenta = nueva
        if sum(cuenta) > MAX_REPARTOS:
            return None
    mejor = (-float("inf"), None)
    contados = 0

    def rec(i, resto, x):
        nonlocal mejor, contados
        if contados > MAX_REPARTOS:
            return
        if i == n:
            contados += 1
            u = utilidad_competencia(tablas, x, B, gamma, ady)
            if u > mejor[0] + 1e-12:
                mejor = (u, list(x))
            return
        for v in range(min(lim[i], resto) + 1):
            x[i] = v
            rec(i + 1, resto - v, x)
        x[i] = 0

    rec(0, B, [0] * n)
    if contados > MAX_REPARTOS:
        return None
    return mejor[1], mejor[0]


# =====================================================================================================
# 5. CARGA DEL JSON
# =====================================================================================================

class EntradaInvalida(ValueError):
    """El JSON no tiene los campos que necesita la variante."""


def _indices(nodos: list) -> dict:
    ids = [n.get("id") for n in nodos]
    if len(set(ids)) != len(ids) or any(i is None for i in ids):
        raise EntradaInvalida("los nodos deben tener 'id' distintos")
    return {v: k for k, v in enumerate(ids)}


def _exigir(nodos: list, campos: tuple):
    for k, n in enumerate(nodos):
        for c in campos:
            if c not in n:
                raise EntradaInvalida(f"nodos[{k}] ({n.get('id')}): falta el campo '{c}'")


def _tablas_ok(nodos: list):
    for n in nodos:
        t = n["utilidad"]
        if len(t) < 1:
            raise EntradaInvalida(f"{n['id']}: 'utilidad' vacia")
        if n["presupuesto_total_nodo"] > len(t) - 1:
            raise EntradaInvalida(f"{n['id']}: presupuesto_total_nodo={n['presupuesto_total_nodo']} pero la "
                                  f"tabla 'utilidad' solo llega a x={len(t) - 1}")


def _aristas(bloque: dict, idx: dict) -> list:
    out = []
    for e in bloque.get("grafo", []):
        if e["u"] not in idx or e["v"] not in idx:
            raise EntradaInvalida(f"arista con nodo desconocido: {e}")
        out.append((idx[e["u"]], idx[e["v"]]))
    return out


def cargar_segunda(ruta, semilla: int = SEMILLA) -> list:
    """Lee el JSON y devuelve una lista de 'tareas' [(tipo, datos)]. Tipos: 'v1', 'v2', 'aditivo', 'competencia'.
    Un archivo de la variante 3 con dos bloques ('aditivo' y 'competencia') da dos tareas.
    """
    d = json.loads(Path(ruta).read_text(encoding="utf-8"))
    tareas = []
    bloques = []
    if "aditivo" in d or "competencia" in d:
        bloques = [(k, d[k]) for k in ("aditivo", "competencia") if k in d]
    else:
        bloques = [(None, d)]
    for nombre, b in bloques:
        p = b.get("parametros", {})
        var = str(p.get("variante", nombre or "")).lower()
        nodos = b.get("nodos")
        if not nodos:
            raise EntradaInvalida("falta la lista 'nodos'")
        idx = _indices(nodos)
        if "costo" in var or "presupuesto_participacion_W" in p:
            _exigir(nodos, ("costo_participacion", "cubre"))
            if any(n["costo_participacion"] < 0 for n in nodos):
                raise EntradaInvalida("los costos de participacion deben ser >= 0")
            tareas.append(("v1", {"nodos": nodos, "W": p["presupuesto_participacion_W"]}))
        elif "ronda" in var or "numero_rondas" in p:
            _exigir(nodos, ("cubre", "utilidad", "presupuesto_total_nodo"))
            _tablas_ok(nodos)
            T = p["numero_rondas"]
            fallas = b.get("fallas", {})
            fij = None
            if "por_ronda" in fallas:
                if len(fallas["por_ronda"]) != T:
                    raise EntradaInvalida(f"fallas.por_ronda tiene {len(fallas['por_ronda'])} rondas, se esperaban {T}")
                fij = [[idx[i] for i in r] for r in fallas["por_ronda"]]
            tareas.append(("v2", {"nodos": nodos, "T": T, "k": p["cupo_participantes_por_ronda_k"],
                                  "B": p["presupuesto_ruido_B"], "fallas_fijadas": fij,
                                  "q": float(fallas.get("q", p.get("q", 0.0))), "semilla": semilla}))
        elif "aditiv" in var:
            _exigir(nodos, ("utilidad", "presupuesto_total_nodo"))
            _tablas_ok(nodos)
            h = b.get("h")
            if h is None:
                raise EntradaInvalida("el caso aditivo necesita la tabla 'h'")
            tareas.append(("aditivo", {"nodos": nodos, "B": p["presupuesto_ruido_B"], "gamma": p.get("gamma", 1),
                                       "h": h, "aristas": _aristas(b, idx)}))
        elif "compet" in var:
            _exigir(nodos, ("utilidad", "presupuesto_total_nodo"))
            _tablas_ok(nodos)
            tareas.append(("competencia", {"nodos": nodos, "B": p["presupuesto_ruido_B"], "gamma": p.get("gamma", 1),
                                           "aristas": _aristas(b, idx)}))
        else:
            raise EntradaInvalida(f"no reconozco la variante '{var}' (esperaba costos, rondas, aditivo o competencia)")
    return tareas


# =====================================================================================================
# 6. ESCRITURA DE RESULTADOS
# =====================================================================================================

def resolver(tipo: str, datos: dict, crono: Cronometro) -> dict:
    """Despacha cada tarea a su variante."""
    if tipo == "v1":
        return variante_1(datos, crono)
    if tipo == "v2":
        return variante_2_comparar(datos, crono)
    if tipo == "aditivo":
        return variante_3_aditivo(datos, crono)
    return variante_3_competencia(datos, crono)


def resumen_texto(tipo: str, r: dict) -> list:
    """Lineas legibles para la consola y el log."""
    L = []
    if tipo == "v1":
        L.append(f"[V1 costos] W={r['W']}")
        L.append(f"  voraz por razon:  A={r['voraz_razon']['A']} f={r['voraz_razon']['f']} costo={r['voraz_razon']['costo']}")
        L.append(f"  mejor individual: A={r['mejor_individual']['A']} f={r['mejor_individual']['f']} "
                 f"costo={r['mejor_individual']['costo']}")
        L.append(f"  SALIDA ({r['salida']['origen']}): A={r['salida']['A']} f={r['salida']['f']} costo={r['salida']['costo']}")
        if "optimo_fuerza_bruta" in r:
            o = r["optimo_fuerza_bruta"]
            L.append(f"  optimo (fuerza bruta): A={o['A']} f={o['f']} costo={o['costo']}  "
                     f"razon={r['razon_salida_sobre_optimo']:.4f} (garantia 0.3161)")
    elif tipo == "v2":
        L.append(f"[V2 rondas] T={r['T']} k={r['k']} B={r['B']}")
        for p in POLITICAS:
            pr = r["politicas"][p]
            L.append(f"  politica {p}: utilidad total={pr['utilidad_total']:g} cobertura total={pr['cobertura_total']}")
            for ro in pr["rondas"]:
                L.append(f"    ronda {ro['ronda']}: fallan={ro['fallan']} S={ro['S']} f={ro['f']} "
                         f"cupo={ro['cupo']} (base {ro['cupo_base']}) gastado={ro['gastado']} "
                         f"pasa={ro['pasa_a_siguiente']} x={ro['x']} u={ro['utilidad']:g}")
        L.append(f"  mejor politica: {r['comparacion']['mejor']}")
    elif tipo == "aditivo":
        L.append(f"[V3 aditivo] B={r['B']} gamma={r['gamma']}")
        L.append(f"  voraz: x={ {k: v for k, v in r['x'].items() if v} } U={r['utilidad']:g}")
        L.append(f"  optimo por DP: U={r['optimo_dp']['utilidad']:g}  -> voraz optimo: {r['cumple']['voraz = optimo (DP)']}")
    else:
        L.append(f"[V3 competencia] B={r['B']} gamma={r['gamma']}")
        L.append(f"  voraz real:  x={r['voraz_real']['x']} U={r['voraz_real']['utilidad']:g}")
        L.append(f"  heuristica H: x={r['heuristica_H']['x']} U={r['heuristica_H']['utilidad']:g} "
                 f"(arranque {r['heuristica_H']['arranque']})")
        if "optimo_enumeracion" in r:
            L.append(f"  optimo (enumeracion): x={r['optimo_enumeracion']['x']} U={r['optimo_enumeracion']['utilidad']:g}"
                     f"  voraz optimo={r['voraz_es_optimo']}  H optima={r['heuristica_es_optima']}")
    ok = all(r["cumple"].values())
    L.append(f"  comprobaciones: {'TODO CUMPLE' if ok else 'FALLO'} {r['cumple']}")
    return L


def _traza_md(tipo: str, r: dict) -> list:
    """Traza paso a paso en Markdown (cada eleccion de cada algoritmo)."""
    L = [f"## {tipo}", ""]
    if tipo == "v1":
        L += ["| paso | nodo elegido | razon | delta | candidatos que cabian | costo acum. | f |",
              "|---|---|---|---|---|---|---|"]
        L += [f"| {p['paso']} | {p['nodo']} | {p['razon']} | {p['delta']} | {p['candidatos']} | {p['costo_acum']} | {p['f']} |"
              for p in r["traza_voraz"]]
    elif tipo == "v2":
        for p in POLITICAS:
            for ro in r["politicas"][p]["rondas"]:
                L.append(f"### {p}, ronda {ro['ronda']} (cupo {ro['cupo']}, fallan {ro['fallan']})")
                L += [f"- selecciona {s['nodo']}: +{s['delta']} elementos (f={s['f']})" for s in ro["pasos_seleccion"]]
                L += [f"- unidad {s['unidad']} -> {s['nodo']} (ganancia {s['ganancia']:g})" for s in ro["pasos_reparto"]]
                L.append("")
    elif tipo == "aditivo":
        L += [f"- unidad {s['unidad']} -> {s['nodo']} (ganancia agrupada {s['ganancia']:g})" for s in r["pasos"]]
    else:
        L += [f"- voraz real: unidad {s['unidad']} -> {s['nodo']} (ganancia {s['ganancia']:g})"
              for s in r["voraz_real"]["pasos"]]
        for k in ("busqueda_desde_sin_competencia", "busqueda_desde_voraz_real"):
            L += [f"- {k}: {m['tipo']} de={m['de']} a={m['a']} (+{m['ganancia']:g}, U={m['utilidad']:g})"
                  for m in r[k]["movimientos"]]
    return L + [""]


def ejecutar_archivo(ruta, out, repeticiones: int = 5, semilla: int = SEMILLA) -> tuple:
    """Carga, resuelve cada tarea (1 calentamiento + 'repeticiones' para la mediana de tiempos) y escribe la
    carpeta <out>/segunda_<nombre>/ con resultado.json, traza.md, tiempo.csv y log.txt. Devuelve (ok, carpeta).
    """
    tareas = cargar_segunda(ruta, semilla)
    nombre = Path(ruta).stem
    destino = Path(out) / f"segunda_{nombre}"
    destino.mkdir(parents=True, exist_ok=True)
    resultados, muestras, log, traza = {}, {}, [f"Archivo: {Path(ruta).name}  semilla={semilla}"], ["# Traza", ""]
    ok_total = True
    for tipo, datos in tareas:
        resolver(tipo, datos, Cronometro())                     # calentamiento (no se mide)
        r = None
        for _ in range(max(1, repeticiones)):
            cr = Cronometro()
            t0 = time.perf_counter()
            r = resolver(tipo, datos, cr)
            cr.t["total"] = time.perf_counter() - t0
            for fase, v in cr.t.items():
                muestras.setdefault((tipo, fase), []).append(v)
        resultados[tipo] = r
        log += resumen_texto(tipo, r)
        traza += _traza_md(tipo, r)
        ok_total &= all(r["cumple"].values())
    (destino / "resultado.json").write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")
    (destino / "traza.md").write_text("\n".join(traza), encoding="utf-8")
    with open(destino / "tiempo.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["tarea", "fase", "mediana_ms", "min_ms", "repeticiones"])
        for (tipo, fase), v in muestras.items():
            w.writerow([tipo, fase, f"{statistics.median(v) * 1e3:.4f}", f"{min(v) * 1e3:.4f}", len(v)])
    log.append(f"Resultado global: {'TODO CUMPLE' if ok_total else 'FALLO'}   salida: {destino.as_posix()}")
    (destino / "log.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    return ok_total, destino, log

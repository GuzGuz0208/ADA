"""Referencias de la variante (c) (informe, vc:obs-enum): enumeracion y DP de grafo completo. Solo para comparar."""
from __future__ import annotations

import math
import time

from .exact import ExactoDemasiadoGrande, dp_reparto
from .model import ganancia_marginal, utilidad
from .related import TOL, CorridaRelacionada, RondaRelacionada, clave_agregar

MAX_REPARTOS = 2_000_000
MAX_NODOS_ENUM = 200        # limita la profundidad de la recursion
MAX_OPS_DP = 50_000_000


def contar_repartos(r: list, B: int, limite: int = MAX_REPARTOS) -> int:
    """|X| = numero de x enteros con 0 <= x_i <= r_i y sum x <= B, saturado en limite+1.

    Cota del texto: |X| <= C(B+n, n) (vc:obs-enum(1)). T = O(n B) con sumas de prefijos.
    """
    cuenta = [0] * (B + 1)                  # cuenta[b]: repartos de los nodos vistos con suma exactamente b
    cuenta[0] = 1
    for ri in r:
        prefijo = [0]
        for v in cuenta:
            prefijo.append(prefijo[-1] + v)
        cuenta = [prefijo[b + 1] - prefijo[max(0, b - ri)] for b in range(B + 1)]
        if sum(cuenta) > limite:            # cada nodo mas solo puede aumentar la cuenta
            return limite + 1
    return sum(cuenta)


def enumerar_competencia(a: list, r: list, B: int, gamma: float, ady: list, limite: int = MAX_REPARTOS) -> tuple:
    """OPT_gamma por enumeracion de todos los repartos factibles. Devuelve (OPT_gamma, x*, repartos visitados).

    Pre: gamma >= 0; ady simetrica sin lazos. Pos: x* optimo (en empate, el primero en orden lexicografico).
    Lanza ExactoDemasiadoGrande si |X| > limite. Al fijar x_i, U^co cambia en u_i(x_i)(1 - c s) - c x_i V, con s y V
    sobre los vecinos anteriores a i (cada arista se cuenta al fijar su extremo mayor). T = O(|X| n (1 + Delta)).
    """
    n = len(a)
    if B == 0 or n == 0:
        return 0.0, [0] * n, 1
    if n > MAX_NODOS_ENUM or contar_repartos(r, B, limite) > limite:
        raise ExactoDemasiadoGrande(f"mas de {limite} repartos factibles (o mas de {MAX_NODOS_ENUM} nodos)")
    c = gamma / B
    prev = [[j for j in ady[i] if j < i] for i in range(n)]
    us = [[utilidad(a[i], t) for t in range(min(r[i], B) + 1)] for i in range(n)]
    x = [0] * n
    mejor: list = [-math.inf, [0] * n, 0]

    def rec(i: int, resto: int, u: float) -> None:
        if i == n:
            mejor[2] += 1
            if u > mejor[0]:
                mejor[0], mejor[1] = u, list(x)
            return
        phi = 1.0 - c * sum(x[j] for j in prev[i])
        cV = c * sum(us[j][x[j]] for j in prev[i])
        for t in range(min(r[i], resto) + 1):
            x[i] = t
            rec(i + 1, resto - t, u + us[i][t] * phi - cV * t)
        x[i] = 0

    rec(0, B, 0.0)
    return mejor[0], mejor[1], mejor[2]


def es_completo(ady: list) -> bool:
    """True si G[S] es completo. Pre: ady sin lazos ni repetidos. T = O(n)."""
    return all(len(v) == len(ady) - 1 for v in ady)


def dp_competencia_completo(a: list, r: list, B: int, gamma: float) -> tuple:
    """OPT_gamma si G[S] es COMPLETO (vc:obs-enum(2)). Devuelve (OPT_gamma, x*).

    Para cada suma exacta b, U^co(x) = sum_i u_i(x_i)(1 - (gamma/B)(b - x_i)) es separable: DP por nodos.
    Pre: G[S] completo; B >= 0. Pos: optimo sobre b en {0..B}. T = O(n B^3) para B >= 1.
    """
    n = len(a)
    mejor, x_mejor = 0.0, [0] * n           # b = 0
    for b in range(1, B + 1):
        dp = [0.0] + [-math.inf] * b        # dp[j]: mejor valor con suma exactamente j
        elec: list = []
        for i in range(n):
            vals = [utilidad(a[i], t) * (1.0 - gamma / B * (b - t)) for t in range(min(r[i], b) + 1)]
            nuevo, el = [-math.inf] * (b + 1), [0] * (b + 1)
            for j in range(b + 1):
                for t in range(min(len(vals) - 1, j) + 1):
                    v = dp[j - t] + vals[t]
                    if v > nuevo[j]:
                        nuevo[j], el[j] = v, t
            dp = nuevo
            elec.append(el)
        if dp[b] > mejor:
            mejor, x, j = dp[b], [0] * n, b
            for i in range(n - 1, -1, -1):
                x[i] = elec[i][j]
                j -= x[i]
            x_mejor = x
    return mejor, x_mejor


def voraz_competencia_lineal(a: list, r: list, B: int, gamma: float, ady: list) -> list:
    """Voraz real SIN monticulo (alternativa del costeo de vc:alg-vc): barrido lineal, menor indice en empate.

    Pre y Pos como ``related.voraz_competencia``; elige los mismos nodos. T = O(n + B (n + Delta)).
    """
    n = len(a)
    x = [0] * n
    if B == 0:
        return x
    c = gamma / B
    s, V = [0] * n, [0.0] * n
    for _ in range(B):
        p, mejor = -1, 0.0
        for i in range(n):
            if x[i] < r[i]:
                A = clave_agregar(a[i], x[i], s[i], V[i], c)
                if A > mejor:
                    p, mejor = i, A
        if p < 0:
            break
        x[p] += 1
        for q in ady[p]:
            s[q] += 1
            V[q] += ganancia_marginal(a[p], x[p] - 1)
    return x


# ---------------------------------------------------------------- comparacion por ronda

def _exacto_aditiva(cor: CorridaRelacionada, r: RondaRelacionada) -> dict | None:
    """DP del reparto con a~ (None si no cabe). T = O(n B^2)."""
    B = cor.inst.B
    if len(r.S) * B * B > MAX_OPS_DP:
        return None
    u, _ = dp_reparto(r.detalle.a_mod, [r.topes[i] for i in r.S], B)
    dif = abs(u - r.utilidad)
    return {"metodo": "dp_reparto con a~", "optimo": u, "dif_abs": dif,
            "coherente": bool(dif <= TOL * max(1.0, abs(u)))}


def _exacto_competencia(cor: CorridaRelacionada, r: RondaRelacionada) -> dict | None:
    """OPT_gamma por enumeracion y/o DP de grafo completo, segun el tamano (None si ninguna cabe).

    Pos: coherente <=> rho OPT_gamma <= U(x^H) <= OPT_gamma <= OPT_0 y, si se calcularon las dos, coinciden.
    T: la suma de las referencias que caben.
    """
    inst, B, n = cor.inst, cor.inst.B, len(r.S)
    a, topes = [float(inst.a[i]) for i in r.S], [r.topes[i] for i in r.S]
    d: dict = {"enumeracion": None, "dp_completo": None}
    try:
        u, x, visitados = enumerar_competencia(a, topes, B, cor.gamma, r.ady)
        d["enumeracion"] = {"OPT_gamma": u, "x": {inst.ids[i]: x[p] for p, i in enumerate(r.S)},
                            "repartos_factibles": visitados}
    except ExactoDemasiadoGrande:
        pass
    if es_completo(r.ady) and n * B ** 3 <= MAX_OPS_DP:
        u, x = dp_competencia_completo(a, topes, B, cor.gamma)
        d["dp_completo"] = {"OPT_gamma": u, "x": {inst.ids[i]: x[p] for p, i in enumerate(r.S)}}
    vals = [v["OPT_gamma"] for v in (d["enumeracion"], d["dp_completo"]) if v is not None]
    if not vals:
        return None
    opt, det = vals[0], r.detalle
    tol = TOL * max(1.0, det.opt0)
    rho = 0.0 if det.rho is None else det.rho
    d.update(OPT_gamma=opt, razon_real=(r.utilidad / opt if opt > 0 else None),
             coherente=bool(abs(vals[0] - vals[-1]) <= tol and rho * opt <= r.utilidad + tol
                            and r.utilidad <= opt + tol and opt <= det.opt0 + tol))
    return d


def comparar_exacto_relacionados(cor: CorridaRelacionada) -> float:
    """Rellena r.exacto por ronda (None si el tamano no lo permite) y devuelve el tiempo en segundos.

    Pos: cor.ok pasa a False si la referencia contradice el certificado. T: ver cada metodo.
    """
    t0 = time.perf_counter()
    metodo = _exacto_aditiva if cor.relacion == "aditiva" else _exacto_competencia
    for r in cor.rondas:
        r.exacto = metodo(cor, r)
        if r.exacto is not None and not r.exacto["coherente"]:
            cor.ok = False
    return time.perf_counter() - t0

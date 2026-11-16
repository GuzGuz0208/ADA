"""Reduccion TOTAL Cobertura Maxima -> Sel-Dec (anexo A de agent/PLAN_REVISION.md), implementada aqui de forma
INDEPENDIENTE del informe, y puesta a prueba exhaustiva y aleatoriamente.

X = (m, [S_1..S_n], k, t) con n, m, k >= 0 y t entero. Pregunta de X: existe I, |I|<=k, con |union S_i| >= t.
Y = (N, M, a, W, k, t) de Sel-Dec. Pregunta de Y: existe A, |A|<=k, con f(A) >= t (f de ``ada_g2.model.f_directa``).
Instancia valida de Sel-Dec: N>=2, M>=1, 1<=k<N, pesos en [0,1], a>=0.
"""
from __future__ import annotations

import itertools
import random
from functools import lru_cache

import numpy as np
import pytest

from ada_g2.model import f_directa

TOL = 1e-9


# ------------------------------------------------------------------ instancias de Sel-Dec (tuplas hashables)
def _inst(N, M, a, W, k, t):
    return (N, M, tuple(a), tuple(tuple(f) for f in W), k, t)


Y0 = _inst(2, 1, (1.0,), [[0.0], [0.0]], 1, 0)      # positiva (A = vacio)
N0 = _inst(2, 1, (1.0,), [[0.0], [0.0]], 1, 1)      # negativa (f == 0 < 1)


def es_valida(Y) -> bool:
    N, M, a, W, k, t = Y
    return (N >= 2 and M >= 1 and 1 <= k < N and len(a) == M and all(x >= 0 for x in a)
            and len(W) == N and all(len(f) == M for f in W)
            and all(0.0 <= w <= 1.0 for f in W for w in f) and isinstance(t, int))


@lru_cache(maxsize=None)
def respuesta_sel(Y) -> bool:
    """Fuerza bruta de Sel-Dec: existe A con |A|<=k y f(A) >= t (usa model.f_directa)."""
    N, M, a, W, k, t = Y
    Wn, an = np.array(W, dtype=float), np.array(a, dtype=float)
    for r in range(0, min(k, N) + 1):
        for A in itertools.combinations(range(N), r):
            if f_directa(Wn, an, list(A)) >= t - TOL:
                return True
    return False


def respuesta_X(n, m, conj, k, t) -> bool:
    """Fuerza bruta de CobMax-Dec: existe I con |I|<=k y |union| >= t."""
    for r in range(0, min(k, n) + 1):
        for I in itertools.combinations(range(n), r):
            u = set()
            for i in I:
                u |= set(conj[i])
            if len(u) >= t:
                return True
    return False


def phi(n, m, conj, k, t):
    """phi total (anexo A). Devuelve (instancia Sel-Dec, numero de caso 1..6)."""
    if t <= 0:
        return Y0, 1
    if k == 0:
        return N0, 2
    if m == 0:
        return N0, 3
    if t > m:
        return N0, 4
    if k >= n:
        u = set()
        for s in conj:
            u |= set(s)
        return (Y0 if len(u) >= t else N0), 5
    W = [[1.0 if (j + 1) in conj[i] else 0.0 for j in range(m)] for i in range(n)]
    return _inst(n, m, [1.0] * m, W, k, t), 6


def phi_ingenua(n, m, conj, k, t):
    """Version ANTERIOR: solo el caso general, sin los casos triviales (1)-(4)."""
    W = [[1.0 if (j + 1) in conj[i] else 0.0 for j in range(m)] for i in range(n)]
    return _inst(n, m, [1.0] * m, W, k, t)


# ------------------------------------------------------------------ generadores de X
def todos_X(nmax=3, mmax=3):
    """Todas las instancias X con n<=nmax, m<=mmax (conjuntos vacios y repetidos incluidos),
    k de 0 a n+1 y t de -1 a m+1."""
    for n in range(nmax + 1):
        for m in range(mmax + 1):
            subs = [tuple(c) for r in range(m + 1) for c in itertools.combinations(range(1, m + 1), r)]
            for conj in itertools.product(subs, repeat=n):
                for k in range(0, n + 2):
                    for t in range(-1, m + 2):
                        yield n, m, list(conj), k, t


def aleatorias_X(semilla, cuantas, nmax, mmax):
    rng = random.Random(semilla)
    for _ in range(cuantas):
        n, m = rng.randint(0, nmax), rng.randint(0, mmax)
        dens = rng.choice([0.0, 0.2, 0.4, 0.7])
        conj = [tuple(j for j in range(1, m + 1) if rng.random() < dens) for _ in range(n)]
        if n >= 2 and rng.random() < 0.3:
            conj[rng.randrange(n)] = conj[rng.randrange(n)]        # conjuntos repetidos
        yield n, m, conj, rng.randint(0, n + 2), rng.randint(-2, m + 2)


# ------------------------------------------------------------------ (a), (b), (c)
def _revisar(X):
    n, m, conj, k, t = X
    Y, caso = phi(n, m, conj, k, t)
    assert es_valida(Y), (X, Y)
    assert respuesta_X(n, m, conj, k, t) == respuesta_sel(Y), (X, Y, caso)
    if caso == 6:                              # (c) todo numero acotado por max(n, m)
        N, M, a, W, kk, tt = Y
        cota = max(n, m)
        nums = [N, M, kk, tt, *a, *(w for f in W for w in f)]
        assert max(nums) <= cota and min(nums) >= 0, (X, Y)
        assert N == n and M == m and kk == k and tt == t
    return caso


def test_exhaustivo_n3_m3():
    casos = set()
    cuenta = 0
    for X in todos_X(3, 3):
        casos.add(_revisar(X))
        cuenta += 1
    assert casos == {1, 2, 3, 4, 5, 6}          # los seis ramales fueron ejercitados
    assert cuenta == 19340


@pytest.mark.parametrize("semilla", [7, 20261116])
def test_aleatorio_phi_total(semilla):
    casos = set()
    for X in aleatorias_X(semilla, 400, nmax=7, mmax=7):
        casos.add(_revisar(X))
    assert casos == {1, 2, 3, 4, 5, 6}


def test_casos_triviales_en_orden():
    """Prioridad de los casos: t<=0 antes que k=0; k=0 antes que m=0; m=0 antes que t>m; t>m antes que k>=n."""
    assert phi(3, 0, [(), (), ()], 0, 0)[1] == 1
    assert phi(3, 0, [(), (), ()], 0, 1)[1] == 2
    assert phi(3, 0, [(), (), ()], 1, 1)[1] == 3
    assert phi(2, 2, [(1,), (2,)], 5, 3)[1] == 4
    assert phi(2, 2, [(1,), (2,)], 2, 2)[1] == 5
    assert phi(0, 0, [], 0, 0) == (Y0, 1) and phi(0, 0, [], 0, 1) == (N0, 2)
    assert phi(0, 3, [], 2, 1) == (N0, 5)       # n=0: la union es vacia


def test_instancias_fijas_son_validas_y_con_la_respuesta_correcta():
    assert es_valida(Y0) and es_valida(N0)
    assert respuesta_sel(Y0) is True and respuesta_sel(N0) is False


def test_defecto_de_la_version_anterior_sin_casos_1_a_4():
    """Sin los casos (1)-(4) el 'caso general' NO produce una instancia de Sel-Dec cuando k=0 o m=0
    (y tampoco cuando n<2 o k>=n), ni queda acotado cuando t>m. La phi total lo arregla."""
    # k = 0 con n>=2, m>=1: 1 <= k falla
    X = (3, 2, [(1,), (2,), (1, 2)], 0, 1)
    assert not es_valida(phi_ingenua(*X))
    assert es_valida(phi(*X)[0])
    # m = 0 con n>=2, k valido: M >= 1 falla
    X = (3, 0, [(), (), ()], 1, 1)
    assert not es_valida(phi_ingenua(*X))
    assert es_valida(phi(*X)[0])
    # t > m: valida pero con t fuera de la cota max(n, m) (la dureza fuerte necesita numeros acotados)
    X = (3, 2, [(1,), (2,), (1, 2)], 1, 1000)
    Y = phi_ingenua(*X)
    assert es_valida(Y) and Y[5] > max(3, 2)
    Yt, caso = phi(*X)
    assert caso == 4 and max(Yt[0], Yt[1], Yt[4], Yt[5]) <= 2
    # barrido: la version ingenua produce instancias invalidas en una fraccion no nula de las X
    invalidas = sum(not es_valida(phi_ingenua(n, m, c, k, t)) for n, m, c, k, t in todos_X(3, 3))
    assert invalidas > 0
    assert all(es_valida(phi(n, m, c, k, t)[0]) for n, m, c, k, t in todos_X(3, 3))


# ------------------------------------------------------------------ subfamilia simetrica (refuerzo)
Y0_SIM = _inst(2, 2, (1.0, 1.0), [[1.0, 0.0], [0.0, 1.0]], 1, 0)
N0_SIM = _inst(2, 2, (1.0, 1.0), [[1.0, 0.0], [0.0, 1.0]], 1, 3)


def es_valida_sim(Y) -> bool:
    N, M, a, W, k, t = Y
    if not es_valida(Y) or M != N or any(x <= 0 for x in a):
        return False
    Wn = np.array(W)
    return (np.array_equal(Wn, Wn.T) and set(np.unique(Wn)) <= {0.0, 1.0}
            and all(Wn[i, i] == 1.0 for i in range(N)))


def phi_sim(n, m, conj, k, t):
    """Refuerzo con los mismos casos triviales; caso general: limpieza + grafo bipartito conjuntos-elementos."""
    if t <= 0:
        return Y0_SIM, 1
    if k == 0:
        return N0_SIM, 2
    if m == 0:
        return N0_SIM, 3
    if t > m:
        return N0_SIM, 4
    if k >= n:
        u = set()
        for s in conj:
            u |= set(s)
        return (Y0_SIM if len(u) >= t else N0_SIM), 5
    U = sorted(set().union(*[set(s) for s in conj]))       # limpieza: solo los elementos cubiertos
    mp = len(U)
    N = n + mp
    W = [[1.0 if i == j else 0.0 for j in range(N)] for i in range(N)]
    for i, s in enumerate(conj):
        for e in s:
            j = n + U.index(e)
            W[i][j] = W[j][i] = 1.0
    a = [1.0 / (n + 1)] * n + [1.0] * mp
    return _inst(N, N, a, W, k, t), 6


def _revisar_sim(X):
    n, m, conj, k, t = X
    Y, caso = phi_sim(n, m, conj, k, t)
    assert es_valida_sim(Y), (X, Y)
    assert respuesta_X(n, m, conj, k, t) == respuesta_sel(Y), (X, Y, caso)
    return caso, (Y[0] - n if caso == 6 else None)


def test_simetrica_exhaustivo_n3_m3():
    casos, sin_elementos = set(), 0
    for X in todos_X(3, 3):
        caso, mp = _revisar_sim(X)
        casos.add(caso)
        sin_elementos += (mp == 0)
    assert casos == {1, 2, 3, 4, 5, 6}
    assert sin_elementos > 0                    # hubo instancias con m' = 0 tras la limpieza


def test_simetrica_sin_elementos_tras_limpieza():
    """Todos los conjuntos vacios (m'=0): la construccion da N = n, W = I, a = 1/(n+1); sigue siendo correcta."""
    for n in (2, 3, 4):
        for m in (1, 2, 3):
            for k in range(1, n):
                for t in range(1, m + 1):
                    X = (n, m, [()] * n, k, t)
                    Y, caso = phi_sim(*X)
                    assert caso == 6 and Y[0] == n
                    assert es_valida_sim(Y)
                    assert respuesta_X(*X) is False and respuesta_sel(Y) is False


@pytest.mark.parametrize("semilla", [11, 20261117])
def test_simetrica_aleatorio(semilla):
    casos = set()
    for X in aleatorias_X(semilla, 120, nmax=5, mmax=5):
        casos.add(_revisar_sim(X)[0])
    assert casos >= {1, 2, 4, 5, 6}

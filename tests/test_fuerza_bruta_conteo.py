"""Conteo de la fuerza bruta (anexo B de agent/PLAN_REVISION.md).

Sin poda: visitados == V(n,k) con V(n,0)=1, V(n,k)=1+sum_{p=1..n} V(n-p,k-1), tambien == sum_{r<=min(k,n)} C(n,r).
Con poda por costo: visitados == #{S : |S|<=kmax, costo(S)<=L} (costos >= 0).
"""
from __future__ import annotations

import itertools
import random
from functools import lru_cache
from math import comb

import numpy as np
import pytest

from ada_g2.exact import fuerza_bruta, num_subconjuntos


@lru_cache(maxsize=None)
def V(n: int, k: int) -> int:
    """Recurrencia del anexo B."""
    if k == 0:
        return 1
    return 1 + sum(V(n - p, k - 1) for p in range(1, n + 1))


def suma_binomial(n: int, k: int) -> int:
    return sum(comb(n, r) for r in range(0, min(k, n) + 1))


def test_recurrencia_igual_suma_binomial_n_hasta_12():
    for n in range(0, 13):
        for k in range(0, n + 2):
            assert V(n, k) == suma_binomial(n, k) == num_subconjuntos(n, k), (n, k)


def test_visitados_igual_recurrencia_y_suma_n_hasta_12():
    rng = np.random.default_rng(20261116)
    for n in range(0, 13):
        W = rng.uniform(0.0, 1.0, size=(n, 3))
        a = rng.uniform(0.5, 3.0, size=3)
        for k in range(0, n + 2):
            r = fuerza_bruta(W, a, [0] * n, list(range(n)), k, float("inf"))
            assert r.visitados == V(n, k) == suma_binomial(n, k) == r.teorico, (n, k, r.visitados)


def test_recurrencia_distinta_de_formulas_erroneas():
    """Control negativo: la prueba distingue V(n,k) de formulas parecidas pero falsas."""
    assert V(5, 2) == 16 and V(5, 2) != 2 ** 5 and V(5, 2) != comb(5, 2)


def _contar(cands, costos, kmax, L):
    cuenta = 0
    for r in range(0, min(kmax, len(cands)) + 1):
        for S in itertools.combinations(cands, r):
            if sum(costos[i] for i in S) <= L:
                cuenta += 1
    return cuenta


def test_visitados_con_poda_por_costo_igual_numero_de_subconjuntos_factibles():
    rng = random.Random(20261116)
    nprocesadas = 0
    podadas = 0
    for _ in range(300):
        n = rng.randint(0, 9)
        costos = [rng.choice([0, 0, 1, 2, 3, 4]) for _ in range(n)]
        cands = sorted(rng.sample(range(n), rng.randint(0, n))) if n else []
        kmax = rng.randint(0, n + 1)
        L = rng.choice([0, 1, 2, 3, rng.randint(0, 15), 10 ** 6])
        W = np.array([[rng.random() for _ in range(3)] for _ in range(n)]).reshape(n, 3)
        a = np.array([rng.uniform(0.5, 3.0) for _ in range(3)])
        r = fuerza_bruta(W, a, costos, cands, kmax, L)
        esperado = _contar(cands, costos, kmax, L)
        assert r.visitados == esperado, (n, costos, cands, kmax, L, r.visitados, esperado)
        nprocesadas += 1
        podadas += esperado < num_subconjuntos(len(cands), kmax)
    assert nprocesadas == 300 and podadas > 50      # la poda realmente actuo en muchas instancias


@pytest.mark.parametrize("n,kmax,L", [(6, 3, 0), (6, 6, 0), (7, 2, 1), (5, 5, 2)])
def test_poda_con_costos_cero_y_positivos_mezclados(n, kmax, L):
    costos = [0, 1, 0, 2, 1, 3, 0][:n]
    W = np.random.default_rng(n).uniform(size=(n, 3))
    a = np.ones(3)
    r = fuerza_bruta(W, a, costos, list(range(n)), kmax, L)
    assert r.visitados == _contar(list(range(n)), costos, kmax, L)

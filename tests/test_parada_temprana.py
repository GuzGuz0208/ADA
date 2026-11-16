"""Parada temprana (anexo D de agent/PLAN_REVISION.md): en modo ``k``, si ``select.voraz`` devuelve menos de k
elementos habiendo candidatos disponibles, el voraz ya es optimo (f == optimo por fuerza bruta)."""
from __future__ import annotations

import random

import numpy as np

from ada_g2 import select as sel
from helpers import cobertura_01, f_naive, optimo_bruto

TOL = 1e-9


def _revisar(W, a, kmax):
    n = W.shape[0]
    c = [1] * n
    cand = np.ones(n, dtype=bool)
    r = sel.voraz(W, a, c, cand, kmax, float("inf"), "ganancia")
    parada = len(r.S) < kmax and n > len(r.S)          # paro antes de tiempo con candidatos disponibles
    if parada:
        opt = optimo_bruto(W, a, c, kmax, float("inf"))
        assert r.f == pytest_approx(opt), (W.tolist(), a.tolist(), kmax, r.S, r.f, opt)
        assert abs(f_naive(W, a, r.S) - r.f) <= TOL
    return parada


def pytest_approx(x):
    import pytest
    return pytest.approx(x, abs=TOL, rel=TOL)


def test_ejemplo_minimo_saturacion():
    """3 candidatos, 2 objetivos: el nodo 0 cubre todo; k=3 pero el voraz para en 1 elemento con f=2=optimo."""
    W = np.array([[1.0, 1.0], [1.0, 0.0], [0.0, 1.0]])
    a = np.array([1.0, 1.0])
    r = sel.voraz(W, a, [1, 1, 1], np.ones(3, dtype=bool), 3, float("inf"), "ganancia")
    assert r.S == [0] and r.f == 2.0
    assert optimo_bruto(W, a, [1, 1, 1], 3, float("inf")) == 2.0
    # via seleccionar en modo k
    res = sel.seleccionar(W, a, [1, 1, 1], np.ones(3, dtype=bool), 3, 10 ** 6, "k")
    assert res.mejor.S == [0]


def test_pesos_01_con_saturacion_aleatorio():
    rng = random.Random(20261116)
    paradas = 0
    for _ in range(400):
        n, m = rng.randint(2, 8), rng.randint(1, 6)
        W = cobertura_01(rng, n, m, dens=rng.choice([0.2, 0.4, 0.6]))
        a = np.array([float(rng.randint(1, 5)) for _ in range(m)])
        kmax = rng.randint(1, n)
        paradas += _revisar(W, a, kmax)
    assert paradas >= 60            # la prueba no es vacua: la parada temprana ocurrio muchas veces


def test_pesos_fraccionarios_con_objetivos_de_peso_cero():
    """Con a_j = 0 en varios objetivos las ganancias se anulan sin 0/1 puros; sigue valiendo."""
    rng = random.Random(1234)
    paradas = 0
    for _ in range(400):
        n = rng.randint(2, 7)
        m = n
        W = np.zeros((n, m))
        for i in range(n):
            W[i, i] = 1.0
            for j in range(n):
                if i != j and rng.random() < 0.4:
                    W[i, j] = round(rng.uniform(0.1, 1.0), 2)
        a = np.array([rng.choice([0.0, 0.0, 1.0, 3.0]) for _ in range(m)])
        paradas += _revisar(W, a, rng.randint(1, n))
    assert paradas >= 60


def test_parada_con_candidatos_restringidos():
    """Mascara de candidatos parcial: 'candidatos disponibles' se cuenta dentro de la mascara."""
    rng = random.Random(77)
    paradas = 0
    for _ in range(300):
        n, m = rng.randint(3, 8), rng.randint(1, 5)
        W = cobertura_01(rng, n, m, dens=0.5)
        a = np.array([float(rng.randint(1, 4)) for _ in range(m)])
        cand = np.array([rng.random() < 0.7 for _ in range(n)])
        if not cand.any():
            continue
        kmax = rng.randint(1, int(cand.sum()))
        r = sel.voraz(W, a, [1] * n, cand, kmax, float("inf"), "ganancia")
        if len(r.S) < kmax and int(cand.sum()) > len(r.S):
            paradas += 1
            idx = [i for i in range(n) if cand[i]]
            mejor = 0.0
            import itertools
            for q in range(0, kmax + 1):
                for S in itertools.combinations(idx, q):
                    mejor = max(mejor, f_naive(W, a, S))
            assert r.f == pytest_approx(mejor), (W.tolist(), a.tolist(), cand.tolist(), kmax, r.S)
    assert paradas >= 30

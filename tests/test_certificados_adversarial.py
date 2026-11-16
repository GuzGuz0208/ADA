"""Certificados (anexo C de agent/PLAN_REVISION.md) puestos a prueba por fuera del codigo de produccion.

(a) Dualidad debil del reparto con MUCHOS lambda >= 0 arbitrarios (cota calculada por enumeracion de z).
(b) La secuencia de ganancias de la traza de ``asignar`` es no creciente.
(c) Cota a posteriori ``certificar_seleccion`` >= optimo por fuerza bruta para un S factible ARBITRARIO.
"""
from __future__ import annotations

import itertools
import math
import random

import numpy as np
import pytest

from ada_g2.allocate import asignar
from ada_g2.certificates import _max_entero, certificar_reparto, certificar_seleccion
from ada_g2.exact import dp_reparto
from ada_g2.model import f_directa
from ada_g2.select import limites, voraz
from helpers import f_naive, simetrica, cobertura_01

TOL = 1e-9


def _inst_reparto(rng):
    n = rng.randint(1, 5)
    a = [round(rng.uniform(0.1, 20.0), 3) for _ in range(n)]
    topes = [rng.choice([0, 1, 2, 3, 5, 8]) for _ in range(n)]
    B = rng.choice([0, 1, rng.randint(0, 20), sum(topes), sum(topes) + 2])
    return a, topes, B


def _max_enum(a, lam, r):
    """max_{z entero en [0,r]} a ln(1+z) - lam z por enumeracion (sin _max_entero)."""
    return max(a * math.log(1.0 + z) - lam * z for z in range(0, r + 1))


def _ub(a, topes, B, lam):
    return lam * B + sum(_max_enum(a[i], lam, topes[i]) for i in range(len(a)))


def _lambdas(rng, a):
    lams = [0.0, 1e-300, 1e-12, 1e-3, 0.1, 0.5, 1.0, 3.0, 10.0, 1e3, 1e9]
    lams += [rng.uniform(0, 5) for _ in range(10)]
    lams += [rng.expovariate(0.3) for _ in range(5)]
    # empates exactos: ganancias marginales g_i(t) = a ln((t+2)/(t+1))
    lams += [x * math.log1p(1.0 / (t + 1)) for x in a for t in range(4)]
    return lams


def test_dualidad_debil_muchos_lambda():
    rng = random.Random(20261116)
    total = 0
    for _ in range(250):
        a, topes, B = _inst_reparto(rng)
        opt, _ = dp_reparto(a, topes, B)
        for lam in _lambdas(rng, a):
            ub = _ub(a, topes, B, lam)
            assert ub >= opt - TOL * max(1.0, opt), (a, topes, B, lam, ub, opt)
            total += 1
    assert total > 9000


def test_max_entero_igual_enumeracion():
    rng = random.Random(7)
    for _ in range(400):
        a = round(rng.uniform(0.05, 30.0), 4)
        r = rng.choice([0, 1, 2, 3, 7, 15, 40])
        for lam in [0.0, 1e-300, 1e-9, rng.uniform(0, 3), rng.expovariate(0.2),
                    a * math.log1p(1.0 / (rng.randint(0, 6) + 1))]:
            esperado = _max_enum(a, lam, r) if r > 0 else 0.0
            assert _max_entero(a, lam, r) == pytest.approx(esperado, rel=1e-9, abs=1e-12), (a, lam, r)


def test_certificar_reparto_cota_y_brecha_cero():
    rng = random.Random(99)
    for _ in range(250):
        a, topes, B = _inst_reparto(rng)
        res = asignar(a, topes, B)
        cert = certificar_reparto(a, topes, B, res)
        opt, _ = dp_reparto(a, topes, B)
        assert abs(res.utilidad - opt) <= TOL * max(1.0, opt), (a, topes, B)
        assert cert["cota_superior"] >= opt - TOL * max(1.0, opt), (a, topes, B, cert)
        assert cert["ok"] and abs(cert["brecha"]) <= TOL * max(1.0, abs(cert["cota_superior"])), (a, topes, B, cert)
        # el lambda del codigo tambien cumple la cota por enumeracion
        assert _ub(a, topes, B, cert["lambda"]) >= opt - TOL * max(1.0, opt)


def test_ganancias_de_la_traza_no_crecientes():
    rng = random.Random(5)
    for _ in range(300):
        n = rng.randint(1, 8)
        a = [rng.choice([1.0, 2.0, 2.0, round(rng.uniform(0.2, 12), 2)]) for _ in range(n)]   # incluye empates
        topes = [rng.choice([0, 1, 3, 10, 30]) for _ in range(n)]
        B = rng.choice([0, 3, rng.randint(0, 40), 10 ** 4])
        res = asignar(a, topes, B)
        g = [p.ganancia for p in res.traza]
        assert all(g[i] >= g[i + 1] for i in range(len(g) - 1)), (a, topes, B)
        assert sum(res.x) <= B and all(res.x[i] <= topes[i] for i in range(n))


# ------------------------------------------------------------------ (c) cota a posteriori
def _opt_bruto(W, a, c, cand, kmax, Lmax):
    mejor = 0.0
    idx = [int(i) for i in np.flatnonzero(cand)]
    for r in range(0, min(kmax, len(idx)) + 1):
        for S in itertools.combinations(idx, r):
            if sum(c[i] for i in S) <= Lmax:
                mejor = max(mejor, f_naive(W, a, S))
    return mejor


def _inst_seleccion(rng):
    n = rng.randint(2, 7)
    if rng.random() < 0.5:
        W = simetrica(rng, n, dens=rng.choice([1.0, 0.5, 0.2]))
        m = n
    else:
        m = rng.randint(1, 7)
        W = cobertura_01(rng, n, m, dens=0.35)
    a = np.array([round(rng.uniform(0.2, 9.0), 2) for _ in range(m)])
    c = [rng.choice([0, 1, 1, 2, 3, 5]) for _ in range(n)]
    cand = np.array([rng.random() < 0.85 for _ in range(n)])
    if not cand.any():
        cand[rng.randrange(n)] = True
    return W, a, c, cand, rng.randint(1, n), rng.randint(0, 12)


def _S_factibles(rng, W, a, c, cand, kmax, Lmax):
    """S vacio, S aleatorios factibles (subconjuntos de cand) y la salida del voraz."""
    idx = [int(i) for i in np.flatnonzero(cand)]
    salida = [[]]
    for _ in range(3):
        rng.shuffle(idx)
        S, costo = [], 0
        for i in idx[: rng.randint(0, len(idx))]:
            if len(S) < kmax and costo + c[i] <= Lmax:
                S.append(i)
                costo += c[i]
        salida.append(sorted(S))
    salida.append(voraz(W, a, c, cand, kmax, Lmax, "ganancia").S)
    return salida


@pytest.mark.parametrize("modo", ["k", "costo", "ambos"])
def test_cota_a_posteriori_es_cota_superior_del_optimo_con_S_arbitrario(modo):
    rng = random.Random(20261116 + len(modo))
    revisadas = 0
    for _ in range(70):
        W, a, c, cand, k, L = _inst_seleccion(rng)
        kmax, Lmax = limites(modo, k, L, int(cand.sum()))
        opt = _opt_bruto(W, a, c, cand, kmax, Lmax)
        for S in _S_factibles(rng, W, a, c, cand, kmax, Lmax):
            f_S = f_naive(W, a, S)
            cert = certificar_seleccion(W, a, c, S, cand, kmax, Lmax, f_S)
            assert cert["ok"], (modo, S, cert)
            assert cert["cota_superior"] >= opt - TOL * max(1.0, opt), (modo, W.tolist(), a.tolist(), c, S, kmax,
                                                                        Lmax, cert, opt)
            assert cert["cota_superior"] >= f_S - TOL
            assert 0 <= cert["razon_certificada"] <= 1 + TOL
            assert f_S <= opt + TOL
            revisadas += 1
    assert revisadas >= 300


def test_cota_con_S_vacio_ejemplo_minimo():
    """S vacio: la cota es el valor del LP sobre las ganancias de los singletons (>= optimo)."""
    W = np.array([[1.0, 1.0], [1.0, 0.0], [0.0, 1.0]])
    a = np.array([1.0, 1.0])
    cand = np.ones(3, dtype=bool)
    cert = certificar_seleccion(W, a, [1, 1, 1], [], cand, 2, float("inf"), 0.0)
    assert cert["cota_superior"] >= 2.0 - TOL      # optimo = 2 (el nodo 0 solo)

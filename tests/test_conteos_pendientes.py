"""Conteos pendientes de la lista del proyecto, contando operaciones (monkeypatch), sin medir tiempos.

(a) asignar con r_i > B para todo i: heapreplace == B y heappop == 0.
(b) modo costo con c == 1 y pesos < 1 fuera de la diagonal: llamadas a ganancias_todas por voraz = min(N, L+1).
(c) en general p <= I <= min(kmax, p+1), p = |S| al salir, I = llamadas a ganancias_todas.
"""
from __future__ import annotations

import heapq
import random
from types import SimpleNamespace

import numpy as np
import pytest

from ada_g2 import allocate
from ada_g2 import select as sel
from helpers import cobertura_01, simetrica


# ------------------------------------------------------------------ (a)
def _contador_heap(monkeypatch):
    llamadas = {"pop": 0, "replace": 0, "heapify": 0}

    def pop(h):
        llamadas["pop"] += 1
        return heapq.heappop(h)

    def rep(h, it):
        llamadas["replace"] += 1
        return heapq.heapreplace(h, it)

    def hfy(h):
        llamadas["heapify"] += 1
        return heapq.heapify(h)

    monkeypatch.setattr(allocate, "heapq", SimpleNamespace(heappop=pop, heapreplace=rep, heapify=hfy))
    return llamadas


def test_asignar_topes_mayores_que_B_replace_igual_B_pop_cero(monkeypatch):
    llamadas = _contador_heap(monkeypatch)
    rng = random.Random(20261116)
    for _ in range(300):
        n = rng.randint(1, 10)
        B = rng.choice([0, 1, 2, rng.randint(0, 40)])
        topes = [B + 1 + rng.randint(0, 5) for _ in range(n)]          # r_i > B para todo i
        a = [round(rng.uniform(0.2, 12.0), 2) for _ in range(n)]
        for k in llamadas:
            llamadas[k] = 0
        r = allocate.asignar(a, topes, B)
        assert llamadas["replace"] == B, (a, topes, B, llamadas)
        assert llamadas["pop"] == 0, (a, topes, B, llamadas)
        assert r.unidades == B and sum(r.x) == B


# ------------------------------------------------------------------ (b) y (c)
def _espiar(monkeypatch):
    c = {"n": 0}
    orig = sel.ganancias_todas

    def espia(W, a, R):
        c["n"] += 1
        return orig(W, a, R)

    monkeypatch.setattr(sel, "ganancias_todas", espia)
    return c


@pytest.mark.parametrize("criterio", ["ganancia", "razon"])
def test_modo_costo_c1_llamadas_igual_min_N_L_mas_1(monkeypatch, criterio):
    cuenta = _espiar(monkeypatch)
    rng = random.Random(42)
    for N in range(1, 9):
        for L in range(0, 12):
            W = simetrica(rng, N, dens=1.0)                  # pesos fuera de la diagonal en (0.05, 0.95) < 1
            a = np.array([round(rng.uniform(0.5, 9.0), 2) for _ in range(N)])
            cand = np.ones(N, dtype=bool)
            kmax, Lmax = sel.limites("costo", 1, L, N)
            cuenta["n"] = 0
            r = sel.voraz(W, a, [1] * N, cand, kmax, Lmax, criterio)
            assert cuenta["n"] == min(N, L + 1), (N, L, criterio, cuenta["n"])
            assert len(r.S) == min(N, L)


def test_modo_costo_c1_seleccionar_total_2_voraces_mas_singleton(monkeypatch):
    cuenta = _espiar(monkeypatch)
    rng = random.Random(43)
    for N in range(1, 8):
        for L in range(0, 10):
            W = simetrica(rng, N, dens=1.0)
            a = np.array([round(rng.uniform(0.5, 9.0), 2) for _ in range(N)])
            cuenta["n"] = 0
            sel.seleccionar(W, a, [1] * N, np.ones(N, dtype=bool), 1, L, "costo")
            assert cuenta["n"] == 2 * min(N, L + 1) + 1, (N, L, cuenta["n"])


@pytest.mark.parametrize("criterio", ["ganancia", "razon"])
def test_p_menor_igual_I_menor_igual_min_kmax_p_mas_1(monkeypatch, criterio):
    cuenta = _espiar(monkeypatch)
    rng = random.Random(20261117)
    ejercitado = {"corta_por_ganancia": 0, "corta_por_kmax": 0, "corta_por_factibles": 0}
    for _ in range(600):
        n = rng.randint(1, 8)
        if rng.random() < 0.5:
            W, m = simetrica(rng, n, dens=rng.choice([1.0, 0.4])), n
        else:
            m = rng.randint(1, 6)
            W = cobertura_01(rng, n, m, dens=0.3)
        a = np.array([rng.choice([0.0, 1.0, 2.0, 5.0]) for _ in range(m)])
        c = [rng.choice([0, 1, 1, 2, 3]) for _ in range(n)]
        cand = np.array([rng.random() < 0.85 for _ in range(n)])
        kmax = rng.randint(0, n + 1)
        Lmax = rng.choice([0, 2, 5, 10, float("inf")])
        cuenta["n"] = 0
        r = sel.voraz(W, a, c, cand, kmax, Lmax, criterio)
        p, I = len(r.S), cuenta["n"]
        assert p <= I <= min(kmax, p + 1), (W.tolist(), a.tolist(), c, kmax, Lmax, p, I)
        if I == p + 1:
            ejercitado["corta_por_ganancia"] += 1      # (o por no haber factibles): el ultimo paso no agrega
        elif I == kmax:
            ejercitado["corta_por_kmax"] += 1
    assert ejercitado["corta_por_kmax"] > 20 and ejercitado["corta_por_ganancia"] > 20


def test_kmax_cero_no_llama_nunca(monkeypatch):
    cuenta = _espiar(monkeypatch)
    W = simetrica(random.Random(1), 4)
    sel.voraz(W, np.ones(4), [1] * 4, np.ones(4, dtype=bool), 0, float("inf"), "ganancia")
    assert cuenta["n"] == 0

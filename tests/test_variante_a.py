"""Variante (a), informe/secciones/06_variante_costos.tex: voraz por razon corregido (alg:va-razon), garantia del
mejor de dos (teo:va-garantia), contraejemplos, conteos (prop:va-costo, prop:va-enum) y obs:va-representacion.

Indices 0-based. En la familia diadica (w en cuartos, a enteros, N <= 9) el float64 es exacto, asi que las elecciones
se comparan con una version literal en Fraction, independiente de src/. Semillas fijas; se cuentan operaciones.
"""
from __future__ import annotations

import itertools
import math
import random
from fractions import Fraction

import numpy as np
import pytest

from ada_g2 import select as sel
from ada_g2.model import f_directa, ganancias_todas
from helpers import f_naive, optimo_bruto, simetrica, todos_subconjuntos

E1 = 1 - 1 / math.e


# ------------------------------------------------------------------ utilidades independientes de src/
def _f_todas(W, a):
    """f de los 2^N subconjuntos por mascara de bits. T = O(2^N M)."""
    n, m = W.shape
    prod = np.ones((1 << n, m))
    for s in range(1, 1 << n):
        b = (s & -s).bit_length() - 1
        prod[s] = prod[s & (s - 1)] * (1.0 - W[b])
    return (1.0 - prod) @ a


def _optimo(W, a, c, cand, kmax, L):
    """max f(S) con S candidato, |S| <= kmax y c(S) <= L, por enumeracion total. T = O(2^N (N + M))."""
    n = len(c)
    f = _f_todas(W, a)
    mejor = 0.0
    for s in range(1 << n):
        S = [i for i in range(n) if s >> i & 1]
        if len(S) <= kmax and all(cand[i] for i in S) and sum(c[i] for i in S) <= L:
            mejor = max(mejor, float(f[s]))
    return mejor


def _corrida(W, a, c, cand, L, kmax, cabe):
    """Voraz literal en fracciones con la prioridad pi_S de def:va-regla; devuelve la secuencia elegida.

    cabe=True: alg:va-razon (F_L). cabe=False: corrida de referencia de def:va-referencia (F sobre C').
    T = O(kmax N M).
    """
    n, m = W.shape
    Wq = [[Fraction(float(W[i, j])) for j in range(m)] for i in range(n)]
    aq = [Fraction(float(x)) for x in a]
    R, S, costo = [Fraction(1)] * m, [], 0
    while len(S) < kmax:
        mejor, pi = None, None
        for i in range(n):
            if not cand[i] or i in S or c[i] > L or (cabe and costo + c[i] > L):
                continue
            d = sum((aq[j] * Wq[i][j] * R[j] for j in range(m)), Fraction(0))
            if d <= 0:
                continue
            p = (1, d, -i) if c[i] == 0 else (0, d / c[i], -i)
            if pi is None or p > pi:
                mejor, pi = i, p
        if mejor is None:
            break
        S.append(mejor)
        costo += c[mejor]
        R = [R[j] * (1 - Wq[mejor][j]) for j in range(m)]
    return S


def _aleatoria(rng, familia):
    """(W, a, c, cand, L) con N <= 9, costos con ceros y algunos > L, mascara parcial y L posiblemente 0."""
    n = rng.choice([1, 2, 5, 6, 7, 8, 9, 9])
    if familia == "diadica":
        m = rng.randint(1, 7)
        W = np.array([[rng.choice([0, 0, 0, 0.25, 0.5, 0.75, 1]) for _ in range(m)] for _ in range(n)], dtype=float)
        a = np.array([float(rng.choice([0, 1, 1, 2, 3, 5])) for _ in range(m)])
    else:
        W = simetrica(rng, n, rng.choice([0.2, 0.5, 1.0]))
        for i in range(n):
            for j in range(i):
                if rng.random() < 0.25:                      # w = 1: ganancias exactamente 0
                    W[i, j] = W[j, i] = 1.0
        a = np.array([rng.uniform(0.2, 10.0) for _ in range(n)])
    L = rng.choice([0, 2, 3, 4, 5, 6, 8])
    c = [rng.choice([0, 0, 1, 1, 2, 2, 3, 3, 4, L + 1]) for _ in range(n)]
    cand = np.array([rng.random() < 0.85 for _ in range(n)])
    return W, a, c, cand, L


def _espiar(monkeypatch):
    cuenta = {"n": 0}

    def espia(W, a, R):
        cuenta["n"] += 1
        return ganancias_todas(W, a, R)

    monkeypatch.setattr(sel, "ganancias_todas", espia)
    return cuenta


def _todos(n):
    return np.ones(n, dtype=bool)


# ------------------------------------------------------------------ (1)-(4) instancias del informe
def test_1_ce_va_h5_instancia_pequena():
    W = np.eye(3)
    W[0, 1] = W[1, 0] = 1.0
    a, c = np.array([5.0, 4.0, 3.0]), [0, 0, 1]
    r = sel.voraz(W, a, c, _todos(3), 3, 10, "razon")
    assert r.S == [0, 2] and r.f == 12.0 == optimo_bruto(W, a, c, 3, 10)
    assert math.isinf(r.pasos[0].puntaje) and r.pasos[1].puntaje == 3.0        # costo 0: puntaje registrado inf
    assert r.pasos[1].evaluados == [(1, 0.0), (2, 3.0)]                        # lista todo fact, tambien el inutil


def test_2_ce_va_h5_N15_mejor_de_tres_recupera_la_garantia():
    W = np.eye(15)
    W[1, 2] = W[2, 1] = 1.0
    a = np.array([2.0] + [1.0] * 14)
    c = [12, 0, 0] + [1] * 12
    kmax, Lmax = sel.limites("costo", 1, 12, 15)
    r = sel.voraz(W, a, c, _todos(15), kmax, Lmax, "razon")
    assert r.S == [1] + list(range(3, 15)) and r.f == 14.0
    opt = optimo_bruto(W, a, c, 15, 12)
    assert opt == 14.0
    res = sel.seleccionar(W, a, c, _todos(15), 1, 12, "costo")
    assert res.mejor.f == 14.0 and res.mejor.heuristica == "voraz_razon"
    por_h = {x.heuristica: x for x in res.alternativas}
    assert por_h["voraz_ganancia"].S == [0, 1] and por_h["voraz_ganancia"].f == 4.0
    assert por_h["singleton"].S == [0] and por_h["singleton"].f == 2.0
    assert 4.0 < 0.5 * E1 * opt                             # lo que devolvia la regla anterior violaba la cota


def test_3_ce_va_razon():
    W, a, c = np.eye(2), np.array([2.0, 10.0]), [1, 10]
    r = sel.voraz(W, a, c, _todos(2), 2, 10, "razon")
    s = sel.mejor_singleton(W, a, c, _todos(2), 2, 10)
    assert r.S == [0] and r.f == 2.0 and s.S == [1] and s.f == 10.0 == optimo_bruto(W, a, c, 2, 10)


def test_4_ce_va_ganancia():
    W, a, c = np.eye(11), np.array([2.0] + [1.0] * 10), [10] + [1] * 10
    assert sel.voraz(W, a, c, _todos(11), 11, 10, "ganancia").f == 2.0
    assert sel.voraz(W, a, c, _todos(11), 11, 10, "razon").f == 10.0 == optimo_bruto(W, a, c, 11, 10)


# ------------------------------------------------------------------ (5) modo ambos
@pytest.mark.parametrize("k,f_esp,opt_esp", [(2, 4.5, 8), (3, 6.5, 18), (4, 8.5, 32), (5, 10.5, 50), (6, 12.5, 72)])
def test_5_ce_va_ambos_familia(k, f_esp, opt_esp):
    N, L = 2 * k + 1, k * (k + 1)
    W = np.eye(N)
    a = np.array([2 * k + 0.5] + [2.0] * k + [2.0 * k] * k)
    c = [L] + [1] * k + [k + 1] * k
    res = sel.seleccionar(W, a, c, _todos(N), k, L, "ambos")
    por_h = {x.heuristica: x for x in res.alternativas}
    assert por_h["voraz_ganancia"].S == [0]
    assert por_h["voraz_razon"].S == list(range(1, k + 1)) and por_h["voraz_razon"].f == 2 * k
    assert res.mejor.f == f_esp
    assert optimo_bruto(W, a, c, k, L) == opt_esp
    assert Fraction(f_esp) / opt_esp == Fraction(4 * k + 1, 4 * k * k)
    if k == 4:                                              # misma instancia en modo costo: 32 = OPT
        assert sel.seleccionar(W, a, c, _todos(N), k, L, "costo").mejor.f == 32.0 == optimo_bruto(W, a, c, N, L)


@pytest.mark.parametrize("familia", ["diadica", "real"])
def test_5_prop_va_unok_f_al_menos_OPT_sobre_k(familia):
    rng = random.Random(20261201)
    for _ in range(150):
        W, a, c, cand, L = _aleatoria(rng, familia)
        k = rng.randint(1, len(c))
        res = sel.seleccionar(W, a, c, cand, k, L, "ambos")
        for x in res.alternativas:
            assert len(x.S) <= k and sum(c[i] for i in x.S) <= L and all(cand[i] for i in x.S)
        opt = _optimo(W, a, c, cand, k, L)
        assert opt + 1e-9 >= res.mejor.f >= opt / k - 1e-9, (W.tolist(), a.tolist(), c, k, L)


# ------------------------------------------------------------------ (6) propiedades en modo costo
@pytest.mark.parametrize("familia", ["diadica", "real"])
def test_6_teo_va_garantia_prop_correcto_lem_prefijo_cor_dos(familia):
    rng = random.Random(20261202)
    visto = {"cabe_entera": 0, "no_cabe": 0, "cero_inutil": 0, "saltos": 0}
    peor = 1.0
    for _ in range(500):
        W, a, c, cand, L = _aleatoria(rng, familia)
        n = len(c)
        ctx = (W.tolist(), a.tolist(), c, cand.tolist(), L)
        kmax, Lmax = sel.limites("costo", 1, L, int(cand.sum()))
        rz = sel.voraz(W, a, c, cand, kmax, Lmax, "razon")
        rg = sel.voraz(W, a, c, cand, kmax, Lmax, "ganancia")
        si = sel.mejor_singleton(W, a, c, cand, kmax, Lmax)
        opt = _optimo(W, a, c, cand, kmax, L)
        assert rz.f == pytest.approx(f_naive(W, a, rz.S), abs=1e-9)
        assert sum(c[i] for i in rz.S) <= L and all(cand[i] for i in rz.S) and len(set(rz.S)) == len(rz.S)
        assert rz.f + si.f >= E1 * opt - 1e-9, ctx                              # teo (a)
        assert max(rz.f, si.f) >= 0.5 * E1 * opt - 1e-9, ctx                    # teo (b)
        assert sel.seleccionar(W, a, c, cand, 1, L, "costo").mejor.f >= 0.5 * E1 * opt - 1e-9, ctx
        assert rg.f >= si.f, ctx                                                # cor:va-dos
        if opt > 0:
            peor = min(peor, max(rz.f, si.f) / opt)
        R = np.ones(W.shape[1])                                                 # prop:va-correcto: F_L(S) vacio
        for i in rz.S:
            R = R * (1.0 - W[i])
        gan = W @ (a * R)
        costo = sum(c[i] for i in rz.S)
        for i in range(n):
            if cand[i] and i not in rz.S and costo + c[i] <= L:
                assert gan[i] <= 0, (i, ctx)
                visto["cero_inutil"] += c[i] == 0
        assert rz.S == _corrida(W, a, c, cand, L, kmax, cabe=True), ctx         # cada eleccion = max pi de F_L
        G = _corrida(W, a, c, cand, L, n, cabe=False)                           # corrida de referencia
        ell = max(i for i in range(len(G) + 1) if sum(c[g] for g in G[:i]) <= L)
        assert rz.S[:ell] == G[:ell], ctx                                       # lem:va-prefijo
        assert set(G[:ell]) <= set(rz.S)
        if ell == len(G):
            visto["cabe_entera"] += 1
            assert rz.S == G and rz.f == pytest.approx(opt, abs=1e-9), ctx      # teo (c)
        else:
            visto["no_cabe"] += 1
            visto["saltos"] += len(rz.S) > ell
    print(f"\n[VARIANTE A] familia={familia}: razon minima mejor-de-dos {peor:.6f}; {visto}")
    assert min(visto.values()) > 10, visto                                      # todos los casos se ejercitan


# ------------------------------------------------------------------ (7) conteos de I
def test_7_prop_va_costo_conteos_de_I(monkeypatch):
    cuenta = _espiar(monkeypatch)
    rng = random.Random(20261203)

    def iteraciones(W, a, c, L):
        n = len(c)
        kmax, Lmax = sel.limites("costo", 1, L, n)
        cuenta["n"] = 0
        r = sel.voraz(W, a, c, _todos(n), kmax, Lmax, "razon")
        assert len(r.S) <= cuenta["n"] <= len(r.S) + 1
        return cuenta["n"]

    for n in range(1, 10):
        W = simetrica(rng, n)                              # 0 < w < 1 fuera de la diagonal
        a = np.array([rng.uniform(0.5, 9.0) for _ in range(n)])
        for L in range(0, 13):
            if L >= 1:
                assert iteraciones(W, a, [1] * n, L) == min(n, L + 1)
            assert iteraciones(W, a, [0] * n, L) == n
            assert iteraciones(W, a, [L + 1] * n, L) == 1
            for z in range(0, n + 1):
                c = [0] * z + [rng.randint(1, 4) for _ in range(n - z)]
                rng.shuffle(c)
                assert iteraciones(W, a, c, L) <= min(n, z + L + 1), (n, L, c)


# ------------------------------------------------------------------ (8) enumeracion parcial (no implementada)
def _pasos_completar(W, a, Y):
    """Pasos del voraz por razon que completa la semilla Y con c = 1 y L >= N (todo cabe). Solo cuenta. T=O(N^2 M)."""
    n = W.shape[0]
    en = np.zeros(n, dtype=bool)
    en[list(Y)] = True
    R = np.prod(1.0 - W[list(Y)], axis=0)
    pasos = 0
    while en.sum() < n:
        pasos += 1
        masc = np.where(en, -np.inf, W @ (a * R))
        i = int(np.argmax(masc))
        if masc[i] <= 0:
            break
        en[i] = True
        R = R * (1.0 - W[i])
    return pasos


def test_8_prop_va_enum_conteo():
    assert math.comb(15, 3) == 455
    assert sum(15 - 3 for _ in itertools.combinations(range(15), 3)) == 5460 == 4 * math.comb(15, 4)
    assert 5460 * 15 * 15 == 1_228_500
    rng = random.Random(20261204)
    for n in (6, 9, 15):                                   # testigo de prop:va-enum, ejecutado
        W, a = simetrica(rng, n), np.array([rng.uniform(0.5, 9.0) for _ in range(n)])
        total = sum(_pasos_completar(W, a, Y) for Y in itertools.combinations(range(n), 3))
        assert total == math.comb(n, 3) * (n - 3) == 4 * math.comb(n, 4)
        assert total >= Fraction(5, 108) * n ** 4


# ------------------------------------------------------------------ (9) obs:va-representacion
def test_9_obs_va_representacion_como_cobertura_con_pesos():
    rng = random.Random(20261205)
    for _ in range(40):
        n, m = rng.randint(1, 6), rng.randint(1, 4)
        W = [[Fraction(rng.randint(0, 5), 5) for _ in range(m)] for _ in range(n)]
        a = [Fraction(rng.randint(0, 6)) for _ in range(m)]
        Ys = [frozenset(Y) for Y in todos_subconjuntos(n)]
        p = {}
        for j in range(m):
            for Y in Ys:
                v = a[j]
                for i in range(n):
                    v *= W[i][j] if i in Y else 1 - W[i][j]
                p[j, Y] = v
                assert v >= 0
            assert sum(p[j, Y] for Y in Ys) == a[j]
        Wf, af = np.array(W, dtype=float), np.array(a, dtype=float)
        for S in Ys:
            cubierto = sum((v for (j, Y), v in p.items() if Y & S), Fraction(0))
            exacta = sum((a[j] * (1 - math.prod((1 - W[i][j] for i in S), start=Fraction(1))) for j in range(m)),
                         Fraction(0))
            assert cubierto == exacta
            assert f_directa(Wf, af, sorted(S)) == pytest.approx(float(cubierto), abs=1e-9)

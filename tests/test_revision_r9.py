"""Pruebas de las afirmaciones nuevas que anadio la revision adversarial R9 al informe (secciones 02, 03, 06, 07, 08).

Cada prueba cita en un comentario ``# etiqueta: ...`` la etiqueta LaTeX que comprueba. Las instancias y los valores
se toman de los .tex TAL COMO estan escritos. Las formulas del texto (psi, psi', water-filling, ...) se implementan
aqui de forma INDEPENDIENTE del codigo de produccion. Las pruebas no corrigen nada: si texto y codigo discrepan,
la prueba queda con ``xfail(strict=True)`` y el motivo cita archivo:linea.

Tiempo: la suite de este archivo debe quedar por debajo de ~20 s (semillas fijas en todo).
"""
from __future__ import annotations

import heapq
import itertools
import math
import random
from fractions import Fraction
from types import SimpleNamespace

import numpy as np
import pytest

from ada_g2 import allocate, exact, rounds
from ada_g2 import select as sel
from ada_g2.generator import generar
from ada_g2.io import Instancia, desde_dict
from ada_g2.model import f_directa

from helpers import f_naive, optimo_bruto

TOL = 1e-9


# =====================================================================================================
# 03 -- obs:nwf-hipotesis : que pasa si falla (H1) y (H2) en la cota 1-1/e
# =====================================================================================================
def _greedy_conjunto(f, N, k):
    """Voraz generico sobre una funcion de conjunto f (frozenset -> float): k pasos de maxima ganancia marginal,
    desempate por menor indice (cualquier desempate vale para el teorema). Devuelve (S, f(S))."""
    S: list = []
    for _ in range(k):
        mejor, gm = None, -math.inf
        for i in range(N):
            if i in S:
                continue
            g = f(frozenset(S + [i])) - f(frozenset(S))
            if g > gm + 1e-15:
                mejor, gm = i, g
        S.append(mejor)
    return S, f(frozenset(S))


def _optimo_conjunto(f, N, k):
    return max(f(frozenset(c)) for r in range(k + 1) for c in itertools.combinations(range(N), r))


def _beta(k):
    return 1.0 - (1.0 - 1.0 / k) ** k


# Contraejemplo de 03 (el que sigue a la observacion): U={1..6}, S1={1,2,3,4}, S2={1,2,5}, S3={3,4,6}, k=2
_CONJ_CE = [{1, 2, 3, 4}, {1, 2, 5}, {3, 4, 6}]


def _cob(A):
    return float(len(set().union(*[_CONJ_CE[i] for i in A]))) if A else 0.0


def test_h1_constante_negativa_rompe_la_cota():
    # obs:nwf-hipotesis (H1): f' = cobertura - 6; el voraz obtiene 5-6=-1, el optimo es 6-6=0, y -1 < beta_2 * 0.
    fp = lambda A: _cob(A) - 6.0
    S, val = _greedy_conjunto(fp, 3, 2)
    assert S == [0, 1]                        # S1 y luego S2 (empate con S3, menor indice)
    assert val == -1.0
    opt = _optimo_conjunto(fp, 3, 2)
    assert opt == 0.0
    assert _beta(2) == 0.75 and val < _beta(2) * opt
    # f' sigue siendo monotona y submodular (restar una constante no cambia las ganancias marginales)
    assert _es_monotona(fp, 3) and _es_submodular(fp, 3)
    assert fp(frozenset()) == -6.0
    # el voraz de produccion hace las mismas elecciones sobre la cobertura (W 0/1)
    W = np.zeros((3, 6))
    for i, s in enumerate(_CONJ_CE):
        for e in s:
            W[i, e - 1] = 1.0
    r = sel.voraz(W, np.ones(6), [1, 1, 1], np.ones(3, dtype=bool), 2, float("inf"), "ganancia")
    assert r.S == [0, 1] and r.f == 5.0


def test_h1_constante_positiva_la_cota_vale_y_formula_general():
    # obs:nwf-hipotesis (H1): f(S_k) >= beta_k OPT + (1-beta_k) c ; si c>0, f(S_k) >= beta_k OPT.
    rng = random.Random(9001)
    for _ in range(300):
        N = rng.randint(3, 7)
        m = rng.randint(3, 9)
        conj = [set(j for j in range(m) if rng.random() < 0.4) for _ in range(N)]
        k = rng.randint(1, min(N, 4))
        for c in (-6.0, -1.0, 0.0, 0.5, 3.0):
            f = lambda A, c=c: float(len(set().union(*[conj[i] for i in A]))) + c if A else c
            S, val = _greedy_conjunto(f, N, k)
            opt = _optimo_conjunto(f, N, k)
            b = _beta(k)
            assert val >= b * opt + (1 - b) * c - TOL
            if c > 0:
                assert val >= b * opt - TOL
    # el caso concreto de 03 con c>0: f+c cumple la cota
    for c in (1.0, 6.0):
        fp = lambda A, c=c: _cob(A) + c
        S, val = _greedy_conjunto(fp, 3, 2)
        assert val >= _beta(2) * _optimo_conjunto(fp, 3, 2)


def _es_monotona(f, N):
    for r in range(N + 1):
        for T in itertools.combinations(range(N), r):
            for i in range(N):
                if i not in T and f(frozenset(T + (i,))) < f(frozenset(T)) - 1e-12:
                    return False
    return True


def _es_submodular(f, N):
    # equivalente local: Delta(i|S) >= Delta(i|S u {j}) para todo S y todo i != j fuera de S
    for r in range(N + 1):
        for S in itertools.combinations(range(N), r):
            fs = f(frozenset(S))
            resto = [x for x in range(N) if x not in S]
            for i in resto:
                for j in resto:
                    if i == j:
                        continue
                    Sj = frozenset(S + (j,))
                    if f(frozenset(S + (i,))) - fs < f(Sj | {i}) - f(Sj) - 1e-12:
                        return False
    return True


@pytest.mark.parametrize("k", [2, 3, 4, 5, 6])
def test_h2_sin_monotonia_la_cota_falla(k):
    # obs:nwf-hipotesis (H2): f(S)=|S| si 1 no esta en S, 1+eps si esta. N=k+1, eps=0.1.
    N, eps = k + 1, 0.1
    f = lambda A: float(len(A)) if 0 not in A else 1.0 + eps
    assert f(frozenset()) == 0.0
    assert _es_submodular(f, N)
    assert not _es_monotona(f, N)
    assert f(frozenset({0, 1, 2})) < f(frozenset({1, 2}))          # 1+eps < 2: el testigo del texto
    S, val = _greedy_conjunto(f, N, k)
    assert S[0] == 0 and val == pytest.approx(1 + eps)
    opt = _optimo_conjunto(f, N, k)
    assert opt == k
    razon = val / opt
    assert razon == pytest.approx((1 + eps) / k)
    assert razon < 0.625 < 1 - 1 / math.e <= _beta(k)


# =====================================================================================================
# 02 -- prop:refuerzo-json : psi y psi' implementadas desde el texto, de forma independiente
# =====================================================================================================
def _origen_responde(sets, k, t):
    """CobMax-Dec por fuerza bruta: existe I con |I|<=k y |union|>=t."""
    n = len(sets)
    for r in range(0, min(k, n) + 1):
        for I in itertools.combinations(range(n), r):
            cob = len(set().union(*[sets[i] for i in I])) if I else 0
            if cob >= t:
                return True
    return False


def _psi(sets, m, k, t):
    """psi de prop:refuerzo. Devuelve (W, a, k', t') con numpy/Fraction -> aqui floats exactos 0/1 y Fractions en a, t.
    Casos triviales: Y0' (I_2, a=(1,1), k=1, t=0) y N0' (t=3)."""
    n = len(sets)
    Y0 = ("trivial", True)
    N0 = ("trivial", False)
    if t <= 0:
        return Y0
    if k == 0 or t > m:
        return N0
    union = set().union(*sets) if sets else set()
    if k >= n:
        return Y0 if len(union) >= t else N0
    # limpieza
    mp = len(union)
    if t > mp:
        return N0
    elem = {e: j for j, e in enumerate(sorted(union))}
    N = n + mp
    W = np.eye(N)
    for i, s in enumerate(sets):
        for e in s:
            W[i, n + elem[e]] = W[n + elem[e], i] = 1.0
    a = [Fraction(1, n + 1)] * n + [Fraction(1)] * mp
    return ("general", W, a, k, Fraction(t), n)


def _psi_prima(sets, m, k, t):
    r = _psi(sets, m, k, t)
    if r[0] == "trivial":
        W = np.eye(2)
        W[0, 1] = W[1, 0] = 0.5
        return ("trivial2", W, [Fraction(1), Fraction(1)], 1, Fraction(0 if r[1] else 3))
    _, W, a, kk, tt, n = r
    N = W.shape[0]
    delta = Fraction(1, 4 * N * N * (n + 1))
    Wp = np.empty((N, N), dtype=object)
    for u in range(N):
        for v in range(N):
            if u == v:
                Wp[u, v] = Fraction(1)
            else:
                Wp[u, v] = (1 - delta) if W[u, v] == 1.0 else delta
    return ("general2", Wp, a, kk, tt - Fraction(1, 2 * (n + 1)), n, W, delta)


def _f_todos(W, a):
    """f(A) para todos los subconjuntos A (mascara de bits), por duplicacion de la tabla de productos.
    Trabaja con floats; devuelve (f, tamanos)."""
    Wf = np.array(W, dtype=float)
    af = np.array([float(x) for x in a])
    N = Wf.shape[0]
    P = np.ones((1, N))
    for i in range(N):
        P = np.concatenate([P, P * (1.0 - Wf[i])], axis=0)         # el bit i de la mascara <-> vertice i
    f = (1.0 - P) @ af
    tam = np.array([bin(m).count("1") for m in range(1 << N)])
    return f, tam


def _responde(W, a, k, t):
    f, tam = _f_todos(W, a)
    return bool(np.any((tam <= k) & (f >= float(t) - 1e-9)))


def _verificar_psi(sets, m, k, t):
    esperado = _origen_responde(sets, k, t)
    r, rp = _psi(sets, m, k, t), _psi_prima(sets, m, k, t)
    # --- psi: subfamilia 0/1 simetrica con diagonal 1
    if r[0] == "trivial":
        W0, a0, k0, t0 = np.eye(2), [1, 1], 1, 0 if r[1] else 3
        assert _responde(W0, a0, k0, t0) == r[1] == esperado
    else:
        _, W, a, kk, tt, n = r
        assert np.array_equal(W, W.T) and np.all(np.diag(W) == 1) and set(np.unique(W)) <= {0.0, 1.0}
        assert 1 <= kk < n < W.shape[0] and all(x > 0 for x in a) and tt.denominator == 1
        assert _responde(W, a, kk, tt) == esperado
    # --- psi': grafo completo con pesos en (0,1)
    if rp[0] == "trivial2":
        _, Wp, ap, kp, tp = rp
        assert Wp[0, 1] == Wp[1, 0] == 0.5 and np.all(np.diag(Wp) == 1)
        assert _responde(Wp, ap, kp, tp) == esperado
        return
    _, Wp, ap, kp, tp, n, W, delta = rp
    N = Wp.shape[0]
    off = ~np.eye(N, dtype=bool)
    assert all(0 < Wp[u, v] < 1 for u in range(N) for v in range(N) if u != v)           # pesos fuera de la diagonal
    assert all(Wp[u, v] == Wp[v, u] for u in range(N) for v in range(N))                 # simetrica
    assert all(Wp[u, u] == 1 for u in range(N))                                          # diagonal 1
    assert all(x > 0 for x in ap) and 1 <= kp < N and delta < Fraction(1, 2)
    f, tam = _f_todos(W, ap)
    fp, _ = _f_todos(Wp, ap)
    assert float(np.max(np.abs(f - fp))) <= 1.0 / (4 * (n + 1)) + 1e-12                  # |f - f'| <= 1/(4(n+1))
    assert _responde(Wp, ap, kp, tp) == esperado                                          # misma respuesta que el origen
    return True


def test_refuerzo_json_exhaustivo_n_m_hasta_3():
    # prop:refuerzo-json : exhaustivo con n, m <= 3 (familias sin repetir orden de conjuntos), todo k y t
    cuenta = 0
    for m in range(0, 4):
        subs = [frozenset(c) for r in range(m + 1) for c in itertools.combinations(range(m), r)]
        for n in range(0, 4):
            for fam in itertools.combinations_with_replacement(subs, n):
                for k in range(0, n + 2):
                    for t in range(-1, m + 2):
                        _verificar_psi(list(fam), m, k, t)
                        cuenta += 1
    assert cuenta > 1500


def test_refuerzo_json_aleatorio_mayor():
    # prop:refuerzo-json : 250 instancias aleatorias con n, m <= 5 (N hasta 10)
    rng = random.Random(20261201)
    nontriv = 0
    for _ in range(250):
        n, m = rng.randint(2, 5), rng.randint(2, 5)
        sets = [frozenset(j for j in range(m) if rng.random() < rng.choice([0.3, 0.5, 0.7])) for _ in range(n)]
        k = rng.randint(1, n - 1)
        t = rng.randint(1, m)
        nontriv += _psi(sets, m, k, t)[0] == "general"
        _verificar_psi(sets, m, k, t)
    assert nontriv > 40          # que la prueba si ejercite el caso general y no solo los triviales


def test_refuerzo_json_los_casos_negativos_estrictos():
    # obs:piezasrefuerzo / prop:refuerzo-json (paso 0): N0'' es negativa y Y0'' positiva con w12=1/2
    Wp = np.eye(2)
    Wp[0, 1] = Wp[1, 0] = 0.5
    f, _ = _f_todos(Wp, [1, 1])
    assert float(f.max()) <= 2 < 3 and f[0] == 0.0
    # la instancia de la limpieza: S1=S2=S3={1}, k=2, t=2 es negativa en el origen y en psi' (m'=1<t)
    assert _origen_responde([frozenset({0})] * 3, 2, 2) is False
    assert _psi([frozenset({0})] * 3, 2, 2, 2) == ("trivial", False)


# =====================================================================================================
# 03 -- obs:waterfilling : x(lambda) del texto contra un optimo numerico del problema continuo
# =====================================================================================================
def _x_lambda(a, r, lam):
    """x_i(lambda) = min{r_i, max{0, a_i/lambda - 1}} (formula del texto)."""
    return [min(ri, max(0.0, ai / lam - 1.0)) for ai, ri in zip(a, r)]


def _waterfilling(a, r, B):
    """Si sum r <= B el optimo es r; si no, biseccion sobre lambda en [min a_i/(1+r_i), max a_i] con X(lambda)=B."""
    if sum(r) <= B:
        return [float(x) for x in r], None
    lo, hi = min(ai / (1 + ri) for ai, ri in zip(a, r)), max(a)
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if sum(_x_lambda(a, r, mid)) > B:
            lo = mid
        else:
            hi = mid
    lam = 0.5 * (lo + hi)
    return _x_lambda(a, r, lam), lam


def _U(a, x):
    return sum(ai * math.log1p(xi) for ai, xi in zip(a, x))


def test_waterfilling_contra_optimo_numerico_y_contra_dp():
    # obs:waterfilling : mismo valor que un optimo numerico (scipy SLSQP) y U_continua >= optimo discreto (DP)
    from scipy.optimize import minimize

    rng = random.Random(777)
    comparadas = 0
    for _ in range(120):
        n = rng.randint(1, 5)
        a = [round(rng.uniform(0.5, 6.0), 2) for _ in range(n)]
        r = [rng.randint(0, 8) for _ in range(n)]
        B = rng.randint(0, 14)
        x, lam = _waterfilling(a, r, B)
        # factibilidad del x(lambda)
        assert all(-1e-12 <= xi <= ri + 1e-12 for xi, ri in zip(x, r)) and sum(x) <= B + 1e-9
        if lam is not None:
            assert sum(x) == pytest.approx(B, abs=1e-8)              # X(lambda*) = B
        u_texto = _U(a, x)
        # optimo numerico independiente
        x0 = np.array([min(ri, B / n) for ri in r], dtype=float)
        res = minimize(lambda y: -_U(a, y), x0, method="SLSQP", bounds=[(0, ri) for ri in r],
                       constraints=[{"type": "ineq", "fun": lambda y: B - np.sum(y)}],
                       options={"ftol": 1e-13, "maxiter": 500})
        if res.success:
            comparadas += 1
            assert u_texto >= -res.fun - 1e-7                         # el texto nunca queda por debajo
            assert u_texto == pytest.approx(-res.fun, abs=1e-6)       # mismo valor
        # U_continua >= optimo discreto (DP exacta)
        dp, _ = exact.dp_reparto(a, r, B)
        assert u_texto >= dp - 1e-9
    assert comparadas > 100


def test_waterfilling_rejilla_fina_dos_nodos():
    # obs:waterfilling : con N=2 el optimo continuo se busca en una rejilla fina del reparto x1 + x2 = min(B, r1 + r2)
    rng = random.Random(4242)
    for _ in range(30):
        a = [round(rng.uniform(0.5, 5.0), 2) for _ in range(2)]
        r = [rng.randint(1, 7) for _ in range(2)]
        B = rng.randint(1, 10)
        x, _ = _waterfilling(a, r, B)
        mejor = -math.inf
        rejilla = list(np.linspace(0.0, min(r[0], B), 4001)) + [min(max(B - r[1], 0.0), min(r[0], B))]   # + el quiebre
        for t in rejilla:
            y2 = min(r[1], B - t)
            if y2 >= 0:
                mejor = max(mejor, _U(a, [t, y2]))
        assert _U(a, x) >= mejor - 1e-9
        assert _U(a, x) == pytest.approx(mejor, abs=1e-5)


# =====================================================================================================
# 03 -- prop:casos-reparto (observacion final): topes = 1 y B >= |S|
# =====================================================================================================
class _Cmp(float):
    """float que cuenta comparaciones '<' (las que hace heapq entre tuplas (-g, i) con g distintos)."""
    n = 0

    def __lt__(self, o):
        _Cmp.n += 1
        return float.__lt__(self, o)

    def __neg__(self):
        return _Cmp(-float(self))


def _reparto_contado(monkeypatch, a, topes, B):
    llamadas = {"pop": 0, "replace": 0}

    def pop(h):
        llamadas["pop"] += 1
        return heapq.heappop(h)

    def rep(h, it):
        llamadas["replace"] += 1
        return heapq.heapreplace(h, it)

    monkeypatch.setattr(allocate, "heapq", SimpleNamespace(heappop=pop, heapreplace=rep, heapify=heapq.heapify))
    orig = allocate.ganancia_marginal
    monkeypatch.setattr(allocate, "ganancia_marginal", lambda ai, t: _Cmp(orig(ai, t)))
    _Cmp.n = 0
    r = allocate.asignar(a, topes, B)
    return r, llamadas, _Cmp.n


def test_asignar_topes_uno_solo_heappop_y_n_log_n(monkeypatch):
    # prop:casos-reparto (obs. 'por que hay que tratar los topes con cuidado'): r = 1, B >= |S| => J = |S|,
    # todas las extracciones son heappop y las comparaciones son Theta(|S| log |S|).
    rng = random.Random(31337)
    razones = []
    for n in list(range(2, 41)) + [64, 100, 129, 257, 500, 1000, 2000]:
        a = [rng.uniform(1.0, 100.0) for _ in range(n)]          # distintos con prob. 1: sin empates de clave
        for B in (n, n + 7, 10 ** 6):
            r, llam, cmp_ = _reparto_contado(monkeypatch, a, [1] * n, B)
            assert llam == {"pop": n, "replace": 0}
            assert r.unidades == n and r.x == [1] * n            # J = |S|
        razones.append((n, cmp_ / (n * math.log2(n))))
    # cota inferior y superior en el barrido: c1 n log n <= comparaciones <= c2 n log n
    assert min(q for _, q in razones) >= 0.4
    assert max(q for _, q in razones) <= 1.3
    # y la razon no se va a 0 ni a infinito al crecer n (Theta): para n >= 64 queda en una banda estrecha
    grandes = [q for n, q in razones if n >= 64]
    assert 0.95 <= min(grandes) <= max(grandes) <= 1.15


# =====================================================================================================
# 03 -- solucion completa: mejor caso del texto (modo k) y modelo G
# =====================================================================================================
def _corrida_con_I(monkeypatch, inst, modo, **kw):
    """ejecuta ``rounds.ejecutar`` registrando, por ronda, las llamadas a ganancias_todas (I_t)."""
    calls = {"n": 0}
    orig = sel.ganancias_todas

    def espia(W, a, R):
        calls["n"] += 1
        return orig(W, a, R)

    por_ronda: list = []
    orig_sel = rounds.seleccionar

    def envuelve(*args):
        antes = calls["n"]
        r = orig_sel(*args)
        por_ronda.append(calls["n"] - antes)
        return r

    monkeypatch.setattr(sel, "ganancias_todas", espia)
    monkeypatch.setattr(rounds, "seleccionar", envuelve)
    cor = rounds.ejecutar(inst, modo, certificar=False, **kw)
    return cor, por_ronda


def test_solucion_completa_mejor_caso_modo_k_pesos_uno(monkeypatch):
    # tab:casos / prop:casos-voraz 'mejor caso de la solucion completa': aristas de peso 1, R = 1, B grande, modo k
    #   => en cada ronda I_t = 2, |S_t| = 1, J_t <= 1; cuando ya no quedan candidatos, I_t = 1 y S_t = vacio.
    for n, T, k in [(4, 6, 3), (5, 3, 2), (6, 7, 4)]:
        d = generar(n=n, rondas=T, k=k, B=10 ** 6, seed=5)
        for e in d["grafo"]:
            e["peso_influencia"] = 1.0
        for nd in d["nodos"]:
            nd["presupuesto_total_nodo"] = 1
        inst = desde_dict(d, "mejor_caso")
        for pol in ("concentrado", "uniforme"):
            cor, I = _corrida_con_I(monkeypatch, inst, "k", politica=pol)
            for t, ronda in enumerate(cor.rondas):
                J = ronda.reparto.unidades
                if t < n:                                   # aun quedan candidatos
                    assert I[t] == 2 and len(ronda.S) == 1 and J <= 1, (n, T, k, pol, t)
                else:                                       # ya no quedan candidatos
                    assert I[t] == 1 and ronda.S == [] and J == 0, (n, T, k, pol, t)
            assert cor.ok


def test_modelo_G_I_igual_k_J_acotado_y_costo_independiente_de_B(monkeypatch):
    # tab:casos 'T_prom de la solucion completa': G con N >= T_r k => I_t = k (modo k), J_t <= 24 k, y el costo
    # (conteo de operaciones, no tiempo) no crece con B.
    for n, T, k in [(15, 3, 5), (20, 3, 5), (12, 4, 3), (18, 2, 9)]:
        assert n >= T * k
        for seed in range(1, 9):
            ops = {}
            for B in (200, 10 ** 4, 10 ** 6):
                inst = desde_dict(generar(n=n, rondas=T, k=k, B=B, seed=seed), "G")
                cor, I = _corrida_con_I(monkeypatch, inst, "k")
                J = [r.reparto.unidades for r in cor.rondas]
                assert I == [k] * T, (n, T, k, seed, B)
                if B >= 24 * k:
                    assert all(j <= 24 * k for j in J)
                ops[B] = (tuple(I), tuple(J), tuple(r.reparto.pasos_monticulo for r in cor.rondas))
            # para B >= 24 k las operaciones (llamadas de seleccion, unidades, pasos del monticulo) son identicas
            assert ops[10 ** 4] == ops[10 ** 6]
            if 200 >= 24 * k:
                assert ops[200] == ops[10 ** 6]
    # modo ambos (L por defecto): 1 <= I_t <= 2k+1
    inst = desde_dict(generar(n=15, rondas=3, k=5, B=10 ** 6, seed=3), "G")
    cor, I = _corrida_con_I(monkeypatch, inst, "ambos")
    assert all(1 <= i <= 2 * 5 + 1 for i in I)


# =====================================================================================================
# 03 -- nota de fidelidad: voraz con w = 1/2 y M != N; conteo de multiplicaciones
# =====================================================================================================
class _Contado(np.ndarray):
    """ndarray que cuenta las multiplicaciones elementales de ``multiply`` y de ``matmul`` (producto matriz-vector)."""
    mult = 0
    matmul = 0

    def __array_ufunc__(self, ufunc, metodo, *entradas, **kw):
        base = [np.asarray(x).view(np.ndarray) if isinstance(x, np.ndarray) else x for x in entradas]
        out = kw.get("out")
        if out is not None:
            kw["out"] = tuple(np.asarray(o).view(np.ndarray) for o in out)
        res = getattr(ufunc, metodo)(*base, **kw)
        if ufunc is np.multiply and metodo == "__call__":
            _Contado.mult += int(np.size(res))
        elif ufunc is np.matmul:
            a0 = base[0]
            _Contado.matmul += int(a0.shape[0] * a0.shape[1]) if a0.ndim == 2 else int(a0.shape[0])
        if out is not None:
            return out[0]
        return np.asarray(res).view(_Contado) if isinstance(res, np.ndarray) else res


def _cnt(x):
    return np.asarray(x, dtype=float).view(_Contado)


def _reset():
    _Contado.mult = 0
    _Contado.matmul = 0


@pytest.mark.parametrize("N,M", [(5, 8), (8, 5), (3, 7), (6, 1), (7, 7), (4, 2)])
def test_voraz_w_medio_rectangular_I_y_multiplicaciones(monkeypatch, N, M):
    # prop:casos-voraz (b): w = 1/2, algun a_j > 0, k < N, M != N admitido. Nota de fidelidad (03): k pasos completos
    # hacen kNM + 2kM multiplicaciones (kNM del matvec, M de formar a*R y M de actualizar R por paso).
    rng = random.Random(N * 100 + M)
    a = np.array([rng.uniform(0.5, 3.0) for _ in range(M)])
    W = np.full((N, M), 0.5)
    cand = np.ones(N, dtype=bool)
    c = [1] * N
    calls = {"n": 0}
    orig = sel.ganancias_todas
    monkeypatch.setattr(sel, "ganancias_todas",
                        lambda W_, a_, R_: (calls.__setitem__("n", calls["n"] + 1), orig(W_, a_, R_))[1])
    # --- modo k y modo ambos (L >= sum c): I = k, p = k, sin salida por break
    for k in range(1, N):
        for kmax, Lmax in ((k, float("inf")), (k, float(sum(c)))):
            for crit in ("ganancia", "razon"):
                calls["n"] = 0
                r = sel.voraz(W, a, c, cand, kmax, Lmax, crit)
                assert calls["n"] == k and len(r.S) == k
    # --- modo costo con c = 1: I = min(N, L+1)
    for L in range(0, N + 3):
        for crit in ("ganancia", "razon"):
            calls["n"] = 0
            r = sel.voraz(W, a, c, cand, N, float(L), crit)
            assert calls["n"] == min(N, L + 1), (L, crit)
            assert len(r.S) == min(N, L)
    # --- c = 0: todos caben siempre y I = N
    for crit in ("ganancia", "razon"):
        calls["n"] = 0
        r = sel.voraz(W, a, [0] * N, cand, N, 0.0, crit)
        assert calls["n"] == N and len(r.S) == N
    # --- multiplicaciones: k pasos completos del voraz por ganancia
    for k in range(1, N):
        _reset()
        r = sel.voraz(_cnt(W), _cnt(a), c, cand, k, float("inf"), "ganancia")
        assert len(r.S) == k
        assert _Contado.matmul == k * N * M
        assert _Contado.mult + _Contado.matmul == k * N * M + 2 * k * M


# =====================================================================================================
# 03 -- comprobacion por atajo de la fuerza bruta: lineas 7 y 13
# =====================================================================================================
class _NpProxy:
    """Sustituye ``exact.np``: devuelve arreglos contados en asarray/ones y delega el resto."""

    def __getattr__(self, nombre):
        return getattr(np, nombre)

    @staticmethod
    def asarray(x, dtype=None):
        return np.asarray(x, dtype=dtype).view(_Contado)

    @staticmethod
    def ones(n):
        return np.ones(n).view(_Contado)


@pytest.mark.parametrize("n,M,kmax", [(4, 3, 6), (5, 2, 5), (5, 4, 9), (3, 6, 4), (6, 3, 2), (6, 3, 3), (5, 5, 1)])
def test_fuerza_bruta_lineas_7_y_13(monkeypatch, n, M, kmax):
    # sec:fb 'Comprobacion por atajo': linea 7 (aR[j] = a[j] R[j]) se ejecuta A*M veces y la linea 13 (g y R')
    # (V-1)*M veces; si k_max > n ninguna visita tiene el cupo lleno, A = V: V*M y (V-1)*M.
    rng = random.Random(n * 17 + M)
    W = np.array([[rng.uniform(0.1, 0.9) for _ in range(M)] for _ in range(n)])
    a = [rng.uniform(1, 5) for _ in range(M)]
    c = [1] * n
    monkeypatch.setattr(exact, "np", _NpProxy())
    _reset()
    res = exact.fuerza_bruta(W.view(_Contado), a, c, list(range(n)), kmax, float("inf"))
    V = res.visitados
    assert V == sum(math.comb(n, r) for r in range(min(kmax, n) + 1))
    llenos = math.comb(n, kmax) if kmax <= n else 0          # visitas con el cupo lleno (V - A)
    A = V - llenos
    assert _Contado.matmul == (V - 1) * M                      # linea 13: acumular g (W[i] @ aR)
    # multiply = linea 7 (A*M) + R' de la linea 13 ((V-1)*M)
    assert _Contado.mult == A * M + (V - 1) * M
    if kmax > n:
        assert A == V and _Contado.mult - _Contado.matmul == V * M   # la linea 7 se ejecuta V*M veces: M mas que la 13


# =====================================================================================================
# 06 -- ce:va-ambos (k = 4) y contador P de prop:va-costo
# =====================================================================================================
def _ce_va_ambos(k):
    n = 2 * k + 1
    a = np.array([2 * k + 0.5] + [2.0] * k + [2.0 * k] * k)
    c = [k * (k + 1)] + [1] * k + [k + 1] * k
    return np.eye(n), a, c, k * (k + 1)


def test_ce_va_ambos_k4_modo_costo_l_p_f():
    # ce:va-ambos : k = 4 en modo costo: corrida de referencia con l = 7 y p = 9, f = 32 = OPT
    W, a, c, L = _ce_va_ambos(4)
    assert L == 20 and a.tolist() == [8.5, 2, 2, 2, 2, 8, 8, 8, 8] and c == [20, 1, 1, 1, 1, 5, 5, 5, 5]
    # corrida de referencia (def:va-referencia), independiente de select.py: razon gan/costo, empate -> menor indice,
    # sin la prueba de 'cabe', mientras queden candidatos con ganancia > 0
    G, costo_acum = [], [0]
    while True:
        util = [i for i in range(9) if i not in G and a[i] * W[i, i] > 0]
        if not util:
            break
        g = max(util, key=lambda i: (a[i] / c[i], -i))
        G.append(g)
        costo_acum.append(costo_acum[-1] + c[g])
    p = len(G)
    l = max(i for i in range(p + 1) if costo_acum[i] <= L)
    assert (l, p) == (7, 9)
    assert G == [1, 2, 3, 4, 5, 6, 7, 8, 0] and costo_acum[7] == 19 and costo_acum[8] == 24
    # voraz de produccion, modo costo
    cand = np.ones(9, dtype=bool)
    res = sel.seleccionar(W, a, c, cand, 4, L, "costo")
    assert res.mejor.f == pytest.approx(32.0)
    ex = exact.fuerza_bruta(W, a, c, list(range(9)), 9, L)
    assert ex.f == pytest.approx(32.0) and res.mejor.f == pytest.approx(ex.f)
    assert res.mejor.heuristica == "voraz_razon" and sorted(res.mejor.S) == [1, 2, 3, 4, 5, 6, 7]
    # el lema del prefijo: G_l esta contenido en la salida del voraz por razon
    assert set(G[:l]) <= set(res.mejor.S)


@pytest.mark.parametrize("k", [2, 3, 4, 5, 6])
def test_ce_va_ambos_familia_modo_ambos(k):
    # ce:va-ambos : en modo ambos el mejor de tres vale 2k + 1/2 y el optimo 2k^2 (fuerza bruta); razon (4k+1)/(4k^2)
    W, a, c, L = _ce_va_ambos(k)
    n = 2 * k + 1
    res = sel.seleccionar(W, a, c, np.ones(n, dtype=bool), k, L, "ambos")
    by = {r.heuristica: r for r in res.alternativas}
    assert by["voraz_ganancia"].S == [0] and by["voraz_razon"].S == list(range(1, k + 1))
    assert by["voraz_razon"].f == pytest.approx(2 * k) and by["singleton"].S == [0]
    assert res.mejor.f == pytest.approx(2 * k + 0.5)
    ex = exact.fuerza_bruta(W, a, c, list(range(n)), k, L)
    assert ex.f == pytest.approx(2 * k * k)
    assert res.mejor.f / ex.f == pytest.approx((4 * k + 1) / (4 * k * k))
    if k == 4:
        assert res.mejor.f / ex.f == pytest.approx(0.265625) and res.mejor.f / ex.f < 0.5 * (1 - 1 / math.e)
    # modo costo con la misma instancia (k irrelevante): la razon deja de fallar
    rc = sel.seleccionar(W, a, c, np.ones(n, dtype=bool), k, L, "costo")
    assert rc.mejor.f >= 0.5 * (1 - 1 / math.e) * optimo_bruto(W, a, c, n, L) - 1e-12


@pytest.mark.parametrize("N,M", [(6, 6), (7, 4), (4, 9)])
def test_contador_P_prop_va_costo_c_uno_w_medio(N, M):
    # prop:va-costo (c) : c = 1, w = 1/2 => P = sum_{t=1}^{m} (N - t + 1), m = min(N, L), P >= m N / 2, m >= min(N, L+1)/2
    rng = random.Random(N + 10 * M)
    a = np.array([rng.uniform(0.5, 3.0) for _ in range(M)])
    W = np.full((N, M), 0.5)
    cand = np.ones(N, dtype=bool)
    for L in range(1, N + 3):
        r = sel.voraz(W, a, [1] * N, cand, N, float(L), "razon")
        m = min(N, L)
        P = sum(len(p.evaluados) for p in r.pasos)
        assert len(r.S) == m
        assert P == sum(N - t + 1 for t in range(1, m + 1)) == m * N - m * (m - 1) // 2
        assert 2 * P >= m * N
        assert 2 * m >= min(N, L + 1)


# =====================================================================================================
# 07 -- cor:vb-rotacion : las 60 instancias de G con T_r = 6 y q = 0
# =====================================================================================================
def _instancia_G(dens, seed, T=6):
    return desde_dict(generar(n=15, rondas=T, k=5, B=30, densidad=dens, seed=seed), f"G_{T}_{dens}_{seed}")


def test_cor_vb_rotacion_60_instancias_G():
    # cor:vb-rotacion : (c) las hipotesis se cumplen en G con T_r = 6; (a)-(b) uniforme mantiene S y gasta exactamente
    # sum_{S_1} R_i, concentrado cambia de S en las 60; medias de unidades 87.50/88.43 (uniforme) y 176.93/175.07.
    medias = {}
    agot_c, agot_u = [], []
    for dens in (1.0, 0.3):
        uni, con, cambia = [], [], 0
        for seed in range(1, 31):
            inst = _instancia_G(dens, seed)
            cu = rounds.ejecutar(inst, "ambos", q=0.0, politica="uniforme", certificar=False)
            cc = rounds.ejecutar(inst, "ambos", q=0.0, politica="concentrado", certificar=False)
            S1 = cu.rondas[0].S
            assert S1 == cc.rondas[0].S                                      # misma seleccion en la ronda 1
            R6 = sum(math.ceil(inst.R[i] / 6) for i in S1)
            assert R6 <= 20 <= inst.B                                        # sum_{S_1} ceil(R_i/6) <= 20 <= B
            assert all(inst.R[i] >= 6 for i in S1) and len(S1) <= 5          # R_i >= T_r en S
            assert all(r.S == S1 for r in cu.rondas)                         # uniforme mantiene S
            assert sum(cu.gasto_total) == sum(inst.R[i] for i in S1)         # y gasta exactamente sum_{S_1} R_i
            if any(r.S != S1 for r in cc.rondas):                            # concentrado cambia de S
                cambia += 1
            uni.append(sum(cu.gasto_total))
            con.append(sum(cc.gasto_total))
            agot_c.append(sum(1 for i in range(15) if inst.R[i] > 0 and cc.gasto_total[i] == inst.R[i]))
            agot_u.append(sum(1 for i in range(15) if inst.R[i] > 0 and cu.gasto_total[i] == inst.R[i]))
        assert cambia == 30, (dens, cambia)
        medias[dens] = (sum(uni) / 30, sum(con) / 30)
    assert medias[1.0][0] == pytest.approx(87.50, abs=0.005) and medias[0.3][0] == pytest.approx(88.43, abs=0.005)
    assert medias[1.0][1] == pytest.approx(176.93, abs=0.005) and medias[0.3][1] == pytest.approx(175.07, abs=0.005)
    # 'Agota 8.4 nodos en promedio; uniforme, a lo sumo 5 (los de S)'
    assert round(sum(agot_c) / len(agot_c), 1) == 8.4 and max(agot_u) <= 5
    # 'al menos 89.43 y 86.63 unidades van a nodos fuera de S_1' (antes decia 86.64: resta de medias redondeadas)
    assert medias[1.0][1] - medias[1.0][0] == pytest.approx(89.43, abs=0.0051)
    assert medias[0.3][1] - medias[0.3][0] == pytest.approx(86.63, abs=0.005)


# =====================================================================================================
# 07 -- prop:vb-costo (d) : testigo del modo ambos
# =====================================================================================================
@pytest.mark.parametrize("modo", ["ambos", "k"])
def test_vb_costo_d_testigo(monkeypatch, modo):
    # prop:vb-costo (d): q = 0, concentrado, k < N, w_ij < 1 fuera de la diagonal, R_i > T_r B, L >= sum c
    #   => ambos: I_t = 2k+1, |S_t| = k, J_t = B (heap de k elementos en cada extraccion); modo k: I_t = k.
    for N, T, k, B in [(12, 3, 4, 10), (9, 2, 3, 7), (15, 4, 5, 12)]:
        for seed in (1, 2, 3):
            d = generar(n=N, rondas=T, k=k, B=B, seed=seed)
            for nd in d["nodos"]:
                nd["presupuesto_total_nodo"] = T * B + 1 + seed
            d["parametros"]["presupuesto_costos_participacion_por_ronda"] = sum(nd["costo_participacion"] for nd in d["nodos"])
            assert all(e["peso_influencia"] < 1 for e in d["grafo"])
            inst = desde_dict(d, "testigo_vb")
            cor, I = _corrida_con_I(monkeypatch, inst, modo, q=0.0, politica="concentrado")
            for t, r in enumerate(cor.rondas):
                assert I[t] == (2 * k + 1 if modo == "ambos" else k), (N, T, k, B, seed, t, modo)
                assert len(r.S) == k and r.reparto.unidades == B
                assert r.reparto.pasos_monticulo == k + B          # heapify de k + B operaciones, h = k siempre
                assert all(x < r.topes[i] for i, x in r.x.items())  # nadie llega a su tope
            if modo == "ambos":
                # el ganador es uno de los dos voraces (ambos con k nodos), no el nodo individual
                assert all(r.seleccion.mejor.heuristica != "singleton" for r in cor.rondas)


# =====================================================================================================
# 07 -- A1 : las fallas hacen subir o bajar I_t y J_t
# =====================================================================================================
def _inst_manual(a, R, W, k, B, T, c=None, L=10 ** 6):
    n = len(a)
    return Instancia(nombre="manual", ids=tuple(f"n{i + 1}" for i in range(n)), a=np.array(a, dtype=float), R=tuple(R),
                     c=tuple(c if c is not None else [1] * n), W=np.array(W, dtype=float), T=T, k=k, B=B, L=L,
                     n_aristas=0, avisos=())


def _semilla_con_fallas(n, q, fallan, tope=100000):
    """Primera semilla tal que en los n primeros sorteos (ronda 1) fallan exactamente los nodos de ``fallan``."""
    for s in range(tope):
        g = random.Random(s)
        sorteo = [g.random() for _ in range(n)]
        if all((sorteo[i] < q) == (i in fallan) for i in range(n)):
            return s
    raise AssertionError("sin semilla")


def test_A1_ce_vb_tension_falla_el_nodo_1():
    # ce:vb-tension (N=2, W=I, a=(2,1), R=(2,8), k=1, B=4, T=2) con concentrado: sin fallas J_1 = min(4, R_1) = 2;
    # si el nodo 1 falla en la ronda 1 se elige el nodo 2 y J_1 = min(4, R_2) = 4.
    inst = _inst_manual([2, 1], [2, 8], np.eye(2), k=1, B=4, T=2)
    sin = rounds.ejecutar(inst, "k", q=0.0, politica="concentrado", certificar=False)
    assert sin.rondas[0].S == [0] and sin.rondas[0].reparto.unidades == 2
    assert sin.rondas[1].S == [1] and sin.rondas[1].reparto.unidades == 4        # S_2 = {2} con 4 (texto del ce)
    q = 0.5
    seed = _semilla_con_fallas(2, q, fallan={0})
    con = rounds.ejecutar(inst, "k", q=q, seed=seed, politica="concentrado", certificar=False)
    r1 = con.rondas[0]
    assert r1.disponibles == [1] and r1.S == [1]
    assert r1.reparto.unidades == 4                                              # J_1 = 4 frente a 2
    assert sin.rondas[0].reparto.unidades == 2


def test_A1_modo_k_nodo_estrella_I_t_sube_si_falla(monkeypatch):
    # obs:vb-costo / A1: en el modo k, si un nodo con w = 1 hacia todos es elegido, el voraz para en la llamada
    # siguiente (I_t = 2); si ese nodo falla, el voraz puede necesitar hasta k llamadas.
    N, k = 5, 3
    W = np.eye(N)
    W[0, :] = 1.0
    W[:, 0] = 1.0                                                                 # nodo 0 = estrella (simetrica)
    inst = _inst_manual([5.0, 4.0, 3.0, 2.0, 1.0], [50] * N, W, k=k, B=10, T=1)
    cor0, I0 = _corrida_con_I(monkeypatch, inst, "k", q=0.0)
    assert I0 == [2] and cor0.rondas[0].S == [0]
    monkeypatch.undo()
    q = 0.3
    seed = _semilla_con_fallas(N, q, fallan={0})
    cor1, I1 = _corrida_con_I(monkeypatch, inst, "k", q=q, seed=seed)
    assert cor1.rondas[0].disponibles == [1, 2, 3, 4] and 0 not in cor1.rondas[0].S
    assert I1 == [k] and I1[0] > I0[0]                                            # I_t sube de 2 a k


# =====================================================================================================
# 08 -- vc:ce-K2 : los dos voraces fallan en K_2
# =====================================================================================================
def _Uco(a, x, B, gamma, ady):
    """U^co(x) = sum_i a_i ln(1+x_i) (1 - (gamma/B) sum_{j en N(i)} x_j), de la definicion."""
    return sum(ai * math.log1p(xi) * (1 - gamma / B * sum(x[j] for j in ady[i])) for i, (ai, xi) in enumerate(zip(a, x)))


def _enumera_repartos(r, B):
    for x in itertools.product(*[range(min(ri, B) + 1) for ri in r]):
        if sum(x) <= B:
            yield x


def test_vc_ce_K2():
    from ada_g2 import related as R
    from ada_g2 import related_exact as RE

    a, r, B, g = [10.0, 9.0], [1, 5], 5, 1.0
    ady, mady = [[1], [0]], [[False, True], [True, False]]
    ln2, ln3, ln5, ln6 = math.log(2), math.log(3), math.log(5), math.log(6)
    # --- optimo a mano (enumeracion independiente): tabla del texto
    tabla = {x: _Uco(a, x, B, g, ady) for x in _enumera_repartos(r, B)}
    assert len(tabla) == 11
    esperados = {0: 10 * ln2, 1: 15.2 * ln2, 2: 6 * ln2 + 7.2 * ln3, 3: 18.4 * ln2, 4: 2 * ln2 + 7.2 * ln5}
    for x2, v in esperados.items():
        assert tabla[(1, x2)] == pytest.approx(v, abs=1e-12)
    assert [round(tabla[(1, y)], 4) for y in range(5)] == [6.9315, 10.5358, 12.0689, 12.7539, 12.9742]
    opt = max(tabla.values())
    assert opt == pytest.approx(9 * ln6) and round(opt, 4) == 16.1258
    assert [x for x, v in tabla.items() if v > opt - 1e-12] == [(0, 5)]           # optimo unico x* = (0, 5)
    # --- heuristica
    res = R.heuristica_competencia(a, r, B, g, ady, mady)
    assert res.reparto_A.x == [1, 4] and res.xB == [1, 4]                          # x^A = x^B = (1, 4)
    assert res.u_xA == pytest.approx(2 * ln2 + 7.2 * ln5) and res.u_xB == pytest.approx(res.u_xA)
    # claves del voraz real: 10 ln2 y luego 5.2 ln2, 1.5331, 0.6850, 0.2203 (cuatro, todas positivas)
    claves = [p.ganancia for p in res.traza_B]
    assert [p.nodo for p in res.traza_B] == [0, 1, 1, 1, 1]
    assert claves[0] == pytest.approx(10 * ln2) and round(claves[0], 4) == 6.9315
    assert [round(x, 4) for x in claves[1:]] == [3.6044, 1.5331, 0.6850, 0.2203]
    assert claves[1] == pytest.approx(5.2 * ln2) and all(x > 0 for x in claves[1:])
    assert sum(claves) == pytest.approx(res.u_xB)                                  # suma de las cinco claves
    assert 0.6850 == pytest.approx(0.8 * 9 * math.log(4 / 3) - 2 * ln2, abs=1e-4)
    # movimientos desde (1,4) (calculados con U): quitar 1 -> +1.5107; quitar del 2 -> -0.2203; 1->2 -> +3.1516
    u0 = tabla[(1, 4)]
    assert tabla[(0, 4)] - u0 == pytest.approx(1.5107, abs=5e-5)
    assert tabla[(1, 3)] - u0 == pytest.approx(-0.2203, abs=5e-5)
    assert tabla[(0, 5)] - u0 == pytest.approx(3.1516, abs=5e-5)
    # movimientos de la busqueda local real: un solo movimiento (transferir 1 -> 2) desde cualquiera de los dos arranques
    assert [m.tipo for m in res.movs_A] == ["transferir"] == [m.tipo for m in res.movs_B]
    m = res.movs_A[0]
    assert (m.p, m.q) == (0, 1) and m.ganancia == pytest.approx(3.1516, abs=5e-5)
    assert res.x == [0, 5] and res.utilidad == pytest.approx(9 * ln6)              # x^H = (0, 5), U = 9 ln 6
    # OPT_0 y razon certificada como en el texto
    assert res.opt0 == pytest.approx(10 * ln2 + 9 * ln5) and round(res.opt0, 4) == 21.4164
    assert res.rho == pytest.approx(0.2)
    assert res.razon == pytest.approx(9 * ln6 / (10 * ln2 + 9 * ln5)) and round(res.razon, 4) == 0.7530
    assert res.rho <= res.razon
    assert u0 / opt == pytest.approx(0.8046, abs=5e-5)                             # razon real del voraz real
    # comprobacion del lema vc:lem-incr(c) para la transferencia: D_1 + A_2 + c (g_2(4) + g_1(0)) = 3.1516
    c = g / B
    D1 = -c * 10 * ln2 + c * 9 * ln5
    A2 = 0.8 * 9 * math.log(6 / 5) - c * 10 * ln2
    extra = c * (9 * math.log(6 / 5) + 10 * ln2)
    assert (round(D1, 4), round(A2, 4), round(extra, 4)) == (1.5107, -0.0736, 1.7145)
    assert D1 + A2 + extra == pytest.approx(3.1516, abs=5e-5)
    # enumeracion y DP de grafo completo coinciden con el optimo
    o_enum, x_enum, vis = RE.enumerar_competencia(a, r, B, g, ady)
    o_dp, x_dp = RE.dp_competencia_completo(a, r, B, g)
    assert o_enum == pytest.approx(9 * ln6) and o_dp == pytest.approx(9 * ln6) and x_enum == [0, 5] == x_dp
    assert vis == len(tabla)
    # el certificado de la ejecucion
    assert R.certificar_competencia(res, a, r, B, g, ady)["ok"]


# =====================================================================================================
# 08 -- vc:obs-tercer : U^co(x^C) >= OPT_0 / min(n, B), y el tercer arranque mejora la garantia
# =====================================================================================================
def _grafo_aleatorio(rng, n, p):
    ady = [[] for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p:
                ady[i].append(j)
                ady[j].append(i)
    return ady, [[j in ady[i] for j in range(n)] for i in range(n)]


def test_vc_obs_tercer_aleatorio():
    from ada_g2 import related as R

    rng = random.Random(808)
    estrictas = 0
    for _ in range(250):
        n = rng.randint(1, 5)
        a = [round(rng.uniform(0.5, 6.0), 2) for _ in range(n)]
        r = [rng.randint(0, 6) for _ in range(n)]
        B = rng.randint(1, 7)
        gamma = rng.choice([0.0, 0.3, 0.7, 1.0])
        ady, mady = _grafo_aleatorio(rng, n, rng.choice([0.0, 0.5, 1.0]))
        factibles = list(_enumera_repartos(r, B))
        opt0 = max(sum(ai * math.log1p(xi) for ai, xi in zip(a, x)) for x in factibles)
        optg = max(_Uco(a, x, B, gamma, ady) for x in factibles)
        z = [min(ri, B) for ri in r]
        ist = max(range(n), key=lambda i: (a[i] * math.log1p(z[i]), -i))
        xC = [0] * n
        xC[ist] = z[ist]
        uC = _Uco(a, xC, B, gamma, ady)
        assert uC == pytest.approx(a[ist] * math.log1p(z[ist]))                    # U^co(x^C) = u_{i*}(z_{i*})
        assert uC * min(n, B) >= opt0 - 1e-9                                        # U^co(x^C) >= OPT_0 / min(n, B)
        # H': busqueda local tambien desde x^C y mejor de las tres salidas
        yC, _ = R.busqueda_local(a, r, B, gamma, ady, mady, xC)
        res = R.heuristica_competencia(a, r, B, gamma, ady, mady)
        uHp = max(res.utilidad, _Uco(a, yC, B, gamma, ady))
        assert _Uco(a, yC, B, gamma, ady) >= uC - 1e-12                              # la busqueda local no baja U
        cota = max(1.0 - gamma * (B - 1) / B, 1.0 / min(n, B))
        assert uHp >= cota * opt0 - 1e-9
        assert cota * opt0 >= cota * optg - 1e-9 and optg <= opt0 + 1e-9
        assert uHp >= cota * optg - 1e-9 and uHp <= optg + 1e-9
        estrictas += (1.0 / min(n, B) > 1.0 - gamma * (B - 1) / B + 1e-12 and opt0 > 0)
    assert estrictas > 20          # la prueba ejercita el caso en que 1/min(n,B) supera a rho
    # texto: en el JSON (n = 5, B = 30) con gamma = 1, la garantia pasaria de rho = 1/30 a 1/5
    assert 1.0 - 1.0 * (30 - 1) / 30 == pytest.approx(1 / 30) and 1.0 / min(5, 30) == pytest.approx(1 / 5)


# =====================================================================================================
# 08 -- vc:obs-ajustada : rho es ajustada para x^A (con y sin delta)
# =====================================================================================================
def _ajustada(B, delta):
    n = 2 * B
    a = [1.0 + delta] * B + [1.0] * B
    ady = [[j for j in range(B) if j != i] if i < B else [] for i in range(n)]
    mady = [[j in ady[i] for j in range(n)] for i in range(n)]
    return a, [1] * n, ady, mady


@pytest.mark.parametrize("B", [1, 2, 3, 4, 5])
@pytest.mark.parametrize("gamma", [0.0, 0.5, 1.0])
@pytest.mark.parametrize("delta", [0.0, 0.01, 0.1])
def test_vc_obs_ajustada(B, gamma, delta):
    from ada_g2 import related as R
    from ada_g2 import related_exact as RE

    a, r, ady, mady = _ajustada(B, delta)
    rho = 1.0 - gamma * (B - 1) / B
    ln2 = math.log(2)
    xA = allocate.asignar(a, r, B).x
    assert xA == [1] * B + [0] * B                                                # una unidad a cada nodo del grafo completo
    uA = _Uco(a, xA, B, gamma, ady)
    assert uA == pytest.approx(rho * B * (1 + delta) * ln2)                       # U^co(x^A) = rho B (1+delta) ln2
    optg, _, _ = RE.enumerar_competencia(a, r, B, gamma, ady)
    assert optg >= B * ln2 - 1e-12                                               # dar las unidades a los aislados
    razon = uA / optg
    assert razon <= rho * (1 + delta) + 1e-12                                     # razon <= rho (1 + delta)
    if delta == 0.0:
        assert optg == pytest.approx(B * ln2) and razon == pytest.approx(rho)     # razon exactamente rho
        xB, _ = R.voraz_competencia(a, r, B, gamma, ady)
        assert _Uco(a, xB, B, gamma, ady) == pytest.approx(optg)                  # el voraz real es optimo aqui


def test_vc_obs_ajustada_ejemplo_del_texto():
    # vc:obs-ajustada con B = 3, gamma = 1, delta = 0.01: rho = 1/3 y la razon queda en (1/3, 1/3 (1 + delta)]
    from ada_g2 import related_exact as RE

    a, r, ady, _ = _ajustada(3, 0.01)
    optg, _, _ = RE.enumerar_competencia(a, r, 3, 1.0, ady)
    uA = _Uco(a, allocate.asignar(a, r, 3).x, 3, 1.0, ady)
    assert 1 / 3 - 1e-12 <= uA / optg <= (1 / 3) * 1.01 + 1e-12


# =====================================================================================================
# 08 -- vc:obs-docente : caso de la profesora con competencia, gamma = 0.5 (comando `relacionados`)
# =====================================================================================================
def test_vc_obs_docente_comando_relacionados(tmp_path):
    import json

    from ada_g2 import cli
    from helpers import CASO, RAIZ

    cod = cli.main(["relacionados", "--input", str(CASO), "--out", str(tmp_path), "--relacion", "competencia",
                    "--gamma", "0.5"])
    assert cod == 0
    res = list(tmp_path.rglob("resultado.json"))
    assert len(res) == 1
    d = json.loads(res[0].read_text(encoding="utf-8"))
    assert d["todo_cumple"] is True and len(d["rondas"]) == 3
    r1, r2, r3 = d["rondas"]
    assert r1["seleccion"] == ["N09", "N11", "N13", "N14", "N15"]
    assert r1["reparto"] == {"N09": 6, "N11": 3, "N13": 4, "N14": 6, "N15": 5}           # x^B = x^H = (6,3,4,6,5)
    assert list(r1["reparto_parte1"]["x"].values()) == [7, 5, 5, 7, 6]                    # x^A
    assert r1["reparto_parte1"]["U"] == pytest.approx(53.3567, abs=5e-5)                  # U^co(x^A)
    assert r1["gasto_ruido"] == 24                                                       # usa 24 de las 30 unidades
    assert r1["OPT_0"] == pytest.approx(88.5640, abs=5e-5)
    assert r1["U"] == pytest.approx(54.6281, abs=5e-5)
    assert r1["rho"] == pytest.approx(1 - 0.5 * 29 / 30) and round(r1["rho"], 4) == 0.5167
    assert round(r1["rho"] * r1["OPT_0"], 4) == 45.7580
    assert round(r1["razon_certificada"], 4) == 0.6168
    assert r3["OPT_0"] == pytest.approx(88.4413, abs=5e-5) and round(r3["razon_certificada"], 4) == 0.6177
    assert r2["seleccion"] == r3["seleccion"] == r1["seleccion"] and r2["reparto"] == r3["reparto"] == r1["reparto"]
    assert round(r2["U"], 4) == round(r3["U"], 4) == 54.6281
    # el archivo versionado que cita el texto dice lo mismo (informe = repo = resultados)
    ref = RAIZ / "results" / "variantes" / "variante_c_competencia_entrada_G2_red_15_nodos" / "resultado.json"
    dr = json.loads(ref.read_text(encoding="utf-8"))
    for t in range(3):
        for clave in ("seleccion", "reparto", "U", "OPT_0", "rho", "razon_certificada"):
            if isinstance(dr["rondas"][t][clave], float):
                assert dr["rondas"][t][clave] == pytest.approx(d["rondas"][t][clave], rel=1e-12), (t, clave)
            else:
                assert dr["rondas"][t][clave] == d["rondas"][t][clave], (t, clave)


def test_vc_obs_docente_cifras_internas():
    # vc:obs-docente : x^A, U^co(x^A), x^B, movimientos de la busqueda local, 302 792 repartos y DP de grafo completo
    from ada_g2 import related as R
    from ada_g2 import related_exact as RE
    from ada_g2.io import cargar
    from helpers import CASO

    inst = cargar(CASO)
    cor = R.ejecutar_relacionados(inst, "competencia", 0.5, "S", "ambos", 0.0, 20261105, "concentrado")
    t_ex = RE.comparar_exacto_relacionados(cor)
    assert t_ex >= 0 and cor.ok
    r1 = cor.rondas[0]
    det = r1.detalle
    assert [inst.ids[i] for i in r1.S] == ["N09", "N11", "N13", "N14", "N15"] and inst.B == 30
    assert all(len(v) == 4 for v in r1.ady)                  # G[S] = K_5
    assert det.reparto_A.x == [7, 5, 5, 7, 6]
    assert det.u_xA == pytest.approx(53.3567, abs=5e-5) and det.opt0 == pytest.approx(88.5640, abs=5e-5)
    assert det.xB == [6, 3, 4, 6, 5] and sum(det.xB) == 24
    assert det.u_xB == pytest.approx(54.6281, abs=5e-5)
    assert det.movs_B == []                                                              # la busqueda local no lo mueve
    assert [m.tipo for m in det.movs_A] == ["quitar"] * 6 and det.yA == det.xB            # seis 'quitar' desde x^A
    assert det.utilidad == pytest.approx(54.6281, abs=5e-5)
    ex = r1.exacto
    assert ex["enumeracion"]["repartos_factibles"] == 302792
    assert ex["enumeracion"]["OPT_gamma"] == pytest.approx(54.6281, abs=5e-5)
    assert ex["dp_completo"]["OPT_gamma"] == pytest.approx(54.6281, abs=5e-5)
    assert ex["razon_real"] == pytest.approx(1.0)
    assert det.rho == pytest.approx(0.5167, abs=5e-5) and det.rho * det.opt0 == pytest.approx(45.7580, abs=5e-5)
    assert det.rho * det.opt0 <= det.u_xA <= det.utilidad
    assert det.razon == pytest.approx(0.6168, abs=5e-5)
    # ronda 3
    r3 = cor.rondas[2]
    assert r3.detalle.opt0 == pytest.approx(88.4413, abs=5e-5) and r3.detalle.razon == pytest.approx(0.6177, abs=5e-5)
    assert r3.detalle.utilidad == pytest.approx(54.6281, abs=5e-5)
    assert r3.exacto["enumeracion"]["OPT_gamma"] == pytest.approx(54.6281, abs=5e-5)
    # 'la competencia quita el 38 % de la utilidad sin competencia'
    assert 1 - det.utilidad / det.opt0 == pytest.approx(0.38, abs=0.005)

"""Pruebas de los ejemplos numericos y de las afirmaciones contables que escribe a mano el informe
(informe/secciones/02_np_dureza.tex y 03_optimalidad_y_cota.tex). Cada prueba cita la etiqueta LaTeX que comprueba.

Reglas: semillas fijas; los pseudocodigos del informe se implementan de forma LITERAL (con contadores por linea)
aqui mismo, sin tocar src/. Donde el texto y el codigo discrepan hay una prueba xfail(strict=True) con la razon.
"""
from __future__ import annotations

import itertools
import math
import random
import sys
from collections import defaultdict
from fractions import Fraction
from math import comb

import numpy as np
import pytest
from scipy.optimize import linprog

import test_certificados_adversarial as tca
import test_conteos_pendientes as tcp
import test_reduccion_total as tr
from ada_g2 import allocate, exact
from ada_g2 import select as sel
from ada_g2.certificates import certificar_seleccion
from ada_g2.exact import dp_reparto, fuerza_bruta, num_subconjuntos
from ada_g2.generator import generar
from ada_g2.io import desde_dict
from ada_g2.model import f_directa, ganancia_marginal, utilidad
from helpers import f_naive, optimo_bruto, simetrica

Y0, N0 = tr.Y0, tr.N0


# =====================================================================================================
# SECCION 02
# =====================================================================================================
def _inst(N, M, a, W, k, t):
    return tr._inst(N, M, a, W, k, t)


def alg_phi(n, m, S, k, t, opciones=(), cnt=None):
    """Algoritmo `alg:phi` TAL COMO ESTA ESCRITO (T1; luego T2 o T3 juntos; luego T4; luego G).

    Devuelve (instancia, etiqueta). `cnt` acumula ejecuciones por linea (numeracion del pseudocodigo).
    `opciones` permite quitar casos: 'sin_T2', 'sin_T3', 'T2_primero' (para `obs:hipotesisphi`).
    """
    c = cnt if cnt is not None else defaultdict(int)
    S = [tuple(s) for s in S]
    if "T2_primero" in opciones and k == 0:
        return N0, "T2"
    c[1] += 1
    if t <= 0:
        c[2] += 1
        return Y0, "T1"
    c[3] += 1
    corta_k0 = (k == 0) and "sin_T2" not in opciones
    corta_tm = (t > m) and "sin_T3" not in opciones
    if corta_k0 or corta_tm:
        c[4] += 1
        return N0, ("T2" if k == 0 else "T3")
    c[5] += 1
    if k >= n:                                               # T4
        visto = [0] * (m + 1)
        for _ in range(m):
            c[6] += 1
            c[7] += 1
        c[6] += 1
        c[8] += 1
        u = 0
        for i in range(n):
            c[9] += 1
            for e in S[i]:
                c[10] += 1
                c[11] += 1
                if visto[e] == 0:
                    c[12] += 1
                    visto[e] = 1
                    u += 1
            c[10] += 1                                       # cabeza final del ciclo interno
        c[9] += 1
        c[13] += 1
        return (Y0 if u >= t else N0), "T4"
    w = [[0.0] * m for _ in range(n)]                        # caso G
    for i in range(n):
        c[14] += 1
        for _ in range(m):
            c[15] += 1
            c[16] += 1
        c[15] += 1
        for e in S[i]:
            c[17] += 1
            c[18] += 1
            w[i][e - 1] = 1.0
        c[17] += 1
    c[14] += 1
    a = [0.0] * m
    for _ in range(m):
        c[19] += 1
        c[20] += 1
    c[19] += 1
    for j in range(m):
        a[j] = 1.0
    c[21] += 1
    return _inst(n, m, a, w, k, t), "G"


def _es_valida_dim(Y):
    """Como tr.es_valida pero sin exigir t entero (el texto exige solo racional)."""
    return tr.es_valida(Y)


# ---- ej:reduccion ------------------------------------------------------------------------------------
CONJ = [(1, 2, 3), (3, 4), (4, 5), (1, 5)]


def test_ej_reduccion_matriz_tabla_y_recorrido():
    """ej:reduccion: W, la tabla de f(A) de los seis pares, instancia positiva, recorrido del filtro."""
    n, m, k, t = 4, 5, 2, 5
    Y, etiqueta = alg_phi(n, m, CONJ, k, t)
    assert etiqueta == "G" and tr.phi(n, m, CONJ, k, t)[1] == 6
    N_, M_, a, W, kk, tt = Y
    assert (N_, M_, kk, tt) == (4, 5, 2, 5) and a == (1.0,) * 5
    assert np.array_equal(np.array(W), np.array([[1, 1, 1, 0, 0], [0, 0, 1, 1, 0], [0, 0, 0, 1, 1], [1, 0, 0, 0, 1]]))
    # recorrido literal: t>0 (no T1); k != 0 (no T2); t <= m (no T3); k < n (no T4)
    assert t > 0 and k != 0 and t <= m and k < n
    Wn, an = np.array(W), np.array(a)
    # calculo con la formula para A={1,3}: productos por columna todos 0; f = 5
    prod = np.prod(1.0 - Wn[[0, 2]], axis=0)
    assert prod.tolist() == [0, 0, 0, 0, 0] and f_directa(Wn, an, [0, 2]) == 5
    # A={1,2}: la columna 5 da 1 y las demas 0 -> f = 4
    assert np.prod(1.0 - Wn[[0, 1]], axis=0).tolist() == [0, 0, 0, 0, 1] and f_directa(Wn, an, [0, 1]) == 4
    tabla = {(1, 2): ({1, 2, 3, 4}, 4), (1, 3): ({1, 2, 3, 4, 5}, 5), (1, 4): ({1, 2, 3, 5}, 4),
             (2, 3): ({3, 4, 5}, 3), (2, 4): ({1, 3, 4, 5}, 4), (3, 4): ({1, 4, 5}, 3)}
    for (p, q), (union, card) in tabla.items():
        u = set(CONJ[p - 1]) | set(CONJ[q - 1])
        assert u == union and len(u) == card
        assert f_directa(Wn, an, [p - 1, q - 1]) == card
        assert f_naive(Wn, an, [p - 1, q - 1]) == card
    # (=>) y (<=): unico A con |A|<=2 y f>=5 es {1,3}; los de tamano 1 valen |S_i| <= 3; f(vacio) = 0
    asientos = [A for r in range(0, 3) for A in itertools.combinations(range(4), r) if f_directa(Wn, an, list(A)) >= 5]
    assert asientos == [(0, 2)]
    assert [f_directa(Wn, an, [i]) for i in range(4)] == [3, 2, 2, 2] and f_directa(Wn, an, []) == 0
    assert tr.respuesta_X(n, m, CONJ, k, t) is True and tr.respuesta_sel(Y) is True


def test_ej_reduccion_instancia_negativa():
    """ej:reduccion: mismos conjuntos, k=1, t=4; ningun caso trivial; ambas negativas."""
    n, m, k, t = 4, 5, 1, 4
    assert t > 0 and k != 0 and t <= m and k < n
    Y, etiqueta = alg_phi(n, m, CONJ, k, t)
    assert etiqueta == "G"
    Wn, an = np.array(Y[3]), np.array(Y[2])
    assert [f_directa(Wn, an, [i]) for i in range(4)] == [len(s) for s in CONJ] and max(len(s) for s in CONJ) == 3
    assert tr.respuesta_X(n, m, CONJ, k, t) is False and tr.respuesta_sel(Y) is False


def test_ej_reduccion_cinco_casos_triviales_y_T4_negativo():
    """ej:reduccion: tabla de cinco casos triviales (cada fila como esta escrita) y el T4 negativo con n=2."""
    n, m = 4, 5
    assert len(set().union(*map(set, CONJ))) == 5            # cob([4]) = 5
    filas = [((2, 0), "T1", Y0), ((0, 1), "T2", N0), ((2, 6), "T3", N0), ((4, 5), "T4", Y0), ((9, 5), "T4", Y0)]
    for (k, t), caso, esperado in filas:
        Y, etiqueta = alg_phi(n, m, CONJ, k, t)
        assert (etiqueta, Y) == (caso, esperado), (k, t)
        assert tr.phi(n, m, CONJ, k, t)[0] == esperado
        assert tr.respuesta_X(n, m, CONJ, k, t) == (esperado == Y0)
    # T4 negativo: solo S_1 y S_2, n=2, m=5, k=2, t=5 -> cob([2]) = 4 < 5 -> N0
    c2 = CONJ[:2]
    assert len(set(c2[0]) | set(c2[1])) == 4 and set(c2[0]) | set(c2[1]) == {1, 2, 3, 4}
    Y, etiqueta = alg_phi(2, 5, c2, 2, 5)
    assert (etiqueta, Y) == ("T4", N0) and tr.respuesta_X(2, 5, c2, 2, 5) is False


# ---- tab:casosphi, alg:phi ---------------------------------------------------------------------------
def _clasificar(n, m, k, t):
    if t <= 0:
        return "T1"
    if k == 0:
        return "T2"
    if t > m:
        return "T3"
    if k >= n:
        return "T4"
    return "G"


def test_tab_casosphi_y_alg_phi_coinciden_con_phi_exhaustivo():
    """tab:casosphi y alg:phi: el algoritmo literal coincide con tests/test_reduccion_total.phi en TODO el barrido
    (fusionar m=0 con t>m no cambia nada), la columna 'X es' de la tabla es correcta y G cumple lo que dice."""
    vistos = defaultdict(int)
    for n, m, conj, k, t in tr.todos_X(3, 3):
        Y, etiqueta = alg_phi(n, m, conj, k, t)
        assert etiqueta == _clasificar(n, m, k, t)
        assert Y == tr.phi(n, m, conj, k, t)[0], (n, m, conj, k, t)         # incluye m=0 fusionado con t>m
        ans = tr.respuesta_X(n, m, conj, k, t)
        cob_total = len(set().union(*map(set, conj))) if conj else 0
        esperado = {"T1": True, "T2": False, "T3": False, "T4": cob_total >= t, "G": None}[etiqueta]
        if etiqueta == "G":
            assert n >= 2 and m >= 1 and 1 <= k < n and 1 <= t <= m          # lo que garantiza llegar a G
            assert _es_valida_dim(Y)
        else:
            assert ans == esperado
            assert Y == (Y0 if ans else N0)
            assert _es_valida_dim(Y)
        vistos[etiqueta] += 1
    assert set(vistos) == {"T1", "T2", "T3", "T4", "G"}
    # condiciones entre parentesis de la tabla: T3 incluye m=0 con t>=1; T4 incluye n=0
    assert alg_phi(3, 0, [(), (), ()], 1, 1)[1] == "T3" and alg_phi(0, 3, [], 2, 1) == (N0, "T4")


def test_alg_phi_aleatorio_mayor_coincide_con_phi():
    for X in tr.aleatorias_X(20261120, 600, nmax=8, mmax=8):
        n, m, conj, k, t = X
        assert alg_phi(n, m, conj, k, t)[0] == tr.phi(n, m, conj, k, t)[0], X


# ---- tab:costophi ------------------------------------------------------------------------------------
def test_tab_costophi_ejecuciones_por_linea():
    """tab:costophi: ejecuciones por linea de alg:phi (filtro, rama T4, caso G) con un contador por linea."""
    rng = random.Random(20261121)
    visto = defaultdict(int)
    for X in tr.aleatorias_X(31, 1500, nmax=7, mmax=7):
        n, m, conj, k, t = X
        c = defaultdict(int)
        Y, et = alg_phi(n, m, conj, k, t, cnt=c)
        sigma = sum(len(s) for s in conj)
        visto[et] += 1
        assert c[1] == 1
        if et == "T1":
            assert c[2] == 1 and c[3] == 0 and c[4] == 0 and c[5] == 0
        elif et in ("T2", "T3"):
            assert c[2] == 0 and c[3] == 1 and c[4] == 1 and c[5] == 0
        else:
            assert c[3] == 1 and c[5] == 1 and c[2] == 0 and c[4] == 0
        costos = {i: rng.randint(1, 9) for i in range(1, 22)}
        if et == "T4":
            cob = len(set().union(*map(set, conj))) if conj else 0
            assert (c[6], c[7], c[8], c[9]) == (m + 1, m, 1, n + 1)
            assert (c[10], c[11], c[12], c[13]) == (sigma + n, sigma, cob, 1) and cob <= sigma
            assert all(c[i] == 0 for i in range(14, 22))
            total = sum(costos[i] * c[i] for i in range(1, 22))
            cota = ((costos[10] + costos[11] + costos[12]) * sigma + (costos[9] + costos[10]) * n
                    + (costos[6] + costos[7]) * m + (costos[1] + costos[3] + costos[5] + costos[6] + costos[8]
                                                    + costos[9] + costos[13]))
            assert total <= cota
        if et == "G":
            assert (c[14], c[15], c[16], c[17], c[18]) == (n + 1, n * (m + 1), n * m, sigma + n, sigma)
            assert (c[19], c[20], c[21]) == (m + 1, m, 1) and all(c[i] == 0 for i in range(6, 14))
            tG = ((costos[15] + costos[16]) * n * m + (costos[17] + costos[18]) * sigma
                  + (costos[14] + costos[15] + costos[17]) * n + (costos[19] + costos[20]) * m
                  + costos[1] + costos[3] + costos[5] + costos[14] + costos[19] + costos[21])
            assert sum(costos[i] * c[i] for i in range(1, 22)) == tG
            assert 0 <= sigma <= n * m
    assert visto["T4"] > 20 and visto["G"] > 20


# ---- obs:hipotesisphi --------------------------------------------------------------------------------
def test_obs_hipotesisphi_contraejemplos_concretos():
    """obs:hipotesisphi: instancias invalidas sin T2 / sin T3 y el orden T1 antes de T2."""
    # sin T2: n=1, m=1, S_1={1}, k=0, t=1 -> pasa a G y produce N=1, k=0 (fallan N>=2 y k>=1)
    Y, et = alg_phi(1, 1, [(1,)], 0, 1, opciones=("sin_T2",))
    assert et == "G" and Y[0] == 1 and Y[4] == 0 and not tr.es_valida(Y)
    assert not (Y[0] >= 2) and not (Y[4] >= 1)
    assert alg_phi(1, 1, [(1,)], 0, 1)[0] == N0               # con T2 es valida
    # sin T3: m=0, n=2, S_1=S_2=vacio, k=1, t=1 -> M=0
    Y, et = alg_phi(2, 0, [(), ()], 1, 1, opciones=("sin_T3",))
    assert et == "G" and Y[1] == 0 and not tr.es_valida(Y)
    assert alg_phi(2, 0, [(), ()], 1, 1)[0] == N0
    # orden: T1 antes de T2. Con k=0 y t<=0 la instancia es positiva; evaluar T2 primero devuelve N0
    for t in (0, -1, -5):
        for n, m in ((0, 0), (1, 1), (3, 2)):
            conj = [(1,)] * n if m else [()] * n
            assert tr.respuesta_X(n, m, conj, 0, t) is True
            assert alg_phi(n, m, conj, 0, t)[0] == Y0
            Yw, _ = alg_phi(n, m, conj, 0, t, opciones=("T2_primero",))
            assert Yw == N0 and tr.respuesta_sel(Yw) is False      # la respuesta cambiaria
    # T4 garantiza k<N y T3 garantiza M>=1 y t<=m en G: ya cubierto en el barrido exhaustivo (alg_phi)


# ---- obs:lecturask, obs:exactared --------------------------------------------------------------------
def _respX(n, conj, k, t, exacto):
    if exacto:
        tam = [k] if k <= n else []
    else:
        tam = range(0, min(k, n) + 1)
    for r in tam:
        for I in itertools.combinations(range(n), r):
            if len(set().union(*(set(conj[i]) for i in I))) >= t if I else 0 >= t:
                return True
    return False


_cache_sel_exacto: dict = {}


def _respY(Y, exacto):
    clave = (Y, exacto)
    if clave not in _cache_sel_exacto:
        if not exacto:
            _cache_sel_exacto[clave] = tr.respuesta_sel(Y)
        else:
            N, M, a, W, k, t = Y
            Wn, an = np.array(W, dtype=float), np.array(a, dtype=float)
            _cache_sel_exacto[clave] = k <= N and any(
                f_directa(Wn, an, list(A)) >= t - 1e-9 for A in itertools.combinations(range(N), k))
    return _cache_sel_exacto[clave]


def test_obs_lecturask_y_exactared_exhaustivo():
    """obs:lecturask: 'exactamente k' = 'a lo sumo k' si k<=n; k>n: exactamente -> no; a lo sumo = min(k,n).
    obs:exactared: con T0 (k>n -> N0) la reduccion vale para 'exactamente k' (en origen, destino y refuerzo)."""
    for n, m, conj, k, t in tr.todos_X(3, 3):
        exa, lo_sumo = _respX(n, conj, k, t, True), _respX(n, conj, k, t, False)
        if k <= n:
            assert exa == lo_sumo, (n, m, conj, k, t)
        else:
            assert exa is False
            assert lo_sumo == _respX(n, conj, n, t, False) == _respX(n, conj, n, t, True)
        # lema cobmax: X -> (U, S, min(k,n), t) reduce 'a lo sumo' a 'exactamente'
        assert lo_sumo == _respX(n, conj, min(k, n), t, True)
        # reduccion con T0 antepuesto
        Y = N0 if k > n else tr.phi(n, m, conj, k, t)[0]
        assert _respY(Y, True) == exa, (n, m, conj, k, t, Y)
        if k <= n:
            assert _respY(Y, True) == _respY(Y, False)             # en el destino las dos lecturas coinciden
        Ys = tr.N0_SIM if k > n else tr.phi_sim(n, m, conj, k, t)[0]
        assert _respY(Ys, True) == exa, ("refuerzo", n, m, conj, k, t)


def test_obs_lecturask_aleatorio():
    for n, m, conj, k, t in tr.aleatorias_X(777, 300, nmax=6, mmax=6):
        exa = _respX(n, conj, k, t, True)
        Y = N0 if k > n else tr.phi(n, m, conj, k, t)[0]
        assert _respY(Y, True) == exa
        if k <= n:
            assert exa == _respX(n, conj, k, t, False)


# ---- obs:piezasrefuerzo ------------------------------------------------------------------------------
def _psi(n, m, conj, k, t, con_chequeo_mp=True, enteros=False):
    """Refuerzo tal como lo escribe prop:refuerzo (pasos 0-2). Devuelve instancia simetrica."""
    Y0s, N0s = tr.Y0_SIM, tr.N0_SIM
    if t <= 0:
        return Y0s
    if k == 0 or t > m:
        return N0s
    if k >= n:
        return Y0s if len(set().union(*map(set, conj))) >= t else N0s
    U = sorted(set().union(*map(set, conj)))
    mp = len(U)
    if con_chequeo_mp and t > mp:
        return N0s
    return _bipartito(n, U, conj, k, t, enteros)


def _bipartito(n, U, conj, k, t, enteros=False):
    mp = len(U)
    N = n + mp
    W = [[1.0 if i == j else 0.0 for j in range(N)] for i in range(N)]
    for i, s in enumerate(conj):
        for e in s:
            j = n + U.index(e)
            W[i][j] = W[j][i] = 1.0
    if enteros:
        a = [1.0] * n + [float(n + 1)] * mp
        return tr._inst(N, N, a, W, k, (n + 1) * t)
    return tr._inst(N, N, [1.0 / (n + 1)] * n + [1.0] * mp, W, k, t)


def test_obs_piezasrefuerzo_limpieza_es_necesaria():
    """obs:piezasrefuerzo: U={1,2}, S1=S2=S3={1}, k=2, t=2: origen negativo; sin limpieza el grafo da positivo
    (A={s1,e2}); con limpieza m'=1<t y se devuelve N0'."""
    n, m, conj, k, t = 3, 2, [(1,), (1,), (1,)], 2, 2
    assert tr.respuesta_X(n, m, conj, k, t) is False
    sin_limpieza = _bipartito(n, [1, 2], conj, k, t)               # universo completo, sin quitar e_2
    assert tr.es_valida_sim(sin_limpieza)
    Wn, an = np.array(sin_limpieza[3]), np.array(sin_limpieza[2])
    A = [0, 3 + 1]                                                 # s_1 y e_2 (e_1 = indice 3, e_2 = indice 4)
    assert f_directa(Wn, an, A) == pytest.approx(2.25) and f_directa(Wn, an, A) >= 2
    assert tr.respuesta_sel(sin_limpieza) is True                  # positiva: contradice a X
    con_limpieza = _psi(n, m, conj, k, t)
    assert con_limpieza == tr.N0_SIM and tr.respuesta_sel(con_limpieza) is False
    assert tr.respuesta_sel(tr.phi_sim(n, m, conj, k, t)[0]) is False        # (sin el chequeo m' tambien da negativa)


def test_obs_piezasrefuerzo_comprobacion_mp_no_indispensable_y_validez():
    """obs:piezasrefuerzo: t>m' no es indispensable (con o sin el chequeo da la misma respuesta); N=M>=3,
    1<=k<n<N, a>0, eps=1/(n+1)<1/n; y los pasos (0): f(I_2) = 0,1,1,2."""
    I2 = np.eye(2)
    assert [f_directa(I2, np.ones(2), A) for A in ([], [0], [1], [0, 1])] == [0, 1, 1, 2]
    for idx, (n, m, conj, k, t) in enumerate(tr.todos_X(3, 3)):
        if idx % 3:
            continue
        ans = tr.respuesta_X(n, m, conj, k, t)
        a = _psi(n, m, conj, k, t)
        b = _psi(n, m, conj, k, t, con_chequeo_mp=False)
        assert tr.es_valida_sim(a) and tr.es_valida_sim(b)
        assert tr.respuesta_sel(a) == tr.respuesta_sel(b) == ans, (n, m, conj, k, t)
        if t >= 1 and k >= 1 and t <= m and k < n and t <= len(set().union(*map(set, conj))):
            assert a[0] >= 3 and 1 <= a[4] < n < a[0]
            assert 1 / (n + 1) < 1 / n


def test_obs_piezasrefuerzo_pesos_enteros():
    """obs:piezasrefuerzo: pesos enteros a(e)=n+1, a(s)=1, umbral (n+1)t: f queda multiplicada por n+1."""
    comprobados = 0
    for idx, (n, m, conj, k, t) in enumerate(tr.todos_X(3, 3)):
        if idx % 2 or not (n >= 2 and 1 <= k < n and 1 <= t <= m):
            continue
        U = sorted(set().union(*map(set, conj)))
        if not U:
            continue
        Yf = _bipartito(n, U, conj, k, t)
        Yi = _bipartito(n, U, conj, k, t, enteros=True)
        Wn = np.array(Yf[3])
        for r in range(0, k + 1):
            for A in itertools.combinations(range(Wn.shape[0]), r):
                fi = f_directa(Wn, np.array(Yi[2]), list(A))
                ff = f_directa(Wn, np.array(Yf[2]), list(A))
                assert fi == pytest.approx((n + 1) * ff)
        assert tr.respuesta_sel(Yi) == tr.respuesta_sel(Yf) == tr.respuesta_X(n, m, conj, k, t)
        comprobados += 1
    assert comprobados > 100


def test_prop_refuerzo_paso_0_y_k_mas_cor_opt_c_numeros_acotados():
    """prop:refuerzo (0) y cor:opt(c): el mayor numero de phi(X) es a lo sumo max(n,m,2)."""
    for n, m, conj, k, t in tr.todos_X(3, 3):
        Y = tr.phi(n, m, conj, k, t)[0]
        N, M, a, W, kk, tt = Y
        mayor = max([N, M, kk, abs(tt), *a, *(w for f in W for w in f)])
        assert mayor <= max(n, m, 2)


# ---- lem:cobmax, obs:cobhechos, cor:opt(b) -----------------------------------------------------------
def test_lem_cobmax_equivalencia_y_cobhechos():
    """lem:cobmax (3)-(4): cob(I) >= m <=> la union es U; obs:cobhechos (C1) monotonia, (C2) 0<=cob<=m."""
    for n, m, conj, k, t in tr.todos_X(3, 3):
        if k != 1 or t != 0:                                  # cob no depende de (k,t): una pasada por (n,m,conj)
            continue
        cob = lambda I: len(set().union(*(set(conj[i]) for i in I))) if I else 0
        for r in range(n + 1):
            for I in itertools.combinations(range(n), r):
                assert 0 <= cob(I) <= m
                assert (cob(I) >= m) == (set().union(*(set(conj[i]) for i in I)) == set(range(1, m + 1)) if I
                                         else m == 0)
                for J in itertools.combinations(range(n), min(n, r + 1)):
                    if set(I) <= set(J):
                        assert cob(I) <= cob(J)


def test_cor_opt_b_modos_costo_y_ambos_desde_modo_k():
    """cor:opt(b): una instancia del modo k es del modo costo con c=1, L=k y del modo ambos con c=0, L=0."""
    rng = random.Random(5)
    for _ in range(120):
        n, m = rng.randint(2, 7), rng.randint(1, 5)
        W = np.array([[rng.choice([0.0, 0.5, 1.0]) for _ in range(m)] for _ in range(n)])
        a = np.array([float(rng.randint(1, 4)) for _ in range(m)])
        k = rng.randint(1, n - 1)
        base = fuerza_bruta(W, a, [0] * n, list(range(n)), k, float("inf")).f
        costo = fuerza_bruta(W, a, [1] * n, list(range(n)), n, k).f              # kmax = n, L = k, c = 1
        ambos = fuerza_bruta(W, a, [0] * n, list(range(n)), k, 0).f              # c = 0, L = 0
        assert base == costo == ambos


# ---- prop:np -----------------------------------------------------------------------------------------
def _f_sin_simplificar(Wpq, apq, A):
    """f(A) con fracciones SIN simplificar: devuelve (numerador, denominador, lista de (nu_j, D_j), Q_j, numP_j)."""
    M = len(apq)
    Qs, numPs, terminos = [], [], []
    for j in range(M):
        Q, numP = 1, 1
        for i in A:
            p, q = Wpq[i][j]
            Q *= q
            numP *= (q - p)
        alpha, beta = apq[j]
        Qs.append(Q)
        numPs.append(numP)
        terminos.append((alpha * (Q - numP), beta * Q))
    D = 1
    for _, dj in terminos:
        D *= dj
    num = 0
    for j, (nu, dj) in enumerate(terminos):
        resto = 1
        for jj, (_, d2) in enumerate(terminos):
            if jj != j:
                resto *= d2
        num += nu * resto
    return num, D, terminos, Qs, numPs


def test_prop_np_cotas_de_longitud_en_bits():
    """prop:np (3a)-(3d): Q_j<2^(r l), numP en [0,Q_j], D_j<2^((r+1)l), nu_j<2^((r+1)l), D<2^(M(r+1)l),
    numerador < M 2^(M(r+1)l); en bits: den <= M(r+1)l, num <= M(r+1)l + ceil(log2 M). Tambien con Fraction
    (simplificada: cumple con holgura) y la comparacion f>=t sin dividir."""
    rng = random.Random(20261122)
    holgura_vista = 0
    for _ in range(500):
        N, M = rng.randint(2, 5), rng.randint(1, 5)
        qmax = rng.choice([2, 7, 30, 64, 1000])
        def racional(maxden):
            q = rng.randint(1, maxden)
            return rng.randint(0, q), q
        Wpq = [[racional(qmax) for _ in range(M)] for _ in range(N)]
        apq = [(rng.randint(0, 3 * qmax), rng.randint(1, qmax)) for _ in range(M)]
        tpq = (rng.randint(-5 * qmax, 5 * qmax), rng.randint(1, qmax))
        ell = max(1, *(x.bit_length() for pq in Wpq for row in [pq] for p_q in row for x in p_q),
                  *(x.bit_length() for pq in apq for x in pq), *(abs(x).bit_length() for x in tpq))
        r = rng.randint(1, N - 1)
        A = rng.sample(range(N), r)
        num, D, terminos, Qs, numPs = _f_sin_simplificar(Wpq, apq, A)
        for j in range(M):
            assert 1 <= Qs[j] < 2 ** (r * ell) and 0 <= numPs[j] <= Qs[j]                  # (3b)
            nu, dj = terminos[j]
            assert 0 <= nu < 2 ** ((r + 1) * ell) and 1 <= dj < 2 ** ((r + 1) * ell)        # (3c)
        X = M * (r + 1) * ell
        assert 1 <= D < 2 ** X                                                              # (3d)
        assert 0 <= num < M * 2 ** X
        assert D.bit_length() <= X
        assert num.bit_length() <= X + (math.ceil(math.log2(M)) if M > 1 else 0)
        # valor exacto con Fraction y cotas con holgura sobre la forma simplificada
        f = sum((Fraction(apq[j][0], apq[j][1]) * (1 - np.prod([Fraction(Wpq[i][j][1] - Wpq[i][j][0], Wpq[i][j][1])
                                                                  for i in A], dtype=object)) for j in range(M)),
                Fraction(0))
        assert f == Fraction(num, D)
        assert f.denominator <= D and f.numerator <= num
        assert f.denominator.bit_length() <= X and f.numerator.bit_length() <= X + (math.ceil(math.log2(M)) if M > 1 else 0)
        holgura_vista += f.denominator < D
        # comparacion con t = tau/rho sin dividir
        tau, rho = tpq
        assert (f >= Fraction(tau, rho)) == (num * rho >= tau * D)
        # coincide con la evaluacion en flotante
        Wf = np.array([[p / q for p, q in row] for row in Wpq])
        af = np.array([al / be for al, be in apq])
        assert f_directa(Wf, af, A) == pytest.approx(float(f), rel=1e-9, abs=1e-12)
    assert holgura_vista > 100                    # Fraction simplifica: la cota se cumple con holgura


# =====================================================================================================
# SECCION 03
# =====================================================================================================
def V(n, q):
    """Recurrencia de prop:visitas(a)."""
    return 1 if q == 0 else 1 + sum(V(n - t, q - 1) for t in range(1, n + 1))


V = __import__("functools").lru_cache(maxsize=None)(V)


def fb_literal(w, a, c, cand, kmax, L, eps=1e-12):
    """Algoritmos `alg:fb` y `alg:explorar` LITERALES. Devuelve dict con contadores por linea (cnt: Explorar, pp: principal),
    orden de visita (tuplas de indices de fila), iteraciones por visita, mejor (S, F)."""
    M, n = len(a), len(cand)
    cnt, pp = defaultdict(int), defaultdict(int)
    orden, iters = [], {}
    S: list = []
    mej = {"S": [], "F": 0.0}

    def explorar(ini, R, f, costo):
        cnt[1] += 1
        orden.append(tuple(S))
        cnt[2] += 1
        if f > mej["F"] + eps:
            cnt[3] += 1
            mej["F"], mej["S"] = f, list(S)
        cnt[4] += 1
        if len(S) >= kmax:
            cnt[5] += 1
            return
        aR = []
        for j in range(M):
            cnt[6] += 1
            cnt[7] += 1
            aR.append(a[j] * R[j])
        cnt[6] += 1
        usados = []
        p = ini
        while True:
            cnt[8] += 1
            if p > n:
                break
            usados.append(p)
            cnt[9] += 1
            i = cand[p - 1]
            cnt[10] += 1
            if costo + c[i] <= L:
                cnt[11] += 1
                g, Rp = 0.0, []
                for j in range(M):
                    cnt[12] += 1
                    cnt[13] += 1
                    g += w[i][j] * aR[j]
                    Rp.append(R[j] * (1.0 - w[i][j]))
                cnt[12] += 1
                cnt[14] += 1
                S.append(i)
                cnt[15] += 1
                explorar(p + 1, Rp, f + g, costo + c[i])
                cnt[16] += 1
                S.pop()
            p += 1
        iters[tuple(S)] = usados

    pp[1] += 1
    R = []
    for j in range(M):
        pp[2] += 1
        pp[3] += 1
        R.append(1.0)
    pp[2] += 1
    pp[4] += 1
    explorar(1, R, 0.0, 0.0)
    pp[5] += 1
    return {"cnt": cnt, "pp": pp, "orden": orden, "iters": iters, "S": mej["S"], "F": mej["F"]}


def orden_produccion(W, a, c, cands, kmax, L):
    """Orden de visita REAL de exact.fuerza_bruta (captura la pila S en cada llamada de `rec` con sys.setprofile)."""
    orden = []

    def perfil(frame, evento, arg):
        if evento == "call" and frame.f_code.co_name == "rec" and frame.f_code.co_filename.endswith("exact.py"):
            orden.append(tuple(frame.f_locals["S"]))

    sys.setprofile(perfil)
    try:
        r = fuerza_bruta(W, a, c, cands, kmax, L)
    finally:
        sys.setprofile(None)
    return orden, r


def _inst_dyadica(rng, n, M):
    w = [[rng.choice([0.0, 0.25, 0.5, 0.75, 1.0]) for _ in range(M)] for _ in range(n)]
    a = [float(rng.randint(1, 3)) for _ in range(M)]
    return w, a


# ---- ej:fb -------------------------------------------------------------------------------------------
def test_ej_fb_orden_de_visita_n3_kmax2():
    """ej:fb: orden de visita con n=3, kmax=2 (pseudocodigo literal Y codigo real) y p probados por visita."""
    esperado = [(), (1,), (1, 2), (1, 3), (2,), (2, 3), (3,)]
    w, a = _inst_dyadica(random.Random(1), 3, 2)
    lit = fb_literal(w, a, [0, 0, 0], [0, 1, 2], 2, math.inf)
    assert [tuple(x + 1 for x in s) for s in lit["orden"]] == esperado
    orden, r = orden_produccion(np.array(w), np.array(a), [0, 0, 0], [0, 1, 2], 2, math.inf)
    assert [tuple(x + 1 for x in s) for s in orden] == esperado
    assert r.visitados == 7 == len(orden) == comb(3, 0) + comb(3, 1) + comb(3, 2)
    # "Desde vacio prueba p=1,2,3; desde {1} p=2,3; desde {2} solo p=3; desde {3} no itera"
    assert lit["iters"][()] == [1, 2, 3] and lit["iters"][(0,)] == [2, 3]
    assert lit["iters"][(1,)] == [3] and lit["iters"][(2,)] == []
    assert (0, 1) not in lit["iters"] and (1, 0) not in lit["orden"]       # {1,2},{1,3},{2,3} regresan por la linea 5
    assert lit["cnt"][5] == 3
    # obs:fb-cruzada: V(3,2) = 1 + V(2,1) + V(1,1) + V(0,1) = 7 con V(2,1)=3, V(1,1)=2
    assert (V(3, 2), V(2, 1), V(1, 1), V(0, 1), V(1, 0), V(0, 0)) == (7, 3, 2, 1, 1, 1)
    assert 1 + V(2, 1) + V(1, 1) + V(0, 1) == 7 and V(2, 1) == 1 + V(1, 0) + V(0, 0) and V(1, 1) == 1 + V(0, 0)


def test_fb_literal_coincide_con_el_codigo_real():
    """El pseudocodigo literal da el mismo orden, visitas, mejor S y mejor f que exact.fuerza_bruta
    (con poda por costo y datos diadicos exactos)."""
    rng = random.Random(20261123)
    for _ in range(150):
        n, M = rng.randint(0, 7), rng.randint(1, 3)
        w, a = _inst_dyadica(rng, n, M)
        c = [rng.choice([0, 1, 2, 3]) for _ in range(n)]
        cands = sorted(rng.sample(range(n), rng.randint(0, n))) if n else []
        kmax, L = rng.randint(0, n + 1), rng.choice([0, 1, 3, 6, math.inf])
        lit = fb_literal(w, a, c, cands, kmax, L)
        orden, r = orden_produccion(np.array(w).reshape(n, M), np.array(a), c, cands, kmax, L)
        assert lit["orden"] == orden and len(orden) == r.visitados
        assert lit["S"] == r.S and lit["F"] == pytest.approx(r.f, abs=1e-12)


# ---- prop:visitas(c), tab de costeo (Explorar), obs:fb-rec-tiempo ------------------------------------
def test_prop_visitas_c_por_tamano_A_V_menos_A_y_X():
    """prop:visitas(c), n<=10 y kmax de 0 a n+1: visitas por tamano = C(n,r), A = V(n,kmax-1) (0 si kmax=0),
    V-A = C(n,kmax), X = V-1 (iteraciones del ciclo), y X coincide con las llamadas recursivas."""
    rng = random.Random(8)
    for n in range(0, 11):
        w, a = _inst_dyadica(rng, n, 2)
        for kmax in range(0, n + 2):
            lit = fb_literal(w, a, [0] * n, list(range(n)), kmax, math.inf)
            orden = lit["orden"]
            kappa = min(kmax, n)
            tamanos = defaultdict(int)
            for s in orden:
                tamanos[len(s)] += 1
            assert dict(tamanos) == {r: comb(n, r) for r in range(kappa + 1)}
            Vt = len(orden)
            A = sum(1 for s in orden if len(s) < kmax)
            assert Vt == V(n, kmax) == sum(comb(n, r) for r in range(kappa + 1))
            assert A == (V(n, kmax - 1) if kmax >= 1 else 0)
            assert Vt - A == comb(n, kmax)                      # cero si kmax>n
            X = lit["cnt"][9]
            assert X == Vt - 1 == lit["cnt"][15] == lit["cnt"][10]
    # el codigo real: visitas por tamano (n<=8)
    for n in range(0, 9):
        w, a = _inst_dyadica(rng, n, 2)
        for kmax in (0, 1, n // 2, n, n + 1):
            orden, r = orden_produccion(np.array(w).reshape(n, 2), np.array(a), [0] * n, list(range(n)), kmax, math.inf)
            assert r.visitados == len(orden) == V(n, kmax)
            for rr in range(min(kmax, n) + 1):
                assert sum(1 for s in orden if len(s) == rr) == comb(n, rr)


def test_tabla_costeo_explorar_con_y_sin_poda_y_formula_tfb():
    """Tabla del Paso 4: ejecuciones por linea (valen con o sin poda), V-1<=X<=Vmax-1, U<=V, y la formula (eq:tfb)
    y T_pp = suma ponderada exacta; obs:fb-rec-tiempo: recurrencia y solucion cerrada de T(m,q)."""
    rng = random.Random(20261124)
    con_poda = 0
    for _ in range(250):
        n, M = rng.randint(0, 7), rng.randint(1, 3)
        w, a = _inst_dyadica(rng, n, M)
        c = [rng.choice([0, 1, 2, 3, 4]) for _ in range(n)]
        cands = list(range(n))
        kmax = rng.randint(0, n + 1)
        L = rng.choice([0, 2, 5, 9, math.inf, 10 ** 6])
        lit = fb_literal(w, a, c, cands, kmax, L)
        cn, pp, orden = lit["cnt"], lit["pp"], lit["orden"]
        Vt = len(orden)
        A = sum(1 for s in orden if len(s) < kmax)
        X = cn[9]
        Vmax = V(n, kmax)
        assert (cn[1], cn[2], cn[4], cn[5]) == (Vt, Vt, Vt, Vt - A)
        assert (cn[6], cn[7], cn[8], cn[9], cn[10]) == (A * (M + 1), A * M, X + A, X, X)
        assert (cn[11], cn[12], cn[13], cn[14], cn[15], cn[16]) == (Vt - 1, (Vt - 1) * (M + 1), (Vt - 1) * M,
                                                                   Vt - 1, Vt - 1, Vt - 1)
        assert Vt - 1 <= X <= Vmax - 1 and cn[3] <= Vt
        assert Vt <= Vmax
        con_poda += Vt < Vmax
        assert dict(pp) == {1: 1, 2: M + 1, 3: M, 4: 1, 5: 1}
        # (eq:tfb) con constantes aleatorias
        cc = {i: rng.randint(1, 9) for i in range(1, 17)}
        suma = sum(cc[i] * cn[i] for i in range(1, 17) if i != 3)
        al1, al2 = cc[6] + cc[7], cc[12] + cc[13]
        b1_, b2_, b3_ = cc[1] + cc[2] + cc[4], cc[6] + cc[8], cc[8] + cc[9] + cc[10]
        b4_ = cc[11] + cc[12] + cc[14] + cc[15] + cc[16]
        formula = (al1 * M * A + al2 * M * (Vt - 1) + b1_ * Vt + b2_ * A + b3_ * X + b4_ * (Vt - 1) + cc[5] * (Vt - A))
        assert suma == formula
        # obs:fb-rec-tiempo (solo sin poda): T(m,q) por recurrencia y por solucion cerrada
        if L == math.inf or L == 10 ** 6:
            b0 = cc[1] + cc[2] + cc[4] + cc[5]
            b1 = cc[1] + cc[2] + cc[4] + cc[6] + cc[8]
            b2 = cc[6] + cc[7]
            b3 = cc[8] + cc[9] + cc[10] + cc[11] + cc[12] + cc[14] + cc[15] + cc[16]
            b4 = cc[12] + cc[13]

            def T(m, q):
                if q == 0:
                    return b0
                return b1 + b2 * M + sum(b3 + b4 * M + T(m - t, q - 1) for t in range(1, m + 1))

            cerrada = b0 * comb(n, kmax) + (b1 + b2 * M) * (V(n, kmax - 1) if kmax >= 1 else 0) \
                + (b3 + b4 * M) * (V(n, kmax) - 1)
            assert T(n, kmax) == cerrada == suma
    assert con_poda > 40


def test_tpp_y_casos_fb_iii_mejor_caso():
    """prop:casos-fb(iii): si c_i>L para todo i (kmax>=1): V=1 y X=n (literal) y visitados=1 (codigo real)."""
    rng = random.Random(3)
    for n in range(0, 8):
        w, a = _inst_dyadica(rng, n, 2)
        c = [rng.randint(3, 6) for _ in range(n)]
        lit = fb_literal(w, a, c, list(range(n)), 3, 2)
        assert len(lit["orden"]) == 1 and lit["cnt"][9] == n
        r = fuerza_bruta(np.array(w).reshape(n, 2), np.array(a), c, list(range(n)), 3, 2)
        assert r.visitados == 1


def test_prop_casos_fb_promedio_cotas_modelo_G():
    """prop:casos-fb, caso promedio en el modelo G (costos en {2..7}): sum_{r<=min(k,L//7)} C(N,r) <= V <=
    sum_{r<=min(k,L//2)} C(N,r)."""
    rng = random.Random(14)
    for _ in range(200):
        n, M = rng.randint(1, 10), 2
        W = np.array([[rng.random() for _ in range(M)] for _ in range(n)])
        a = np.array([1.0, 2.0])
        c = [rng.randint(2, 7) for _ in range(n)]
        k, L = rng.randint(1, n), rng.randint(0, 30)
        v = fuerza_bruta(W, a, c, list(range(n)), k, L).visitados
        inf = sum(comb(n, r) for r in range(0, min(k, L // 7) + 1))
        sup = sum(comb(n, r) for r in range(0, min(k, L // 2) + 1))
        assert inf <= v <= sup, (n, c, k, L, v, inf, sup)


def test_obs_fb_hipotesis_costo_negativo_rompe_la_poda():
    """obs:fb-hipotesis: con c=(5,-5) y L=0, {1,2} cuesta 0 y es factible, pero la rama se corta en {1}."""
    W = np.array([[1.0, 0.0], [0.0, 1.0]])
    a = np.array([1.0, 1.0])
    r = fuerza_bruta(W, a, [5, -5], [0, 1], 2, 0)
    assert r.visitados == 2                                  # solo {} y {2}
    factibles = [S for q in range(3) for S in itertools.combinations(range(2), q) if sum([5, -5][i] for i in S) <= 0]
    assert len(factibles) == 3 and (0, 1) in factibles       # {1,2} es factible y NO se visita
    assert r.f == pytest.approx(1.0)
    assert optimo_bruto_neg(W, a, [5, -5], 2, 0) == 2.0       # el optimo real (con {1,2}) es 2 > 1
    # el validador de la entrada exige c_i >= 0
    d = generar(5, k=2)
    d["nodos"][0]["costo_participacion"] = -1
    with pytest.raises(Exception):
        desde_dict(d)


def optimo_bruto_neg(W, a, c, kmax, Lmax):
    mejor = 0.0
    for q in range(kmax + 1):
        for S in itertools.combinations(range(len(W)), q):
            if sum(c[i] for i in S) <= Lmax:
                mejor = max(mejor, f_naive(W, a, S))
    return mejor


# ---- lem:hockey, obs:fb-exp --------------------------------------------------------------------------
def test_lem_hockey_m_r_hasta_25():
    """lem:hockey: sum_{t=1}^m C(m-t,r) = C(m,r+1) para m,r <= 25 (con C(u,v)=0 si v>u)."""
    for m in range(0, 26):
        for r in range(0, 26):
            assert sum(comb(m - t, r) for t in range(1, m + 1)) == comb(m, r + 1), (m, r)


def test_obs_fb_exp_15_5_y_cotas_hasta_N30():
    """obs:fb-exp: V(15,5)=4944 con los sumandos del texto; V<=2C(N,k) si 3k<=N+1; (N/k)^k<=V<=(N+1)^k;
    V>=2^N/(N+1) con k=floor(N/2); V(N,N)=2^N."""
    assert [comb(15, r) for r in range(6)] == [1, 15, 105, 455, 1365, 3003]
    assert sum(comb(15, r) for r in range(6)) == 4944 == num_subconjuntos(15, 5) == V(15, 5)
    assert 3 * 5 == 15 <= 16 and 3003 <= 4944 <= 2 * 3003
    W = np.random.default_rng(0).uniform(size=(15, 3))
    r = fuerza_bruta(W, np.ones(3), [0] * 15, list(range(15)), 5, float("inf"))
    assert r.visitados == 4944 == r.teorico
    for N in range(1, 31):
        assert sum(comb(N, r) for r in range(N + 1)) == 2 ** N
        for k in range(1, N + 1):
            Vnk = sum(comb(N, r) for r in range(k + 1))
            assert Vnk == comb(N, k) + sum(comb(N, r) for r in range(k)) >= comb(N, k)
            if 3 * k <= N + 1:
                assert Vnk <= 2 * comb(N, k)
                for r in range(1, k + 1):
                    assert Fraction(comb(N, r - 1), comb(N, r)) == Fraction(r, N - r + 1) <= Fraction(1, 2)
                for i in range(0, k + 1):
                    assert comb(N, k - i) * 2 ** i <= comb(N, k)
            if 2 * k <= N:
                assert Vnk <= (k + 1) * comb(N, k)
            assert N ** k <= Vnk * k ** k                                  # (N/k)^k <= V
            assert Vnk <= (N + 1) ** k                                      # V <= (N+1)^k
            assert comb(N, k) >= Fraction(N, k) ** k
            for i in range(0, k):
                assert Fraction(N - i, k - i) >= Fraction(N, k)
            assert sum(N ** r for r in range(k + 1)) <= (N + 1) ** k
        if N >= 2:
            k = N // 2
            Vnk = sum(comb(N, r) for r in range(k + 1))
            assert Vnk >= comb(N, k) == max(comb(N, r) for r in range(N + 1))
            assert Vnk * (N + 1) >= 2 ** N and comb(N, k) * (N + 1) >= 2 ** N


# ---- alg:reparto, costo de dp_reparto, observaciones del reparto -------------------------------------
def reparto_literal(a, r, B):
    """alg:reparto literal (extraer y reinsertar por separado) con contadores por linea."""
    import heapq
    N = len(a)
    cnt = defaultdict(int)
    x = [0] * N
    for _ in range(N):
        cnt[1] += 1
        cnt[2] += 1
    cnt[1] += 1
    cnt[3] += 1
    H = []
    for i in range(N):
        cnt[4] += 1
        cnt[5] += 1
        if r[i] > 0:
            cnt[6] += 1
            H.append((-ganancia_marginal(a[i], 0), i))
    cnt[4] += 1
    cnt[7] += 1
    heapq.heapify(H)
    cnt[8] += 1
    b = 0
    while True:
        cnt[9] += 1
        if not (b < B and H):
            break
        cnt[10] += 1
        negg, i = heapq.heappop(H)
        cnt[11] += 1
        x[i] += 1
        b += 1
        cnt[12] += 1
        if x[i] < r[i]:
            cnt[13] += 1
            heapq.heappush(H, (-ganancia_marginal(a[i], x[i]), i))
    cnt[14] += 1
    return x, cnt


def test_tabla_costeo_reparto_y_x_igual_a_asignar():
    """Tabla de costeo de alg:reparto: ejecuciones por linea con J=min(B,sum r), N'=#{r_i>0}, Z=#{x_i=r_i>0};
    ademas el reparto literal es igual al de allocate.asignar."""
    rng = random.Random(20261125)
    for _ in range(300):
        N = rng.randint(1, 8)
        a = [round(rng.uniform(0.3, 9), 1) for _ in range(N)]
        r = [rng.choice([0, 1, 2, 5, 12]) for _ in range(N)]
        B = rng.choice([0, 1, rng.randint(0, 30), 10 ** 3])
        x, c = reparto_literal(a, r, B)
        J = min(B, sum(r))
        Np = sum(1 for v in r if v > 0)
        Z = sum(1 for i in range(N) if x[i] == r[i] > 0)
        assert sum(x) == J
        assert (c[1], c[2], c[3], c[4], c[5], c[6], c[7], c[8]) == (N + 1, N, 1, N + 1, N, Np, 1, 1)
        assert (c[9], c[10], c[11], c[12], c[13], c[14]) == (J + 1, J, J, J, J - Z, 1)
        assert asignar_x(a, r, B) == x


def asignar_x(a, r, B):
    return allocate.asignar(a, r, B).x


def test_obs_reparto_r1_y_B_ge_N_es_todo_heappop(monkeypatch):
    """Observacion de la seccion 'casos del reparto': con r==1 y B>=N, J=N y cada extraccion es un heappop."""
    llam = tcp._contador_heap(monkeypatch)
    for N in range(1, 12):
        for k in llam:
            llam[k] = 0
        r = allocate.asignar([float(i + 1) for i in range(N)], [1] * N, N + 5)
        assert r.unidades == N and llam["pop"] == N and llam["replace"] == 0


def test_dp_reparto_numero_de_iteraciones_y_suma_min():
    """Referencia exacta del reparto: sum_b min(b,r) = r(r+1)/2+(B-r)r (r<=B) en [Br/2,Br]; =B(B+1)/2 si r>B;
    y el ciclo interno de dp_reparto hace exactamente sum_i sum_b (min(b,r_i)+1) iteraciones."""
    for B in range(0, 25):
        for r in range(0, 40):
            s = sum(min(b, r) for b in range(B + 1))
            if r <= B:
                assert s == r * (r + 1) // 2 + (B - r) * r and B * r / 2 <= s <= B * r
            else:
                assert s == B * (B + 1) // 2
    rng = random.Random(9)
    for _ in range(40):
        n, B = rng.randint(1, 4), rng.randint(0, 10)
        a = [rng.uniform(0.5, 5) for _ in range(n)]
        r = [rng.randint(0, 12) for _ in range(n)]
        llamadas = [0]
        orig = exact.utilidad

        def espia(x, y, orig=orig, llamadas=llamadas):
            llamadas[0] += 1
            return orig(x, y)

        exact.utilidad = espia
        try:
            dp_reparto(a, r, B)
        finally:
            exact.utilidad = orig
        assert llamadas[0] == sum(min(b, ri) + 1 for ri in r for b in range(B + 1))


def test_lem_heapq_profundidades_de_las_hojas():
    """lem:heapq (2): hojas p>=floor(h/2); profundidad floor(log2(p+1)) entre floor(log2 h)-1 y floor(log2 h)."""
    for h in range(1, 1000):
        piso = h.bit_length() - 1                                  # floor(log2 h)
        prof = lambda p: (p + 1).bit_length() - 1
        hojas = range(h // 2, h)
        assert min(prof(p) for p in hojas) >= piso - 1
        assert max(prof(p) for p in range(h)) <= piso


def test_obs_waterfilling_puntos_de_quiebre_y_relajacion():
    """obs:waterfilling: x_i(lam)=min{r_i,max{0,a_i/lam-1}}; sum x(lam) es lineal a trozos en s=1/lam con 2N quiebres
    (s=1/a_i y (1+r_i)/a_i); el optimo continuo es una cota superior del entero (dp_reparto)."""
    rng = random.Random(12)
    for _ in range(60):
        n = rng.randint(1, 5)
        a = [round(rng.uniform(0.5, 9), 2) for _ in range(n)]
        r = [rng.randint(1, 10) for _ in range(n)]
        tot = lambda s: sum(min(ri, max(0.0, ai * s - 1.0)) for ai, ri in zip(a, r))
        puntos = sorted({1 / ai for ai in a} | {(1 + ri) / ai for ai, ri in zip(a, r)})
        assert len(puntos) <= 2 * n
        for p, q in zip(puntos, puntos[1:]):
            m, m2 = (p + q) / 2, (3 * p + q) / 4
            assert tot(m) == pytest.approx((tot(p) + tot(q)) / 2, abs=1e-9)
            assert tot(m2) == pytest.approx(0.75 * tot(p) + 0.25 * tot(q), abs=1e-9)
        B = rng.randint(1, sum(r))
        if sum(r) <= B:
            continue
        lo, hi = 0.0, max(puntos) + 1.0                           # biseccion en s
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if tot(mid) < B else (lo, mid)
        s = (lo + hi) / 2
        xs = [min(ri, max(0.0, ai * s - 1.0)) for ai, ri in zip(a, r)]
        assert sum(xs) == pytest.approx(B, abs=1e-8)
        cont = sum(ai * math.log1p(x) for ai, x in zip(a, xs))
        entero, _ = dp_reparto(a, r, B)
        assert cont >= entero - 1e-9


# ---- alg:voraz: tabla de costeo y P -------------------------------------------------------------------
def voraz_literal(w, a, k):
    """alg:voraz LITERAL (sin parada temprana), con contadores por linea. w: lista N x M."""
    N, M = len(w), len(a)
    cnt = defaultdict(int)
    R = [1.0] * M
    for _ in range(M):
        cnt[1] += 1
        cnt[2] += 1
    cnt[1] += 1
    cnt[3] += 1
    S, enS = [], [False] * N
    for _ in range(k):
        cnt[4] += 1
        cnt[5] += 1
        gmax, mejor = -math.inf, -1
        for i in range(N):
            cnt[6] += 1
            cnt[7] += 1
            if not enS[i]:
                cnt[8] += 1
                d = 0.0
                for j in range(M):
                    cnt[9] += 1
                    cnt[10] += 1
                    d += a[j] * w[i][j] * R[j]
                cnt[9] += 1
                cnt[11] += 1
                if d > gmax:
                    cnt[12] += 1
                    gmax, mejor = d, i
        cnt[6] += 1
        cnt[13] += 1
        S.append(mejor)
        enS[mejor] = True
        for j in range(M):
            cnt[14] += 1
            cnt[15] += 1
            R[j] *= 1.0 - w[mejor][j]
        cnt[14] += 1
    cnt[4] += 1
    return S, cnt


def test_tabla_costeo_voraz_P_y_P_por_M():
    """sec:costoP2: P = kN-k(k-1)/2 en (kN/2, kN]; ejecuciones por linea de alg:voraz; linea 10 = P*M;
    y el voraz literal elige lo mismo que select.voraz cuando no hay parada temprana."""
    rng = random.Random(20261126)
    for _ in range(120):
        N = rng.randint(2, 7)
        M = N                                                # M=N con diagonal 1 y pesos en (0,1): ganancias > 0
        k = rng.randint(1, N - 1)
        w = [[round(rng.uniform(0.1, 0.9), 2) for _ in range(M)] for _ in range(N)]
        a = [round(rng.uniform(5, 15), 1) for _ in range(M)]
        for i in range(N):
            w[i][i] = 1.0
        S, c = voraz_literal(w, a, k)
        P = k * N - k * (k - 1) // 2
        assert P == sum(N - t + 1 for t in range(1, k + 1)) and k * N / 2 < P <= k * N
        assert (c[1], c[2], c[3], c[4], c[5]) == (M + 1, M, 1, k + 1, k)
        assert (c[6], c[7]) == (k * (N + 1), k * N)
        assert c[8] == P and c[9] == P * (M + 1)
        assert c[10] == P * M and c[11] == P and c[12] <= P and c[13] == k and c[14] == k * (M + 1) and c[15] == k * M
        # filas combinadas del texto: 6-7 -> k(N+1)+kN ; 9-10 -> P(M+1)+PM ; 11-12 -> <= 2P ; 14-15 -> k(M+1)+kM
        assert c[6] + c[7] == k * (N + 1) + k * N
        assert c[9] + c[10] == P * (M + 1) + P * M
        assert c[11] + c[12] <= 2 * P
        assert c[14] + c[15] == k * (M + 1) + k * M and c[1] + c[2] == (M + 1) + M
        # misma salida que el codigo real
        Wn, an = np.array(w), np.array(a)
        real = sel.voraz(Wn, an, [1] * N, np.ones(N, dtype=bool), k, float("inf"), "ganancia")
        assert real.S == S and len(real.S) == k


# ---- contraejemplos numericos y obs:dualidad-uso -----------------------------------------------------
def test_contraejemplo_sin_concavidad_y_obs_dualidad_uso():
    """contraejemplo (sin concavidad) y obs:dualidad-uso: g1=(1,10), g2=(2,1), B=2: voraz x=(1,1) con U=3,
    optimo x=(2,0) con 11; m_1(1)=9, m_2(1)=1, UB(1)=12, brecha 9; (a) vale sin concavidad."""
    g = [(1, 10), (2, 1)]
    u = [[0, 1, 11], [0, 2, 3]]
    B = 2
    # voraz del Algoritmo (clave (-g, i), empate: menor indice)
    x = [0, 0]
    ult = None
    for _ in range(B):
        cand = [(-g[i][x[i]], i) for i in range(2) if x[i] < len(g[i])]
        negg, i = min(cand)
        ult = -negg
        x[i] += 1
    assert x == [1, 1] and sum(u[i][x[i]] for i in range(2)) == 3 and ult == 1
    opt = max(u[0][x0] + u[1][x1] for x0 in range(3) for x1 in range(3) if x0 + x1 <= B)
    assert opt == 11 and u[0][2] + u[1][0] == 11
    lam = 1
    m = [max(u[i][z] - lam * z for z in range(3)) for i in range(2)]
    assert m == [9, 1]
    UB = lam * B + sum(m)
    assert UB == 12 and UB >= opt and UB - 3 == 9
    # (a) vale para u arbitrarias (no concavas): UB(lam) >= optimo para muchos lam
    rng = random.Random(31)
    for _ in range(200):
        n_ = rng.randint(1, 3)
        us = [[0] + [rng.randint(-3, 15) for _ in range(rng.randint(0, 4))] for _ in range(n_)]
        Bb = rng.randint(0, 6)
        mejor = max(sum(us[i][z[i]] for i in range(n_)) for z in itertools.product(*[range(len(v)) for v in us])
                    if sum(z) <= Bb)
        for lam2 in [0, 0.5, 1, 2, 3.7, 10, rng.uniform(0, 8)]:
            ub = lam2 * Bb + sum(max(us[i][z] - lam2 * z for z in range(len(us[i]))) for i in range(n_))
            assert ub >= mejor - 1e-9


def test_contraejemplos_h3_h4_y_parte2_numericos():
    """Contraejemplos numericos: H3 (f no submodular: voraz 1 vs OPT 10, razon 0.1); H4 (razon ganancia/costo: 2 vs L);
    el voraz de la Parte 2 con conjuntos S1,S2,S3 (5 vs 6, razon 5/6 >= 0.75)."""
    # (H3)
    def f(S):
        return 10 * ({1, 2} <= set(S)) + 1 * (3 in S)
    assert f({2}) - f(set()) == 0 and f({1, 2}) - f({1}) == 10 and f({1}) - f(set()) == 0
    S = []
    gan = []
    for _ in range(2):
        gs = {e: f(S + [e]) - f(S) for e in (1, 2, 3) if e not in S}
        e = max(sorted(gs), key=lambda e_: gs[e_])
        gan.append(gs[e])
        S.append(e)
    assert S == [3, 1] and gan == [1, 0] and f(S) == 1 and f({1, 2}) == 10
    assert 1 / 10 < 1 - 1 / math.e
    # (H4): dos elementos de cobertura disjunta; f({1})=2 (c=1); f({2})=L (c=L)
    for L in range(3, 9):
        M = 2 + L
        W = np.zeros((2, M))
        W[0, :2] = 1.0
        W[1, 2:] = 1.0
        a = np.ones(M)
        r = sel.voraz(W, a, [1, L], np.ones(2, dtype=bool), 2, L, "razon")
        assert r.S == [0] and r.f == 2.0                           # razon 2 > 1: elige 1 y ya no cabe 2
        assert optimo_bruto(W, a, [1, L], 2, L) == L
        mejor = sel.seleccionar(W, a, [1, L], np.ones(2, dtype=bool), 2, L, "costo").mejor
        assert mejor.f == L                                        # el mejor de 3 (singleton) lo repara
    # contraejemplo del voraz en la Parte 2
    conj = [{1, 2, 3, 4}, {1, 2, 5}, {3, 4, 6}]
    W = np.zeros((3, 6))
    for i, s in enumerate(conj):
        for e in s:
            W[i, e - 1] = 1.0
    a = np.ones(6)
    r = sel.voraz(W, a, [1, 1, 1], np.ones(3, dtype=bool), 2, float("inf"), "ganancia")
    assert [p.ganancia for p in r.pasos] == [4, 1] and r.S == [0, 1] and r.f == 5
    assert [g for _, g in r.pasos[0].evaluados] == [4, 3, 3]
    assert [g for _, g in r.pasos[1].evaluados] == [1, 1]          # empate, elige S2
    assert fuerza_bruta(W, a, [1, 1, 1], [0, 1, 2], 2, float("inf")).f == 6
    assert 5 / 6 == pytest.approx(0.8333, abs=1e-4) and 5 / 6 >= 1 - (1 - 1 / 2) ** 2 == 0.75


# ---- obs:cert-limites --------------------------------------------------------------------------------
def _P_lp(delta, cap, c, L):
    """P(S) por linprog con TODAS las variables e en C\\S y las restricciones del enunciado (cupo y, si L finito, costo)."""
    A = [np.ones(len(delta))]
    b = [float(cap)]
    if math.isfinite(L):
        A.append(np.array([float(x) for x in c]))
        b.append(float(L))
    res = linprog(-np.array(delta), A_ub=np.array(A), b_ub=np.array(b), bounds=(0, 1), method="highs")
    assert res.status == 0
    return float(-res.fun), res


def _cota_multiplicadores(delta, c, cap, L, mu, nu):
    return mu * cap + (nu * L if math.isfinite(L) else 0.0) + sum(max(0.0, d - mu - nu * ce)
                                                                   for d, ce in zip(delta, c))


@pytest.mark.parametrize("modo", ["k", "costo", "ambos"])
def test_obs_cert_limites_cota_por_multiplicadores(modo):
    """obs:cert-limites: P(S) <= mu*kmax + nu*L + sum_e max(0, D_e - mu - nu c_e) para (mu,nu)>=0 arbitrarios;
    con los duales del solver la cota es ajustada; coincide con el PL del codigo (extra)."""
    rng = random.Random(4242 + len(modo))
    ajustes = 0
    for _ in range(60):
        W, a, c, cand, k, L = tca._inst_seleccion(rng)
        kmax, Lmax = sel.limites(modo, k, L, int(cand.sum()))
        S = rng.choice(tca._S_factibles(rng, W, a, c, cand, kmax, Lmax))
        idx = [int(i) for i in np.flatnonzero(cand) if int(i) not in S]
        if not idx:
            continue
        delta = [f_naive(W, a, list(S) + [e]) - f_naive(W, a, S) for e in idx]
        ce = [c[e] for e in idx]
        P, res = _P_lp(delta, kmax, ce, Lmax)
        # (1) cota para (mu, nu) arbitrarios
        for _ in range(40):
            mu, nu = rng.choice([0.0, rng.uniform(0, 6), rng.uniform(0, 1)]), \
                (0.0 if not math.isfinite(Lmax) else rng.choice([0.0, rng.uniform(0, 3), rng.uniform(0, 0.5)]))
            assert _cota_multiplicadores(delta, ce, kmax, Lmax, mu, nu) >= P - 1e-8
        # (2) con los multiplicadores del solver la cota coincide con P(S)
        mu_s = -res.ineqlin.marginals[0]
        nu_s = -res.ineqlin.marginals[1] if math.isfinite(Lmax) else 0.0
        assert mu_s >= -1e-9 and nu_s >= -1e-9
        assert _cota_multiplicadores(delta, ce, kmax, Lmax, max(mu_s, 0), max(nu_s, 0)) == pytest.approx(P, abs=1e-6)
        ajustes += 1
        # (3) el codigo (con sus simplificaciones c1-c3) da el mismo P(S)
        f_S = f_naive(W, a, S)
        cert = certificar_seleccion(W, a, c, S, cand, kmax, Lmax, f_S)
        assert cert["extra"] == pytest.approx(P, abs=1e-7), (modo, cert, P)
        # (4) modo k: mu = (kmax+1)-esima mayor delta (o 0): cota = suma de las kmax mayores
        if modo == "k":
            orden = sorted(delta, reverse=True)
            mu = orden[kmax] if len(orden) > kmax else 0.0
            cota = _cota_multiplicadores(delta, ce, kmax, math.inf, mu, 0.0)
            assert cota == pytest.approx(sum(orden[:kmax]), abs=1e-9)
            assert cota == pytest.approx(cert["extra"], abs=1e-7)
    assert ajustes > 40


# ---- prop:casos-voraz y prop:casos-reparto: testigos y cotas numericas -------------------------------
def test_prop_casos_voraz_testigos(monkeypatch):
    """prop:casos-voraz: testigo 1 (c_i>L: I=1, S vacio; seleccionar da exactamente 3 llamadas), testigo 2 (estrella,
    modo k: I=2, |S|=1), (b) c==0 en modo costo: I=N, modos k/ambos con w<1: p=I=k."""
    cuenta = tcp._espiar(monkeypatch)
    rng = random.Random(77)
    for _ in range(40):
        n = rng.randint(3, 8)
        W = simetrica(rng, n)
        a = np.array([float(rng.randint(1, 9)) for _ in range(n)])
        cand = np.ones(n, dtype=bool)
        L = 4
        c_alto = [L + 1 + rng.randint(0, 3) for _ in range(n)]
        for modo in ("costo", "ambos"):
            kmax, Lmax = sel.limites(modo, 2, L, n)
            cuenta["n"] = 0
            r = sel.voraz(W, a, c_alto, cand, kmax, Lmax, "ganancia")
            assert cuenta["n"] == 1 and r.S == []
            cuenta["n"] = 0
            sel.seleccionar(W, a, c_alto, cand, 2, L, modo)
            assert cuenta["n"] == 3                                   # 1 + 1 de los voraces + 1 del singleton
        # testigo 2: nodo estrella
        W2 = W.copy()
        W2[0, :] = 1.0
        W2[:, 0] = 1.0
        for k in (2, 3):
            cuenta["n"] = 0
            r = sel.voraz(W2, a, [1] * n, cand, k, float("inf"), "ganancia")
            assert r.S == [0] and cuenta["n"] == 2
        # (b) modo costo con c == 0 -> I = N; modos k/ambos con w<1 fuera de la diagonal -> p = I = k
        cuenta["n"] = 0
        r = sel.voraz(W, a, [0] * n, cand, n, 0, "ganancia")
        assert cuenta["n"] == n and len(r.S) == n
        k = rng.randint(1, n - 1)
        cuenta["n"] = 0
        r = sel.voraz(W, a, [1] * n, cand, k, float(n), "ganancia")
        assert cuenta["n"] == k == len(r.S)


def test_prop_casos_voraz_c_modelo_G_cotas():
    """prop:casos-voraz(c): en el modelo G, Delta(i|S) >= 5*0.1^|S|; con L=round(3.6k): p>=min(k,L//7), I>=max(1,L//7),
    I<=k (ambos); modo costo: L//7 <= p <= L//2."""
    cuenta_calls = {"n": 0}
    for seed in range(40):
        n = 10 + seed % 11
        k = 1 + seed % 6
        inst = desde_dict(generar(n, k=k, seed=seed))
        cand = np.ones(inst.N, dtype=bool)
        assert inst.L == round(3.6 * k) or inst.L == max(1, round(0.8 * k * 4.5))
        for crit in ("ganancia", "razon"):
            kmax, Lmax = sel.limites("ambos", inst.k, inst.L, inst.N)
            r = sel.voraz(inst.W, inst.a, inst.c, cand, kmax, Lmax, crit)
            p = len(r.S)
            I = p if p == kmax else p + 1
            assert p >= min(k, inst.L // 7) and I >= max(1, inst.L // 7) and I <= k
            for ps in r.pasos:
                assert all(g >= 5 * 0.1 ** (ps.paso - 1) for _, g in ps.evaluados)
            kmax, Lmax = sel.limites("costo", inst.k, inst.L, inst.N)
            r = sel.voraz(inst.W, inst.a, inst.c, cand, kmax, Lmax, crit)
            assert inst.L // 7 <= len(r.S) <= inst.L // 2 and len(r.S) <= inst.N


def test_prop_casos_voraz_c_ambos_cota_corregida_con_L_grande():
    """prop:casos-voraz(c), modo ambos. El texto anterior decia I >= max(1, L//7), falso si L//7 > k
    (hallazgo del verifier, C-0021). El texto corregido dice I >= max(1, min(k, L//7))."""
    inst = desde_dict(generar(15, k=2, seed=1, L=100))
    cand = np.ones(inst.N, dtype=bool)
    kmax, Lmax = sel.limites("ambos", inst.k, inst.L, inst.N)
    r = sel.voraz(inst.W, inst.a, inst.c, cand, kmax, Lmax, "ganancia")
    p = len(r.S)
    I = p if p == kmax else p + 1
    assert I == 2 and inst.L // 7 == 14                            # el contraejemplo que cita el texto
    assert not I >= max(1, inst.L // 7)                            # la cota anterior falla: 2 >= 14 es falso
    assert I >= max(1, min(inst.k, inst.L // 7))                   # la cota corregida se cumple


@pytest.mark.parametrize("k", [1, 2, 3, 4, 5, 8, 12, 20])
def test_prop_casos_voraz_c_ambos_L_por_defecto_da_theta_k(k):
    """Con L = round(3.6k) del generador: L//7 < k y max(1, L//7) >= k/4, como afirma el texto corregido."""
    L = max(1, round(3.6 * k))
    assert L // 7 < k
    assert max(1, L // 7) >= k / 4


# ---- numeros de linea que el informe cita del codigo -------------------------------------------------
def _linea(archivo, n):
    from pathlib import Path
    ruta = Path(__file__).resolve().parent.parent / "src" / "ada_g2" / archivo
    return ruta.read_text(encoding="utf-8").splitlines()[n - 1]


@pytest.mark.parametrize("archivo,n,subcadena", [
    # exact.py (03_optimalidad_y_cota.tex: 'Correspondencia con el codigo', prop:casos-fb)
    ("exact.py", 39, "sorted(cands)"), ("exact.py", 42, "mejor ="), ("exact.py", 43, "cuenta ="),
    ("exact.py", 46, "cuenta[0] += 1"), ("exact.py", 47, "max_visitas"), ("exact.py", 49, "if f > mejor"),
    ("exact.py", 50, "list(S)"), ("exact.py", 51, "len(S) >= kmax"), ("exact.py", 53, "aw * R"),
    ("exact.py", 54, "for pos in range(inicio"), ("exact.py", 56, "costo + carr[i] > Lmax"),
    ("exact.py", 58, "W[i] @ aR"), ("exact.py", 59, "S.append"), ("exact.py", 60, "rec(pos + 1"),
    ("exact.py", 61, "S.pop()"), ("exact.py", 63, "rec(0"), ("exact.py", 64, "return ResultadoExacto"),
    # select.py (prop:casos-voraz)
    ("select.py", 74, "while len(S) < kmax"), ("select.py", 75, "ganancias_todas"), ("select.py", 77, "fact.any()"),
    ("select.py", 78, "break"), ("select.py", 86, "gan[i] <= 0"), ("select.py", 87, "break"),
    ("select.py", 94, "actualizar_residual"),
    ("select.py", 66, "n = W.shape[0]"), ("select.py", 67, "carr ="), ("select.py", 69, "en_S ="),
    ("select.py", 76, "fact ="), ("select.py", 85, "np.argmax(masc)"), ("select.py", 90, "PasoSeleccion("),
    ("select.py", 91, "flatnonzero(fact)"), ("select.py", 95, "return ResultadoVoraz"),
    # allocate.py (prop:casos-reparto, lem:heapq)
    ("allocate.py", 43, "n = len(a)"), ("allocate.py", 46, "heapify"), ("allocate.py", 51, "while paso < B"),
    ("allocate.py", 59, "heapreplace"), ("allocate.py", 61, "heappop"), ("allocate.py", 64, "util_dir"),
    ("allocate.py", 65, "return ResultadoReparto"),
    # certificates.py (obs:dualidad-uso, obs:cert-limites)
    ("certificates.py", 21, "def _max_entero"), ("certificates.py", 41, "res.unidades == B"),
    ("certificates.py", 47, "ub ="), ("certificates.py", 48, "brecha ="), ("certificates.py", 49, "ok ="),
    ("certificates.py", 54, "def certificar_seleccion"), ("certificates.py", 61, "residual_inicial"),
    ("certificates.py", 64, "ganancias_todas"), ("certificates.py", 66, "idx ="), ("certificates.py", 67, "if not idx"),
    ("certificates.py", 71, "kmax < len(idx)"), ("certificates.py", 74, "isfinite(Lmax)"),
    ("certificates.py", 78, "linprog"), ("certificates.py", 79, "res.status"), ("certificates.py", 82, "extra"),
    ("certificates.py", 85, "razon_certificada"),
    # rounds.py
    ("rounds.py", 154, "disp ="), ("rounds.py", 165, "asignar("),
])
def test_lineas_de_codigo_citadas_en_el_informe(archivo, n, subcadena):
    """03_optimalidad_y_cota.tex cita lineas de src/ada_g2: cada una debe contener lo que el texto dice."""
    assert subcadena in _linea(archivo, n), (archivo, n, _linea(archivo, n))

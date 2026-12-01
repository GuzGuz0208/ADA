"""Variante (c), nodos relacionados: numeros de los ejemplos y contraejemplos de 08_variante_relacionados.tex,
identidades incrementales, heuristica H contra enumeracion y CLI. Semillas fijas; instancias pequenas."""
from __future__ import annotations

import itertools
import json
import math
import random

import pytest

from ada_g2 import certificates, related, related_exact, rounds
from ada_g2.allocate import asignar
from ada_g2.cli import main
from ada_g2.generator import generar
from ada_g2.io import cargar, desde_dict
from ada_g2.model import ganancia_marginal, utilidad
from ada_g2.related import (MonticuloIndexado, aristas, busqueda_local, clave_agregar, clave_quitar, certificar_aditivo,
                            certificar_competencia, ejecutar_relacionados, heuristica_competencia, mejor_movimiento,
                            mover_unidad, reparto_aditivo, rho_garantia, subgrafo, utilidad_competencia,
                            voraz_competencia)
from ada_g2.related_exact import (contar_repartos, dp_competencia_completo, enumerar_competencia, es_completo,
                                  voraz_competencia_lineal)

from helpers import CASO

L2, L3 = math.log(2), math.log(3)
TOL = 1e-9


# ------------------------------------------------------------ utilidades independientes del codigo probado

def grafo(n, pares):
    return subgrafo(n, [(min(p), max(p), 1.0) for p in pares], list(range(n)))


def factibles(r, B):
    return [x for x in itertools.product(*(range(min(ri, B) + 1) for ri in r)) if sum(x) <= B]


def u_co(a, x, B, gamma, pares):
    """vc:eq-co por las aristas, sin usar el modulo."""
    s = [0] * len(a)
    for p, q in pares:
        s[p] += x[q]
        s[q] += x[p]
    return sum(a[i] * math.log(1 + x[i]) * (1 - gamma * s[i] / B) for i in range(len(a)))


def optimo(a, r, B, gamma, pares):
    return max(u_co(a, x, B, gamma, pares) for x in factibles(r, B))


def h_de(a, r, B, gamma, pares):
    ady, mady = grafo(len(a), pares)
    return heuristica_competencia(a, r, B, gamma, ady, mady), ady


def aleatoria(rng, nmax=5, Bmax=4, rmax=3):
    """Instancia pequena: incluye gamma 0 y 1, B 0 y 1, topes 0 y nodos aislados (densidad 0)."""
    n = rng.randint(1, nmax)
    dens = rng.choice([0.0, 0.3, 0.6, 1.0])
    pares = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < dens]
    a = [float(rng.randint(1, 10)) if rng.random() < 0.6 else rng.uniform(0.1, 10) for _ in range(n)]
    r = [rng.randint(0, rmax) for _ in range(n)]
    gamma = rng.choice([0.0, 0.25, 0.5, 0.75, 1.0, rng.random()])
    return a, r, rng.randint(0, Bmax), gamma, pares


def instancia(a, r, B, pares, n_rondas=1):
    ids = [f"n{i}" for i in range(len(a))]
    return desde_dict({
        "parametros": {"numero_nodos": len(a), "numero_rondas": n_rondas, "cupo_participantes_por_ronda_k": len(a),
                       "presupuesto_ruido_por_ronda_B": B, "presupuesto_costos_participacion_por_ronda": 1000},
        "grafo": [{"u": ids[p], "v": ids[q], "peso_influencia": w} for p, q, w in pares],
        "nodos": [{"id": ids[i], "coeficiente_utilidad": a[i], "presupuesto_total_nodo": r[i],
                   "costo_participacion": 1} for i in range(len(a))]})


# ------------------------------------------------------------ caso aditivo

def test_ejemplo_aditivo_vc_ej_aditivo():
    inst = instancia([9, 10, 9], [2, 2, 2], 2, [(0, 1, 0.3), (1, 2, 0.7)])
    res = reparto_aditivo(inst, aristas(inst), [0, 1, 2], list(inst.R), 0.5, [0, 1, 2])
    assert res.d == [1, 2, 1] and res.a_mod == [9.5, 11.0, 9.5]
    assert res.reparto.x == [1, 1, 0]
    assert res.u_agrupada == pytest.approx(20.5 * L2, abs=TOL) and res.u_directa == pytest.approx(20.5 * L2, abs=TOL)
    assert [round(p.ganancia, 4) for p in res.reparto.traza] == [7.6246, 6.5849]
    assert round(20.5 * L2, 4) == 14.2095 and round(11 * math.log(1.5), 4) == 4.4601
    otros = {(1, 0, 1): 13.1698, (0, 2, 0): 12.0847, (2, 0, 0): 10.4368, (0, 0, 2): 10.4368, (0, 1, 1): 14.2095}
    for x, v in otros.items():
        assert round(related.utilidad_aditiva_agrupada([9, 10, 9], [1, 2, 1], 0.5, list(x)), 4) == v
    assert certificar_aditivo(res, [2, 2, 2], 2)["ok"]


def test_ce_gneg_voraz_falla_con_gamma_negativo():
    """vc:ce-gneg: h(x) = min(x,1) y gamma = -1/2 (no es el h del codigo: voraz y enumeracion propios)."""
    a, d = [1, 1, 0.4], [1, 1, 0]
    ut = [[a[j] * math.log1p(x) - 0.5 * d[j] * min(x, 1) for x in range(3)] for j in range(3)]
    assert [round(v, 4) for v in ut[0]] == [0.0, 0.1931, 0.5986]
    x, pasos = [0, 0, 0], []
    for _ in range(2):
        claves = [(ut[j][x[j] + 1] - ut[j][x[j]], -j) for j in range(3) if x[j] < 2]
        _, mj = max(claves)
        pasos.append([round(c[0], 4) for c in claves])
        x[-mj] += 1
    assert pasos == [[0.1931, 0.1931, 0.2773], [0.1931, 0.1931, 0.1622]] and x == [1, 0, 1]
    val = {y: sum(ut[j][y[j]] for j in range(3)) for y in factibles([2, 2, 2], 2)}
    assert len(val) == 10 and round(val[1, 0, 1], 4) == 0.4704
    mejor = max(val.values())
    assert mejor == pytest.approx(L3 - 0.5, abs=TOL)
    assert {y for y in val if val[y] > mejor - TOL} == {(2, 0, 0), (0, 2, 0)}
    assert sorted(round(v, 4) for v in val.values()) == [0.0, 0.1931, 0.1931, 0.2773, 0.3863, 0.4394, 0.4704, 0.4704,
                                                         0.5986, 0.5986]


@pytest.mark.parametrize("benef", ["S", "V"])
def test_aditivo_agrupada_igual_a_directa_y_optimo_por_enumeracion(benef):
    rng = random.Random(801)
    for _ in range(150):
        n = rng.randint(1, 6)
        pares = [(i, j, rng.choice([0.0, 0.2, 1.0])) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.7]
        a, r = [rng.uniform(0.1, 9) for _ in range(n)], [rng.randint(0, 3) for _ in range(n)]
        B, gamma = rng.randint(0, 5), rng.choice([0.0, 0.5, 2.0, rng.random()])
        inst = instancia(a, r, B, pares)
        S = sorted(rng.sample(range(n), rng.randint(1, min(n, 4))))
        W = S if benef == "S" else list(range(n))
        res = reparto_aditivo(inst, aristas(inst), S, r, gamma, W)
        assert res.u_agrupada == pytest.approx(res.u_directa, abs=TOL)
        assert certificar_aditivo(res, [r[i] for i in S], B)["ok"]
        mejor = 0.0
        for y in factibles([r[i] for i in S], B):
            x = [0] * n
            for p, i in enumerate(S):
                x[i] = y[p]
            u = sum(a[i] * math.log1p(x[i]) for i in W)
            for p, q, w in pares:                       # aristas de peso 0 no cuentan (VC-1)
                if w > 0:
                    u += gamma * ((p in W) * math.log1p(x[q]) + (q in W) * math.log1p(x[p]))
            mejor = max(mejor, u)
        assert res.u_agrupada == pytest.approx(mejor, abs=TOL)


# ------------------------------------------------------------ competencia: ejemplos del texto

CAMINO = [(0, 1), (1, 2)]


def test_ce_comp_tabla_voraces_y_heuristica():
    a, r, B, g = [9.0, 10.0, 9.0], [2, 2, 2], 2, 0.5
    ady, _ = grafo(3, CAMINO)
    tabla = {(0, 0, 0): 0, (1, 0, 0): 9 * L2, (0, 0, 1): 9 * L2, (0, 1, 0): 10 * L2, (2, 0, 0): 9 * L3,
             (0, 0, 2): 9 * L3, (0, 2, 0): 10 * L3, (1, 1, 0): 14.25 * L2, (0, 1, 1): 14.25 * L2, (1, 0, 1): 18 * L2}
    assert set(tabla) == set(factibles(r, B))
    for x, v in tabla.items():
        assert utilidad_competencia(a, list(x), B, g, ady) == pytest.approx(v, abs=TOL)
        assert u_co(a, x, B, g, CAMINO) == pytest.approx(v, abs=TOL)
    impresos = [0.0, 6.2383, 6.9315, 9.8875, 10.9861, 9.8773, 12.4766]
    assert [round(v, 4) for v in (0, 9 * L2, 10 * L2, 9 * L3, 10 * L3, 14.25 * L2, 18 * L2)] == impresos
    assert [x for x in tabla if tabla[x] > 18 * L2 - TOL] == [(1, 0, 1)]
    res, _ = h_de(a, r, B, g, CAMINO)
    assert res.reparto_A.x == [1, 1, 0] and res.opt0 == pytest.approx(19 * L2, abs=TOL)
    assert round(19 * L2, 4) == 13.1698
    assert res.u_xA == pytest.approx(14.25 * L2, abs=TOL) and round(res.u_xA / (18 * L2), 4) == 0.7917
    assert res.xB == [0, 2, 0] and [round(p.ganancia, 4) for p in res.traza_B] == [6.9315, 4.0547]
    assert round(res.u_xB / (18 * L2), 4) == 0.8805
    assert clave_agregar(9, 0, 1, 10 * L2, 0.25) == pytest.approx(4.25 * L2, abs=TOL)
    assert round(4.25 * L2, 4) == 2.9459
    assert res.yB == [0, 2, 0] and res.movs_B == []
    assert res.yA == [1, 0, 1] and res.x == [1, 0, 1] and res.origen == "xA"
    m, = res.movs_A
    assert (m.tipo, m.p, m.q) == ("transferir", 1, 2) and m.ganancia == pytest.approx(3.75 * L2, abs=TOL)
    assert res.rho == 0.75 and 0.75 * res.opt0 == pytest.approx(res.u_xA, abs=TOL)
    assert res.razon == pytest.approx(18 / 19, abs=TOL) and round(res.razon, 4) == 0.9474
    assert certificar_competencia(res, a, r, B, g, ady)["ok"]


def test_ce_comp_movimientos_de_una_unidad():
    """vc:obs-falla(2) y vc:ej-heur: ganancia de cada movimiento."""
    a, B, g = [9.0, 10.0, 9.0], 2, 0.5

    def dif(x, y):
        return u_co(a, y, B, g, CAMINO) - u_co(a, x, B, g, CAMINO)

    b, aa = (0, 2, 0), (1, 1, 0)
    assert round(dif(b, (0, 1, 0)), 4) == -4.0547
    assert round(dif(b, (1, 1, 0)), 4) == round(dif(b, (0, 1, 1)), 4) == -1.1088
    esperado = {(0, 1, 0): -2.9459, (1, 0, 0): -3.6390, (0, 2, 0): 1.1088, (0, 1, 1): 0.0, (2, 0, 0): 0.0102,
                (1, 0, 1): 2.5993}
    for y, v in esperado.items():
        assert dif(aa, y) == pytest.approx(v, abs=5.1e-5)


def test_ej_sobra_presupuesto():
    a, r, B, g = [1.0, 0.5], [1, 1], 2, 1.0
    ady, _ = grafo(2, [(0, 1)])
    vals = [round(u_co(a, x, B, g, [(0, 1)]), 4) for x in ((1, 0), (0, 1), (1, 1), (0, 0))]
    assert vals == [0.6931, 0.3466, 0.5199, 0]
    assert asignar(a, r, B).x == [1, 1]
    assert clave_agregar(0.5, 0, 1, L2, 0.5) == pytest.approx(-0.25 * L2, abs=TOL)
    assert round(-0.25 * L2, 4) == -0.1733
    assert voraz_competencia(a, r, B, g, ady)[0] == [1, 0]
    assert h_de(a, r, B, g, [(0, 1)])[0].x == [1, 0]


def test_ce_H_no_optima():
    a, r, B, g = [10.0, 10.0, 9.0, 9.0, 9.0], [1] * 5, 3, 1.0
    pares = [(p, q) for p in (0, 1) for q in (2, 3, 4)]
    vals = {(0, 0): 0, (1, 0): 10, (0, 1): 9, (2, 0): 20, (1, 1): 38 / 3, (0, 2): 18, (2, 1): 49 / 3, (1, 2): 46 / 3,
            (0, 3): 27}
    for x in factibles(r, B):
        assert u_co(a, x, B, g, pares) == pytest.approx(vals[x[0] + x[1], sum(x[2:])] * L2, abs=TOL)
    res, ady = h_de(a, r, B, g, pares)
    assert res.reparto_A.x == [1, 1, 1, 0, 0] and res.opt0 == pytest.approx(29 * L2, abs=TOL)
    assert res.u_xA == pytest.approx(49 / 3 * L2, abs=TOL) and res.xB == [1, 1, 0, 0, 0]
    m, = res.movs_A
    assert (m.tipo, m.p) == ("quitar", 2) and m.ganancia == pytest.approx(11 / 3 * L2, abs=TOL)
    assert round(11 / 3 * L2, 4) == 2.5415
    assert res.movs_B == [] and res.x == [1, 1, 0, 0, 0] and res.utilidad == pytest.approx(20 * L2, abs=TOL)
    assert [round(v, 4) for v in (27 * L2, 29 * L2, 49 / 3 * L2, 20 * L2)] == [18.7150, 20.1013, 11.3214, 13.8629]
    opt, x_opt, _ = enumerar_competencia(a, r, B, g, ady)
    assert opt == pytest.approx(27 * L2, abs=TOL) and x_opt == [0, 0, 1, 1, 1]
    assert (round(20 / 27, 4), round(res.razon, 4), res.rho) == (0.7407, 0.6897, pytest.approx(1 / 3))

    def dif(x, y):
        return (u_co(a, y, B, g, pares) - u_co(a, x, B, g, pares)) / L2

    ini, loc = (1, 1, 1, 0, 0), (1, 1, 0, 0, 0)
    assert dif(ini, (0, 1, 1, 0, 0)) == pytest.approx(-11 / 3) and dif(ini, (0, 1, 1, 1, 0)) == pytest.approx(-1)
    assert dif(ini, (1, 1, 0, 1, 0)) == pytest.approx(0, abs=TOL)
    assert dif(loc, (1, 1, 1, 0, 0)) == pytest.approx(-11 / 3) and dif(loc, (0, 1, 0, 0, 0)) == pytest.approx(-10)
    assert dif(loc, (0, 1, 1, 0, 0)) == pytest.approx(-22 / 3)


@pytest.mark.parametrize("B", [1, 2, 3, 5])
@pytest.mark.parametrize("g", [0.0, 0.25, 0.5, 1.0])
def test_obs_ajustada_rho_se_alcanza_en_xA(B, g):
    a, r = [1.0] * (2 * B), [1] * (2 * B)
    pares = list(itertools.combinations(range(B), 2))
    res, _ = h_de(a, r, B, g, pares)
    assert res.u_xA == pytest.approx((1 - g * (B - 1) / B) * B * L2, abs=TOL)
    assert res.opt0 == pytest.approx(B * L2, abs=TOL) and res.u_xB == pytest.approx(B * L2, abs=TOL)


def test_factor_negativo_gamma_3():
    """vc:prop-factor, interpretacion: con gamma = 3 repartir es peor que no repartir."""
    ady, _ = grafo(2, [(0, 1)])
    assert utilidad_competencia([1, 1], [1, 1], 2, 3.0, ady) == pytest.approx(-L2, abs=TOL)
    assert utilidad_competencia([1, 1], [0, 0], 2, 3.0, ady) == 0.0


def test_prop_np_utilidad_en_la_subfamilia():
    """vc:prop-np paso (1): con a = r = 1, U^co(1_X) = ln2 (|X| - (2 gamma / B) e(X))."""
    rng = random.Random(5)
    for _ in range(40):
        n, B, g = rng.randint(1, 6), rng.randint(1, 6), rng.random()
        pares = [p for p in itertools.combinations(range(n), 2) if rng.random() < 0.5]
        ady, _ = grafo(n, pares)
        for x in factibles([1] * n, B):
            e = sum(x[p] and x[q] for p, q in pares)
            assert utilidad_competencia([1.0] * n, list(x), B, g, ady) == pytest.approx(
                L2 * (sum(x) - 2 * g / B * e), abs=TOL)


# ------------------------------------------------------------ identidades, monticulo, rendimientos decrecientes

def test_identidades_incrementales_vc_lem_incr():
    """(a)-(c) contra diferencias directas, tambien con gamma > 1 (el lema no lo excluye)."""
    rng = random.Random(802)
    for _ in range(120):
        a, _, B, g, pares = aleatoria(rng)
        B, n = max(B, 1), len(a)
        g *= rng.choice([1, 3])
        x = [rng.randint(0, 4) for _ in range(n)]
        ady, mady = grafo(n, pares)
        c = g / B
        s = [sum(x[j] for j in ady[i]) for i in range(n)]
        V = [sum(utilidad(a[j], x[j]) for j in ady[i]) for i in range(n)]
        base = u_co(a, x, B, g, pares)

        def cambia(*deltas):
            y = list(x)
            for i, dv in deltas:
                y[i] += dv
            return u_co(a, y, B, g, pares) - base

        for p in range(n):
            A = clave_agregar(a[p], x[p], s[p], V[p], c)
            assert A == pytest.approx(cambia((p, 1)), abs=TOL)
            if x[p] == 0:
                continue
            D = clave_quitar(a[p], x[p], s[p], V[p], c)
            assert D == pytest.approx(cambia((p, -1)), abs=TOL)
            for q in range(n):
                if q != p:
                    Aq = clave_agregar(a[q], x[q], s[q], V[q], c)
                    t = D + Aq + mady[p][q] * c * (ganancia_marginal(a[q], x[q]) + ganancia_marginal(a[p], x[p] - 1))
                    assert t == pytest.approx(cambia((p, -1), (q, 1)), abs=TOL)
        i = rng.randrange(n)
        signo = 1 if x[i] == 0 else rng.choice([1, -1])
        mover_unidad(a, x, s, V, ady, i, signo)            # linea 23 de vc:alg-bl
        assert s == [sum(x[j] for j in ady[v]) for v in range(n)]
        assert V == pytest.approx([sum(utilidad(a[j], x[j]) for j in ady[v]) for v in range(n)], abs=TOL)


def test_monticulo_indexado_contra_diccionario():
    rng = random.Random(803)
    for _ in range(60):
        n = rng.randint(1, 12)
        ref = {i: rng.choice([0.0, 1.0, 2.0, rng.random()]) for i in range(n) if rng.random() < 0.8}
        Q = MonticuloIndexado([(k, i) for i, k in ref.items()], n)
        for _ in range(60):
            assert len(Q) == len(ref) and all((Q.pos[i] != 0) == (i in ref) for i in range(n))
            if not ref:
                break
            i = min(ref, key=lambda v: (-ref[v], v))
            assert Q.maximo() == (ref[i], i)
            if rng.random() < 0.2:
                assert Q.extraer_max() == i
                del ref[i]
            else:
                j = rng.choice(list(ref))
                ref[j] = rng.choice([0.0, 1.0, 2.0, rng.random()])
                Q.cambiar_clave(j, ref[j])


def test_voraz_monticulo_igual_a_barrido_lineal_y_vc_prop_vc():
    rng = random.Random(804)
    for _ in range(300):
        a, r, B, g, pares = aleatoria(rng, nmax=9, Bmax=12, rmax=5)
        ady, _ = grafo(len(a), pares)
        x, traza = voraz_competencia(a, r, B, g, ady)
        assert x == voraz_competencia_lineal(a, r, B, g, ady)
        assert sum(x) <= B and all(0 <= x[i] <= r[i] for i in range(len(a)))
        gan = [p.ganancia for p in traza]
        assert all(v > 0 for v in gan)                                       # (b)
        assert all(gan[t] >= gan[t + 1] - TOL for t in range(len(gan) - 1))  # (c)
        assert sum(gan) == pytest.approx(utilidad_competencia(a, x, B, g, ady), abs=TOL)


def test_voraz_real_nada_que_agregar_mejora():
    """vc:prop-vc(d) por enumeracion."""
    rng = random.Random(805)
    for _ in range(100):
        a, r, B, g, pares = aleatoria(rng)
        if B:
            x = voraz_competencia(a, r, B, g, grafo(len(a), pares)[0])[0]
            u = u_co(a, x, B, g, pares)
            assert all(u_co(a, y, B, g, pares) <= u + TOL for y in factibles(r, B) if all(map(int.__ge__, y, x)))


# ------------------------------------------------------------ heuristica H contra enumeracion

def test_H_contra_enumeracion_en_instancias_aleatorias():
    rng = random.Random(806)
    vistos = set()
    for _ in range(500):
        a, r, B, g, pares = aleatoria(rng)
        res, ady = h_de(a, r, B, g, pares)
        assert certificar_competencia(res, a, r, B, g, ady)["ok"]
        assert res.unidades_traza == sum(res.x)
        opt, x_opt, visitados = enumerar_competencia(a, r, B, g, ady)
        fact = factibles(r, B)
        assert visitados == len(fact) == contar_repartos(r, B)
        if B == 0:
            assert res.x == [0] * len(a) and res.rho is None and res.razon is None
            vistos.add("B0")
            continue
        ref = optimo(a, r, B, g, pares)
        assert opt == pytest.approx(ref, abs=TOL) and u_co(a, x_opt, B, g, pares) == pytest.approx(ref, abs=TOL)
        opt0 = max(sum(a[i] * math.log(1 + x[i]) for i in range(len(a))) for x in fact)
        assert res.opt0 == pytest.approx(opt0, abs=TOL)
        assert res.rho * opt <= res.utilidad + TOL and res.utilidad <= opt + TOL and opt <= opt0 + TOL
        assert (res.razon is None) == (opt0 == 0) and (res.razon is None or res.razon <= res.utilidad / opt + TOL)
        if g == 0 or B == 1 or not pares:                  # vc:prop-vc(e): exacta
            assert res.utilidad == pytest.approx(opt, abs=TOL)
        for nombre, cond in (("g0", g == 0), ("g1", g == 1), ("B1", B == 1), ("tope0", 0 in r),
                             ("aislado", bool(pares) and any(not v for v in ady)), ("sin_aristas", not pares)):
            if cond:
                vistos.add(nombre)
    assert vistos == {"B0", "g0", "g1", "B1", "tope0", "aislado", "sin_aristas"}


def test_busqueda_local_termina_en_optimo_local_y_respeta_kmax():
    rng = random.Random(807)
    for _ in range(200):
        a, r, B, g, pares = aleatoria(rng, nmax=6, Bmax=6)
        ady, mady = grafo(len(a), pares)
        x0 = list(rng.choice(factibles(r, B)))
        copia = list(x0)
        assert len(busqueda_local(a, r, B, g, ady, mady, x0, kmax=1)[1]) <= 1
        assert busqueda_local(a, r, B, g, ady, mady, x0, kmax=0) == (x0, [])
        x, movs = busqueda_local(a, r, B, g, ady, mady, x0)
        assert x0 == copia and len(movs) <= B and sum(x) <= B and all(0 <= x[i] <= r[i] for i in range(len(a)))
        if B == 0:
            continue
        us = [u_co(a, x0, B, g, pares)] + [m.utilidad for m in movs]
        assert all(us[t] < us[t + 1] for t in range(len(movs)))
        u = u_co(a, x, B, g, pares)
        assert us[-1] == pytest.approx(u, abs=TOL)
        if len(movs) < B:
            for y in factibles(r, B):
                dif = [y[i] - x[i] for i in range(len(a))]
                if sorted(filter(None, dif)) in ([1], [-1], [-1, 1]):
                    assert u_co(a, y, B, g, pares) <= u + TOL


def test_primer_mejor_movimiento_y_orden():
    """Empate exacto: gana el primero examinado (agregar, quitar, transferir; menor indice)."""
    _, mady = grafo(3, [])
    delta, mov = mejor_movimiento([1.0] * 3, [1] * 3, [0] * 3, [0] * 3, [0.0] * 3, 0.0, 0, 1, mady, 1e-12)
    assert mov == ("agregar", None, 0) and delta == pytest.approx(L2)
    _, mov = mejor_movimiento([1.0, 5.0, 5.0], [1] * 3, [1, 0, 0], [0] * 3, [0.0] * 3, 0.0, 1, 1, mady, 1e-12)
    assert mov == ("transferir", 0, 1)


def test_dp_grafo_completo_igual_a_enumeracion():
    rng = random.Random(808)
    for _ in range(150):
        n, B, g = rng.randint(1, 5), rng.randint(0, 6), rng.choice([0.0, 0.5, 1.0, rng.random()])
        a, r = [rng.uniform(0.1, 9) for _ in range(n)], [rng.randint(0, 5) for _ in range(n)]
        ady, _ = grafo(n, list(itertools.combinations(range(n), 2)))
        assert es_completo(ady)
        u, x = dp_competencia_completo(a, r, B, g)
        assert u == pytest.approx(enumerar_competencia(a, r, B, g, ady)[0], abs=TOL)
        assert u == pytest.approx(utilidad_competencia(a, x, B, g, ady), abs=TOL) and sum(x) <= B


def test_conteo_de_repartos_y_tope():
    assert contar_repartos([30] * 5, 30) == math.comb(35, 5) == 324_632
    assert contar_repartos([9] * 30, 60, limite=100) == 101
    with pytest.raises(related_exact.ExactoDemasiadoGrande):
        enumerar_competencia([1.0] * 5, [30] * 5, 30, 0.5, [[]] * 5, limite=1000)


def test_rho():
    assert rho_garantia(0.5, 2) == 0.75 and rho_garantia(1.0, 1) == 1.0 and rho_garantia(0.3, 0) is None
    assert rho_garantia(1.0, 4) == 0.25


# ------------------------------------------------------------ cadena de rondas y CLI

@pytest.mark.parametrize("relacion", ["aditiva", "competencia"])
@pytest.mark.parametrize("kw", [{}, {"q": 0.3, "seed": 7}, {"politica": "uniforme"}, {"modo": "k"}])
def test_gamma_cero_recupera_run_en_el_caso_docente(relacion, kw):
    """VC-4: con gamma = 0 la seleccion, los topes, el reparto y la utilidad son los de rounds.ejecutar."""
    inst = cargar(CASO)
    base, var = rounds.ejecutar(inst, **kw), ejecutar_relacionados(inst, relacion, 0.0, **kw)
    assert var.ok and len(base.rondas) == len(var.rondas)
    for b, v in zip(base.rondas, var.rondas):
        assert (b.disponibles, b.S, b.topes, b.rem_antes, b.x) == (v.disponibles, v.S, v.topes, v.rem_antes, v.x)
        assert v.utilidad == pytest.approx(b.utilidad, abs=TOL)


def test_caso_docente_grados_y_exacto():
    inst = cargar(CASO)
    for benef, g in (("S", 4), ("V", 14)):                 # vc:obs-json
        c = ejecutar_relacionados(inst, "aditiva", beneficiarios=benef)
        assert c.ok and all(r.detalle.d == [g] * 5 for r in c.rondas)
    c = ejecutar_relacionados(inst, "competencia")
    related_exact.comparar_exacto_relacionados(c)
    assert c.ok
    for r in c.rondas:
        assert es_completo(r.ady) and r.exacto["coherente"]
        assert r.exacto["enumeracion"]["OPT_gamma"] == pytest.approx(r.exacto["dp_completo"]["OPT_gamma"], abs=TOL)


@pytest.fixture
def entrada(tmp_path):
    p = tmp_path / "chico.json"
    p.write_text(json.dumps(generar(7, rondas=2, k=3, B=8, seed=3, densidad=0.5)), encoding="utf-8")
    return p


def _cli(entrada, tmp_path, relacion, *extra):
    rc = main(["relacionados", "--input", str(entrada), "--out", str(tmp_path / "out"), "--relacion", relacion, *extra])
    return rc, tmp_path / "out" / f"variante_c_{relacion}_{entrada.stem}"


@pytest.mark.parametrize("relacion", ["aditiva", "competencia"])
@pytest.mark.parametrize("extra", [(), ("--beneficiarios", "V", "--modo", "k"),
                                   ("--politica", "uniforme", "--q", "0.4"), ("--gamma", "0"), ("--gamma", "1")])
def test_cli_0_y_determinista(entrada, tmp_path, relacion, extra):
    rc, destino = _cli(entrada, tmp_path, relacion, *extra)
    assert rc == 0
    assert {p.name for p in destino.iterdir()} == {"resultado.json", "traza.md", "LEEME.md", "tiempo.csv"}
    res = json.loads((destino / "resultado.json").read_text(encoding="utf-8"))
    assert res["todo_cumple"] is True and len(res["rondas"]) == 2
    for r in res["rondas"]:
        assert all(ch["cumple"] for ch in r["verificacion_restricciones"]) and r["comparacion_exacto"]["coherente"]
    antes = [(destino / f).read_bytes() for f in ("resultado.json", "traza.md", "LEEME.md")]
    _cli(entrada, tmp_path, relacion, *extra)
    assert antes == [(destino / f).read_bytes() for f in ("resultado.json", "traza.md", "LEEME.md")]


@pytest.mark.parametrize("relacion,extra", [
    ("competencia", ("--gamma", "1.01")), ("competencia", ("--gamma", "-0.1")), ("competencia", ("--gamma", "nan")),
    ("aditiva", ("--gamma", "-0.1")), ("aditiva", ("--gamma", "inf")), ("aditiva", ("--gamma", "nan")),
    ("aditiva", ("--q", "1")), ("competencia", ("--q", "-0.1"))])
def test_cli_2_parametro_invalido(entrada, tmp_path, capsys, relacion, extra):
    rc, destino = _cli(entrada, tmp_path, relacion, *extra)
    assert rc == 2 and "ERROR" in capsys.readouterr().err and not destino.exists()


def test_cli_2_entrada_invalida(tmp_path):
    malo = tmp_path / "malo.json"
    malo.write_text("{}", encoding="utf-8")
    assert _cli(malo, tmp_path, "aditiva")[0] == 2
    assert _cli(tmp_path / "no_existe.json", tmp_path, "competencia")[0] == 2


@pytest.mark.parametrize("relacion", ["aditiva", "competencia"])
def test_cli_3_certificado_o_restriccion_fallidos(entrada, tmp_path, monkeypatch, relacion):
    orig_c, orig_v = certificates.certificar_reparto, rounds.verificar_ronda
    with monkeypatch.context() as m:
        m.setattr(certificates, "certificar_reparto", lambda *a, **k: dict(orig_c(*a, **k), ok=False))
        rc, destino = _cli(entrada, tmp_path, relacion)
        assert rc == 3
        assert json.loads((destino / "resultado.json").read_text(encoding="utf-8"))["todo_cumple"] is False

    def viola(*a, **k):
        chk = orig_v(*a, **k)
        chk[2] = dict(chk[2], cumple=False)
        return chk

    with monkeypatch.context() as m:
        m.setattr(rounds, "verificar_ronda", viola)
        assert _cli(entrada, tmp_path, relacion)[0] == 3


def test_cli_3_cota_de_competencia_violada(entrada, tmp_path, monkeypatch):
    """Si la heuristica devolviera el reparto nulo, rho OPT_0 <= U falla y el codigo es 3."""
    orig = related.heuristica_competencia

    def nula(a, *r, **k):
        res = orig(a, *r, **k)
        res.x, res.utilidad, res.unidades_traza = [0] * len(a), 0.0, 0
        return res

    monkeypatch.setattr(related, "heuristica_competencia", nula)
    assert _cli(entrada, tmp_path, "competencia")[0] == 3


@pytest.mark.parametrize("relacion", ["aditiva", "competencia"])
@pytest.mark.parametrize("B,r", [(0, [2, 3]), (4, [0, 0]), (1, [1, 0])])
def test_casos_borde_B_cero_y_topes_cero(relacion, B, r):
    c = ejecutar_relacionados(instancia([1.0, 2.0], r, B, [(0, 1, 0.5)], n_rondas=2), relacion)
    related_exact.comparar_exacto_relacionados(c)
    assert c.ok
    if B == 0 or sum(r) == 0:
        assert c.utilidad_total == 0


# ------------------------------------------------------------ peor razon hallada (no es una cota demostrada)

def test_peor_razon_de_H_en_instancias_pequenas():
    """Busqueda aleatoria con semilla fija: la razon U(x^H)/OPT_gamma nunca baja de rho y H no siempre es optima."""
    rng = random.Random(20261105)
    peor = 1.0
    for _ in range(3000):
        n = rng.randint(2, 5)
        pares = [p for p in itertools.combinations(range(n), 2) if rng.random() < 0.5]
        a = [float(rng.randint(5, 10)) for _ in range(n)]
        B = rng.randint(1, 4)
        r = [rng.randint(1, 2) for _ in range(n)]
        res, ady = h_de(a, r, B, 1.0, pares)
        razon = res.utilidad / enumerar_competencia(a, r, B, 1.0, ady)[0]
        assert razon >= res.rho - TOL
        peor = min(peor, razon)
    assert 0.25 - TOL <= peor < 1.0

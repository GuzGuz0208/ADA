"""Variante (b), rondas con fallas (informe, seccion 7): contraejemplos, caso docente y umbral exacto."""
from __future__ import annotations

import itertools
import math
from pathlib import Path

import pytest

from ada_g2 import rounds
from ada_g2.generator import generar
from ada_g2.io import cargar, desde_dict
from ada_g2.rounds import ejecutar

JSON = Path(__file__).resolve().parents[1] / "project-docs" / "entrada_G2_red_15_nodos.json"


def inst(a, R, k, B, T=2, aristas=()):
    ids = [f"N{i}" for i in range(len(a))]
    return desde_dict({
        "parametros": {"numero_nodos": len(a), "numero_rondas": T, "cupo_participantes_por_ronda_k": k,
                       "presupuesto_ruido_por_ronda_B": B, "presupuesto_costos_participacion_por_ronda": 0},
        "grafo": [{"u": ids[i], "v": ids[j], "peso_influencia": 1.0} for i, j in aristas],
        "nodos": [{"id": ids[i], "coeficiente_utilidad": a[i], "presupuesto_total_nodo": R[i],
                   "costo_participacion": 1} for i in range(len(a))]})


ESTRELLAS = [(0, j) for j in (3, 4, 7, 8, 9)] + [(1, j) for j in (3, 4, 5, 6)] + [(2, j) for j in (7, 8, 9, 10)]
L2, L3 = math.log(2), math.log(3)


@pytest.mark.parametrize("nombre,args,politica,S,x,F,U", [
    # ce:vb-unif
    ("unif", ((1, 1), (2, 0), 1, 2), "concentrado", [[0], []], [(2,), ()], 1, L3),
    ("unif", ((1, 1), (2, 0), 1, 2), "uniforme", [[0], [0]], [(1,), (1,)], 2, 2 * L2),
    # ce:vb-tension
    ("tension", ((2, 1), (2, 8), 1, 4), "concentrado", [[0], [1]], [(2,), (4,)], 3, 2 * L3 + math.log(5)),
    ("tension", ((2, 1), (2, 8), 1, 4), "uniforme", [[0], [0]], [(1,), (1,)], 4, 4 * L2),
    # ce:vb-conc
    ("conc", ([.1] * 3 + [1] * 8, [2] + [100] * 10, 2, 4, 2, ESTRELLAS), "concentrado",
     [[0, 1], [1, 2]], [(2, 2), (2, 2)], 15.4, 0.4 * L3),
    ("conc", ([.1] * 3 + [1] * 8, [2] + [100] * 10, 2, 4, 2, ESTRELLAS), "uniforme",
     [[0, 1], [0, 1]], [(1, 3), (1, 3)], 14.4, 0.6 * L2),
])
def test_contraejemplos(nombre, args, politica, S, x, F, U):
    c = ejecutar(inst(*args), modo="k", politica=politica)
    assert [r.S for r in c.rondas] == S and [tuple(r.x.values()) for r in c.rondas] == x
    assert c.f_total == pytest.approx(F) and c.utilidad_total == pytest.approx(U)


def test_ej_vb_profesora_uniforme():
    """ej:vb-profesora: 6 unidades a cada participante en cada ronda, misma F y U = 136.2 ln 7 > U de concentrado."""
    i = cargar(JSON)
    u, c = ejecutar(i, politica="uniforme"), ejecutar(i)
    assert u.ok and all(set(r.x.values()) == {6} for r in u.rondas)
    assert [r.S for r in u.rondas] == [r.S for r in c.rondas] and u.f_total == pytest.approx(c.f_total)
    assert u.utilidad_total == pytest.approx(136.2 * math.log(7)) and u.utilidad_total > c.utilidad_total


class _Fallas:
    """Sustituye random.Random: el nodo 0 falla en la ronda t si patron[t] (es el unico nodo que se sortea)."""

    def __init__(self, patron):
        self.it = iter(patron)

    def random(self):
        return 0.0 if next(self.it) else 0.999


def _esperanza(q, politica, monkeypatch):
    U = F = 0.0
    for patron in itertools.product((True, False), repeat=2):
        monkeypatch.setattr(rounds.random, "Random", lambda seed, p=patron: _Fallas(p))
        c = ejecutar(inst((1, 1), (2, 0), 1, 2), modo="k", q=q, politica=politica, certificar=False)
        p = math.prod(q if falla else 1 - q for falla in patron)
        U, F = U + p * c.utilidad_total, F + p * c.f_total
    return U, F


@pytest.mark.parametrize("q,dif", [(0.1, 0.196531), (0.2, 0.119242), (0.3, 0.055817), (0.5, -0.029446)])
def test_prop_vb_umbral(q, dif, monkeypatch):
    """prop:vb-umbral: E[U_unif] - E[U_conc] = (1-q)((2-q) ln 2 - ln 3), enumerando los 4 patrones de falla."""
    (uu, fu), (uc, fc) = _esperanza(q, "uniforme", monkeypatch), _esperanza(q, "concentrado", monkeypatch)
    assert uu - uc == pytest.approx((1 - q) * ((2 - q) * L2 - L3), abs=1e-12)
    assert uu - uc == pytest.approx(dif, abs=1e-6)
    assert fu - fc == pytest.approx((1 - q) ** 2, abs=1e-12)
    assert (uu > uc) == (q < 2 - math.log2(3))


@pytest.mark.parametrize("politica", rounds.POLITICAS)
@pytest.mark.parametrize("q", [0.0, 0.2, 0.5])
def test_prop_vb_invariante_y_prop_vb_uniforme(politica, q):
    """x <= tope <= restante, sum_t x_it <= R_i; con uniforme, el gasto acumulado tras s rondas es <= s ceil(R_i/T) si q=0."""
    for s in range(1, 11):
        i = desde_dict(generar(12, rondas=4, k=4, B=20, seed=s))
        c = ejecutar(i, q=q, seed=s, politica=politica)
        acum = [0] * i.N
        for r in c.rondas:
            for n, v in r.x.items():
                assert 0 <= v <= r.topes[n] <= r.rem_antes[n]
                acum[n] += v
                if politica == "uniforme" and q == 0:
                    assert acum[n] <= r.t * math.ceil(i.R[n] / 4)
        assert all(acum[n] <= i.R[n] for n in range(i.N)) and c.ok

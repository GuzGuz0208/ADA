"""Hallazgo H5 (agent/PLAN_REVISION.md), CORREGIDO: el voraz por razon daba puntaje infinito a todo costo 0 y cortaba
con candidatos utiles todavia disponibles. Regresion de la instancia minima; el resto, en test_variante_a.py.

W = I_3 mas w_12 = w_21 = 1 (indices 0 y 1), a = (5, 4, 3), c = (0, 0, 1), todos candidatos, kmax = 3, Lmax = 10.
"""
from __future__ import annotations

import numpy as np
import pytest

from ada_g2 import select as sel
from helpers import optimo_bruto

W = np.eye(3)
W[0, 1] = W[1, 0] = 1.0
A = np.array([5.0, 4.0, 3.0])
C = [0, 0, 1]
CAND = np.ones(3, dtype=bool)


def test_referencia_criterio_ganancia_y_optimo():
    """El criterio 'ganancia' y el optimo valen 12; el mejor-de-3 tambien."""
    r = sel.voraz(W, A, C, CAND, 3, 10, "ganancia")
    assert r.f == pytest.approx(12.0) and sorted(r.S) == [0, 2]
    assert optimo_bruto(W, A, C, 3, 10) == pytest.approx(12.0)
    mejor = sel.seleccionar(W, A, C, CAND, 3, 10, "ambos").mejor
    assert mejor.f == pytest.approx(12.0)


def test_razon_no_para_mientras_haya_candidato_factible_con_ganancia_positiva():
    r = sel.voraz(W, A, C, CAND, 3, 10, "razon")
    costo = sum(C[i] for i in r.S)
    R = np.ones(3)
    for i in r.S:
        R *= 1.0 - W[i]
    gan = W @ (A * R)
    if len(r.S) < 3:                                   # quedan cupos
        for i in range(3):
            if i not in r.S and costo + C[i] <= 10:
                assert gan[i] <= 1e-12, (r.S, i, gan[i])     # ya nadie aporta
    assert r.f == pytest.approx(optimo_bruto(W, A, C, 3, 10))

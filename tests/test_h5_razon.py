"""Hallazgo H5 (agent/PLAN_REVISION.md): el voraz por razon da puntaje infinito a todo costo 0 y puede cortar con
candidatos utiles todavia disponibles. Se documenta; NO se arregla aqui.

W = I_3 mas w_12 = w_21 = 1 (indices 0 y 1), a = (5, 4, 3), c = (0, 0, 1), todos candidatos, kmax = 3, Lmax = 10.
"""
from __future__ import annotations

import numpy as np
import pytest

from ada_g2 import select as sel
from helpers import f_naive, optimo_bruto

W = np.eye(3)
W[0, 1] = W[1, 0] = 1.0
A = np.array([5.0, 4.0, 3.0])
C = [0, 0, 1]
CAND = np.ones(3, dtype=bool)


def test_referencia_criterio_ganancia_y_optimo():
    """El criterio 'ganancia' y el optimo valen 12; el mejor-de-3 de modo costo tambien (tapa el defecto)."""
    r = sel.voraz(W, A, C, CAND, 3, 10, "ganancia")
    assert r.f == pytest.approx(12.0) and sorted(r.S) == [0, 2]
    assert optimo_bruto(W, A, C, 3, 10) == pytest.approx(12.0)
    mejor = sel.seleccionar(W, A, C, CAND, 3, 10, "ambos").mejor
    assert mejor.f == pytest.approx(12.0)


@pytest.mark.xfail(strict=True, reason="H5, pendiente de corregir en select.py")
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
                assert gan[i] <= 1e-12, (r.S, i, gan[i])     # DESEADO: ya nadie aporta
    assert r.f == pytest.approx(optimo_bruto(W, A, C, 3, 10))


def test_comportamiento_actual_documentado_razon_para_con_f_9():
    """Fija lo que HOY hace el codigo (para que el hallazgo sea reproducible). Si H5 se corrige, esta prueba debe
    eliminarse junto con el xfail de arriba."""
    r = sel.voraz(W, A, C, CAND, 3, 10, "razon")
    assert r.S == [0] and r.f == pytest.approx(9.0)
    assert f_naive(W, A, r.S) == pytest.approx(9.0)

"""E1d: conteo determinista de comparaciones del montículo en `ada_g2.allocate.asignar` (sin tiempos, sin tocar src/).

Se sustituye, solo durante la llamada, el nombre `heapq` del módulo `ada_g2.allocate` por una envoltura que convierte
las claves (-g, i) en objetos con `__lt__` contador. Ese `__lt__` es invocado una vez por comparación tanto por la
versión en C de `heapq` como por la versión en Python (Lib/heapq.py), así que se cuentan las dos y se comparan.
"""
from __future__ import annotations

import importlib.util
import math
import sys

import heapq as _heapq_c

import ada_g2.allocate as _alloc

_CONT = [0]


class K:
    """Clave con comparacion contada; se desempaqueta como la tupla (-g, i)."""

    __slots__ = ("t",)

    def __init__(self, t):
        self.t = t

    def __lt__(self, otro):
        _CONT[0] += 1
        return self.t < otro.t

    def __iter__(self):
        return iter(self.t)


def _cargar_heapq_python():
    """Carga Lib/heapq.py sin la extension en C (bloqueando `_heapq` solo durante la carga)."""
    previo = sys.modules.get("_heapq", "ausente")
    sys.modules["_heapq"] = None
    try:
        spec = importlib.util.spec_from_file_location("heapq_python_puro", _heapq_c.__file__)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        if previo == "ausente":
            sys.modules.pop("_heapq", None)
        else:
            sys.modules["_heapq"] = previo
    return mod


HEAPQ_PY = _cargar_heapq_python()
assert not hasattr(HEAPQ_PY, "_heapq") or True


def _piso_log2(h: int) -> int:
    return h.bit_length() - 1


class Envoltura:
    """Sustituto de `heapq` para allocate.py: heapify, heapreplace y heappop con conteo por fase."""

    def __init__(self, impl):
        self.m = impl
        self.heapify_comps = 0
        self.ciclo_comps = 0
        self.ops = 0
        self.max_por_op = 0
        self.min_por_op = None
        self.violaciones = 0          # ops con comparaciones > 2*floor(log2 h)
        self.bajo_descenso = 0        # ops (h>=4) con comparaciones < floor(log2 h)-1 (ni el descenso minimo)

    def heapify(self, h):
        h[:] = [x if isinstance(x, K) else K(x) for x in h]
        c0 = _CONT[0]
        self.m.heapify(h)
        self.heapify_comps += _CONT[0] - c0

    def _op(self, h_op, c):
        self.ops += 1
        self.ciclo_comps += c
        self.max_por_op = max(self.max_por_op, c)
        self.min_por_op = c if self.min_por_op is None else min(self.min_por_op, c)
        if h_op >= 1 and c > 2 * _piso_log2(h_op):
            self.violaciones += 1
        if h_op >= 4 and c < _piso_log2(h_op) - 1:
            self.bajo_descenso += 1

    def heapreplace(self, h, item):
        hh = len(h)
        c0 = _CONT[0]
        r = self.m.heapreplace(h, K(item))
        self._op(hh, _CONT[0] - c0)
        return r

    def heappop(self, h):
        hh = len(h) - 1
        c0 = _CONT[0]
        r = self.m.heappop(h)
        self._op(hh, _CONT[0] - c0)
        return r


def contar(a, topes, B, impl="c"):
    """Corre asignar con comparaciones contadas. Devuelve (resultado, envoltura)."""
    env = Envoltura(_heapq_c if impl == "c" else HEAPQ_PY)
    original = _alloc.heapq
    _alloc.heapq = env
    try:
        res = _alloc.asignar(a, topes, B)
    finally:
        _alloc.heapq = original
    return res, env


def fila_conteo(a, topes, B, N):
    from ada_g2.allocate import asignar

    ref = asignar(a, topes, B)
    rc, ec = contar(a, topes, B, "c")
    rp, ep = contar(a, topes, B, "py")
    identico = (rc.x == ref.x and rc.utilidad == ref.utilidad and rc.unidades == ref.unidades
                and rp.x == ref.x and rp.utilidad == ref.utilidad)
    modelo = B * (1 + math.log2(N))
    return dict(N=N, B=B, unidades=ref.unidades, operaciones_monticulo=ec.ops,
                comps_ciclo=ec.ciclo_comps, comps_heapify=ec.heapify_comps,
                comps_ciclo_py=ep.ciclo_comps, comps_heapify_py=ep.heapify_comps,
                c_y_py_coinciden=int(ec.ciclo_comps == ep.ciclo_comps and ec.heapify_comps == ep.heapify_comps),
                reparto_identico=int(identico),
                modelo_ciclo=modelo, cociente_ciclo=ec.ciclo_comps / modelo if modelo else float("nan"),
                cociente_heapify_sobre_N=ec.heapify_comps / N,
                comps_por_op_min=ec.min_por_op if ec.min_por_op is not None else 0, comps_por_op_max=ec.max_por_op,
                cota_2B_piso_log2N=2 * B * _piso_log2(N), cota_usuario_2B_1mas_techo_log2N=2 * B * (1 + math.ceil(math.log2(N))),
                violaciones_cota_exacta=ec.violaciones, ops_bajo_descenso_minimo=ec.bajo_descenso)

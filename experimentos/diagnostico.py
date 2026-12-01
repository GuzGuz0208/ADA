"""Diagnosticos de las anomalias de E1a y E2a (medicion separada; NO modifica src/).

E1a: se cronometran por separado las fases de `asignar` (se replican sus lineas con las mismas funciones de
ada_g2.model) y se compara la suma con la llamada real. Tambien se mide `asignar` con B=0 (solo la parte Theta(N)).
E2a: producto W@(a*R) frente al resto de trabajo de Python por paso de `select.voraz` (lista `evaluados`, etc.).
"""
from __future__ import annotations

import gc
import heapq
import statistics
import time

import numpy as np

from ada_g2.allocate import asignar
from ada_g2.model import ganancia_marginal, utilidad
from ada_g2.select import seleccionar


def _med(fn, reps):
    fn()
    ts = []
    for _ in range(reps):
        gc.collect()
        t0 = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t0)
    return statistics.median(ts)


def diag_E1(Ns, B, reps, instancia):
    """instancia(N) -> (a, topes). Devuelve filas por N con tiempos de fase en ms y ns por nodo/iteracion."""
    filas = []
    for N in Ns:
        a, topes = instancia(N)
        t_total = _med(lambda: asignar(a, topes, B), reps)
        t_b0 = _med(lambda: asignar(a, topes, 0), reps)

        def f_comp():
            return [(-ganancia_marginal(a[i], 0), i) for i in range(N) if topes[i] > 0]

        heap0 = f_comp()
        t_comp = _med(f_comp, reps)

        def f_heapify():
            h = list(heap0)
            heapq.heapify(h)
            return h

        t_copy = _med(lambda: list(heap0), reps)
        t_heapify = _med(f_heapify, reps) - t_copy
        x = [min(B, 5)] * N
        t_sum = _med(lambda: sum(utilidad(a[i], x[i]) for i in range(N)), reps)

        def f_bucle():                                   # solo el ciclo de B iteraciones (sin traza ni objetos)
            h = list(heap0)
            heapq.heapify(h)
            xx = [0] * N
            paso = 0
            while paso < B and h:
                negg, i = h[0]
                paso += 1
                xx[i] += 1
                heapq.heapreplace(h, (-ganancia_marginal(a[i], xx[i]), i))

        t_bucle = _med(f_bucle, reps) - t_copy - t_heapify
        filas.append(dict(N=N, B=B, asignar_ms=t_total * 1e3, asignar_B0_ms=t_b0 * 1e3, comprension_ms=t_comp * 1e3,
                          heapify_ms=t_heapify * 1e3, suma_utilidades_ms=t_sum * 1e3,
                          bucle_sin_traza_ms=t_bucle * 1e3,
                          resto_ms=(t_total - t_b0) * 1e3,
                          asignar_B0_ns_por_nodo=t_b0 * 1e9 / N,
                          comprension_ns_por_nodo=t_comp * 1e9 / N, heapify_ns_por_nodo=t_heapify * 1e9 / N,
                          suma_ns_por_nodo=t_sum * 1e9 / N,
                          bucle_ns_por_iter=t_bucle * 1e9 / B, resto_ns_por_iter=(t_total - t_b0) * 1e9 / B))
    return filas


def diag_gc(Ns, B, reps, instancia):
    filas = []
    for N in Ns:
        a, topes = instancia(N)
        res = {}
        for activo in (True, False):
            asignar(a, topes, B)
            ts = []
            for _ in range(reps):
                gc.collect()
                if not activo:
                    gc.disable()
                t0 = time.perf_counter()
                asignar(a, topes, B)
                ts.append(time.perf_counter() - t0)
                gc.enable()
            res[activo] = statistics.median(ts)
        filas.append(dict(N=N, B=B, gc_activo_ms=res[True] * 1e3, gc_inactivo_ms=res[False] * 1e3,
                          sobrecoste_gc=res[True] / res[False] - 1))
    return filas


def diag_E2(Ns, reps, matriz):
    """matriz(N) -> (W, a). Mediciones INTERCALADAS (misma ronda): producto, lista `evaluados`, seleccionar con k=1 y k=3.

    Se repite `reps` veces (>=30) y se informan medianas y minimos. `t_k1` incluye un producto, un paso completo y el
    costo fijo de la llamada; por construccion debe cumplirse producto <= t_k1 (si no, hay ruido: se marca).
    """
    filas = []
    for N in Ns:
        W, a = matriz(N)
        R = np.ones(N)
        fact = np.ones(N, dtype=bool)
        gan = W @ (a * R)
        cand = np.ones(N, dtype=bool)
        c = [1] * N
        fns = {
            "mv": lambda: W @ (a * R),
            "ev": lambda: [(int(j), float(gan[j])) for j in np.flatnonzero(fact)],
            "k1": lambda: seleccionar(W, a, c, cand, 1, 10**9, "k"),
            "k3": lambda: seleccionar(W, a, c, cand, 3, 10**9, "k"),
        }
        ts = {k: [] for k in fns}
        for f in fns.values():
            f()
        gc.collect()
        for _ in range(reps):
            for k, f in fns.items():
                t0 = time.perf_counter()
                f()
                ts[k].append(time.perf_counter() - t0)
        med = {k: statistics.median(v) for k, v in ts.items()}
        mn = {k: min(v) for k, v in ts.items()}
        filas.append(dict(N=N, reps=reps, matriz_MB=W.nbytes / 1e6,
                          matvec_ms=med["mv"] * 1e3, matvec_min_ms=mn["mv"] * 1e3, matvec_max_ms=max(ts["mv"]) * 1e3,
                          lista_evaluados_ms=med["ev"] * 1e3, lista_min_ms=mn["ev"] * 1e3,
                          lista_sobre_matvec=med["ev"] / med["mv"], lista_sobre_matvec_min=mn["ev"] / mn["mv"],
                          t_k1_ms=med["k1"] * 1e3, t_k1_min_ms=mn["k1"] * 1e3,
                          paso_ms=(med["k3"] - med["k1"]) / 2 * 1e3,
                          matvec_sobre_k1=med["mv"] / med["k1"], matvec_sobre_paso=med["mv"] / ((med["k3"] - med["k1"]) / 2)
                          if med["k3"] > med["k1"] else float("nan"),
                          consistente=int(med["mv"] <= med["k1"])))
    return filas


def diag_E3b_op(Ms, N, V, reps, matriz):
    """Costo por elemento de las operaciones que `fuerza_bruta` hace por visita (aw*R, W[i]@aR, R*(1-W[i])) aisladas.

    matriz(M) -> (W N x M, aw). Si el salto de E3b entre M=3e4 y M=1e5 aparece tambien aqui, es de NumPy/memoria y no del algoritmo.
    """
    filas = []
    for M in Ms:
        W, aw = matriz(M)
        R = np.ones(M)

        def visita():
            aR = aw * R
            g = float(W[1] @ aR)
            return g, R * (1.0 - W[1])

        t = []
        visita()
        gc.collect()
        for _ in range(reps):
            t0 = time.perf_counter()
            for _ in range(50):
                visita()
            t.append((time.perf_counter() - t0) / 50)
        med = statistics.median(t)
        filas.append(dict(M=M, N=N, V=V, visita_aislada_us=med * 1e6, ns_por_elemento=med * 1e9 / M,
                          bytes_array_KB=M * 8 / 1024, W_MB=W.nbytes / 1e6))
    return filas

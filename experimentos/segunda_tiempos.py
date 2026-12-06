"""Medicion de tiempos de la segunda entrega: cada pieza en >= 5 tamanos, contrastada con su T(n).

Uso (desde la raiz):  python -m experimentos.segunda_tiempos
Salida: results/segunda_entrega/experimentos/tiempos.csv y RESUMEN.md. Semilla fija 20261105.
Pendiente esperada en log-log (tiempo vs tamano que se hace crecer, lo demas fijo):
  V1 voraz por razon, N creciente ............ O(N^2 tau)            -> pendiente ~2
  V2 rondas, B creciente (N, k, T fijos) ..... O(T(Nk tau+N+B log N)) -> pendiente ~1 (en B)
  V3 aditivo, B creciente .................... O(N + m + B log N)    -> pendiente ~1
  V3 competencia (heuristica H), N creciente . O(B^2 N (N+m))        -> pendiente ~2 (B fijo, m ~ N)
"""
from __future__ import annotations

import csv
import math
import random
import statistics
import time
from pathlib import Path

from ada_g2 import segunda as sg

SEMILLA = 20261105
REP = 7
OUT = Path("results/segunda_entrega/experimentos")


def tabla(rng, r):
    g = sorted((rng.randint(1, 30) for _ in range(r)), reverse=True)
    t = [0]
    for v in g:
        t.append(t[-1] + v)
    return t


def medir(f):
    f()
    v = []
    for _ in range(REP):
        t0 = time.perf_counter()
        f()
        v.append(time.perf_counter() - t0)
    return statistics.median(v)


def pendiente(xs, ys):
    lx, ly = [math.log(x) for x in xs], [math.log(y) for y in ys]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


def inst_v1(rng, n):
    return {"nodos": [{"id": f"N{i}", "costo_participacion": rng.randint(1, 10),
                       "cubre": rng.sample(range(4 * n), 5)} for i in range(n)], "W": 3 * n}


def inst_v2(rng, B):
    n = 20
    return {"nodos": [{"id": f"N{i}", "presupuesto_total_nodo": B, "utilidad": tabla(rng, B),
                       "cubre": rng.sample(range(80), 5)} for i in range(n)],
            "T": 4, "k": 10, "B": B, "fallas_fijadas": None, "q": 0.1, "semilla": SEMILLA}


def inst_ad(rng, B):
    n = 100
    return {"nodos": [{"id": f"N{i}", "presupuesto_total_nodo": 1000, "utilidad": tabla(rng, 1000)} for i in range(n)],
            "B": B, "gamma": 1, "h": tabla(rng, 1000), "aristas": [(i, i + 1) for i in range(n - 1)]}


def inst_co(rng, n):
    return {"nodos": [{"id": f"N{i}", "presupuesto_total_nodo": 3, "utilidad": tabla(rng, 3)} for i in range(n)],
            "B": 6, "gamma": 1, "aristas": [(i, i + 1) for i in range(n - 1)]}


def main():
    rng = random.Random(SEMILLA)
    piezas = [
        ("V1 voraz por razon", "N", [50, 100, 200, 400, 800], inst_v1,
         lambda d: sg.voraz_razon(d["nodos"], d["W"]), 2),
        ("V2 rondas (dos politicas)", "B", [5000, 10000, 20000, 40000, 80000], inst_v2,
         lambda d: [sg.variante_2(d, p, sg.Cronometro()) for p in sg.POLITICAS], 1),
        ("V3 aditivo (voraz)", "B", [5000, 10000, 20000, 40000, 80000],
         lambda rng, B: (_ad(inst_ad(rng, B)), B),          # tablas agrupadas armadas FUERA del cronometro
         lambda d: sg.reparto_tabla(*d[0], d[1]), 1),
        ("V3 competencia (heuristica H sin exacto)", "N", [10, 20, 30, 40, 60], inst_co, _heur, 2),
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    filas, md = [], ["# Tiempos de la segunda entrega", "", f"Semilla {SEMILLA}, mediana de {REP} repeticiones "
                     "(mas 1 de calentamiento).", "", "| pieza | tamano | valores | pendiente medida | esperada |",
                     "|---|---|---|---|---|"]
    for nombre, var, tams, gen, f, esp in piezas:
        ts = []
        for t in tams:
            d = gen(rng, t)
            s = medir(lambda: f(d))
            ts.append(s)
            filas.append([nombre, var, t, f"{s * 1e3:.4f}"])
            print(f"{nombre:45s} {var}={t:6d}  {s * 1e3:10.3f} ms", flush=True)
        p = pendiente(tams, ts)
        md.append(f"| {nombre} | {var} | {tams} | {p:.3f} | ~{esp} |")
    with open(OUT / "tiempos.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["pieza", "variable", "tamano", "mediana_ms"])
        w.writerows(filas)
    (OUT / "RESUMEN.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


def _ad(d):
    ady = sg.vecinos(len(d["nodos"]), d["aristas"])
    w = [[nd["utilidad"][x] + d["gamma"] * len(ady[j]) * d["h"][x] for x in range(1001)] for j, nd in enumerate(d["nodos"])]
    return w, [1000] * len(w), list(range(len(w)))


def _heur(d):
    tablas = [nd["utilidad"] for nd in d["nodos"]]
    topes = [3] * len(tablas)
    ady = sg.vecinos(len(tablas), d["aristas"])
    xb, _ = sg.voraz_competencia(tablas, topes, d["B"], d["gamma"], ady)
    return sg.busqueda_local(tablas, topes, d["B"], d["gamma"], ady, xb)


if __name__ == "__main__":
    main()

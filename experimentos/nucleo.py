"""Nucleo del arnes experimental: instancias, medicion, ajuste, graficas y resumen.

No modifica src/ada_g2: solo lo importa. Todo numero sale de la ejecucion (semilla fija).
"""
from __future__ import annotations

import argparse
import csv
import gc
import json
import math
import os
import platform
import statistics
import sys
import time
from math import comb
from pathlib import Path

import numpy as np
from scipy.optimize import nnls

import ada_g2
from ada_g2.allocate import asignar
from ada_g2.exact import dp_reparto, fuerza_bruta
from ada_g2.generator import instancia_ajustada
from ada_g2.select import seleccionar

from . import NUMPY_PREIMPORTADO

RAIZ = Path(__file__).resolve().parent.parent
SEMILLA = 20261105
VERSION = "v" + ada_g2.__version__
COTA_E = 1.0 - 1.0 / math.e
GC_POR_REP = True   # gc.collect() antes de cada repeticion (fuera del cronometro); en --rapido solo una vez por punto

# ---------------------------------------------------------------- tamanos
TAM = {
    "completo": {
        "E1a": dict(B=2000, Ns=[100, 200, 400, 800, 1600, 3200, 6400, 12800, 25600, 51200, 102400]),
        "E1c": dict(B=20000, Ns=[100, 200, 400, 800, 1600, 3200, 6400, 12800, 25600, 51200, 102400]),
        "E1b": dict(N=1000, Bs=[1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000, 256000]),
        "E2a": dict(k=10, Ns=[100, 200, 400, 800, 1600, 3200, 6400]),
        "E2b": dict(N=800, ks=[5, 10, 20, 40, 80, 160, 320]),
        "E3": dict(Ns=[9, 12, 15, 18, 21, 24]),
        "E4": dict(por_familia=200),
        "E5": dict(n=500),
        "D": dict(Ns1=[100, 400, 1600, 6400, 25600, 102400], B1=20000, Ns2=[100, 200, 400, 800, 1600, 3200], reps=9),
        "reps": {"E1": 7, "E2": 7, "E3": 5},
    },
    "rapido": {
        "E1a": dict(B=200, Ns=[20, 40, 80, 160, 320, 640]),
        "E1c": dict(B=2000, Ns=[20, 40, 80, 160, 320, 640]),
        "E1b": dict(N=40, Bs=[50, 100, 200, 400, 800, 1600]),
        "E2a": dict(k=3, Ns=[20, 40, 80, 160, 320, 640]),
        "E2b": dict(N=60, ks=[2, 4, 8, 16, 32, 48]),
        "E3": dict(Ns=[6, 7, 8, 9, 10, 11]),
        "E4": dict(por_familia=12),
        "E5": dict(n=25),
        "D": dict(Ns1=[40, 80, 160], B1=200, Ns2=[40, 80, 160], reps=5),
        "reps": {"E1": 5, "E2": 5, "E3": 5},
    },
}


# ---------------------------------------------------------------- utilidades
def rng_de(semilla: int, *clave: int) -> np.random.Generator:
    return np.random.default_rng([semilla, *clave])


def medir(fn, reps: int):
    """Un calentamiento sin medir y `reps` mediciones con perf_counter. Devuelve (tiempos, resultado)."""
    res = fn()
    ts = []
    gc.collect()
    for _ in range(reps):
        if GC_POR_REP:
            gc.collect()
        t0 = time.perf_counter()
        res = fn()
        ts.append(time.perf_counter() - t0)
    return ts, res


def estad(ts):
    med = statistics.median(ts)
    mad = statistics.median(abs(t - med) for t in ts)
    return dict(reps=len(ts), mediana_s=med, minimo_s=min(ts), maximo_s=max(ts), mad_s=mad)


def matriz_pesos(n: int, rng) -> np.ndarray:
    """W simetrica, diagonal 1, w_ij ~ U[0.1,0.9] redondeado a 2 decimales (distribucion del generador)."""
    W = np.empty((n, n))
    for i in range(n):
        fila = np.round(rng.uniform(0.1, 0.9, n - i - 1), 2)
        W[i, i + 1:] = fila
        W[i + 1:, i] = fila
        W[i, i] = 1.0
    return W


def coef_a(m: int, rng) -> np.ndarray:
    """a_i ~ U[5,15] a 1 decimal (distribucion del generador)."""
    return np.round(rng.uniform(5.0, 15.0, m), 1)


def escribir_csv(ruta: Path, filas: list):
    if not filas:
        return
    cols = list(filas[0].keys())
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in filas:
            w.writerow({c: (repr(r[c]) if isinstance(r[c], float) else r[c]) for c in cols})


# ---------------------------------------------------------------- barridos de tiempo
def _res_rep(r):
    return dict(utilidad=r.utilidad, unidades=r.unidades, pasos_monticulo=r.pasos_monticulo)


def _res_sel(r):
    return dict(f=r.mejor.f, tam_S=len(r.mejor.S), ultimo=r.mejor.S[-1] if r.mejor.S else -1)


def _terminos_rep(p):
    return [p["N"], p["B"] * (1 + math.log2(p["N"]))]


def spec_E1a(cfg, semilla):
    B0 = cfg["B"]

    def construir(N, i):
        rng = rng_de(semilla, 11, N)
        a = [float(x) for x in coef_a(N, rng)]
        topes = [B0 + 1 + int(x) for x in rng.integers(0, 10, N)]       # r_i > B
        return (lambda: asignar(a, topes, B0)), dict(N=N, B=B0)

    return dict(barrido="E1a", xcol="N", xlabel="Número de nodos N", sizes=cfg["Ns"], construir=construir,
                p_de_x=lambda x: dict(N=x, B=B0), terminos=_terminos_rep,
                nombres=["c1 (s por nodo)", "c2 (s por B(1+log2 N))"], nominal=1.0,
                titulo=f"E1a reparto: N creciente, B={B0}, topes r_i>B", resultado=_res_rep)


def spec_E1c(cfg, semilla):
    """E1c = E1a con B grande para que el termino B(1+log N) domine en todo el rango."""
    s = spec_E1a(cfg, semilla)
    B0 = cfg["B"]
    s.update(barrido="E1c", titulo=f"E1c reparto: N creciente, B={B0} (grande), topes r_i>B")
    return s


def spec_E1b(cfg, semilla):
    N0 = cfg["N"]

    def construir(B, i):
        rng = rng_de(semilla, 12, B)
        a = [float(x) for x in coef_a(N0, rng)]
        topes = [B + 1 + int(x) for x in rng.integers(0, 10, N0)]
        return (lambda: asignar(a, topes, B)), dict(N=N0, B=B)

    return dict(barrido="E1b", xcol="B", xlabel="Presupuesto de ruido B (unidades)", sizes=cfg["Bs"],
                construir=construir, p_de_x=lambda x: dict(N=N0, B=x), terminos=_terminos_rep,
                nombres=["c1 (s por nodo)", "c2 (s por B(1+log2 N))"], nominal=1.0,
                titulo=f"E1b reparto: B creciente, N={N0}, topes r_i>B", resultado=_res_rep)


def spec_E2a(cfg, semilla):
    k0 = cfg["k"]

    def construir(N, i):
        rng = rng_de(semilla, 21, N)
        W = matriz_pesos(N, rng)
        a = coef_a(N, rng)
        c = [int(x) for x in rng.integers(2, 8, N)]
        cand = np.ones(N, dtype=bool)
        return (lambda: seleccionar(W, a, c, cand, k0, 10**9, "k")), dict(N=N, M=N, k=k0)

    return dict(barrido="E2a", xcol="N", xlabel="Número de nodos N (= M)", sizes=cfg["Ns"], construir=construir,
                p_de_x=lambda x: dict(N=x, M=x, k=k0), terminos=lambda p: [p["k"] * p["N"] * p["M"]],
                nombres=["c (s por k·N·M)"], nominal=2.0,
                terminos_ext=lambda p: [p["k"] * p["N"] * p["M"], p["k"] * p["N"], 1.0],
                nombres_ext=["c (k·N·M)", "c' (k·N)", "c'' (constante)"], titulo=f"E2a voraz modo k: N creciente, k={k0}, M=N",
                resultado=_res_sel)


def spec_E2b(cfg, semilla):
    N0 = cfg["N"]

    def construir(k, i):
        rng = rng_de(semilla, 22, N0)           # misma instancia para todos los k
        W = matriz_pesos(N0, rng)
        a = coef_a(N0, rng)
        c = [int(x) for x in rng.integers(2, 8, N0)]
        cand = np.ones(N0, dtype=bool)
        return (lambda: seleccionar(W, a, c, cand, k, 10**9, "k")), dict(N=N0, M=N0, k=k)

    return dict(barrido="E2b", xcol="k", xlabel="Cupo k (pasos del voraz)", sizes=cfg["ks"], construir=construir,
                p_de_x=lambda x: dict(N=N0, M=N0, k=x), terminos=lambda p: [p["k"] * p["N"] * p["M"]],
                nombres=["c (s por k·N·M)"], nominal=1.0,
                terminos_ext=lambda p: [p["k"] * p["N"] * p["M"], p["k"] * p["N"], 1.0],
                nombres_ext=["c (k·N·M)", "c' (k·N)", "c'' (constante)"], titulo=f"E2b voraz modo k: k creciente, N=M={N0}",
                resultado=_res_sel)


def _V(p):
    return sum(comb(p["N"], r) for r in range(0, p["k"] + 1))


def spec_E3(cfg, semilla):
    def construir(N, i):
        rng = rng_de(semilla, 31, N)
        W = matriz_pesos(N, rng)
        a = coef_a(N, rng)
        c = [1] * N
        k = N // 3
        cands = list(range(N))
        return (lambda: fuerza_bruta(W, a, c, cands, k, float("inf"), max_visitas=10**8)), dict(N=N, M=N, k=k)

    return dict(barrido="E3", xcol="N", xlabel="Número de nodos N (k = ⌊N/3⌋)", sizes=cfg["Ns"], construir=construir,
                p_de_x=lambda x: dict(N=int(x), M=int(x), k=int(x) // 3), terminos=lambda p: [p["M"] * _V(p)],
                nombres=["c (s por M·V)"], nominal=None,
                terminos_ext=lambda p: [p["M"] * _V(p), float(_V(p)), 1.0],
                nombres_ext=["c (M·V)", "c' (V)", "c'' (constante)"], entero=True, logy=True,
                titulo="E3 fuerza bruta modo k: N creciente, k=⌊N/3⌋ (sin poda por costo)",
                resultado=lambda r: dict(f=r.f, visitados=r.visitados, teorico=r.teorico))


# ---------------------------------------------------------------- ajuste
def ajustar(X, t):
    """Minimos cuadrados no negativos del error RELATIVO: min sum ((X c - t)/t)^2, c>=0."""
    X = np.asarray(X, float)
    t = np.asarray(t, float)
    c, _ = nnls(X / t[:, None], np.ones_like(t))
    pred = X @ c
    ss_res = float(np.sum((t - pred) ** 2))
    ss_tot = float(np.sum((t - t.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    return c, pred, r2, float(np.max(np.abs(pred / t - 1.0)))


def pendiente(x, y):
    if len(x) < 2:
        return float("nan")
    return float(np.polyfit(np.log(np.asarray(x, float)), np.log(np.asarray(y, float)), 1)[0])


def correr_barrido(spec, reps, semilla, salida: Path, graficas: bool):
    filas, X, Xe, ts_med = [], [], [], []
    for i, x in enumerate(spec["sizes"]):
        fn, p = spec["construir"](x, i)
        ts, res = medir(fn, reps)
        e = estad(ts)
        fila = dict(experimento=spec["barrido"], semilla=semilla, version=VERSION, **p, **e)
        fila.update(spec["resultado"](res))
        filas.append(fila)
        X.append(spec["terminos"](p))
        if "terminos_ext" in spec:
            Xe.append(spec["terminos_ext"](p))
        ts_med.append(e["mediana_s"])
        print(f"  {spec['barrido']} {spec['xcol']}={x:>7} mediana={e['mediana_s']*1e3:10.3f} ms "
              f"[{e['minimo_s']*1e3:.3f}, {e['maximo_s']*1e3:.3f}]", flush=True)
        del fn
    X = np.array(X, float)
    t = np.array(ts_med)
    c, pred, r2, errmax = ajustar(X, t)
    xs = np.array(spec["sizes"], float)
    modelo_T = X.sum(axis=1)
    for f, mt, pr in zip(filas, modelo_T, pred):
        f["modelo_T"] = float(mt)
        f["cociente_s_por_unidad"] = f["mediana_s"] / float(mt)
        f["modelo_ajustado_s"] = float(pr)
        f["cociente_ajuste"] = f["mediana_s"] / float(pr) if pr > 0 else float("nan")
    mitad = len(xs) // 2
    q = t / modelo_T
    aj = dict(
        barrido=spec["barrido"], xcol=spec["xcol"], puntos=len(xs), rango=float(xs[-1] / xs[0]),
        constantes="; ".join(f"{n}={v:.4e}" for n, v in zip(spec["nombres"], c)),
        r2=r2, err_rel_max=errmax,
        pend_todos=pendiente(xs, t), pend_mitad_sup=pendiente(xs[mitad:], t[mitad:]),
        pend_nominal=spec["nominal"] if spec["nominal"] is not None else float("nan"),
        pend_modelo_todos=pendiente(xs, modelo_T), pend_modelo_mitad_sup=pendiente(xs[mitad:], modelo_T[mitad:]),
        pend_t_vs_modelo=pendiente(modelo_T, t),
        cociente_max_sobre_min=float(q.max() / q.min()),
        cociente_ult_sobre_prim=float(q[-1] / q[0]),
        cociente_mitad_sup_max_sobre_min=float(q[mitad:].max() / q[mitad:].min()),
    )
    if Xe:                                   # diagnostico (HIPOTESIS de sobrecoste): modelo ampliado, no es el T(n) del informe
        ce, prede, r2e, erre = ajustar(Xe, t)
        aj["ext_constantes"] = "; ".join(f"{n}={v:.4e}" for n, v in zip(spec["nombres_ext"], ce))
        aj["ext_r2"] = r2e
        aj["ext_err_rel_max"] = erre
        for f, pr in zip(filas, prede):
            f["modelo_ampliado_s"] = float(pr)
            f["cociente_ampliado"] = f["mediana_s"] / float(pr) if pr > 0 else float("nan")
    sufijo = f"seed{semilla}_{VERSION}"
    escribir_csv(salida / f"{spec['barrido']}_{sufijo}.csv", filas)
    if graficas:
        graficar(spec, filas, c, salida / f"{spec['barrido']}_{sufijo}.png")
    return filas, aj


# ---------------------------------------------------------------- graficas
def graficar(spec, filas, c, ruta: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    xs = np.array([f[spec["xcol"]] for f in filas], float)
    t = np.array([f["mediana_s"] for f in filas])
    lo = t - np.array([f["minimo_s"] for f in filas])
    hi = np.array([f["maximo_s"] for f in filas]) - t
    xx = np.geomspace(xs.min(), xs.max(), 200)
    if spec.get("entero"):
        xx = np.unique(np.rint(xx))
    curva = np.array([float(np.dot(c, spec["terminos"](spec["p_de_x"](x)))) for x in xx])
    ratio = np.array([f["cociente_ajuste"] for f in filas])

    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
    for a_ in ax[:2]:
        a_.errorbar(xs, t, yerr=[lo, hi], fmt="o", color="black", mfc="white", capsize=3,
                    label="Medición (mediana; barra mín–máx)")
        a_.plot(xx, curva, "-", color="0.35", lw=1.4, label="Modelo ajustado c·T(n)")
        a_.grid(alpha=0.3, which="both")
        a_.set_xlabel(spec["xlabel"])
        a_.set_ylabel("Tiempo de ejecución (s)")
    if spec.get("logy"):
        ax[0].set_yscale("log")
        ax[0].set_title("Eje y logarítmico")
    else:
        ax[0].set_title("Escala lineal")
    ax[1].set_xscale("log")
    ax[1].set_yscale("log")
    ax[1].set_title("Escala log–log")
    ax[0].legend(fontsize=8)
    ax[2].plot(xs, ratio, "s--", color="black", mfc="0.6")
    ax[2].axhline(1.0, color="0.4", ls=":")
    ax[2].set_xscale("log")
    ax[2].set_xlabel(spec["xlabel"])
    ax[2].set_ylabel("Tiempo medido / modelo ajustado")
    ax[2].set_title("Cociente (ideal: constante = 1)")
    ax[2].grid(alpha=0.3, which="both")
    fig.suptitle(spec["titulo"], fontsize=11)
    fig.tight_layout()
    fig.savefig(ruta, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------- E4 y E5
FAMILIAS = ("cobertura01_dispersa", "pesos_aleatorios", "grafo_ralo")


def _familia(nombre, rng, idx):
    """Devuelve (W, a, k) de una instancia pequena de la familia."""
    k = (2, 3, 4)[idx % 3]
    if nombre == "cobertura01_dispersa":
        n, m = 12, 20
        W = (rng.random((n, m)) < 0.2).astype(float)
        a = rng.integers(1, 11, m).astype(float)
    elif nombre == "pesos_aleatorios":
        n = m = 12
        W = matriz_pesos(n, rng)
        a = coef_a(m, rng)
    elif nombre == "grafo_ralo":
        n = m = 14
        W = np.eye(n)
        for i in range(n):
            for j in range(i + 1, n):
                if rng.random() < 0.15:
                    W[i, j] = W[j, i] = round(float(rng.uniform(0.1, 0.9)), 2)
        a = coef_a(m, rng)
    else:
        raise ValueError(nombre)
    return W, a, k


def _voraz_y_optimo(W, a, k):
    n = W.shape[0]
    g = seleccionar(W, a, [1] * n, np.ones(n, dtype=bool), k, 10**9, "k").mejor.f
    o = fuerza_bruta(W, a, [1] * n, list(range(n)), k, float("inf"), max_visitas=10**7).f
    return g, o


def correr_E4(cfg, semilla, salida: Path, graficas: bool):
    filas, nulos = [], {}
    for fi, fam in enumerate(FAMILIAS):
        rng = rng_de(semilla, 41, fi)
        hechas = 0
        nulos[fam] = 0
        while hechas < cfg["por_familia"]:
            W, a, k = _familia(fam, rng, hechas)
            g, o = _voraz_y_optimo(W, a, k)
            if o <= 1e-12:
                nulos[fam] += 1                 # optimo nulo: razon indefinida; se re-sortea y se cuenta
                continue
            cota = 1 - (1 - 1 / k) ** k
            filas.append(dict(experimento="E4", familia=fam, semilla=semilla, version=VERSION, idx=hechas,
                              N=W.shape[0], M=W.shape[1], k=k, f_voraz=g, f_optimo=o, razon=g / o, cota=cota,
                              bajo_cota=int(g / o < cota - 1e-12), bajo_1_menos_1_sobre_e=int(g / o < COTA_E - 1e-12)))
            hechas += 1
    ajust = []
    for k in (2, 3, 4, 5):
        W, a, m = instancia_ajustada(k)
        g, o = _voraz_y_optimo(W, a, k)
        cota = 1 - (1 - 1 / k) ** k
        ajust.append(dict(experimento="E4_ajustada", familia="instancia_ajustada", semilla=semilla, version=VERSION,
                          idx=k, N=W.shape[0], M=W.shape[1], k=k, f_voraz=g, f_optimo=o, razon=g / o, cota=cota,
                          dif_razon_cota=g / o - cota, bajo_cota=int(g / o < cota - 1e-12),
                          bajo_1_menos_1_sobre_e=int(g / o < COTA_E - 1e-12)))
    suf = f"seed{semilla}_{VERSION}"
    escribir_csv(salida / f"E4_razones_{suf}.csv", filas)
    escribir_csv(salida / f"E4_ajustada_{suf}.csv", ajust)
    res = []
    for fam in (*FAMILIAS, "TODAS"):
        sel = [f for f in filas if fam == "TODAS" or f["familia"] == fam]
        r = [f["razon"] for f in sel]
        res.append(dict(familia=fam, instancias=len(r), minimo=min(r), mediana=statistics.median(r), maximo=max(r),
                        bajo_cota=sum(f["bajo_cota"] for f in sel),
                        bajo_1_menos_1_sobre_e=sum(f["bajo_1_menos_1_sobre_e"] for f in sel),
                        optimos_nulos_resorteados=sum(nulos.values()) if fam == "TODAS" else nulos[fam]))
    escribir_csv(salida / f"E4_resumen_{suf}.csv",
                 [dict(experimento="E4", semilla=semilla, version=VERSION, **x) for x in res])
    if graficas:
        graficar_E4(filas, ajust, salida / f"E4_razones_{suf}.png")
    return res, ajust


def graficar_E4(filas, ajust, ruta: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8.5, 5))
    marc = {2: "o", 3: "s", 4: "^"}
    jr = np.random.default_rng(1)
    for xi, fam in enumerate(FAMILIAS):
        for k in (2, 3, 4):
            r = [f["razon"] for f in filas if f["familia"] == fam and f["k"] == k]
            ax.scatter(xi + jr.uniform(-0.28, 0.28, len(r)), r, marker=marc[k], s=22, facecolors="none",
                       edgecolors="black", label=f"k={k}" if xi == 0 else None)
    xa = len(FAMILIAS)
    for f in ajust:
        ax.scatter([xa + (f["k"] - 3.5) * 0.12], [f["razon"]], marker="*", s=110, color="black",
                   label="instancia ajustada (k=2..5)" if f["k"] == 2 else None)
    ax.axhline(COTA_E, color="black", ls="--", lw=1.2, label="1 − 1/e")
    for k, ls in ((2, ":"), (3, "-."), (4, (0, (5, 1)))):
        ax.axhline(1 - (1 - 1 / k) ** k, color="0.45", ls=ls, lw=1, label=f"1 − (1 − 1/k)^k, k={k}")
    ax.set_xticks(range(len(FAMILIAS) + 1))
    ax.set_xticklabels([*(f.replace("_", "\n") for f in FAMILIAS), "instancia\najustada"])
    ax.set_ylabel("Razón f(voraz) / f(óptimo)")
    ax.set_xlabel("Familia de instancias")
    ax.set_title("E4: razón voraz/óptimo frente a las cotas")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7, loc="lower right", ncol=2)
    fig.tight_layout()
    fig.savefig(ruta, dpi=130)
    plt.close(fig)


def correr_E5(cfg, semilla, salida: Path):
    rng = np.random.default_rng([semilla, 51])
    filas = []
    for i in range(cfg["n"]):
        n = int(rng.integers(1, 6))
        B = int(rng.integers(0, 13))
        a = [float(x) for x in coef_a(n, rng)]
        topes = [int(x) for x in rng.integers(0, 9, n)]
        r = asignar(a, topes, B)
        u_dp, _ = dp_reparto(a, topes, B)
        factible = sum(r.x) <= B and all(0 <= xi <= ri for xi, ri in zip(r.x, topes))
        filas.append(dict(experimento="E5", semilla=semilla, version=VERSION, idx=i, N=n, B=B,
                          suma_topes=sum(topes), u_voraz=r.utilidad, u_dp=u_dp, dif_abs=abs(r.utilidad - u_dp),
                          factible=int(factible)))
    escribir_csv(salida / f"E5_optimalidad_seed{semilla}_{VERSION}.csv", filas)
    d = [f["dif_abs"] for f in filas]
    return dict(instancias=len(filas), max_dif_abs=max(d), mediana_dif_abs=statistics.median(d),
                no_factibles=sum(1 - f["factible"] for f in filas), con_dif_mayor_1e9=sum(x > 1e-9 for x in d))


# ---------------------------------------------------------------- entorno, resumen
def entorno(args):
    import scipy
    info = dict(python=sys.version, numpy=np.__version__, scipy=scipy.__version__,
                ada_g2=ada_g2.__version__, sistema=platform.platform(), procesador=platform.processor(),
                maquina=platform.machine(), cpu_logicas=os.cpu_count(), semilla=args.semilla,
                modo="rapido" if args.rapido else "completo",
                variables_hilos={v: os.environ.get(v) for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
                                                                "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")},
                numpy_importado_antes_de_fijar_hilos=NUMPY_PREIMPORTADO,
                decision_hilos=("Se fija 1 hilo de BLAS/OpenMP antes de importar numpy (experimentos/__init__.py): "
                                "el producto matriz-vector es limitado por memoria y con varios hilos los tiempos "
                                "dependen de la carga del sistema; con 1 hilo la medicion es mas estable y T(n) se "
                                "interpreta como costo secuencial, que es el modelo del informe."),
                gc="recoleccion de basura ACTIVA; gc.collect() antes de cada repeticion (fuera del cronometro); en modo rapido, una vez por punto")
    try:
        from threadpoolctl import threadpool_info
        info["threadpoolctl"] = threadpool_info()
    except Exception:
        info["threadpoolctl"] = "threadpoolctl no instalado: hilos reales de BLAS no consultados (solo variables de entorno)"
    try:
        cfg = np.show_config(mode="dicts")
        info["blas"] = cfg.get("Build Dependencies", {}).get("blas", {})
    except Exception as e:  # pragma: no cover
        info["blas"] = f"no disponible: {e}"
    return info


def f4(x):
    return f"{x:.4g}"


def construir_resumen(salida, args, ajustes, e4, aj_e4, e5, duraciones, duracion_total, notas, diag=None):
    L = ["# Resumen de la validación experimental (T13)\n",
         f"Semilla `{args.semilla}`, versión del paquete `{VERSION}`, modo `{'rápido' if args.rapido else 'completo'}`. "
         f"Duración total: {duracion_total:.1f} s. Todo número de este archivo sale de la ejecución "
         f"(`.venv/Scripts/python.exe -m experimentos`). **Medición** = lo que dice el CSV; **hipótesis** = explicación "
         f"no comprobada.\n",
         "Protocolo: `time.perf_counter`, un calentamiento sin medir, mediana de las repeticiones indicadas "
         "(mín. y máx. en el CSV), solo se cronometra la llamada al algoritmo (no la generación), 1 hilo de BLAS. "
         "El ajuste de constantes es por mínimos cuadrados del error relativo (constantes no negativas, "
         "`scipy.optimize.nnls`); R² está en escala absoluta. "
         "«Pend. modelo» = pendiente log-log del propio modelo T(n) en los mismos tamaños (es la esperada); "
         "«Pend. nominal» = la asintótica (1 lineal, 2 cuadrática); «Pend. t vs modelo» = pendiente de log t contra "
         "log T(n) (ideal 1).\n",
         "## Barridos de tiempo (E1–E3)\n"]
    if ajustes:
        L.append("| Barrido | Puntos | Rango | Pend. medida (todos) | Pend. medida (mitad sup.) | Pend. modelo (todos) | Pend. modelo (mitad sup.) | Pend. nominal | Pend. t vs modelo | Cociente máx/mín | Cociente mitad sup. máx/mín | R² | Error rel. máx |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for a in ajustes:
        L.append(f"| {a['barrido']} | {a['puntos']} | {a['rango']:.0f}× | {a['pend_todos']:.3f} | {a['pend_mitad_sup']:.3f} | "
                 f"{a['pend_modelo_todos']:.3f} | {a['pend_modelo_mitad_sup']:.3f} | {f4(a['pend_nominal'])} | "
                 f"{a['pend_t_vs_modelo']:.3f} | {a['cociente_max_sobre_min']:.2f} | {a['cociente_mitad_sup_max_sobre_min']:.2f} | "
                 f"{a['r2']:.5f} | {a['err_rel_max']:.2%} |")
    L.append("\nConstantes ajustadas:\n")
    for a in ajustes:
        L.append(f"- {a['barrido']}: {a['constantes']}")
    if any(isinstance(a.get("ext_r2"), float) for a in ajustes):
        L.append("\nDiagnóstico con modelo ampliado (**hipótesis de sobrecoste, no es el T(n) del informe**: se añaden un término "
                 "proporcional al trabajo de Python por elemento y una constante; mismo ajuste NNLS relativo):\n")
        for a in ajustes:
            if isinstance(a.get("ext_r2"), float):
                L.append(f"- {a['barrido']}: {a['ext_constantes']}; R²={a['ext_r2']:.5f}; error rel. máx={a['ext_err_rel_max']:.2%}")
    for a in ajustes:
        L.append(f"\n### {a['barrido']}: tamaños, medianas y cocientes\n")
        L.append(f"| {a['xcol']} | mediana (ms) | mín (ms) | máx (ms) | T(n) sin ajustar | mediana/T(n) (µs por unidad) | mediana/modelo ajustado |")
        L.append("|---|---|---|---|---|---|---|")
        for f in a["filas"]:
            L.append(f"| {f[a['xcol']]} | {f['mediana_s']*1e3:.3f} | {f['minimo_s']*1e3:.3f} | {f['maximo_s']*1e3:.3f} | "
                     f"{f['modelo_T']:.4g} | {f['cociente_s_por_unidad']*1e6:.4f} | {f['cociente_ajuste']:.3f} |")
        if a["barrido"] == "E3":
            ok = all(f["visitados"] == f["teorico"] for f in a["filas"])
            L.append(f"\n`visitados` = Σ_(r≤k) C(N,r) en todos los tamaños: **{ok}** (columnas `visitados` y `teorico` del CSV). "
                     f"Aquí T(n) = M·V y el crecimiento es exponencial; la «pendiente log-log contra N» no es la esperada "
                     f"de un polinomio (se informa solo por completitud); la comprobación relevante es «Pend. t vs modelo» y el cociente.")
    if e4:
        L.append("\n## E4: razón voraz/óptimo\n")
        L.append("| Familia | Instancias | Mínimo | Mediana | Máximo | Bajo la cota 1−(1−1/k)^k | Bajo 1−1/e | Óptimo nulo re-sorteado |")
        L.append("|---|---|---|---|---|---|---|---|")
        for r in e4:
            L.append(f"| {r['familia']} | {r['instancias']} | {r['minimo']:.6f} | {r['mediana']:.6f} | {r['maximo']:.6f} | "
                     f"{r['bajo_cota']} | {r['bajo_1_menos_1_sobre_e']} | {r['optimos_nulos_resorteados']} |")
        L.append(f"\n1 − 1/e = {COTA_E:.6f}. Instancia ajustada (`generator.instancia_ajustada`):\n")
        L.append("| k | razón voraz/óptimo | cota 1−(1−1/k)^k | diferencia |")
        L.append("|---|---|---|---|")
        for r in aj_e4:
            L.append(f"| {r['k']} | {r['razon']:.12f} | {r['cota']:.12f} | {r['dif_razon_cota']:.2e} |")
    if e5:
        L.append("\n## E5: optimalidad del reparto frente a `exact.dp_reparto`\n")
        L.append(f"- Instancias: {e5['instancias']}. Máxima diferencia absoluta de utilidad: **{e5['max_dif_abs']:.3e}**; "
                 f"mediana: {e5['mediana_dif_abs']:.3e}; con diferencia > 1e-9: {e5['con_dif_mayor_1e9']}; "
                 f"asignaciones no factibles: {e5['no_factibles']}.")
    if diag:
        L.append("\n## Diagnóstico de E1 y E2 (medición separada; `experimentos/diagnostico.py`)\n")
        d1 = [f for f in diag if f["diagnostico"] == "E1_fases"]
        d2 = [f for f in diag if f["diagnostico"] == "E1_gc"]
        d3 = [f for f in diag if f["diagnostico"] == "E2_paso"]
        if d1:
            L.append(f"Fases de `asignar` (B={d1[0]['B']}); ns por nodo en las fases Θ(N) y ns por iteración en el ciclo:\n")
            L.append("| N | asignar total (ms) | asignar con B=0 (ms) | comprensión (ns/nodo) | heapify (ns/nodo) | suma de utilidades (ns/nodo) | B=0 total (ns/nodo) | ciclo sin traza (ns/iter) | ciclo con traza = (total−B=0)/B (ns/iter) |")
            L.append("|---|---|---|---|---|---|---|---|---|")
            for f in d1:
                L.append(f"| {f['N']} | {f['asignar_ms']:.3f} | {f['asignar_B0_ms']:.3f} | {f['comprension_ns_por_nodo']:.0f} | "
                         f"{f['heapify_ns_por_nodo']:.0f} | {f['suma_ns_por_nodo']:.0f} | {f['asignar_B0_ns_por_nodo']:.0f} | "
                         f"{f['bucle_ns_por_iter']:.0f} | {f['resto_ns_por_iter']:.0f} |")
        if d2:
            L.append("\n| N | `asignar` con GC activo (ms) | con GC desactivado (ms) | sobrecoste del GC |")
            L.append("|---|---|---|---|")
            for f in d2:
                L.append(f"| {f['N']} | {f['gc_activo_ms']:.3f} | {f['gc_inactivo_ms']:.3f} | {f['sobrecoste_gc']:.1%} |")
        if d3:
            L.append("\nPaso del voraz (E2): producto `W@(a·R)` frente al resto del paso:\n")
            L.append("| N | W (MB) | matvec (ms) | lista `evaluados` (ms) | lista/matvec | paso completo (ms) | matvec/paso | costo fijo por llamada a `seleccionar` (ms) |")
            L.append("|---|---|---|---|---|---|---|---|")
            for f in d3:
                L.append(f"| {f['N']} | {f['matriz_MB']:.2f} | {f['matvec_ms']:.4f} | {f['lista_evaluados_ms']:.4f} | "
                         f"{f['lista_sobre_matvec']:.2f} | {f['paso_voraz_ms']:.4f} | {f['matvec_sobre_paso']:.2f} | {f['fijo_seleccionar_ms']:.4f} |")
    L.append("\n## Duración por experimento (s)\n")
    for k, v in duraciones.items():
        L.append(f"- {k}: {v:.1f}")
    if notas:
        L.append("\n## Interpretación\n")
        L.append(notas)
    (salida / "RESUMEN.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def calentamiento_global(rapido: bool):
    """Calentamiento previo (sin medir) de ~0.5 s para sacar a la CPU del estado de bajo reloj antes del primer punto."""
    rng = rng_de(SEMILLA, 99)
    N = 200 if rapido else 2000
    W = matriz_pesos(N, rng)
    a = coef_a(N, rng)
    t0 = time.perf_counter()
    lim = 0.05 if rapido else 0.6
    while time.perf_counter() - t0 < lim:
        seleccionar(W, a, [1] * N, np.ones(N, dtype=bool), 3, 10**9, "k")
        asignar([float(x) for x in a], [N] * N, N)


# ---------------------------------------------------------------- estado en disco (resumen desde CSV)
ORDEN = ["E1a", "E1c", "E1b", "E2a", "E2b", "E3"]


def _num(v):
    for f in (int, float):
        try:
            return f(v)
        except (TypeError, ValueError):
            pass
    return v


def _leer_csv(ruta: Path):
    with open(ruta, newline="", encoding="utf-8") as f:
        return [{k: _num(v) for k, v in r.items()} for r in csv.DictReader(f)]


def correr_diag(cfg, semilla, salida: Path):
    from . import diagnostico as d

    reps = cfg["D"]["reps"]

    def inst(N):
        rng = rng_de(semilla, 11, N)
        B = cfg["D"]["B1"]
        return [float(x) for x in coef_a(N, rng)], [B + 1 + int(x) for x in rng.integers(0, 10, N)]

    def mat(N):
        rng = rng_de(semilla, 21, N)
        return matriz_pesos(N, rng), coef_a(N, rng)

    filas = []
    for f in d.diag_E1(cfg["D"]["Ns1"], cfg["D"]["B1"], reps, inst):
        filas.append(dict(diagnostico="E1_fases", semilla=semilla, version=VERSION, **f))
    for f in d.diag_gc(cfg["D"]["Ns1"], cfg["D"]["B1"], reps, inst):
        filas.append(dict(diagnostico="E1_gc", semilla=semilla, version=VERSION, **f))
    for f in d.diag_E2(cfg["D"]["Ns2"], reps, mat):
        filas.append(dict(diagnostico="E2_paso", semilla=semilla, version=VERSION, **f))
    cols = []
    for f in filas:
        cols += [c for c in f if c not in cols]
    filas = [{c: f.get(c, "") for c in cols} for f in filas]
    escribir_csv(salida / f"DIAG_seed{semilla}_{VERSION}.csv", filas)
    return filas


def cargar_estado(salida: Path, suf: str):
    ajustes = []
    pa = salida / f"ajustes_{suf}.csv"
    if pa.exists():
        por = {r["barrido"]: r for r in _leer_csv(pa)}
        for b in ORDEN:
            if b in por:
                a = por[b]
                a["filas"] = _leer_csv(salida / f"{b}_{suf}.csv")
                ajustes.append(a)
    e4 = aj_e4 = e5 = diag = None
    if (salida / f"E4_resumen_{suf}.csv").exists():
        e4 = _leer_csv(salida / f"E4_resumen_{suf}.csv")
        aj_e4 = _leer_csv(salida / f"E4_ajustada_{suf}.csv")
    p5 = salida / f"E5_optimalidad_{suf}.csv"
    if p5.exists():
        f5 = _leer_csv(p5)
        d = [f["dif_abs"] for f in f5]
        e5 = dict(instancias=len(d), max_dif_abs=max(d), mediana_dif_abs=statistics.median(d),
                  no_factibles=sum(1 - f["factible"] for f in f5), con_dif_mayor_1e9=sum(x > 1e-9 for x in d))
    if (salida / f"DIAG_{suf}.csv").exists():
        diag = _leer_csv(salida / f"DIAG_{suf}.csv")
    return ajustes, e4, aj_e4, e5, diag


# ---------------------------------------------------------------- principal
def main(argv=None) -> int:
    todos = ["E1", "E1c", "E2", "E3", "E4", "E5", "D"]
    ap = argparse.ArgumentParser(prog="experimentos", description="Validacion experimental T13 (ver experimentos/README.md)")
    ap.add_argument("--exp", nargs="+", default=todos, choices=todos,
                    help="E1 = E1a+E1b; E1c = E1a con B grande; D = diagnosticos de sobrecoste")
    ap.add_argument("--semilla", type=int, default=SEMILLA)
    ap.add_argument("--reps", type=int, default=None, help="repeticiones (>=5); por defecto 7 (E1,E2) y 5 (E3)")
    ap.add_argument("--rapido", action="store_true", help="tamanos pequenos (humo/pruebas)")
    ap.add_argument("--salida", default=str(Path("results") / "experimentos"))
    ap.add_argument("--sin-graficas", action="store_true")
    ap.add_argument("--solo-resumen", action="store_true", help="regenera RESUMEN.md desde los CSV, sin medir")
    args = ap.parse_args(argv)
    for fl in (sys.stdout, sys.stderr):
        if hasattr(fl, "reconfigure"):
            fl.reconfigure(encoding="utf-8", errors="replace")
    if args.reps is not None and args.reps < 5:
        ap.error("--reps debe ser >= 5 (D-11)")
    salida = Path(args.salida)
    if not salida.is_absolute():
        salida = RAIZ / salida
    salida.mkdir(parents=True, exist_ok=True)
    global GC_POR_REP
    GC_POR_REP = not args.rapido
    cfg = TAM["rapido" if args.rapido else "completo"]
    suf = f"seed{args.semilla}_{VERSION}"
    notas_p = Path(__file__).resolve().parent / "notas_interpretacion.md"

    def reps(g):
        g = "E1" if g == "E1c" else g
        return args.reps if args.reps is not None else cfg["reps"][g]

    graf = not args.sin_graficas
    t_ini = time.perf_counter()
    dur = {}
    pm = salida / f"metadatos_{suf}.json"
    meta_prev = json.loads(pm.read_text(encoding="utf-8")) if pm.exists() else {}
    if not args.solo_resumen:
        calentamiento_global(args.rapido)
        especs = {"E1": [spec_E1a, spec_E1b], "E1c": [spec_E1c], "E2": [spec_E2a, spec_E2b], "E3": [spec_E3]}
        nuevos = []
        for g in ("E1", "E1c", "E2", "E3"):
            if g not in args.exp:
                continue
            t0 = time.perf_counter()
            for mk in especs[g]:
                spec = mk(cfg[mk.__name__[5:]], args.semilla)
                print(f"{spec['titulo']}  (reps={reps(g)})", flush=True)
                filas, aj = correr_barrido(spec, reps(g), args.semilla, salida, graf)
                nuevos.append(aj)
            dur[g] = time.perf_counter() - t0
        if nuevos:
            pa = salida / f"ajustes_{suf}.csv"
            hechos = {a["barrido"] for a in nuevos}
            previos = [r for r in (_leer_csv(pa) if pa.exists() else []) if r["barrido"] not in hechos]
            todas = previos + [dict(a) for a in nuevos]
            todas.sort(key=lambda r: ORDEN.index(r["barrido"]))
            cols = []
            for r in todas:
                cols += [c for c in r if c not in cols]
            escribir_csv(pa, [{c: r.get(c, "") for c in cols} for r in todas])
        if "E4" in args.exp:
            t0 = time.perf_counter()
            res, _ = correr_E4(cfg["E4"], args.semilla, salida, graf)
            dur["E4"] = time.perf_counter() - t0
            print("E4:", res[-1], flush=True)
        if "E5" in args.exp:
            t0 = time.perf_counter()
            print("E5:", correr_E5(cfg["E5"], args.semilla, salida), flush=True)
            dur["E5"] = time.perf_counter() - t0
        if "D" in args.exp:
            t0 = time.perf_counter()
            correr_diag(cfg, args.semilla, salida)
            dur["D"] = time.perf_counter() - t0
        total = time.perf_counter() - t_ini
        meta = entorno(args)
        todos_dur = dict(meta_prev.get("duracion_por_experimento_s", {}))
        todos_dur.update(dur)
        meta["duracion_por_experimento_s"] = todos_dur
        meta["duracion_total_s"] = sum(todos_dur.values())
        meta["ultima_ejecucion"] = dict(experimentos=args.exp, duracion_s=total,
                                        nota="una ejecucion parcial sobrescribe solo los archivos de esos experimentos")
        pm.write_text(json.dumps(meta, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        meta_prev = meta
    ajustes, e4, aj_e4, e5, diag = cargar_estado(salida, suf)
    notas = notas_p.read_text(encoding="utf-8") if (notas_p.exists() and not args.rapido) else ""
    construir_resumen(salida, args, ajustes, e4, aj_e4, e5, meta_prev.get("duracion_por_experimento_s", {}),
                      meta_prev.get("duracion_total_s", 0.0), notas, diag)
    print(f"Listo. Salida: {salida}")
    return 0

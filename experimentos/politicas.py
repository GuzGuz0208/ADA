"""E6: politicas de gasto con fallas (variante b), uniforme frente a concentrado. Diseno: informe, sec:vb-exp.

No modifica src/ada_g2. Todo numero sale de la ejecucion. Sin tiempos: son resultados de calidad (F, U), no de costo.
Factores: politica x q in {0, .1, .2, .3}, modo 'ambos', semillas de falla 20261105+j, certificar=False.
Bloque P: instancia de la profesora. Bloque G: generar(n=15, rondas in {3,6}, k=5, B=30, densidad in {1, .3}, seed=1..30).
"""
from __future__ import annotations

import json
import math
import statistics
from math import ceil, log
from pathlib import Path

import numpy as np
from scipy import stats

from ada_g2.generator import generar
from ada_g2.io import cargar, desde_dict
from ada_g2.rounds import ejecutar

SEMILLA_FALLAS = 20261105
POLS = ("concentrado", "uniforme")
QS = (0.0, 0.1, 0.2, 0.3)
QS_POS = (0.1, 0.2, 0.3)
TOL_CERO = 1e-9
UMBRAL_QS = (0.1, 0.3, 0.5)

CFG = {
    "completo": dict(nP=200, nG=100, ninst=30, Ts=(3, 6), dens=(1.0, 0.3), nUmbral=2000),
    "rapido": dict(nP=6, nG=3, ninst=2, Ts=(3, 6), dens=(1.0, 0.3), nUmbral=200),
}


class ComprobacionFallida(RuntimeError):
    pass


# ---------------------------------------------------------------- metricas y estadistica
def metricas(c) -> dict:
    """F, U y auxiliares de una Corrida."""
    inst = c.inst
    k = inst.k
    return dict(
        F=c.f_total, U=c.utilidad_total,
        unidades=sum(c.gasto_total),
        sin_usar=sum(inst.B - sum(r.x.values()) for r in c.rondas),
        agotados=sum(1 for i in range(inst.N) if inst.R[i] > 0 and c.gasto_total[i] == inst.R[i]),
        rondas_incompletas=sum(1 for r in c.rondas if len(r.S) < k),
        ok=int(bool(c.ok)),
    )


def ic95(x):
    """(media, lo, hi, sd, n); t de Student. n<2 o sd=0 -> ic degenerado."""
    n = len(x)
    m = float(np.mean(x))
    if n < 2:
        return m, float("nan"), float("nan"), float("nan"), n
    sd = float(np.std(x, ddof=1))
    h = float(stats.t.ppf(0.975, n - 1)) * sd / math.sqrt(n)
    return m, m - h, m + h, sd, n


def p_t(x) -> float:
    """p bilateral de H0: E[x]=0 (t de una muestra). Caso sd=0: p=1 si la media es 0, p=0 si no."""
    x = np.asarray(x, float)
    if len(x) < 2:
        return float("nan")
    if np.std(x, ddof=1) == 0.0:
        return 1.0 if abs(x.mean()) <= TOL_CERO else 0.0
    return float(stats.ttest_1samp(x, 0.0).pvalue)


def holm(ps):
    """Ajuste de Holm (control de FWER). Devuelve p ajustados en el orden original."""
    m = len(ps)
    orden = sorted(range(m), key=lambda i: ps[i])
    aj = [0.0] * m
    previo = 0.0
    for r, i in enumerate(orden):
        previo = max(previo, min(1.0, (m - r) * ps[i]))
        aj[i] = previo
    return aj


def signos(d):
    return (sum(1 for v in d if v > TOL_CERO), sum(1 for v in d if abs(v) <= TOL_CERO), sum(1 for v in d if v < -TOL_CERO))


# ---------------------------------------------------------------- comprobaciones exactas
def _cota_uniforme_ok(c) -> bool:
    """gasto acumulado del nodo i tras s rondas <= s*d_i + min(s, rho_i) (prop:vb-uniforme(b))."""
    inst = c.inst
    T = inst.T
    acum = [0] * inst.N
    for s, r in enumerate(c.rondas, start=1):
        for i, xi in r.x.items():
            acum[i] += xi
        for i in range(inst.N):
            d, rho = divmod(inst.R[i], T)
            if acum[i] > s * d + min(s, rho):
                return False
    return True


def _s_constante(c) -> bool:
    return all(r.S == c.rondas[0].S for r in c.rondas)


class Acum:
    """Acumula las comprobaciones exactas durante el barrido (cuenta violaciones)."""

    def __init__(self):
        self.corridas = 0
        self.no_ok = 0
        self.cota_unif_viol = 0
        self.unif_cota_chequeos = 0
        self.q0_unif_S_no_const = 0
        self.q0_unif_chequeos = 0
        self.q0_unif_R_menor_T = 0

    def ver(self, c):
        self.corridas += 1
        if not c.ok:
            self.no_ok += 1
        if c.politica == "uniforme":
            self.unif_cota_chequeos += 1
            if not _cota_uniforme_ok(c):
                self.cota_unif_viol += 1
            if c.q == 0.0:
                self.q0_unif_chequeos += 1
                S1 = c.rondas[0].S
                if any(c.inst.R[i] < c.inst.T for i in S1):
                    self.q0_unif_R_menor_T += 1     # hipotesis no cumplida: no se exige S_t constante
                elif not _s_constante(c):
                    self.q0_unif_S_no_const += 1


def correr(inst, pol, q, seed):
    return ejecutar(inst, modo="ambos", q=q, seed=seed, politica=pol, certificar=False)


# ---------------------------------------------------------------- umbral (prop:vb-umbral)
def instancia_umbral():
    d = {"parametros": {"numero_nodos": 2, "numero_rondas": 2, "cupo_participantes_por_ronda_k": 1,
                        "presupuesto_ruido_por_ronda_B": 2, "presupuesto_costos_participacion_por_ronda": 10},
         "grafo": [],
         "nodos": [{"id": "N1", "coeficiente_utilidad": 1.0, "presupuesto_total_nodo": 2, "costo_participacion": 1},
                   {"id": "N2", "coeficiente_utilidad": 1.0, "presupuesto_total_nodo": 0, "costo_participacion": 1}]}
    return desde_dict(d, "umbral")


def umbral_exacto(q):
    return (1 - q) * ((2 - q) * log(2) - log(3))


def correr_umbral(n, acum: Acum):
    inst = instancia_umbral()
    filas = []
    for q in UMBRAL_QS:
        dU, dF, med = [], [], {p: dict(F=[], U=[]) for p in POLS}
        for j in range(n):
            s = SEMILLA_FALLAS + j
            r = {p: correr(inst, p, q, s) for p in POLS}
            for p in POLS:
                acum.ver(r[p])
                med[p]["F"].append(r[p].f_total)
                med[p]["U"].append(r[p].utilidad_total)
            dU.append(r["uniforme"].utilidad_total - r["concentrado"].utilidad_total)
            dF.append(r["uniforme"].f_total - r["concentrado"].f_total)
        m, _, _, sd, _ = ic95(dU)
        ee = sd / math.sqrt(n)
        ex = umbral_exacto(q)
        # F exacta: E[F_unif]-E[F_conc] = (1-q)^2
        filas.append(dict(q=q, n=n, D_U_media=m, D_U_exacta=ex, error_estandar=ee, z=(m - ex) / ee if ee > 0 else float("nan"),
                          D_F_media=float(np.mean(dF)), D_F_exacta=(1 - q) ** 2,
                          F_conc=float(np.mean(med["concentrado"]["F"])), F_unif=float(np.mean(med["uniforme"]["F"])),
                          U_conc=float(np.mean(med["concentrado"]["U"])), U_unif=float(np.mean(med["uniforme"]["U"])),
                          dentro_4_ee=int(abs(m - ex) < 4 * ee)))
    return filas


# ---------------------------------------------------------------- barrido principal
def _fila_ic(prefijo, x):
    m, lo, hi, sd, n = ic95(x)
    return {f"{prefijo}_media": m, f"{prefijo}_ic_lo": lo, f"{prefijo}_ic_hi": hi}


def _resumen_dif(bloque, celda, q, dF, dU, nombre_n):
    """Una fila de resumen para (bloque, celda, q). dF, dU: listas de diferencias (por semilla en P, por instancia en G)."""
    fila = dict(bloque=bloque, celda=celda, q=q, unidades_de_analisis=nombre_n, n=len(dU))
    for nom, d in (("DF", dF), ("DU", dU)):
        m, lo, hi, sd, n = ic95(d)
        pos, cero, neg = signos(d)
        fila.update({f"{nom}_media": m, f"{nom}_ic_lo": lo, f"{nom}_ic_hi": hi, f"{nom}_sd": sd,
                     f"{nom}_pos": pos, f"{nom}_cero": cero, f"{nom}_neg": neg, f"{nom}_p": p_t(d) if q > 0 else float("nan")})
    return fila


def _holm_celda(filas_q):
    """filas_q: filas de resumen con q>0 de una misma celda: familia = {H0^F, H0^U} x q in QS_POS (6 pruebas)."""
    ps = []
    for f in filas_q:
        ps += [f["DF_p"], f["DU_p"]]
    aj = holm(ps)
    for i, f in enumerate(filas_q):
        f["DF_p_holm"], f["DU_p_holm"] = aj[2 * i], aj[2 * i + 1]
        f["DF_rechaza_5"] = int(f["DF_p_holm"] < 0.05)
        f["DU_rechaza_5"] = int(f["DU_p_holm"] < 0.05)


def correr_E6(cfg, semilla_unused, salida: Path, version: str, graficas: bool, ruta_prof: Path):
    suf = f"seed{SEMILLA_FALLAS}_{version}"
    acum = Acum()
    nP, nG = cfg["nP"], cfg["nG"]

    # ---------------- bloque P
    prof = cargar(ruta_prof)
    corridas_P, dif_P = [], []
    por_q = {}
    for q in QS:
        ns = 1 if q == 0.0 else nP
        for j in range(ns):
            s = SEMILLA_FALLAS + j
            m = {}
            for p in POLS:
                c = correr(prof, p, q, s)
                acum.ver(c)
                m[p] = metricas(c)
                corridas_P.append(dict(politica=p, q=q, semilla=s, **m[p]))
            dif_P.append(dict(q=q, semilla=s, DF=m["uniforme"]["F"] - m["concentrado"]["F"],
                              DU=m["uniforme"]["U"] - m["concentrado"]["U"]))
    # comprobaciones exactas del caso q=0
    q0 = [d for d in dif_P if d["q"] == 0.0][0]
    U_unif0 = [r for r in corridas_P if r["q"] == 0.0 and r["politica"] == "uniforme"][0]["U"]
    U_conc0 = [r for r in corridas_P if r["q"] == 0.0 and r["politica"] == "concentrado"][0]["U"]
    ref = 136.2 * log(7)

    # ---------------- bloque G
    dif_G, medias_G, dif_G_inst = [], [], []
    for T in cfg["Ts"]:
        for dens in cfg["dens"]:
            celda = f"T={T},dens={dens}"
            for iid in range(1, cfg["ninst"] + 1):
                inst = desde_dict(generar(n=15, rondas=T, k=5, B=30, densidad=dens, seed=iid), f"G_{T}_{dens}_{iid}")
                for q in QS:
                    ns = 1 if q == 0.0 else nG
                    acc = {p: [] for p in POLS}
                    for j in range(ns):
                        s = SEMILLA_FALLAS + j
                        for p in POLS:
                            c = correr(inst, p, q, s)
                            acum.ver(c)
                            acc[p].append(metricas(c))
                    mm = {p: {k: float(np.mean([r[k] for r in acc[p]])) for k in acc[p][0]} for p in POLS}
                    for p in POLS:
                        medias_G.append(dict(celda=celda, T=T, dens=dens, instancia=iid, q=q, politica=p, n_semillas=ns, **mm[p]))
                    dF = [u["F"] - c_["F"] for u, c_ in zip(acc["uniforme"], acc["concentrado"])]
                    dU = [u["U"] - c_["U"] for u, c_ in zip(acc["uniforme"], acc["concentrado"])]
                    dif_G.append(dict(celda=celda, T=T, dens=dens, instancia=iid, q=q, n_semillas=ns,
                                      DF_media=float(np.mean(dF)), DU_media=float(np.mean(dU)),
                                      DF_sd=float(np.std(dF, ddof=1)) if ns > 1 else float("nan"),
                                      DU_sd=float(np.std(dU, ddof=1)) if ns > 1 else float("nan")))

    # ---------------- umbral
    umbral = correr_umbral(cfg["nUmbral"], acum)

    # ---------------- comprobaciones
    comp = []

    def reg(nombre, cumple, detalle):
        comp.append(dict(comprobacion=nombre, cumple=int(bool(cumple)), detalle=detalle))

    reg("ok=True en todas las ejecuciones", acum.no_ok == 0, f"{acum.corridas} ejecuciones, {acum.no_ok} con ok=False")
    reg("P, q=0: D_F=0", abs(q0["DF"]) <= TOL_CERO, f"D_F={q0['DF']!r}")
    reg("P, q=0: U_uniforme = 136.2*ln7", abs(U_unif0 - ref) < 1e-9, f"U_unif={U_unif0!r}; 136.2 ln7={ref!r}")
    reg("P, q=0: D_U = 136.2*ln7 - U_conc > 0", q0["DU"] > 0 and abs(q0["DU"] - (ref - U_conc0)) < 1e-9,
        f"D_U={q0['DU']!r}; U_conc={U_conc0!r}")
    reg("uniforme y q=0: S_t constante (R_i>=T en S_1)", acum.q0_unif_S_no_const == 0 and acum.q0_unif_R_menor_T == 0,
        f"{acum.q0_unif_chequeos} ejecuciones; con S_t no constante: {acum.q0_unif_S_no_const}; con R_i<T en S_1 (hipotesis no valida): {acum.q0_unif_R_menor_T}")
    reg("uniforme: gasto acumulado <= s*d_i+min(s,rho_i)", acum.cota_unif_viol == 0,
        f"{acum.unif_cota_chequeos} ejecuciones uniformes, {acum.cota_unif_viol} con violacion")
    for u in umbral:
        reg(f"umbral q={u['q']}: media de D_U a < 4 errores estandar del exacto", u["dentro_4_ee"],
            f"n={u['n']}; media={u['D_U_media']:.6f}; exacto={u['D_U_exacta']:.6f}; ee={u['error_estandar']:.6f}; z={u['z']:.3f}")
    falla = [c for c in comp if not c["cumple"]]

    # ---------------- resumenes
    res = []
    for nombre_celda in ["profesora"]:
        for q in QS:
            sel = [d for d in dif_P if d["q"] == q]
            res.append(_resumen_dif("P", nombre_celda, q, [d["DF"] for d in sel], [d["DU"] for d in sel], "semillas"))
    celdas = [f"T={T},dens={d}" for T in cfg["Ts"] for d in cfg["dens"]]
    for celda in celdas:
        for q in QS:
            sel = [d for d in dif_G if d["celda"] == celda and d["q"] == q]
            res.append(_resumen_dif("G", celda, q, [d["DF_media"] for d in sel], [d["DU_media"] for d in sel],
                                    "medias por instancia"))
    for bl, cl in [("P", "profesora")] + [("G", c) for c in celdas]:
        _holm_celda([r for r in res if r["bloque"] == bl and r["celda"] == cl and r["q"] > 0])
    for r in res:
        if r["q"] == 0:
            for k in ("DF_p_holm", "DU_p_holm", "DF_rechaza_5", "DU_rechaza_5"):
                r[k] = ""

    # medias por politica y q con IC (P por semilla, G por instancia)
    medias = []
    for q in QS:
        for p in POLS:
            sel = [r for r in corridas_P if r["q"] == q and r["politica"] == p]
            f = dict(bloque="P", celda="profesora", q=q, politica=p, n=len(sel))
            f.update(_fila_ic("F", [r["F"] for r in sel]))
            f.update(_fila_ic("U", [r["U"] for r in sel]))
            for k in ("unidades", "sin_usar", "agotados", "rondas_incompletas"):
                f[f"{k}_media"] = float(np.mean([r[k] for r in sel]))
            f["ok_todas"] = int(all(r["ok"] for r in sel))
            medias.append(f)
    for celda in celdas:
        for q in QS:
            for p in POLS:
                sel = [r for r in medias_G if r["celda"] == celda and r["q"] == q and r["politica"] == p]
                f = dict(bloque="G", celda=celda, q=q, politica=p, n=len(sel))
                f.update(_fila_ic("F", [r["F"] for r in sel]))
                f.update(_fila_ic("U", [r["U"] for r in sel]))
                for k in ("unidades", "sin_usar", "agotados", "rondas_incompletas"):
                    f[f"{k}_media"] = float(np.mean([r[k] for r in sel]))
                f["ok_todas"] = int(all(r["ok"] == 1.0 for r in sel))
                medias.append(f)

    # conjetura: D_U(0.1) - D_U(0.3)
    conj = []
    d01 = {d["semilla"]: d["DU"] for d in dif_P if d["q"] == 0.1}
    d03 = {d["semilla"]: d["DU"] for d in dif_P if d["q"] == 0.3}
    x = [d01[s] - d03[s] for s in sorted(d01)]
    m, lo, hi, sd, n = ic95(x)
    conj.append(dict(bloque="P", celda="profesora", n=n, unidades_de_analisis="semillas (pareadas por indice j)",
                     dif_media=m, ic_lo=lo, ic_hi=hi, ic_excluye_0=int(lo > 0 or hi < 0)))
    for celda in celdas:
        a = {d["instancia"]: d["DU_media"] for d in dif_G if d["celda"] == celda and d["q"] == 0.1}
        b = {d["instancia"]: d["DU_media"] for d in dif_G if d["celda"] == celda and d["q"] == 0.3}
        x = [a[i] - b[i] for i in sorted(a)]
        m, lo, hi, sd, n = ic95(x)
        conj.append(dict(bloque="G", celda=celda, n=n, unidades_de_analisis="medias por instancia",
                         dif_media=m, ic_lo=lo, ic_hi=hi, ic_excluye_0=int(lo > 0 or hi < 0)))

    # ---------------- escritura
    from .nucleo import escribir_csv
    escribir_csv(salida / f"E6_P_corridas_{suf}.csv", corridas_P)
    escribir_csv(salida / f"E6_G_diferencias_instancia_{suf}.csv", dif_G)
    escribir_csv(salida / f"E6_G_medias_instancia_{suf}.csv", medias_G)
    escribir_csv(salida / f"E6_resumen_{suf}.csv", res)
    escribir_csv(salida / f"E6_medias_{suf}.csv", medias)
    escribir_csv(salida / f"E6_conjetura_{suf}.csv", conj)
    escribir_csv(salida / f"E6_umbral_{suf}.csv", umbral)
    escribir_csv(salida / f"E6_comprobaciones_{suf}.csv", comp)
    if graficas:
        graficar_E6(medias, dif_P, dif_G, celdas, salida / f"E6_medias_{suf}.png", salida / f"E6_distribucion_DU_{suf}.png")
    if falla:
        raise ComprobacionFallida("E6: comprobaciones exactas fallidas: " + "; ".join(c["comprobacion"] + " -> " + c["detalle"] for c in falla))
    return dict(comprobaciones=comp, resumen=res, medias=medias, conjetura=conj, umbral=umbral)


# ---------------------------------------------------------------- graficas
def graficar_E6(medias, dif_P, dif_G, celdas, ruta_medias: Path, ruta_dist: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    estilo = {"concentrado": dict(color="black", marker="o", mfc="white", ls="-"),
              "uniforme": dict(color="0.45", marker="s", mfc="0.75", ls="--")}
    bloques = [("P", "profesora", "Instancia de la profesora")] + [("G", c, f"Generador, {c}") for c in celdas]
    fig, ax = plt.subplots(len(bloques), 2, figsize=(10, 3.0 * len(bloques)), squeeze=False)
    for i, (bl, cl, tit) in enumerate(bloques):
        for jx, (var, lab) in enumerate((("F", r"$\bar F$ (cobertura total)"), ("U", r"$\bar U$ (utilidad total)"))):
            for p in POLS:
                fs = sorted([m for m in medias if m["bloque"] == bl and m["celda"] == cl and m["politica"] == p], key=lambda m: m["q"])
                q = np.array([m["q"] for m in fs], float)
                mu = np.array([m[f"{var}_media"] for m in fs])
                lo = np.array([m[f"{var}_ic_lo"] for m in fs], float)
                hi = np.array([m[f"{var}_ic_hi"] for m in fs], float)
                off = 0.004 if p == "uniforme" else -0.004
                yerr = np.vstack([np.nan_to_num(mu - lo), np.nan_to_num(hi - mu)])
                ax[i][jx].errorbar(q + off, mu, yerr=yerr, capsize=3, label=p, **estilo[p])
            ax[i][jx].set_xlabel("probabilidad de falla q")
            ax[i][jx].set_ylabel(lab)
            ax[i][jx].set_title(tit, fontsize=9)
            ax[i][jx].grid(alpha=0.3)
            ax[i][jx].set_xticks(list(QS))
    ax[0][0].legend(fontsize=8)
    fig.suptitle("E6: medias por política y q con IC 95 % (en G, IC sobre las medias por instancia; q=0 determinista)", fontsize=10)
    fig.tight_layout()
    fig.savefig(ruta_medias, dpi=130)
    plt.close(fig)

    fig, ax = plt.subplots(1, len(bloques), figsize=(3.4 * len(bloques), 4.2), squeeze=False)
    for i, (bl, cl, tit) in enumerate(bloques):
        if bl == "P":
            datos = [[d["DU"] for d in dif_P if d["q"] == q] for q in QS_POS]
            sub = "D_U por semilla"
        else:
            datos = [[d["DU_media"] for d in dif_G if d["celda"] == cl and d["q"] == q] for q in QS_POS]
            sub = "D_U (media por instancia)"
        ax[0][i].boxplot(datos, tick_labels=[str(q) for q in QS_POS], showmeans=True)
        ax[0][i].axhline(0.0, color="0.4", ls=":")
        ax[0][i].set_xlabel("q")
        ax[0][i].set_ylabel("uniforme − concentrado")
        ax[0][i].set_title(f"{tit}\n{sub}", fontsize=8)
        ax[0][i].grid(alpha=0.3)
    fig.suptitle("E6: distribución de D_U = U_uniforme − U_concentrado por q", fontsize=10)
    fig.tight_layout()
    fig.savefig(ruta_dist, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------- seccion de RESUMEN.md
def _leer(ruta: Path):
    import csv
    with open(ruta, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def resumen_md(salida: Path, version: str) -> list:
    """Lineas de RESUMEN.md para E6 (vacio si no hay CSV). Solo formatea; no calcula nada nuevo."""
    suf = f"seed{SEMILLA_FALLAS}_{version}"
    pc = salida / f"E6_comprobaciones_{suf}.csv"
    if not pc.exists():
        return []
    fl = lambda v, d=4: f"{float(v):.{d}f}"
    L = ["\n## E6: políticas de gasto con fallas, uniforme frente a concentrado (variante b; `experimentos/politicas.py`)\n",
         "Diseño fijado antes de medir en el informe (sec. «Diseño del experimento de políticas»). Modo `ambos`, `certificar=False`, "
         "semillas de falla 20261105+j, q ∈ {0, 0.1, 0.2, 0.3}. Bloque P: instancia de la profesora (200 semillas por q>0 y política). "
         "Bloque G: `generar(n=15, k=5, B=30, L por defecto)` con T ∈ {3, 6} y densidad ∈ {1.0, 0.3}, 30 instancias por celda "
         "(semillas 1..30) y 100 semillas de falla por q>0 y política; en G se promedia por instancia y el IC se calcula sobre las 30 medias. "
         "No hay tiempos: se mide calidad (F, U). D_F = F_uniforme − F_concentrado, D_U = U_uniforme − U_concentrado. "
         "IC 95 % por t de Student. Conteo +/0/− con |D| ≤ 1e-9 como cero (en G, sobre las medias por instancia). "
         "Contraste H0: E[D]=0 bilateral (t de una muestra); corrección de Holm sobre la familia de 6 pruebas "
         "{H0^F, H0^U} × q ∈ {0.1, 0.2, 0.3} de cada bloque/celda (5 familias; no se corrige entre familias). "
         "**Advertencia:** con la misma semilla las dos políticas no ven las mismas fallas en cuanto alguien se agota en una y no en la otra "
         "(`rounds.py` solo sortea nodos no agotados); los pares (D_F, D_U) siguen siendo independientes entre semillas y sus medias son insesgadas.\n",
         "### Comprobaciones exactas\n", "| Comprobación | Cumple | Detalle |", "|---|---|---|"]
    for r in _leer(pc):
        L.append(f"| {r['comprobacion']} | {'sí' if r['cumple'] == '1' else 'NO'} | {r['detalle']} |")
    L += ["\n### Diferencias por celda y q (uniforme − concentrado)\n",
          "| Bloque | Celda | q | n | D̄_F [IC 95 %] | +/0/− (F) | p Holm (F) | D̄_U [IC 95 %] | +/0/− (U) | p Holm (U) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in _leer(salida / f"E6_resumen_{suf}.csv"):
        ph = lambda v: "—" if v == "" else (f"{float(v):.3g}")
        L.append(f"| {r['bloque']} | {r['celda']} | {r['q']} | {r['n']} | {fl(r['DF_media'])} [{fl(r['DF_ic_lo'])}, {fl(r['DF_ic_hi'])}] | "
                 f"{r['DF_pos']}/{r['DF_cero']}/{r['DF_neg']} | {ph(r['DF_p_holm'])} | "
                 f"{fl(r['DU_media'])} [{fl(r['DU_ic_lo'])}, {fl(r['DU_ic_hi'])}] | {r['DU_pos']}/{r['DU_cero']}/{r['DU_neg']} | {ph(r['DU_p_holm'])} |")
    L += ["\n### Medias por política (IC 95 %) y auxiliares\n",
          "| Bloque | Celda | q | Política | F̄ [IC] | Ū [IC] | unidades | Σ_t(B−Σx) | agotados | rondas con #(S_t) < k |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in _leer(salida / f"E6_medias_{suf}.csv"):
        L.append(f"| {r['bloque']} | {r['celda']} | {r['q']} | {r['politica']} | {fl(r['F_media'], 3)} [{fl(r['F_ic_lo'], 3)}, {fl(r['F_ic_hi'], 3)}] | "
                 f"{fl(r['U_media'], 3)} [{fl(r['U_ic_lo'], 3)}, {fl(r['U_ic_hi'], 3)}] | {fl(r['unidades_media'], 2)} | "
                 f"{fl(r['sin_usar_media'], 2)} | {fl(r['agotados_media'], 2)} | {fl(r['rondas_incompletas_media'], 2)} |")
    L += ["\n### Conjetura (no demostrada): E[D_U] decrece con q; IC de D̄_U(0.1) − D̄_U(0.3)\n",
          "| Bloque | Celda | n | Diferencia media | IC 95 % | IC excluye 0 |", "|---|---|---|---|---|---|"]
    for r in _leer(salida / f"E6_conjetura_{suf}.csv"):
        L.append(f"| {r['bloque']} | {r['celda']} | {r['n']} | {fl(r['dif_media'])} | [{fl(r['ic_lo'])}, {fl(r['ic_hi'])}] | {'sí' if r['ic_excluye_0'] == '1' else 'no'} |")
    L += ["\n### Instancia del umbral (Proposición del informe), simulación frente a valor exacto\n",
          "| q | n | D̄_U simulada | D_U exacta | error estándar | z | D̄_F simulada | D_F exacta (1−q)² |", "|---|---|---|---|---|---|---|---|"]
    for r in _leer(salida / f"E6_umbral_{suf}.csv"):
        L.append(f"| {r['q']} | {r['n']} | {fl(r['D_U_media'], 6)} | {fl(r['D_U_exacta'], 6)} | {fl(r['error_estandar'], 6)} | {fl(r['z'], 2)} | "
                 f"{fl(r['D_F_media'], 4)} | {fl(r['D_F_exacta'], 4)} |")
    return L

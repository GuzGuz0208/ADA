"""Linea de comandos: ``run`` (ejecuta un caso) y ``generar`` (instancia sintetica)."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import statistics
import sys
import time
from pathlib import Path

from . import SEMILLA_POR_DEFECTO
from .generator import generar
from .io import EntradaInvalida, cargar
from .rounds import MODOS, POLITICAS, comparar_exacto, ejecutar
from .trace import escribir_json, escribir_leeme, escribir_tiempos, escribir_traza


def _salida_invalida(out) -> int | None:
    """2 si ``--out`` existe y no es una carpeta (AUD-03); None si es utilizable."""
    if Path(out).exists() and not Path(out).is_dir():
        print(f"ERROR: --out debe ser una carpeta, no un archivo: {out}", file=sys.stderr)
        return 2
    return None


def cmd_run(args) -> int:
    """Carga, ejecuta con calentamiento y N repeticiones, escribe resultado/tiempo/traza/LEEME. Devuelve codigo.

    0 = todo cumple; 2 = entrada invalida; 3 = alguna restriccion o certificado fallo.
    """
    try:
        t_c = []
        for _ in range(max(1, args.repeticiones)):
            t0 = time.perf_counter()
            inst = cargar(args.input)
            t_c.append(time.perf_counter() - t0)
    except (EntradaInvalida, OSError) as ex:
        print(f"ERROR: {ex}", file=sys.stderr)
        return 2
    if (cod := _salida_invalida(args.out)) is not None:
        return cod
    kw = dict(modo=args.modo, q=args.q, seed=args.seed, politica=args.politica)
    ejecutar(inst, **kw)                                   # calentamiento (no se mide)
    muestras: dict = {"carga_json": t_c}
    corrida = None
    for _ in range(max(1, args.repeticiones)):
        corrida = ejecutar(inst, **kw)
        for fase, v in corrida.tiempos.items():
            muestras.setdefault(fase, []).append(v)
    t_ex = comparar_exacto(corrida)
    if t_ex:
        muestras["referencia_exacta (1 corrida)"] = [t_ex]
    destino = Path(args.out) / f"caso_{inst.nombre}"
    destino.mkdir(parents=True, exist_ok=True)
    archivo = Path(args.input).name                     # sin carpeta: nada de rutas absolutas en la salida
    sha = hashlib.sha256(Path(args.input).read_bytes()).hexdigest()
    generado_en = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    escribir_json(corrida, destino / "resultado.json", archivo, sha)
    escribir_tiempos(destino / "tiempo.csv", muestras, args.repeticiones)
    escribir_traza(corrida, destino / "traza.md", destino / "traza.csv")
    escribir_leeme(corrida, destino / "LEEME.md", muestras, max(1, args.repeticiones), archivo, sha, generado_en)
    print(f"Caso {inst.nombre}: N={inst.N} T={inst.T} k={inst.k} B={inst.B} L={inst.L} modo={args.modo}")
    for r in corrida.rondas:
        print(f"  ronda {r.t}: S={[inst.ids[i] for i in r.S]} f={r.f:.4f} costo={r.costo} "
              f"reparto={ {inst.ids[i]: r.x[i] for i in r.S} } u={r.utilidad:.4f}")
    print(f"  suma f={corrida.f_total:.4f}  suma u={corrida.utilidad_total:.4f}  "
          f"pipeline (mediana)={statistics.median(muestras['pipeline_total']) * 1e3:.3f} ms")
    print(f"  restricciones y certificados: {'TODO CUMPLE' if corrida.ok else 'FALLO (ver resultado.json)'}")
    print(f"  salida: {destino}")
    return 0 if corrida.ok else 3


def cmd_generar(args) -> int:
    """Escribe una instancia sintetica (mismo esquema) en --out. Determinista por --seed."""
    d = generar(args.n, rondas=args.rondas, k=args.k, B=args.B, L=args.L, seed=args.seed, densidad=args.densidad)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"escrito {args.out} (N={args.n}, aristas={len(d['grafo'])}, semilla={args.seed})")
    return 0


def cmd_ajustada(args) -> int:
    """Para cada k: construye la instancia ajustada, corre voraz (modo k) y fuerza bruta e imprime la razon exacta.

    0 si la razon observada es exactamente 1-(1-1/k)^k para todos los k; 3 si no.
    """
    from fractions import Fraction

    import numpy as np

    from .exact import fuerza_bruta
    from .generator import instancia_ajustada
    from .select import seleccionar

    ok = True
    print("k | N x M | voraz S | f(voraz) | f(optimo) | razon | 1-(1-1/k)^k")
    for k in args.k:
        if k ** (k + 1) > 10**7:
            print(f"{k} | omitido (M = k^(k+1) = {k ** (k + 1)} demasiado grande)")
            continue
        W, a, _ = instancia_ajustada(k)
        n = W.shape[0]
        res = seleccionar(W, a, [1] * n, np.ones(n, dtype=bool), k, 10**9, "k").mejor
        opt = fuerza_bruta(W, a, [1] * n, list(range(n)), k, float("inf"))
        razon = Fraction(int(round(res.f)), int(round(opt.f)))
        teo = 1 - (1 - Fraction(1, k)) ** k
        ok &= razon == teo
        print(f"{k} | {n} x {W.shape[1]} | {res.S} | {res.f:.0f} | {opt.f:.0f} | {razon} = {float(razon):.5f} | {teo}")
    print("cota alcanzada exactamente" if ok else "FALLO: la razon no coincide con la cota")
    return 0 if ok else 3


def cmd_relacionados(args) -> int:
    """Variante (c), nodos relacionados: ejecuta, compara con el exacto si cabe y escribe resultado/tiempo/traza.

    0 = todo cumple; 2 = entrada o parametro invalido (p. ej. gamma fuera de rango, VC-4); 3 = alguna restriccion,
    certificado o referencia exacta fallo.
    """
    from .related import ejecutar_relacionados, validar_parametros
    from .related_exact import comparar_exacto_relacionados
    from .related_trace import escribir

    try:
        inst = cargar(args.input)
        params = (args.relacion, args.gamma, args.beneficiarios, args.modo, args.q)
        validar_parametros(*params, args.politica, inst.N)
    except (ValueError, OSError) as ex:                    # EntradaInvalida es un ValueError
        print(f"ERROR: {ex}", file=sys.stderr)
        return 2
    if (cod := _salida_invalida(args.out)) is not None:
        return cod
    cor = ejecutar_relacionados(inst, *params, args.seed, args.politica)
    t_ex = comparar_exacto_relacionados(cor)
    sha = hashlib.sha256(Path(args.input).read_bytes()).hexdigest()
    destino = escribir(cor, Path(args.out), Path(args.input).name, sha, t_ex)
    print(f"Variante (c) {cor.relacion}: caso {inst.nombre}, gamma={cor.gamma}, B={inst.B}, modo={cor.modo}")
    for r in cor.rondas:
        print(f"  ronda {r.t}: reparto={ {inst.ids[i]: r.x[i] for i in r.S} } U={r.utilidad:.4f} "
              f"(reparto de la Parte 1: {r.u_xP1:.4f})")
    print(f"  suma U={cor.utilidad_total:.4f}")
    print(f"  restricciones y certificados: {'TODO CUMPLE' if cor.ok else 'FALLO (ver resultado.json)'}")
    print(f"  salida: {destino}")
    return 0 if cor.ok else 3


def cmd_segunda(args) -> int:
    """Segunda entrega: corre la(s) variante(s) de un JSON con el formato de data-segunda-entrega/g2.

    0 = todo cumple; 2 = entrada invalida; 3 = alguna comprobacion fallo. Codigo en ``segunda.py``.
    """
    from .segunda import EntradaInvalida as EntradaSegunda
    from .segunda import ejecutar_archivo

    if (cod := _salida_invalida(args.out)) is not None:
        return cod
    try:
        ok, destino, log = ejecutar_archivo(args.input, args.out, args.repeticiones, args.seed)
    except (EntradaSegunda, OSError, KeyError, ValueError, json.JSONDecodeError) as ex:
        print(f"ERROR: entrada invalida: {ex!r}", file=sys.stderr)
        return 2
    for linea in log:
        print(linea)
    return 0 if ok else 3


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="ada_g2", description="ADA 2026-B Grupo 2")
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("run", help="ejecutar un caso JSON")
    r.add_argument("--input", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--modo", choices=MODOS, default="ambos")
    r.add_argument("--seed", type=int, default=SEMILLA_POR_DEFECTO)
    r.add_argument("--repeticiones", type=int, default=5)
    r.add_argument("--q", type=float, default=0.0, help="prob. de falla por nodo y ronda (D-07: 0)")
    r.add_argument("--politica", choices=POLITICAS, default="concentrado")
    r.set_defaults(fn=cmd_run)
    g = sp.add_parser("generar", help="generar instancia sintetica con semilla fija")
    g.add_argument("--n", type=int, required=True)
    g.add_argument("--rondas", type=int, default=3)
    g.add_argument("--k", type=int, default=5)
    g.add_argument("--B", type=int, default=30)
    g.add_argument("--L", type=int, default=None)
    g.add_argument("--seed", type=int, default=SEMILLA_POR_DEFECTO)
    g.add_argument("--densidad", type=float, default=1.0)
    g.add_argument("--out", required=True)
    g.set_defaults(fn=cmd_generar)
    aj = sp.add_parser("ajustada", help="instancia ajustada (D-15): muestra que la cota 1-(1-1/k)^k del voraz se alcanza")
    aj.add_argument("--k", type=int, nargs="+", default=[2, 3, 5])
    aj.set_defaults(fn=cmd_ajustada)
    rl = sp.add_parser("relacionados", help="variante (c): nodos relacionados (aditiva o competencia)")
    rl.add_argument("--input", required=True)
    rl.add_argument("--out", required=True)
    rl.add_argument("--relacion", choices=("aditiva", "competencia"), required=True)
    rl.add_argument("--gamma", type=float, default=0.5, help="aditiva: gamma >= 0; competencia: gamma en [0,1] (VC-4)")
    rl.add_argument("--beneficiarios", choices=("S", "V"), default="S",
                    help="aditiva: nodos cuya utilidad se cuenta (VC-2); sin efecto en la competencia")
    rl.add_argument("--modo", choices=MODOS, default="ambos")
    rl.add_argument("--seed", type=int, default=SEMILLA_POR_DEFECTO)
    rl.add_argument("--q", type=float, default=0.0, help="prob. de falla por nodo y ronda (D-07: 0)")
    rl.add_argument("--politica", choices=POLITICAS, default="concentrado")
    rl.set_defaults(fn=cmd_relacionados)
    sg = sp.add_parser("segunda", help="segunda entrega: variantes 1, 2 y 3 con el formato de data-segunda-entrega")
    sg.add_argument("--input", required=True)
    sg.add_argument("--out", required=True)
    sg.add_argument("--repeticiones", type=int, default=5)
    sg.add_argument("--seed", type=int, default=SEMILLA_POR_DEFECTO, help="solo si las fallas son con probabilidad q")
    sg.set_defaults(fn=cmd_segunda)
    args = ap.parse_args(argv)
    return args.fn(args)

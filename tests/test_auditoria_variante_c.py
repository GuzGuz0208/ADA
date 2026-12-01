"""Auditoria independiente de la variante (c), nodos relacionados (informe 08_variante_relacionados.tex, D-45).

Escrita por el verificador a partir del TEXTO (definiciones vc:eq-ad, vc:eq-co, VC-1 a VC-6), no del codigo: las
utilidades y los optimos de referencia (enumeracion y programacion dinamica) se implementan aqui desde cero y solo se
usan del modulo probado las funciones que se auditan. Semillas fijas.

Secciones: (A) referencias propias; (B) >= 500 instancias aleatorias por relacion contra enumeracion;
(C) cadena de rondas y caso docente por la CLI; (D) fallos de entrada; (E) conteos del texto con contadores;
(F) propiedades del texto con referencias propias; (G) pruebas dirigidas a mutantes que la suite previa no detectaba.

Los hallazgos reales se marcan con ``xfail(strict=True)`` (ya corregidos: AUD-01, AUD-02 en el texto, AUD-03) y el identificador AUD-xx: la suite sigue en verde y, si el
implementador corrige el defecto, el xfail estricto avisa para retirar la marca.
"""
from __future__ import annotations

import itertools
import json
import math
import random
from pathlib import Path

import pytest

from ada_g2 import related, related_exact
from ada_g2.cli import main
from ada_g2.io import desde_dict
from ada_g2.related import (aristas, busqueda_local, ejecutar_relacionados, grados, heuristica_competencia,
                            mejor_movimiento, reparto_aditivo, subgrafo, voraz_competencia)

from helpers import CASO, RAIZ

TOL = 1e-9
L2 = math.log(2)


# ====================================================================== (A) referencias propias (desde el texto)

def vecinos(n, pares):
    """N(i) = {j : {i,j} en E, w_ij > 0} (VC-1). pares = [(p, q, w)]."""
    nb = [set() for _ in range(n)]
    for p, q, w in pares:
        if w > 0:
            nb[p].add(q)
            nb[q].add(p)
    return nb


def u_ad(a, nb, W, g, x):
    """vc:eq-ad: sum_{i en W} [a_i ln(1+x_i) + g sum_{j en N(i)} ln(1+x_j)]; x tiene longitud n (ceros fuera de S)."""
    return sum(a[i] * math.log(1 + x[i]) + g * sum(math.log(1 + x[j]) for j in nb[i]) for i in W)


def u_co(a, nb, S, B, g, x):
    """vc:eq-co: sum_{i en S} a_i ln(1+x_i) (1 - (g/B) sum_{j en N(i) inter S} x_j). Exige B >= 1."""
    tot = 0.0
    for i in S:
        s = sum(x[j] for j in nb[i] if j in S)
        tot += a[i] * math.log(1 + x[i]) * (1 - g / B * s)
    return tot


def u_0(a, S, x):
    return sum(a[i] * math.log(1 + x[i]) for i in S)


def repartos(topes_S, B):
    """Todos los x sobre S con 0 <= x_i <= tope_i y sum <= B."""
    return [y for y in itertools.product(*(range(min(t, B) + 1) for t in topes_S)) if sum(y) <= B]


def expandir(n, S, y):
    x = [0] * n
    for p, i in enumerate(S):
        x[i] = y[p]
    return x


def opt_ad(a, nb, S, W, topes, B, g):
    n = len(a)
    return max(u_ad(a, nb, W, g, expandir(n, S, y)) for y in repartos([topes[i] for i in S], B))


def opt_co(a, nb, S, topes, B, g):
    """(OPT_gamma, OPT_0) por enumeracion. B >= 1."""
    n, Sset = len(a), set(S)
    xs = [expandir(n, S, y) for y in repartos([topes[i] for i in S], B)]
    return max(u_co(a, nb, Sset, B, g, x) for x in xs), max(u_0(a, S, x) for x in xs)


def dp_completo(a, r, B, g):
    """OPT_gamma en G[S] completo, escrito aqui: para cada b exacto, s_i = b - x_i y el problema es separable."""
    best = 0.0
    for b in range(1, B + 1):
        dp = [0.0] + [-math.inf] * b
        for ai, ri in zip(a, r):
            nuevo = [-math.inf] * (b + 1)
            for j in range(b + 1):
                for t in range(min(ri, j) + 1):
                    if dp[j - t] > -math.inf:
                        nuevo[j] = max(nuevo[j], dp[j - t] + ai * math.log(1 + t) * (1 - g / B * (b - t)))
            dp = nuevo
        best = max(best, dp[b])
    return best


def dp_aditivo(at, r, B):
    """max sum at_i ln(1+x_i), sum x <= B, x_i <= r_i (mochila por nodos)."""
    dp = [0.0] * (B + 1)                      # dp[j]: mejor con suma <= j
    for ai, ri in zip(at, r):
        dp = [max(dp[j - t] + ai * math.log(1 + t) for t in range(min(ri, j) + 1)) for j in range(B + 1)]
    return dp[B]


def inst_de(a, r, B, pares, T=1, k=None, L=10**6, ids=None):
    n = len(a)
    ids = ids or [f"n{i}" for i in range(n)]
    return desde_dict({
        "parametros": {"numero_nodos": n, "numero_rondas": T, "cupo_participantes_por_ronda_k": k or n,
                       "presupuesto_ruido_por_ronda_B": B, "presupuesto_costos_participacion_por_ronda": L},
        "grafo": [{"u": ids[p], "v": ids[q], "peso_influencia": w} for p, q, w in pares],
        "nodos": [{"id": ids[i], "coeficiente_utilidad": a[i], "presupuesto_total_nodo": r[i],
                   "costo_participacion": 1} for i in range(n)]})


FAMILIAS = ("completo", "estrella", "vacio", "camino", "aleatorio", "completo_con_ceros")


def generar(rng, nmax=5, Bmax=5, rmax=3):
    """Instancia pequena (n <= 5, B <= 5) de una familia de grafos; incluye B = 0, topes 0 y aristas de peso 0."""
    n = rng.randint(1, nmax)
    fam = rng.choice(FAMILIAS)
    if fam == "completo":
        pares = [(i, j, rng.choice([0.2, 0.7, 1.0])) for i in range(n) for j in range(i + 1, n)]
    elif fam == "estrella":
        c = rng.randrange(n)
        pares = [(min(c, j), max(c, j), 0.5) for j in range(n) if j != c]
    elif fam == "vacio":
        pares = []
    elif fam == "camino":
        pares = [(i, i + 1, 0.4) for i in range(n - 1)]
    elif fam == "aleatorio":
        pares = [(i, j, 0.5) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.5]
    else:
        pares = [(i, j, rng.choice([0.0, 0.0, 0.6])) for i in range(n) for j in range(i + 1, n)]
    a = [float(rng.randint(1, 9)) if rng.random() < 0.5 else round(rng.uniform(0.3, 9.0), 3) for _ in range(n)]
    r = [rng.choice([0, 1, 2, 3]) if rng.random() < 0.8 else rng.randint(0, rmax) for _ in range(n)]
    return {"fam": fam, "n": n, "pares": pares, "a": a, "r": r, "B": rng.randint(0, Bmax)}


def subconjunto(rng, n):
    return sorted(rng.sample(range(n), rng.randint(1, n)))


# ====================================================================== (B) >= 500 instancias contra enumeracion

def test_aditiva_500_instancias_contra_enumeracion_y_agrupacion():
    """vc:teo-aditivo: el voraz con a~ es EXACTO. n <= 5, B <= 5, gamma en {0, 0.3, 1}, W = S y W = V, grafos varios."""
    rng = random.Random(9001)
    cubiertas = set()
    for it in range(600):
        d = generar(rng)
        n, a, r, B = d["n"], d["a"], d["r"], d["B"]
        g, benef = rng.choice([0.0, 0.3, 1.0]), rng.choice(["S", "V"])
        inst = inst_de(a, r, B, d["pares"])
        nb = vecinos(n, d["pares"])
        S = subconjunto(rng, n)
        W = S if benef == "S" else list(range(n))
        res = reparto_aditivo(inst, aristas(inst), S, r, g, W)
        x = expandir(n, S, res.reparto.x)
        assert all(0 <= x[i] <= r[i] for i in range(n)) and sum(x) <= B
        ref = opt_ad(a, nb, S, W, r, B, g)
        assert res.u_agrupada == pytest.approx(ref, abs=TOL), (it, d, S, g, benef)
        assert res.u_directa == pytest.approx(ref, abs=TOL)
        assert u_ad(a, nb, W, g, x) == pytest.approx(ref, abs=TOL)
        # d_W(j) = |N(j) inter W| (vc:lem-agrupar), calculado aqui por conjuntos
        assert res.d == [len(nb[j] & set(W)) for j in S]
        assert res.a_mod == pytest.approx([a[j] + g * len(nb[j] & set(W)) for j in S], abs=1e-12)
        cubiertas.add((d["fam"], benef))
    assert len(cubiertas) == len(FAMILIAS) * 2


def test_competencia_700_instancias_contra_enumeracion():
    """Heuristica H: factible, rho OPT <= U(x^H) <= OPT <= OPT_0, U recalculada por mi formula, y las referencias
    exactas del programa (enumeracion y DP de grafo completo) coinciden con las mias."""
    rng = random.Random(9002)
    vistos = set()
    for it in range(700):
        d = generar(rng)
        n, a, r, B = d["n"], d["a"], d["r"], d["B"]
        g = rng.choice([0.0, 0.3, 1.0])
        inst = inst_de(a, r, B, d["pares"])
        nb = vecinos(n, d["pares"])
        S = subconjunto(rng, n)
        ady, mady = subgrafo(n, aristas(inst), S)
        loc = {i: p for p, i in enumerate(S)}
        assert [sorted(v) for v in ady] == [sorted(loc[j] for j in nb[i] if j in loc) for i in S]   # G[S]
        aS, rS = [a[i] for i in S], [r[i] for i in S]
        res = heuristica_competencia(aS, rS, B, g, ady, mady)
        assert len(res.x) == len(S) and all(0 <= res.x[p] <= rS[p] for p in range(len(S))) and sum(res.x) <= B
        if B == 0:
            assert res.x == [0] * len(S) and res.utilidad == 0 and res.rho is None
            vistos.add("B0")
            continue
        opt, opt0 = opt_co(a, nb, S, r, B, g)
        x = expandir(n, S, res.x)
        u = u_co(a, nb, set(S), B, g, x)
        assert res.utilidad == pytest.approx(u, abs=TOL), (it, d, S, g)
        rho = 1 - g * (B - 1) / B
        assert res.rho == pytest.approx(rho, abs=1e-12) and res.opt0 == pytest.approx(opt0, abs=TOL)
        assert rho * opt <= u + TOL and u <= opt + TOL and opt <= opt0 + TOL, (it, d, S, g)
        assert res.razon is None or res.razon <= u / opt + TOL
        if g == 0 or B == 1 or all(not v for v in ady):             # vc:prop-vc(e): exacta
            assert u == pytest.approx(opt, abs=TOL), (it, d, S, g)
        e_opt, _, _ = related_exact.enumerar_competencia(aS, rS, B, g, ady)
        assert e_opt == pytest.approx(opt, abs=TOL)
        if related_exact.es_completo(ady):
            assert related_exact.dp_competencia_completo(aS, rS, B, g)[0] == pytest.approx(opt, abs=TOL)
            assert dp_completo(aS, rS, B, g) == pytest.approx(opt, abs=TOL)
            vistos.add("completo")
        vistos.add((d["fam"], g))
    assert {"B0", "completo"} <= vistos and all((f, g) in vistos for f in FAMILIAS for g in (0.0, 0.3, 1.0))


@pytest.mark.parametrize("relacion", ["aditiva", "competencia"])
def test_cadena_de_rondas_150_instancias(relacion):
    """Pipeline completo (T = 2 rondas): por ronda, S, topes y x del programa contra mi enumeracion."""
    rng = random.Random(9003 if relacion == "aditiva" else 9004)
    for it in range(150):
        d = generar(rng, nmax=5, Bmax=5)
        n, a, r, B = d["n"], d["a"], d["r"], d["B"]
        g = rng.choice([0.0, 0.3, 1.0])
        benef = rng.choice(["S", "V"])
        inst = inst_de(a, r, B, d["pares"], T=2)
        nb = vecinos(n, d["pares"])
        c = ejecutar_relacionados(inst, relacion, g, benef)
        assert c.ok, (it, d)
        gasto = [0] * n
        for ro in c.rondas:
            S = ro.S
            x = expandir(n, S, [ro.x[i] for i in S])
            assert all(0 <= x[i] <= ro.topes[i] for i in range(n)) and sum(x) <= B
            if relacion == "aditiva":
                W = S if benef == "S" else list(range(n))
                assert ro.utilidad == pytest.approx(u_ad(a, nb, W, g, x), abs=TOL)
                assert ro.utilidad == pytest.approx(opt_ad(a, nb, S, W, ro.topes, B, g), abs=TOL)
            elif B >= 1 and S:
                opt, opt0 = opt_co(a, nb, S, ro.topes, B, g)
                u = u_co(a, nb, set(S), B, g, x)
                assert ro.utilidad == pytest.approx(u, abs=TOL)
                assert (1 - g * (B - 1) / B) * opt <= u + TOL and u <= opt + TOL
            for i in S:
                gasto[i] += x[i]
        assert all(gasto[i] <= r[i] for i in range(n))                           # sum_t x_it <= R_i
        assert gasto == list(c.gasto_total)


# ====================================================================== (C) caso docente por la CLI

def _leer_grafo(ruta):
    d = json.loads(Path(ruta).read_text(encoding="utf-8"))
    ids = [nd["id"] for nd in d["nodos"]]
    pos = {v: i for i, v in enumerate(ids)}
    pares = [(min(pos[e["u"]], pos[e["v"]]), max(pos[e["u"]], pos[e["v"]]), e["peso_influencia"]) for e in d["grafo"]]
    return d, ids, [nd["coeficiente_utilidad"] for nd in d["nodos"]], pares


@pytest.fixture(scope="module")
def docente():
    return _leer_grafo(CASO)


@pytest.mark.parametrize("benef", ["S", "V"])
@pytest.mark.parametrize("g", [0.0, 0.5, 1.0])
def test_docente_cli_aditiva(tmp_path, docente, benef, g):
    d, ids, a, pares = docente
    B = d["parametros"]["presupuesto_ruido_por_ronda_B"]
    nb = vecinos(len(ids), pares)
    assert main(["relacionados", "--input", str(CASO), "--out", str(tmp_path), "--relacion", "aditiva",
                 "--gamma", str(g), "--beneficiarios", benef]) == 0
    res = json.loads((tmp_path / f"variante_c_aditiva_{CASO.stem}" / "resultado.json").read_text(encoding="utf-8"))
    assert res["todo_cumple"] and len(res["rondas"]) == d["parametros"]["numero_rondas"]
    for ro in res["rondas"]:
        S = [ids.index(v) for v in ro["seleccion"]]
        x = [0] * len(ids)
        for v, u in ro["reparto"].items():
            x[ids.index(v)] = u
        topes = [0] * len(ids)
        for v, t in ro["topes_efectivos"].items():
            topes[ids.index(v)] = t
        assert sum(x) <= B and all(x[i] <= topes[i] for i in range(len(ids)))
        W = S if benef == "S" else list(range(len(ids)))
        dW = [len(nb[j] & set(W)) for j in S]
        assert dW == [4 if benef == "S" else 14] * len(S)                   # vc:obs-json
        assert [ro["grado_d_W"][ids[j]] for j in S] == dW
        assert ro["U"] == pytest.approx(u_ad(a, nb, W, g, x), abs=TOL)
        opt = dp_aditivo([a[j] + g * dW[p] for p, j in enumerate(S)], [topes[j] for j in S], B)
        assert ro["U"] == pytest.approx(opt, abs=TOL)
        assert ro["comparacion_exacto"]["optimo"] == pytest.approx(opt, abs=TOL)


@pytest.mark.parametrize("g", [0.0, 0.5, 1.0])
def test_docente_cli_competencia(tmp_path, docente, g):
    d, ids, a, pares = docente
    B = d["parametros"]["presupuesto_ruido_por_ronda_B"]
    nb = vecinos(len(ids), pares)
    assert main(["relacionados", "--input", str(CASO), "--out", str(tmp_path), "--relacion", "competencia",
                 "--gamma", str(g)]) == 0
    res = json.loads((tmp_path / f"variante_c_competencia_{CASO.stem}" / "resultado.json").read_text(encoding="utf-8"))
    assert res["todo_cumple"]
    rho = 1 - g * (B - 1) / B
    for ro in res["rondas"]:
        S = [ids.index(v) for v in ro["seleccion"]]
        x = [0] * len(ids)
        for v, u in ro["reparto"].items():
            x[ids.index(v)] = u
        topes = [0] * len(ids)
        for v, t in ro["topes_efectivos"].items():
            topes[ids.index(v)] = t
        assert sum(x) <= B and all(x[i] <= topes[i] for i in range(len(ids)))
        u = u_co(a, nb, set(S), B, g, x)
        assert ro["U"] == pytest.approx(u, abs=TOL)
        opt = dp_completo([a[j] for j in S], [topes[j] for j in S], B, g)          # G[S] es completo (obs-json)
        opt0 = dp_aditivo([a[j] for j in S], [topes[j] for j in S], B)
        assert ro["comparacion_exacto"]["OPT_gamma"] == pytest.approx(opt, abs=TOL)
        assert ro["OPT_0"] == pytest.approx(opt0, abs=TOL) and ro["rho"] == pytest.approx(rho, abs=1e-12)
        assert rho * opt <= u + TOL and u <= opt + TOL
        assert ro["razon_certificada"] == pytest.approx(u / opt0, abs=TOL)
        if g == 0:
            assert u == pytest.approx(opt, abs=TOL)
        # el candidato ganador es el mejor de los dos arranques
        c = ro["candidatos"]
        assert u == pytest.approx(max(c["yA_busqueda_desde_xA"]["U"], c["yB_busqueda_desde_xB"]["U"]), abs=TOL)


@pytest.mark.parametrize("relacion", ["aditiva", "competencia"])
def test_resultados_versionados_son_reproducibles(tmp_path, relacion):
    """results/variantes/<...>/resultado.json (gamma = 0.5 por defecto) coincide con una corrida nueva, salvo 'entorno'."""
    guardado = RAIZ / "results" / "variantes" / f"variante_c_{relacion}_{CASO.stem}" / "resultado.json"
    if not guardado.exists():
        pytest.skip("no hay resultados versionados")
    assert main(["relacionados", "--input", str(CASO), "--out", str(tmp_path), "--relacion", relacion]) == 0
    nuevo = json.loads((tmp_path / f"variante_c_{relacion}_{CASO.stem}" / "resultado.json").read_text(encoding="utf-8"))
    viejo = json.loads(guardado.read_text(encoding="utf-8"))
    for k in ("entorno",):
        nuevo.pop(k), viejo.pop(k)
    assert nuevo == viejo


# ====================================================================== (D) fallos de entrada

def _json(tmp_path, d, nombre="e.json"):
    p = tmp_path / nombre
    p.write_text(json.dumps(d), encoding="utf-8")
    return p


def _base(nodos, pares=(), B=4, k=3):
    return {"parametros": {"numero_nodos": len(nodos), "numero_rondas": 1, "cupo_participantes_por_ronda_k": k,
                           "presupuesto_ruido_por_ronda_B": B, "presupuesto_costos_participacion_por_ronda": 100},
            "grafo": [{"u": f"n{p}", "v": f"n{q}", "peso_influencia": w} for p, q, w in pares],
            "nodos": [{"id": f"n{i}", "coeficiente_utilidad": a, "presupuesto_total_nodo": r, "costo_participacion": 1}
                      for i, (a, r) in enumerate(nodos)]}


def _cli(entrada, out, relacion, *extra):
    return main(["relacionados", "--input", str(entrada), "--out", str(out), "--relacion", relacion, *extra])


@pytest.mark.parametrize("relacion", ["aditiva", "competencia"])
@pytest.mark.parametrize("g", ["-0.1", "-1e-9", "nan", "inf", "1e400"])
def test_gamma_invalido_codigo_2_sin_traza(tmp_path, capsys, relacion, g):
    e = _json(tmp_path, _base([(2.0, 3), (1.0, 2)], [(0, 1, 0.5)]))
    assert _cli(e, tmp_path / "out", relacion, f"--gamma={g}") == 2
    assert "ERROR" in capsys.readouterr().err and not (tmp_path / "out").exists()


@pytest.mark.parametrize("g", ["1.0000001", "2", "1e308"])
def test_gamma_mayor_que_uno_solo_en_competencia(tmp_path, capsys, g):
    e = _json(tmp_path, _base([(2.0, 3), (1.0, 2)], [(0, 1, 0.5)]))
    assert _cli(e, tmp_path / "o1", "competencia", "--gamma", g) == 2
    assert "ERROR" in capsys.readouterr().err
    if g != "1e308":                                     # aditiva admite gamma >= 0 grande (vc:teo-aditivo)
        assert _cli(e, tmp_path / "o2", "aditiva", "--gamma", g) == 0


@pytest.mark.parametrize("g", ["abc", ""])
def test_gamma_no_numerico_argparse(tmp_path, g):
    e = _json(tmp_path, _base([(2.0, 3)]))
    with pytest.raises(SystemExit) as ex:
        _cli(e, tmp_path / "out", "aditiva", "--gamma", g)
    assert ex.value.code == 2


@pytest.mark.parametrize("contenido", [b"{no es json", b"", b"[1, 2]", b"null", b"\xff\xfe\x00\x01",
                                       b'{"parametros": {}, "grafo": [], "nodos": []}'])
@pytest.mark.parametrize("relacion", ["aditiva", "competencia"])
def test_json_invalido_codigo_2(tmp_path, capsys, relacion, contenido):
    p = tmp_path / "malo.json"
    p.write_bytes(contenido)
    assert _cli(p, tmp_path / "out", relacion) == 2
    assert "ERROR" in capsys.readouterr().err and not (tmp_path / "out").exists()


@pytest.mark.parametrize("cambio", ["nodo_inexistente", "lazo", "peso_fuera", "numero_nodos", "a_no_positivo", "r_negativo"])
def test_json_con_esquema_roto_codigo_2(tmp_path, capsys, cambio):
    d = _base([(2.0, 3), (1.0, 2)], [(0, 1, 0.5)])
    if cambio == "nodo_inexistente":
        d["grafo"][0]["v"] = "zzz"
    elif cambio == "lazo":
        d["grafo"][0]["v"] = "n0"
    elif cambio == "peso_fuera":
        d["grafo"][0]["peso_influencia"] = 1.5
    elif cambio == "numero_nodos":
        d["parametros"]["numero_nodos"] = 7
    elif cambio == "a_no_positivo":
        d["nodos"][0]["coeficiente_utilidad"] = 0
    else:
        d["nodos"][1]["presupuesto_total_nodo"] = -1
    assert _cli(_json(tmp_path, d), tmp_path / "out", "competencia") == 2
    assert "ERROR" in capsys.readouterr().err


def test_out_inexistente_se_crea(tmp_path):
    e = _json(tmp_path, _base([(2.0, 3)]))
    destino = tmp_path / "no" / "existe" / "aun"
    assert _cli(e, destino, "aditiva") == 0
    assert (destino / "variante_c_aditiva_e" / "resultado.json").exists()


@pytest.mark.parametrize("relacion", ["aditiva", "competencia"])
def test_out_es_un_archivo_codigo_2(tmp_path, relacion):
    e = _json(tmp_path, _base([(2.0, 3)]))
    archivo = tmp_path / "soy_archivo"
    archivo.write_text("x")
    assert _cli(e, archivo, relacion) == 2


@pytest.mark.parametrize("relacion", ["aditiva", "competencia"])
def test_input_es_un_directorio_codigo_2(tmp_path, relacion):
    assert _cli(tmp_path, tmp_path / "out", relacion) == 2


@pytest.mark.parametrize("relacion", ["aditiva", "competencia"])
@pytest.mark.parametrize("g", ["0", "0.5", "1"])
def test_un_solo_nodo_y_nodos_sin_aristas(tmp_path, relacion, g):
    """N = 1 (sin aristas posibles) y varios nodos sin aristas: sin competencia ni aditividad, reparto de la Parte 1."""
    for nodos in ([(2.0, 3)], [(2.0, 3), (1.0, 2), (3.0, 5)]):
        e = _json(tmp_path, _base(nodos, B=4), f"n{len(nodos)}.json")
        out = tmp_path / f"out{len(nodos)}"
        assert _cli(e, out, relacion, "--gamma", g) == 0
        res = json.loads((out / f"variante_c_{relacion}_n{len(nodos)}" / "resultado.json").read_text(encoding="utf-8"))
        assert res["todo_cumple"]
        ro = res["rondas"][0]
        S = [int(v[1:]) for v in ro["seleccion"]]
        x = [ro["reparto"].get(f"n{i}", 0) for i in range(len(nodos))]
        topes = [t for _, t in nodos]
        assert sum(x) <= 4 and all(x[i] <= topes[i] for i in range(len(nodos)))
        assert ro["U"] == pytest.approx(dp_aditivo([nodos[i][0] for i in S], [topes[i] for i in S], 4), abs=TOL)


@pytest.mark.parametrize("relacion", ["aditiva", "competencia"])
def test_arista_de_peso_cero_no_es_vecindad(tmp_path, relacion):
    """VC-1: w_ij = 0 no es vecindad. Con gamma = 1 el resultado es el mismo que sin esa arista."""
    base = [(5.0, 3), (4.0, 3), (3.0, 3)]
    outs = []
    for nombre, pares in (("con0", [(0, 1, 0.0), (1, 2, 0.5)]), ("sin", [(1, 2, 0.5)])):
        e = _json(tmp_path, _base(base, pares, B=4), f"{nombre}.json")
        assert _cli(e, tmp_path / "o", relacion, "--gamma", "1", "--beneficiarios", "V") == 0
        res = json.loads((tmp_path / "o" / f"variante_c_{relacion}_{nombre}" / "resultado.json").read_text(encoding="utf-8"))
        outs.append((res["rondas"][0]["reparto"], res["rondas"][0]["U"]))
    assert outs[0] == outs[1]


# ====================================================================== (E) conteos y T(n) con contadores

class _Contador(related.MonticuloIndexado):
    """Monticulo que cuenta operaciones publicas y movimientos internos (posiciones escritas) desde el final de
    la construccion."""

    vivos: list = []

    def __init__(self, pares, n):
        self._mov = 0
        super().__init__(pares, n)
        self.cambiar = self.extraer = 0
        self.mov_max = 0
        self._mov = 0
        self.tam_ini = len(self)
        _Contador.vivos.append(self)

    def _poner(self, t, i):
        self._mov += 1
        super()._poner(t, i)

    def cambiar_clave(self, i, k):
        self.cambiar += 1
        self._mov = 0
        super().cambiar_clave(i, k)
        self.mov_max = max(self.mov_max, self._mov)

    def extraer_max(self):
        self.extraer += 1
        self._mov = 0
        out = super().extraer_max()
        self.mov_max = max(self.mov_max, self._mov)
        return out


def test_conteos_del_voraz_real_y_del_monticulo(monkeypatch):
    """vc:alg-vc: J_c <= min(B, sum r); Z = nodos que llegan al tope = ExtraerMax; CambiarClave = (J_c - Z) + vecinos
    que siguen en Q <= D <= J_c Delta; cada operacion mueve <= 1 + floor(log2 n) posiciones; construccion en n'."""
    monkeypatch.setattr(related, "MonticuloIndexado", _Contador)
    rng = random.Random(9005)
    for it in range(400):
        d = generar(rng, nmax=9, Bmax=14, rmax=4)
        n, a, r, B = d["n"], d["a"], d["r"], d["B"]
        g = rng.choice([0.0, 0.3, 1.0])
        ady = [sorted(v) for v in vecinos(n, d["pares"])]
        _Contador.vivos.clear()
        x, traza = voraz_competencia(a, r, B, g, ady)
        if B == 0:
            assert x == [0] * n and traza == [] and not _Contador.vivos     # VC-5: devuelve sin mas calculo
            continue
        Q, = _Contador.vivos
        J = len(traza)
        assert J <= min(B, sum(r)) and sum(x) == J
        assert Q.tam_ini == sum(1 for v in r if v > 0)
        Z = sum(1 for i in range(n) if r[i] > 0 and x[i] == r[i])
        assert Q.extraer == Z and Z <= min(n, J)
        xs, D, vivos = [0] * n, 0, 0
        for p in (t.nodo for t in traza):
            xs[p] += 1
            D += len(ady[p])
            vivos += sum(1 for q in ady[p] if xs[q] < r[q])
        Delta = max((len(v) for v in ady), default=0)
        assert D <= J * Delta and vivos <= D
        assert Q.cambiar == (J - Z) + vivos, (it, d)
        assert Q.mov_max <= 1 + int(math.log2(max(n, 1))) + 1


def test_conteos_de_la_busqueda_local(monkeypatch):
    """vc:alg-bl: movimientos <= K_max; pasadas R = min(it + 1, K_max); por pasada se examinan n agregar/quitar y
    <= n(n-1) transferencias, comprobado contando las evaluaciones de g (1 por agregar/quitar factible y 2 por
    transferencia entre vecinos)."""
    pasadas, llamadas_g = [], []
    orig_mm, orig_g = mejor_movimiento, related.ganancia_marginal
    cuenta = [0]

    def g_contada(a, t):
        cuenta[0] += 1
        return orig_g(a, t)

    def mm(a, r, x, s, V, c, b, B, mady, eps):
        cuenta[0] = 0
        out = orig_mm(a, r, x, s, V, c, b, B, mady, eps)
        n = len(a)
        agr = sum(1 for i in range(n) if x[i] < r[i])
        qui = sum(1 for i in range(n) if x[i] > 0)
        pares = [(p, q) for p in range(n) for q in range(n) if p != q and x[p] > 0 and x[q] < r[q]]
        ady_pares = sum(1 for p, q in pares if mady[p][q])
        assert len(pares) <= n * (n - 1)
        assert cuenta[0] == agr + qui + 2 * ady_pares
        pasadas.append(1)
        return out

    monkeypatch.setattr(related, "mejor_movimiento", mm)
    monkeypatch.setattr(related, "ganancia_marginal", g_contada)
    rng = random.Random(9006)
    for it in range(250):
        d = generar(rng, nmax=6, Bmax=6)
        n, a, r, B = d["n"], d["a"], d["r"], d["B"]
        if B == 0:
            continue
        g = rng.choice([0.0, 0.3, 1.0])
        pares_g = [(p, q, w) for p, q, w in d["pares"]]
        ady, mady = subgrafo(n, [(p, q, w) for p, q, w in pares_g], list(range(n)))
        x0 = list(rng.choice(repartos(r, B)))
        for kmax in (None, 1, 2, B):
            pasadas.clear()
            x, movs = busqueda_local(a, r, B, g, ady, mady, x0, kmax)
            K = B if kmax is None else kmax
            assert len(movs) <= K and len(pasadas) == min(len(movs) + 1, K), (it, d, kmax)
    monkeypatch.setattr(related, "ganancia_marginal", orig_g)


def test_conteo_de_actualizaciones_de_grados_y_aristas():
    """vc:alg-aditivo: las lineas 4-7 incrementan d a lo sumo 2 veces por arista; sum_j d_W(j) coincide con mi conteo;
    aristas() devuelve cada arista de peso > 0 una sola vez, con u < v y en orden lexicografico."""
    rng = random.Random(9007)
    for _ in range(300):
        d = generar(rng)
        n = d["n"]
        inst = inst_de(d["a"], d["r"], d["B"], d["pares"])
        aris = aristas(inst)
        validas = sorted((p, q) for p, q, w in d["pares"] if w > 0)
        assert [(u, v) for u, v, _ in aris] == validas
        S = subconjunto(rng, n)
        W = rng.choice([S, list(range(n))])
        en_S, en_W = [i in S for i in range(n)], [i in W for i in range(n)]
        dd = grados(n, aris, en_S, en_W)
        esperado = sum((p in W and q in S) + (q in W and p in S) for p, q in validas)
        assert sum(dd) == esperado <= 2 * len(validas)
        assert all(dd[j] == 0 for j in range(n) if j not in S)


# ====================================================================== (F) propiedades del texto con mis referencias

def test_prop_cota_factor_y_rendimientos_decrecientes_por_enumeracion():
    """vc:prop-factor, vc:prop-cota, vc:lem-dr y vc:lem-incr(d) en todo x factible, con mi enumeracion."""
    rng = random.Random(9008)
    for _ in range(120):
        d = generar(rng, nmax=4, Bmax=5)
        n, a, r, B = d["n"], d["a"], d["r"], d["B"]
        if B == 0:
            continue
        nb, S = vecinos(n, d["pares"]), list(range(n))
        g = rng.choice([0.0, 0.3, 0.7, 1.0])
        c, rho = g / B, 1 - g * (B - 1) / B
        X = [expandir(n, S, y) for y in repartos(r, B)]
        assert len(X) <= math.comb(B + n, n)                                      # vc:obs-enum(1)
        for x in X:
            assert all(0 <= sum(x[j] for j in nb[i]) <= B - x[i] for i in S)      # prop-factor(a)
            assert all(a[i] * math.log(1 + x[i]) * (1 - c * sum(x[j] for j in nb[i])) >= -1e-15 for i in S)
            assert rho * u_0(a, S, x) - TOL <= u_co(a, nb, set(S), B, g, x) <= u_0(a, S, x) + TOL     # prop-cota

        def A(p, x):
            y = list(x)
            y[p] += 1
            return u_co(a, nb, set(S), B, g, y) - u_co(a, nb, set(S), B, g, x)

        for x in X:
            for y in X:
                if all(x[i] <= y[i] for i in S) and sum(y) <= B:
                    for p in S:
                        if y[p] + 1 <= r[p] and x[p] + 1 <= r[p]:
                            assert A(p, x) >= A(p, y) - TOL                       # lem-dr
        for x in X:
            for p, q in itertools.combinations(S, 2):
                if sum(x) + 2 <= B and x[p] < r[p] and x[q] < r[q] and x[p] + 1 <= r[p]:
                    xp, xq, xpq = list(x), list(x), list(x)
                    xp[p] += 1
                    xq[q] += 1
                    xpq[p] += 1
                    xpq[q] += 1
                    cruz = (u_co(a, nb, set(S), B, g, xpq) - u_co(a, nb, set(S), B, g, xp)
                            - u_co(a, nb, set(S), B, g, xq) + u_co(a, nb, set(S), B, g, x))
                    esperado = -c * (q in nb[p]) * (a[p] * math.log((x[p] + 2) / (x[p] + 1))
                                                     + a[q] * math.log((x[q] + 2) / (x[q] + 1)))
                    assert cruz == pytest.approx(esperado, abs=TOL)                # lem-incr(d)


def test_reduccion_clique_prop_np():
    """vc:prop-np: (F, k) tiene clique de tamano k <=> max U^co >= k ln2 en el complemento (a = r = 1, B = k = t)."""
    rng = random.Random(9009)
    for _ in range(60):
        nF = rng.randint(2, 6)
        F = {p for p in itertools.combinations(range(nF), 2) if rng.random() < 0.5}
        k = rng.randint(1, nF)
        hay = any(all(p in F for p in itertools.combinations(X, 2)) for X in itertools.combinations(range(nF), k))
        comp = [(p, q, 1.0) for p, q in itertools.combinations(range(nF), 2) if (p, q) not in F]
        nb = vecinos(nF, comp)
        g = rng.choice([0.25, 0.5, 1.0])
        S = list(range(nF))
        opt, _ = opt_co([1.0] * nF, nb, S, [1] * nF, k, g)
        assert (opt >= k * L2 - 1e-9) == hay


def test_voraz_real_contra_voraz_propio_por_diferencias():
    """vc:alg-vc: mi voraz, que calcula cada clave como U(x + e_p) - U(x) (sin formulas incrementales), elige las
    mismas ganancias; con nodos identicos y sin aristas, desempate por menor indice."""
    rng = random.Random(9010)
    for _ in range(300):
        d = generar(rng, nmax=6, Bmax=8)
        n, a, r, B = d["n"], d["a"], d["r"], d["B"]
        if B == 0:
            continue
        g = rng.choice([0.0, 0.3, 1.0])
        nb, S = vecinos(n, d["pares"]), list(range(n))
        ady = [sorted(v) for v in nb]
        x, traza = voraz_competencia(a, r, B, g, ady)
        y, mis = [0] * n, []
        for _ in range(B):
            claves = []
            for p in S:
                if y[p] < r[p]:
                    z = list(y)
                    z[p] += 1
                    claves.append((u_co(a, nb, set(S), B, g, z) - u_co(a, nb, set(S), B, g, y), p))
            if not claves:
                break
            kmax = max(k for k, _ in claves)
            if kmax <= 1e-12:
                break
            p = min(q for k, q in claves if k >= kmax - 1e-12)
            mis.append(kmax)
            y[p] += 1
        assert [t.ganancia for t in traza] == pytest.approx(mis, abs=1e-9), (d, g)
        assert u_co(a, nb, set(S), B, g, x) == pytest.approx(u_co(a, nb, set(S), B, g, y), abs=TOL)
    # nodos identicos, sin aristas: una unidad a cada nodo en orden de indice (D-12)
    x, _ = voraz_competencia([1.0] * 5, [1] * 5, 3, 0.7, [[] for _ in range(5)])
    assert x == [1, 1, 1, 0, 0]
    x, _ = voraz_competencia([1.0] * 4, [2] * 4, 6, 0.0, [[] for _ in range(4)])
    assert x == [2, 2, 1, 1]


# ====================================================================== (G) hallazgos y pruebas de mutantes

def test_voraz_real_con_clave_cero_exacta_no_agrega_unidad():
    # a = (1, 2), una arista, B = 3, gamma = 1 (c = 1/3): tras el nodo 2, A_1 = ln2 (2/3) - (1/3) 2 ln2 = 0 exacto
    x, traza = voraz_competencia([1.0, 2.0], [1, 1], 3, 1.0, [[1], [0]])
    assert x == [0, 1] and all(t.ganancia > 1e-12 for t in traza)


def test_voraz_real_con_clave_cero_exacta_lo_importante_es_la_utilidad():
    """Aunque se cuele la unidad de ganancia nula (AUD-01), U no cambia y x sigue factible."""
    x, traza = voraz_competencia([1.0, 2.0], [1, 1], 3, 1.0, [[1], [0]])
    nb = [{1}, {0}]
    assert u_co([1.0, 2.0], nb, {0, 1}, 3, 1.0, x) == pytest.approx(u_co([1.0, 2.0], nb, {0, 1}, 3, 1.0, [0, 1]), abs=1e-12)


def test_clave_cero_exacta_en_aritmetica_exacta_se_detiene():
    """Clave exactamente 0 representable: a = (1, 1), B = 2, gamma = 1: el nodo 2 vale 0 tras el nodo 1; el
    voraz debe parar en (1, 0) y NO agregar (mutante M13: '>= 0')."""
    x, traza = voraz_competencia([1.0, 1.0], [1, 1], 2, 1.0, [[1], [0]])
    assert x == [1, 0] and len(traza) == 1


def test_busqueda_local_revisa_quitar_y_el_epsilon():
    """Mutantes M09/M11: hace falta quitar para mejorar (vc:ej-sobra con x_ini = (1,1)); una mejora de 1e-6 (mayor que
    eps = 1e-12) se aplica y un empate exacto no."""
    ady, mady = subgrafo(2, [(0, 1, 1.0)], [0, 1])
    x, movs = busqueda_local([1.0, 0.5], [1, 1], 2, 1.0, ady, mady, [1, 1])
    assert x == [1, 0] and [m.tipo for m in movs] == ["quitar"] and movs[0].ganancia == pytest.approx(0.25 * L2, abs=TOL)
    a, B, g = [9.0, 10.0, 9.0], 2, 0.5
    ady, mady = subgrafo(3, [(0, 1, 1.0), (1, 2, 1.0)], [0, 1, 2])
    x, movs = busqueda_local(a, [2, 2, 2], B, g, ady, mady, [1, 1, 0])
    assert x == [1, 0, 1] and len(movs) == 1 and (movs[0].tipo, movs[0].p, movs[0].q) == ("transferir", 1, 2)
    # mejora minuscula (1e-6 > eps): debe aplicarse
    x2, movs2 = busqueda_local([1.0, 1.0], [1, 1], 1, 0.0, [[], []], [[False] * 2] * 2, [1, 0])
    assert movs2 == [] and x2 == [1, 0]                                            # empate exacto: sin movimiento
    x3, movs3 = busqueda_local([1.0, 1.0 + 1e-6], [1, 1], 1, 0.0, [[], []], [[False] * 2] * 2, [1, 0])
    assert x3 == [0, 1] and len(movs3) == 1 and movs3[0].ganancia == pytest.approx(1e-6 * L2, abs=1e-12)
    assert u_co([1.0, 1.0 + 1e-6], [set(), set()], {0, 1}, 1, 0.0, x3) > u_co([1.0, 1.0 + 1e-6], [set(), set()], {0, 1}, 1, 0.0, [1, 0])


def test_busqueda_local_primer_mejor_en_empate_y_kmax():
    """Mutantes M10/M10b/M12: en empate exacto gana el PRIMER movimiento examinado y K_max por defecto es B."""
    # tres nodos identicos sin aristas, x = (1,0,0), B = 1: transferir 0 -> 1 y 0 -> 2 empatan (gana 0 -> 1)
    ady, mady = [[], [], []], [[False] * 3 for _ in range(3)]
    x, movs = busqueda_local([5.0, 5.0, 5.0], [1, 1, 1], 1, 0.0, ady, mady, [1, 0, 0])
    assert movs == [] and x == [1, 0, 0]                                           # empates exactos: no hay mejora > eps
    # a1 = a2 > a0: transferir 0 -> 1 y 0 -> 2 dan la misma ganancia; debe elegir el destino 1
    _, mov = mejor_movimiento([1.0, 5.0, 5.0], [1, 1, 1], [1, 0, 0], [0, 0, 0], [0.0] * 3, 0.0, 1, 1, mady, 1e-12)
    assert mov == ("transferir", 0, 1)
    # K_max por defecto = B: una cadena de exactamente B mejoras se completa; con K_max = B - 1 no
    a = [1.0, 2.0, 3.0, 4.0]
    x_ini = [1, 1, 1, 0]
    x, movs = busqueda_local(a, [1, 1, 1, 1], 3, 0.0, [[] for _ in a], [[False] * 4 for _ in a], x_ini)
    assert x == [0, 1, 1, 1] and len(movs) == 1
    # dos transferencias necesarias (B = 2): hacen falta 2 movimientos = B
    x, movs = busqueda_local([1.0, 1.0, 9.0, 8.0], [1] * 4, 2, 0.0, [[] for _ in range(4)],
                             [[False] * 4 for _ in range(4)], [1, 1, 0, 0])
    assert x == [0, 0, 1, 1] and len(movs) == 2
    x, movs = busqueda_local([1.0, 1.0, 9.0, 8.0], [1] * 4, 2, 0.0, [[] for _ in range(4)],
                             [[False] * 4 for _ in range(4)], [1, 1, 0, 0], kmax=1)
    assert len(movs) == 1


def test_heuristica_desempate_y_dos_arranques():
    """Mutantes M14/M15/M15b: (1) en empate exacto de U(y^A) y U(y^B) con vectores DISTINTOS gana y^B (texto, linea 7
    del algoritmo H); (2) hay casos en que y^B gana estrictamente y casos en que y^A gana estrictamente."""
    # (1) a = (1, 1), una arista, r = (1, 1), B = 2, gamma = 1: y^A = (1,1) y y^B = (1,0), ambos con ln2 exacto
    ady, mady = subgrafo(2, [(0, 1, 1.0)], [0, 1])
    r = heuristica_competencia([1.0, 1.0], [1, 1], 2, 1.0, ady, mady)
    assert r.yA == [1, 1] and r.yB == [1, 0] and r.u_yA == r.u_yB
    assert r.origen == "xB" and r.x == [1, 0]
    # (2a) y^B gana estrictamente (n = 4, B = 3, gamma = 1): el voraz de la Parte 1 queda peor tras su busqueda local
    pares = [(0, 1, 1.0), (0, 2, 1.0), (0, 3, 1.0), (1, 2, 1.0)]
    ady, mady = subgrafo(4, pares, [0, 1, 2, 3])
    r = heuristica_competencia([4.0, 7.0, 9.0, 4.0], [1, 2, 1, 2], 3, 1.0, ady, mady)
    assert r.u_yB > r.u_yA + 1e-3 and r.origen == "xB" and r.x == r.yB == [0, 0, 1, 2]
    nb = vecinos(4, pares)
    assert r.utilidad == pytest.approx(u_co([4.0, 7.0, 9.0, 4.0], nb, {0, 1, 2, 3}, 3, 1.0, r.x), abs=TOL)
    # (2b) y^A gana estrictamente (vc:ce-comp)
    ady, mady = subgrafo(3, [(0, 1, 1.0), (1, 2, 1.0)], [0, 1, 2])
    r = heuristica_competencia([9.0, 10.0, 9.0], [2, 2, 2], 2, 0.5, ady, mady)
    assert r.u_yA > r.u_yB + 1e-3 and r.origen == "xA" and r.x == [1, 0, 1]


def test_aditiva_w_igual_v_cuenta_vecinos_fuera_de_S_y_grado_unico_por_extremo():
    """Mutantes M05/M16/M35: S = {0}, nodo 1 fuera de S es vecino; con W = V el grado de 0 es 1, con W = S es 0."""
    inst = inst_de([2.0, 3.0, 1.0], [2, 2, 2], 2, [(0, 1, 0.5), (1, 2, 0.5)])
    aris = aristas(inst)
    r_s = reparto_aditivo(inst, aris, [0], [2, 2, 2], 1.0, [0])
    r_v = reparto_aditivo(inst, aris, [0], [2, 2, 2], 1.0, [0, 1, 2])
    assert r_s.d == [0] and r_v.d == [1]
    assert r_v.a_mod == [3.0]
    # estrella centrada en 0 con W = S = todos: d = (2, 1, 1); camino: d = (1, 2, 1) (grado una vez por extremo)
    inst = inst_de([1.0] * 3, [1] * 3, 1, [(0, 1, 1.0), (0, 2, 1.0)])
    assert reparto_aditivo(inst, aristas(inst), [0, 1, 2], [1] * 3, 1.0, [0, 1, 2]).d == [2, 1, 1]
    # nodos S-solo de un extremo: arista (0,1) con 0 en S, 1 en W pero no en S: d[0] = 1 y d[1] = 0 (1 no esta en S)
    inst = inst_de([1.0, 1.0], [1, 1], 1, [(0, 1, 1.0)])
    d = grados(2, aristas(inst), [True, False], [True, True])
    assert d == [1, 0]
    d = grados(2, aristas(inst), [False, True], [True, False])
    assert d == [0, 1]


def test_mady_simetrica_y_transferencia_con_cruzado_desde_indice_mayor():
    """Mutante M17: transferir p -> q con p > q entre vecinos necesita Mady[p][q]. Es el espejo de vc:ej-heur:
    desde (0, 1, 1) el mejor movimiento es 1 -> 0 (ganancia 3.75 ln2) y llega al optimo (1, 0, 1)."""
    ady, mady = subgrafo(3, [(0, 1, 1.0), (1, 2, 1.0)], [0, 1, 2])
    assert all(mady[p][q] == mady[q][p] for p in range(3) for q in range(3))
    assert [sorted(v) for v in ady] == [[1], [0, 2], [1]]
    x, movs = busqueda_local([9.0, 10.0, 9.0], [2, 2, 2], 2, 0.5, ady, mady, [0, 1, 1])
    assert x == [1, 0, 1] and len(movs) == 1
    assert (movs[0].tipo, movs[0].p, movs[0].q) == ("transferir", 1, 0)
    assert movs[0].ganancia == pytest.approx(3.75 * L2, abs=TOL)
    nb = vecinos(3, [(0, 1, 1.0), (1, 2, 1.0)])
    real = u_co([9.0, 10.0, 9.0], nb, {0, 1, 2}, 2, 0.5, [1, 0, 1]) - u_co([9.0, 10.0, 9.0], nb, {0, 1, 2}, 2, 0.5, [0, 1, 1])
    assert movs[0].ganancia == pytest.approx(real, abs=TOL)


def test_aristas_de_peso_cero_y_umbral_de_vecindad():
    """Mutantes M18/M36 (VC-1): la arista de peso 0 existe en el JSON (cuenta en n_aristas) pero no es vecindad."""
    inst = inst_de([1.0, 1.0, 1.0], [1, 1, 1], 1, [(0, 1, 0.0), (1, 2, 0.01)])
    assert inst.n_aristas == 2
    assert aristas(inst) == [(1, 2, 0.01)]
    d = grados(3, aristas(inst), [True] * 3, [True] * 3)
    assert d == [0, 1, 1]
    ady, _ = subgrafo(3, aristas(inst), [0, 1, 2])
    assert [sorted(v) for v in ady] == [[], [2], [1]]


def test_validar_parametros_limites_exactos():
    """Mutantes M28/M29: gamma = 1 admitido y 1 + 1e-12 rechazado en competencia; aditiva: 0 admitido, -1e-12 no."""
    v = related.validar_parametros
    v("competencia", 1.0, "S", "ambos", 0.0, "concentrado", 5)
    v("competencia", 0.0, "S", "ambos", 0.0, "concentrado", 5)
    for g in (1.0 + 1e-12, -1e-12, 1.2, 1.5, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            v("competencia", g, "S", "ambos", 0.0, "concentrado", 5)
    v("aditiva", 0.0, "S", "ambos", 0.0, "concentrado", 5)
    v("aditiva", 123.4, "V", "k", 0.5, "uniforme", 5)
    for g in (-1e-12, -0.5, -1.0, float("nan"), float("inf"), -float("inf")):
        with pytest.raises(ValueError):
            v("aditiva", g, "S", "ambos", 0.0, "concentrado", 5)


def test_rho_y_razon_certificada_exactos():
    """Mutante M23: rho = 1 - gamma (B - 1)/B (B = 1 => 1; gamma = 1, B = 4 => 1/4); B = 0 => None."""
    assert related.rho_garantia(1.0, 1) == 1.0 and related.rho_garantia(0.0, 9) == 1.0
    assert related.rho_garantia(1.0, 4) == pytest.approx(0.25) and related.rho_garantia(0.5, 2) == pytest.approx(0.75)
    assert related.rho_garantia(0.7, 0) is None


def test_trazas_acumuladas_coinciden_con_la_utilidad_directa():
    """Mutantes M32/M33: la utilidad acumulada de cada traza (voraz real y busqueda local) es U^co recalculada."""
    rng = random.Random(9011)
    for _ in range(150):
        d = generar(rng, nmax=6, Bmax=6)
        n, a, r, B = d["n"], d["a"], d["r"], d["B"]
        if B == 0:
            continue
        g = rng.choice([0.0, 0.3, 1.0])
        nb = vecinos(n, d["pares"])
        ady = [sorted(v) for v in nb]
        _, mady = subgrafo(n, [(p, q, w) for p, q, w in d["pares"]], list(range(n)))
        x, tz = voraz_competencia(a, r, B, g, ady)
        if tz:
            assert tz[-1].utilidad_acum == pytest.approx(u_co(a, nb, set(range(n)), B, g, x), abs=TOL)
        x0 = list(rng.choice(repartos(r, B)))
        y, movs = busqueda_local(a, r, B, g, ady, mady, x0)
        if movs:
            assert movs[-1].utilidad == pytest.approx(u_co(a, nb, set(range(n)), B, g, y), abs=TOL)
            assert all(m.ganancia > 1e-12 for m in movs)
        assert [t.paso for t in tz] == list(range(1, len(tz) + 1))


def test_busqueda_local_no_transfiere_a_un_nodo_en_su_tope():
    """Mutante M07c: transferir 0 -> 1 daria +4.05 pero x_1 = r_1; debe quedarse en x_ini y devolver x factible."""
    x, movs = busqueda_local([1.0, 10.0], [2, 1], 2, 0.0, [[], []], [[False] * 2 for _ in range(2)], [1, 1])
    assert x == [1, 1] and movs == []


def test_busqueda_local_no_persigue_ruido_de_coma_flotante():
    """Mutante M11b (eps = 0): en a = (1, 2), una arista, B = 3, gamma = 1, agregar al nodo 0 vale exactamente 0 y en
    coma flotante sale +5.6e-17; con eps = 1e-12 no se aplica (VC-6). Ver AUD-01."""
    ady, mady = [[1], [0]], [[False, True], [True, False]]
    x, movs = busqueda_local([1.0, 2.0], [1, 1], 3, 1.0, ady, mady, [0, 1])
    assert x == [0, 1] and movs == []


def test_grados_exige_peso_positivo_por_su_cuenta():
    """Mutante M36: ``grados`` recibe la lista con una arista de peso 0 (aunque ``aristas`` ya las filtra)."""
    d = grados(3, [(0, 1, 0.0), (1, 2, 0.01)], [True] * 3, [True] * 3)
    assert d == [0, 1, 1]


def test_busqueda_local_devuelve_siempre_factible_y_traza_coherente():
    rng = random.Random(9012)
    for _ in range(300):
        d = generar(rng, nmax=6, Bmax=6)
        n, a, r, B = d["n"], d["a"], d["r"], d["B"]
        nb = vecinos(n, d["pares"])
        ady = [sorted(v) for v in nb]
        _, mady = subgrafo(n, d["pares"], list(range(n)))
        x0 = list(rng.choice(repartos(r, B)))
        y, movs = busqueda_local(a, r, B, rng.choice([0.0, 0.5, 1.0]), ady, mady, x0)
        assert all(0 <= y[i] <= r[i] for i in range(n)) and sum(y) <= B


class _Matriz:
    """Matriz de ceros que cuenta los accesos W[u, v]."""

    def __init__(self):
        self.accesos = 0

    def __getitem__(self, ij):
        self.accesos += 1
        return 0.0


def test_aristas_recorre_n_cuadrado_pares_una_vez():
    """AUD-02: aristas() recorre los N(N-1)/2 pares de W (Theta(N^2)), como dice ahora el informe (vc:teo-aditivo);
    el Theta(N + m) del texto vale a partir de la lista de aristas."""
    inst = inst_de([1.0] * 40, [1] * 40, 3, [])
    inst.W = _Matriz()
    assert aristas(inst) == []
    assert inst.W.accesos == inst.N * (inst.N - 1) // 2

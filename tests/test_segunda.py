"""Pruebas de la segunda entrega (src/ada_g2/segunda.py): controles de la guia, datos de la profesora y propiedades."""
import json
import random
from pathlib import Path

import pytest

from ada_g2 import segunda as sg
from ada_g2.cli import main

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "data-segunda-entrega" / "g2"
CONTROL = RAIZ / "casos_control" / "g2_control_competencia.json"


def _correr(ruta):
    return {t: sg.resolver(t, d, sg.Cronometro()) for t, d in sg.cargar_segunda(ruta)}


# ------------------------------------------------------------------ control de la guia (variante 3, competencia)

def test_control_guia_competencia():
    r = _correr(CONTROL)["competencia"]
    assert r["voraz_real"]["x"] == {"A": 2} and r["voraz_real"]["utilidad"] == pytest.approx(7)
    assert r["optimo_enumeracion"]["x"] == {"B": 2} and r["optimo_enumeracion"]["utilidad"] == pytest.approx(9)
    assert r["heuristica_H"]["utilidad"] == pytest.approx(9) and r["heuristica_es_optima"]


# ------------------------------------------------------------------ datos de data-segunda-entrega (regresion)

@pytest.mark.skipif(not DATOS.exists(), reason="sin data-segunda-entrega")
def test_datos_profesora():
    v1 = _correr(DATOS / "variante_1.json")["v1"]
    assert v1["salida"]["f"] == 12 and v1["salida"]["costo"] <= 12 and v1["optimo_fuerza_bruta"]["f"] == 12
    v2 = _correr(DATOS / "variante_2.json")["v2"]
    assert v2["comparacion"]["uniforme"] == pytest.approx(344)
    assert v2["comparacion"]["concentrado"] == pytest.approx(326)
    r1 = v2["politicas"]["uniforme"]["rondas"][0]
    assert r1["cupo"] > r1["gastado"] == 4          # LEEME: en la ronda 1 el cupo supera lo que se puede recibir
    v3 = _correr(DATOS / "variante_3.json")
    assert v3["aditivo"]["cumple"]["voraz = optimo (DP)"] and v3["aditivo"]["utilidad"] == pytest.approx(118)
    co = v3["competencia"]
    assert not co["voraz_es_optimo"] and co["heuristica_es_optima"]
    assert co["voraz_real"]["utilidad"] == pytest.approx(16) and co["heuristica_H"]["utilidad"] == pytest.approx(18)


def test_cli_segunda(tmp_path):
    assert main(["segunda", "--input", str(CONTROL), "--out", str(tmp_path), "--repeticiones", "1"]) == 0
    d = tmp_path / "segunda_g2_control_competencia"
    for f in ("resultado.json", "traza.md", "tiempo.csv", "log.txt"):
        assert (d / f).exists()


def test_cli_entrada_invalida(tmp_path):
    malo = tmp_path / "malo.json"
    malo.write_text(json.dumps({"parametros": {"variante": "costos_participacion", "presupuesto_participacion_W": 3},
                                "nodos": [{"id": "N1", "cubre": ["e1"]}]}), encoding="utf-8")
    assert main(["segunda", "--input", str(malo), "--out", str(tmp_path)]) == 2


# ------------------------------------------------------------------ propiedades con instancias aleatorias

def _tabla_concava(rng, r):
    g = sorted((rng.randint(0, 20) for _ in range(r)), reverse=True)
    t = [0]
    for v in g:
        t.append(t[-1] + v)
    return t


def test_v1_garantia_khuller():
    rng = random.Random(1)
    for _ in range(150):
        n = rng.randint(1, 9)
        nodos = [{"id": f"N{i}", "costo_participacion": rng.randint(1, 6),
                  "cubre": rng.sample([f"e{j}" for j in range(12)], rng.randint(0, 5))} for i in range(n)]
        W = rng.randint(0, 15)
        r = sg.variante_1({"nodos": nodos, "W": W}, sg.Cronometro())
        assert r["salida"]["costo"] <= W
        assert r["salida"]["f"] >= 0.5 * (1 - 1 / 2.718281828459045) * r["optimo_fuerza_bruta"]["f"] - 1e-9


def test_reparto_tabla_exacto_si_concava():
    rng = random.Random(2)
    for _ in range(200):
        n = rng.randint(1, 6)
        topes = [rng.randint(0, 4) for _ in range(n)]
        tablas = [_tabla_concava(rng, t) for t in topes]
        B = rng.randint(0, 12)
        x, u, gast, _ = sg.reparto_tabla(tablas, topes, list(range(n)), B)
        _, udp = sg.dp_separable(tablas, topes, B)
        assert u == pytest.approx(udp) and gast <= B and all(x[i] <= topes[i] for i in range(n))


def test_aditivo_voraz_igual_dp():
    rng = random.Random(3)
    for _ in range(100):
        n = rng.randint(1, 7)
        nodos = [{"id": f"N{i}", "presupuesto_total_nodo": 3, "utilidad": _tabla_concava(rng, 3)} for i in range(n)]
        aris = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.4]
        d = {"nodos": nodos, "B": rng.randint(0, 10), "gamma": rng.choice([0, 0.5, 1, 2]),
             "h": _tabla_concava(rng, 3), "aristas": aris}
        r = sg.variante_3_aditivo(d, sg.Cronometro())
        assert all(r["cumple"].values())


def test_competencia_heuristica_no_peor_que_voraz():
    rng = random.Random(4)
    for _ in range(100):
        n = rng.randint(1, 5)
        nodos = [{"id": f"N{i}", "presupuesto_total_nodo": 2, "utilidad": _tabla_concava(rng, 2)} for i in range(n)]
        aris = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.5]
        d = {"nodos": nodos, "B": rng.randint(0, 4), "gamma": rng.choice([0, 0.5, 1]), "aristas": aris}
        r = sg.variante_3_competencia(d, sg.Cronometro())
        assert all(r["cumple"].values())
        assert r["heuristica_H"]["utilidad"] <= r["optimo_enumeracion"]["utilidad"] + 1e-9


@pytest.mark.parametrize("pol", sg.POLITICAS)
def test_cupos_suman_B(pol):
    for B in range(0, 40):
        for T in range(1, 8):
            c = sg.cupos_por_ronda(B, T, pol)
            assert sum(c) == B and min(c) >= 0
    assert sg.cupos_por_ronda(15, 3, "uniforme") == [5, 5, 5]
    assert sg.cupos_por_ronda(15, 3, "concentrado") == [7, 5, 3]


def test_v2_con_probabilidad_q_reproducible():
    rng = random.Random(5)
    nodos = [{"id": f"N{i}", "presupuesto_total_nodo": 3, "utilidad": _tabla_concava(rng, 3),
              "cubre": rng.sample([f"e{j}" for j in range(15)], 3)} for i in range(8)]
    d = {"nodos": nodos, "T": 4, "k": 3, "B": 12, "fallas_fijadas": None, "q": 0.3, "semilla": 7}
    a = sg.variante_2_comparar(d, sg.Cronometro())
    b = sg.variante_2_comparar(d, sg.Cronometro())
    assert a["comparacion"] == b["comparacion"] and all(a["cumple"].values())
    for p in sg.POLITICAS:
        dado = {}
        for ro in a["politicas"][p]["rondas"]:
            for k, v in ro["x"].items():
                dado[k] = dado.get(k, 0) + v
        assert all(dado.get(n["id"], 0) <= n["presupuesto_total_nodo"] for n in nodos)

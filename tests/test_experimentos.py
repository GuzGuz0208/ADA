"""Prueba de humo del arnes de experimentos (modo rapido, escribe en tmp_path)."""
from __future__ import annotations

import csv
from math import comb
from pathlib import Path

import pytest

from experimentos.nucleo import VERSION, main

SEMILLA = 20261105
TEMPORALES = {"reps", "mediana_s", "minimo_s", "maximo_s", "mad_s", "cociente_s_por_unidad", "modelo_ajustado_s",
              "cociente_ajuste", "modelo_ampliado_s", "cociente_ampliado"}


def _csv(ruta: Path):
    with open(ruta, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _quitar_tiempos(filas):
    return [{k: v for k, v in r.items() if k not in TEMPORALES} for r in filas]


@pytest.fixture(scope="module")
def dos_corridas(tmp_path_factory):
    a, b = tmp_path_factory.mktemp("a"), tmp_path_factory.mktemp("b")
    for d in (a, b):
        assert main(["--rapido", "--exp", "E1", "E2", "E3", "E4", "E5", "--sin-graficas", "--salida", str(d)]) == 0
    return a, b


def test_archivos_y_columnas(dos_corridas):
    a, _ = dos_corridas
    suf = f"seed{SEMILLA}_{VERSION}"
    for b in ("E1a", "E1b", "E2a", "E2b", "E3"):
        filas = _csv(a / f"{b}_{suf}.csv")
        assert len(filas) >= 6
        for col in ("experimento", "semilla", "version", "reps", "mediana_s", "minimo_s", "maximo_s",
                    "modelo_T", "cociente_s_por_unidad"):
            assert col in filas[0], (b, col)
        assert all(int(r["reps"]) >= 5 for r in filas)
        assert all(float(r["minimo_s"]) <= float(r["mediana_s"]) <= float(r["maximo_s"]) for r in filas)
    for nombre in (f"ajustes_{suf}.csv", f"metadatos_{suf}.json", "RESUMEN.md", f"E4_resumen_{suf}.csv",
                   f"E5_optimalidad_{suf}.csv"):
        assert (a / nombre).exists(), nombre


def test_columnas_no_temporales_deterministas(dos_corridas):
    a, b = dos_corridas
    suf = f"seed{SEMILLA}_{VERSION}"
    for nombre in ("E1a", "E1b", "E2a", "E2b", "E3", "E4_razones", "E4_ajustada", "E5_optimalidad"):
        ruta = f"{nombre}_{suf}.csv" if nombre != "E5_optimalidad" else f"E5_optimalidad_{suf}.csv"
        fa, fb = _csv(a / ruta), _csv(b / ruta)
        assert _quitar_tiempos(fa) == _quitar_tiempos(fb), nombre


def test_visitados_igual_suma_de_combinaciones(dos_corridas):
    a, _ = dos_corridas
    filas = _csv(a / f"E3_seed{SEMILLA}_{VERSION}.csv")
    for r in filas:
        N, k = int(r["N"]), int(r["k"])
        assert k == N // 3
        assert int(r["visitados"]) == sum(comb(N, j) for j in range(k + 1)) == int(r["teorico"])


def test_e4_e5_cumplen_cotas(dos_corridas):
    a, _ = dos_corridas
    suf = f"seed{SEMILLA}_{VERSION}"
    for r in _csv(a / f"E4_resumen_{suf}.csv"):
        assert int(r["bajo_cota"]) == 0 and int(r["bajo_1_menos_1_sobre_e"]) == 0
    for r in _csv(a / f"E4_ajustada_{suf}.csv"):
        assert abs(float(r["dif_razon_cota"])) < 1e-9
    assert max(float(r["dif_abs"]) for r in _csv(a / f"E5_optimalidad_{suf}.csv")) < 1e-9


# ---------------------------------------------------------------- conteos deterministas (E1d) y E2c/E2d/E3b/E3c
def test_conteos_deterministas_y_cota_exacta():
    import math
    import random

    from ada_g2.allocate import asignar
    from experimentos.conteos import contar, fila_conteo

    rng = random.Random(SEMILLA)
    for N, B in ((2, 5), (3, 40), (17, 60), (64, 100), (257, 300)):
        a = [round(rng.uniform(5, 15), 1) for _ in range(N)]
        topes = [B + 1 + rng.randrange(10) for _ in range(N)]
        f1 = fila_conteo(a, topes, B, N)
        f2 = fila_conteo(list(a), list(topes), B, N)
        assert f1 == f2                                              # deterministas
        assert f1["reparto_identico"] == 1 and f1["c_y_py_coinciden"] == 1
        assert f1["violaciones_cota_exacta"] == 0                    # por operacion: <= 2*floor(log2 h)
        assert f1["comps_ciclo"] <= f1["cota_2B_piso_log2N"] <= f1["cota_usuario_2B_1mas_techo_log2N"]
        assert f1["comps_ciclo"] <= 2 * B * (1 + math.ceil(math.log2(N)))
        assert f1["unidades"] == B and f1["operaciones_monticulo"] == B
    # con topes que se agotan (heappop) la cota por operacion tambien vale y el reparto no cambia
    a = [10.0, 7.0, 5.5, 9.1, 6.2, 8.8]
    topes = [1, 2, 1, 3, 0, 2]
    r, env = contar(a, topes, 8, "c")
    assert r.x == asignar(a, topes, 8).x and env.violaciones == 0


def test_e2_e3_nuevos_barridos(tmp_path):
    suf = f"seed{SEMILLA}_{VERSION}"
    assert main(["--rapido", "--exp", "E1d", "E2c", "E2d", "E3b", "E3c", "--sin-graficas", "--salida", str(tmp_path)]) == 0
    for b in ("E2c", "E2d"):
        filas = _csv(tmp_path / f"{b}_{suf}.csv")
        assert len(filas) >= 6
        assert all(int(r["llamadas_ganancias_todas"]) == int(r["esperado_k"]) == int(r["pasos_hechos"]) for r in filas)
    for b in ("E3b", "E3c"):
        filas = _csv(tmp_path / f"{b}_{suf}.csv")
        assert len(filas) >= 6
        for r in filas:
            N, k = int(r["N"]), int(r["k"])
            assert int(r["visitados"]) == sum(comb(N, j) for j in range(k + 1))
    for nombre in ("E1d_N", "E1d_B"):
        filas = _csv(tmp_path / f"{nombre}_{suf}.csv")
        assert all(int(r["violaciones_cota_exacta"]) == 0 and int(r["c_y_py_coinciden"]) == 1 for r in filas)


# ---------------------------------------------------------------- E6: politicas de gasto con fallas (modo reducido)
def test_e6_politicas_reducido(tmp_path):
    import math

    from experimentos import politicas as pol
    from experimentos.nucleo import RAIZ

    cfg = dict(nP=4, nG=2, ninst=1, Ts=(3,), dens=(1.0,), nUmbral=150)
    suf = f"seed{SEMILLA}_{VERSION}"
    res = pol.correr_E6(cfg, SEMILLA, tmp_path, VERSION, False, RAIZ / "project-docs" / "entrada_G2_red_15_nodos.json")
    assert all(c["cumple"] for c in res["comprobaciones"])          # si falla alguna, correr_E6 habria lanzado
    for nombre in ("E6_P_corridas", "E6_resumen", "E6_medias", "E6_conjetura", "E6_umbral", "E6_comprobaciones"):
        assert (tmp_path / f"{nombre}_{suf}.csv").exists(), nombre
    q0 = [r for r in res["resumen"] if r["bloque"] == "P" and r["q"] == 0.0][0]
    assert q0["DF_media"] == 0.0 and abs(q0["DU_media"] - (136.2 * math.log(7) - 262.7386810650499)) < 1e-6
    # valores exactos de la proposicion del umbral
    for q, v in ((0.1, 0.196531), (0.3, 0.055817), (0.5, -0.029446)):
        assert abs(pol.umbral_exacto(q) - v) < 5e-7
    # Holm: 6 pruebas, ajustes monotonos y acotados por 1
    aj = pol.holm([0.01, 0.04, 0.03, 0.5, 0.2, 0.001])
    assert aj[5] == pytest.approx(0.006) and max(aj) <= 1.0 and aj[0] == pytest.approx(0.05)
    assert pol.signos([1.0, 1e-10, -1.0, 0.0]) == (1, 2, 1)

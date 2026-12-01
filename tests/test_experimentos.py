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

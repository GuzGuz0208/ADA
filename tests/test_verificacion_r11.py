"""R11: filas nuevas de verificacion por ronda, campo ``procedencia`` y LEEME.md por caso."""
from __future__ import annotations

import json

import numpy as np
import pytest

from ada_g2.cli import main as cli_main
from ada_g2.io import cargar
from ada_g2.rounds import ejecutar, verificar_ronda

from helpers import CASO

NUEVAS = ("x_i entero (tipo)", "S sin repetidos", "S indices validos", "sum x = unidades de la traza")


@pytest.fixture(scope="module")
def inst():
    return cargar(CASO)


def _filas(inst, S, x, unidades=None):
    """verificar_ronda con topes = restante = R y todos los nodos disponibles (entradas fabricadas)."""
    n = inst.N
    ver = verificar_ronda(inst, "ambos", S, x, list(inst.R), list(range(n)), list(inst.R), unidades_traza=unidades)
    return {v["restriccion"]: v for v in ver}


def test_entrada_valida_cumple_todo(inst):
    S = [0, 1]
    v = _filas(inst, S, {0: 1, 1: np.int64(2)}, unidades=3)
    assert all(f["cumple"] for f in v.values())
    for nombre in NUEVAS:
        assert v[nombre]["aplica"]


def test_nodo_repetido_falla(inst):
    v = _filas(inst, [0, 0, 1], {0: 1, 1: 1})
    assert v["S sin repetidos"]["cumple"] is False
    assert v["S sin repetidos"]["valor"] == [inst.ids[0]]
    assert v["S indices validos"]["cumple"] is True


def test_indice_invalido_falla(inst):
    n = inst.N
    v = _filas(inst, [0, n, -1], {0: 1, n: 1, -1: 1})
    assert v["S indices validos"]["cumple"] is False
    assert v["S indices validos"]["valor"] == [n, -1]
    assert v["S sin repetidos"]["cumple"] is True


def test_reparto_float_falla(inst):
    v = _filas(inst, [0, 1], {0: 2.0, 1: 1}, unidades=3)
    assert v["x_i entero (tipo)"]["cumple"] is False
    assert v["x_i entero (tipo)"]["valor"] == [inst.ids[0]]
    assert v["x_i>=0 entero"]["cumple"] is False          # la fila existente ahora tambien exige entero


def test_reparto_negativo_falla(inst):
    v = _filas(inst, [0], {0: -1})
    assert v["x_i>=0 entero"]["cumple"] is False and v["x_i entero (tipo)"]["cumple"] is True


def test_unidades_traza_incoherentes(inst):
    assert _filas(inst, [0], {0: 2}, unidades=3)["sum x = unidades de la traza"]["cumple"] is False
    sin = _filas(inst, [0], {0: 2})["sum x = unidades de la traza"]
    assert sin["aplica"] is False and sin["cumple"] is True


def test_caso_docente_todo_cumple(inst):
    c = ejecutar(inst)
    assert c.ok
    for r in c.rondas:
        nombres = [v["restriccion"] for v in r.verificacion]
        assert all(n in nombres for n in NUEVAS)
        assert all(v["cumple"] for v in r.verificacion)


def _correr(tmp, *extra):
    assert cli_main(["run", "--input", str(CASO), "--out", str(tmp), "--repeticiones", "1", *extra]) == 0
    return tmp / f"caso_{CASO.stem}"


def test_procedencia_determinista_y_leeme(tmp_path):
    d1, d2 = _correr(tmp_path / "a"), _correr(tmp_path / "b")
    r1 = json.loads((d1 / "resultado.json").read_text(encoding="utf-8"))
    r2 = json.loads((d2 / "resultado.json").read_text(encoding="utf-8"))
    p = r1["procedencia"]
    assert p["archivo_entrada"] == CASO.name and p["semilla"] == 20261105 and p["modo"] == "ambos"
    assert f"--input {CASO.name}" in p["comando_equivalente"] and ":" not in p["comando_equivalente"]
    assert len(p["sha256_entrada"]) == 64
    r1.pop("entorno"), r2.pop("entorno")
    assert r1 == r2
    for d in (d1, d2):
        leeme = (d / "LEEME.md").read_text(encoding="utf-8")
        assert "perf_counter" in leeme and "segundos" in leeme and "calentamiento" in leeme
        assert "referencia_exacta (1 corrida)" in leeme and "--out" in leeme


def test_caso_versionado_tiene_leeme():
    from helpers import RAIZ
    carpeta = RAIZ / "results" / f"caso_{CASO.stem}"
    assert (carpeta / "LEEME.md").exists()
    res = json.loads((carpeta / "resultado.json").read_text(encoding="utf-8"))
    assert "procedencia" in res and res["todo_cumple"]

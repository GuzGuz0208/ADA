"""Codigo de salida 3 del CLI (restriccion o certificado fallido). El codigo correcto nunca viola nada, asi que el
fallo se FUERZA con monkeypatch sobre los verificadores; la salida se escribe en tmp_path."""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from ada_g2 import certificates, cli, rounds
from ada_g2.cli import main
from ada_g2.generator import generar


@pytest.fixture
def entrada(tmp_path):
    p = tmp_path / "chico.json"
    p.write_text(json.dumps(generar(7, rondas=2, k=3, B=8, seed=3)), encoding="utf-8")
    return p


def _run(entrada, tmp_path, *extra):
    rc = main(["run", "--input", str(entrada), "--out", str(tmp_path / "out"), "--repeticiones", "1", *extra])
    return rc, tmp_path / "out" / f"caso_{entrada.stem}"


def test_control_sin_parches_devuelve_0(entrada, tmp_path):
    rc, _ = _run(entrada, tmp_path)
    assert rc == 0


@pytest.mark.parametrize("modo", ["k", "costo", "ambos"])
def test_certificado_de_reparto_fallido_da_3(entrada, tmp_path, monkeypatch, modo):
    monkeypatch.setattr(certificates, "certificar_reparto",
                        lambda *a, **k: {"lambda": 0.0, "cota_superior": 0.0, "utilidad": 0.0, "brecha": 1.0,
                                         "tolerancia": 1e-9, "ok": False})
    rc, destino = _run(entrada, tmp_path, "--modo", modo)
    assert rc == 3
    res = json.loads((destino / "resultado.json").read_text(encoding="utf-8"))
    assert res["todo_cumple"] is False                      # el JSON de salida tambien lo dice


def test_certificado_de_seleccion_fallido_da_3(entrada, tmp_path, monkeypatch):
    monkeypatch.setattr(certificates, "certificar_seleccion",
                        lambda *a, **k: {"f_S": 0.0, "extra": None, "cota_superior": None,
                                         "razon_certificada": None, "ok": False, "error": "forzado"})
    rc, destino = _run(entrada, tmp_path)
    assert rc == 3


def test_restriccion_violada_da_3(entrada, tmp_path, monkeypatch):
    orig = rounds.verificar_ronda

    def viola(*a, **k):
        chk = orig(*a, **k)
        chk[0] = dict(chk[0], cumple=False)                 # simula |S| <= k violada
        return chk

    monkeypatch.setattr(rounds, "verificar_ronda", viola)
    rc, destino = _run(entrada, tmp_path)
    assert rc == 3
    assert (destino / "resultado.json").exists() and (destino / "traza.csv").exists()


def test_restriccion_real_violada_por_reparto_que_excede_B(entrada, tmp_path, monkeypatch):
    """Violacion REAL (no un cheque falsificado): asignar devuelve mas unidades que B."""
    orig = rounds.asignar

    def exceso(a, topes, B):
        r = orig(a, topes, B)
        r.x = [xi + 1 for xi in r.x]
        return r

    monkeypatch.setattr(rounds, "asignar", exceso)
    rc, _ = _run(entrada, tmp_path)
    assert rc == 3


def test_entrada_invalida_sigue_dando_2_no_3(tmp_path):
    p = tmp_path / "mala.json"
    p.write_text("{}", encoding="utf-8")
    assert main(["run", "--input", str(p), "--out", str(tmp_path / "o")]) == 2


def test_ajustada_da_3_si_la_razon_no_coincide(monkeypatch, capsys):
    from ada_g2 import select as sel_mod
    monkeypatch.setattr(sel_mod, "seleccionar",
                        lambda *a, **k: SimpleNamespace(mejor=SimpleNamespace(f=1.0, S=[0])))
    assert main(["ajustada", "--k", "2"]) == 3
    assert "FALLO" in capsys.readouterr().out

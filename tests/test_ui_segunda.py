"""Interfaz con el formato de la segunda entrega: envoltura sin navegador y prueba de humo con AppTest."""
import json
import sys
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "ui"))

import envoltura_segunda as env2  # noqa: E402
from ada_g2.cli import main as cli_main  # noqa: E402

CONTROL = RAIZ / "casos_control" / "g2_control_competencia.json"
V2 = RAIZ / "data-segunda-entrega" / "g2" / "variante_2.json"


def test_detecta_formato():
    assert env2.es_formato_segunda(CONTROL.read_bytes())
    assert not env2.es_formato_segunda((RAIZ / "project-docs" / "entrada_G2_red_15_nodos.json").read_bytes())
    assert not env2.es_formato_segunda(b"no es json")


def test_envoltura_igual_al_cli(tmp_path):
    ej = env2.ejecutar_segunda(CONTROL.read_bytes(), CONTROL.name, repeticiones=1)
    assert ej.codigo == 0 and ej.error_inesperado == "" and "TODO CUMPLE" in ej.log
    assert cli_main(["segunda", "--input", str(CONTROL), "--out", str(tmp_path), "--repeticiones", "1"]) == 0
    directo = json.loads((tmp_path / f"segunda_{CONTROL.stem}" / "resultado.json").read_text(encoding="utf-8"))
    assert ej.resultado["competencia"]["heuristica_H"] == directo["competencia"]["heuristica_H"]


def test_envoltura_invalida():
    ej = env2.ejecutar_segunda(b'{"parametros": {"variante": "costos_participacion"}, "nodos": [{"id": "a"}]}',
                               "malo.json")
    assert ej.codigo == 2 and ej.resultado is None


def test_app_muestra_segunda():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(RAIZ / "ui" / "app.py"), default_timeout=60)
    at.run()
    sel = at.sidebar.selectbox[-1]
    sel.select(V2).run()
    [b for b in at.sidebar.button if "segunda" in b.label][0].click().run()
    assert not at.exception
    assert any("TODO CUMPLE" in s.value for s in at.success)
    assert any("344" in m.value for m in at.metric)

"""Pruebas de la interfaz (ui/): envoltura sin navegador y prueba de humo con AppTest.

Se omite entero si Streamlit (dependencia opcional) no esta instalado.
"""
import json
import sys
from pathlib import Path

import pytest

pytest.importorskip("streamlit")

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "ui"))

import envoltura  # noqa: E402
from ada_g2.cli import main as cli_main  # noqa: E402

EJEMPLO = RAIZ / "project-docs" / "entrada_G2_red_15_nodos.json"


def test_envoltura_igual_al_cli(tmp_path):
    """El resultado.json de la envoltura es el del CLI llamado directamente; codigo 0."""
    ej = envoltura.ejecutar_caso(EJEMPLO.read_bytes(), EJEMPLO.name)
    assert ej.codigo == 0 and ej.error_inesperado == ""
    assert cli_main(["run", "--input", str(EJEMPLO), "--out", str(tmp_path), "--repeticiones", "1"]) == 0
    directo = json.loads((tmp_path / f"caso_{EJEMPLO.stem}" / "resultado.json").read_text(encoding="utf-8"))
    assert ej.resultado == directo
    assert ej.nombre_caso == EJEMPLO.stem
    assert ej.traza_md.startswith("# Traza") and ej.tiempo and ej.traza_csv


def test_envoltura_entrada_invalida():
    """Un JSON que no cumple el esquema da codigo 2 y la lista de errores del programa."""
    ej = envoltura.ejecutar_caso(b'{"nodos": 3}', "malo.json")
    assert ej.codigo == 2 and not ej.tiene_salida
    assert "ERROR" in ej.stderr and ej.error_inesperado == ""


def test_envoltura_no_json():
    """Un archivo que ni siquiera es JSON no tumba la envoltura."""
    ej = envoltura.ejecutar_caso(b"esto no es json", "basura.json")
    assert ej.codigo in (2, -1)
    assert ej.stderr or ej.error_inesperado


def test_app_humo_caso_de_ejemplo():
    """AppTest no simula la carga de archivos; se usa el boton del caso de ejemplo."""
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(RAIZ / "ui" / "app.py"), default_timeout=60).run()
    assert not at.exception
    boton = next(b for b in at.sidebar.button if "ejemplo" in b.label)
    boton.click().run()
    assert not at.exception
    assert any("TODO CUMPLE" in s.value for s in at.success)
    assert not at.error


def test_app_entrada_invalida_muestra_errores():
    """Con una ejecucion de codigo 2 en la sesion, la app muestra los errores sin excepcion."""
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(RAIZ / "ui" / "app.py"), default_timeout=60)
    at.session_state["ej"] = envoltura.ejecutar_caso(b'{"nodos": 3}', "malo.json")
    at.run()
    assert not at.exception
    assert any("Entrada inválida" in e.value for e in at.error)
    assert any("ERROR" in c.value for c in at.code)

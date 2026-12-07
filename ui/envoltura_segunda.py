"""Envoltura de ``ada_g2 segunda`` (formato de data-segunda-entrega) sin dependencia de Streamlit.

Igual que ``envoltura.py``: guarda el JSON en una carpeta temporal, llama EN EL MISMO PROCESO a
``ada_g2.cli.main(["segunda", ...])`` y lee los cuatro archivos que escribe (resultado.json, traza.md,
tiempo.csv, log.txt). No recalcula nada.
"""
from __future__ import annotations

import contextlib
import csv
import io
import json
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from ada_g2 import SEMILLA_POR_DEFECTO
from ada_g2.cli import main as cli_main

RAIZ = Path(__file__).resolve().parents[1]
EJEMPLOS = sorted((RAIZ / "data-segunda-entrega" / "g2").glob("*.json")) + \
    sorted((RAIZ / "casos_control").glob("*.json"))


def es_formato_segunda(contenido: bytes) -> bool:
    """True si el JSON tiene el formato nuevo. Solo mira NOMBRES de campos para elegir el comando del CLI."""
    try:
        d = json.loads(contenido.decode("utf-8"))
    except Exception:                              # noqa: BLE001 - JSON roto: lo reporta el comando 'run'
        return False
    if not isinstance(d, dict):
        return False
    if "aditivo" in d or "competencia" in d:
        return True
    nodos = d.get("nodos")
    if isinstance(nodos, list) and nodos and isinstance(nodos[0], dict):
        return "cubre" in nodos[0] or isinstance(nodos[0].get("utilidad"), list)
    return False


@dataclass
class EjecucionSegunda:
    """codigo: 0 todo cumple, 2 entrada invalida, 3 fallo una comprobacion, -1 error inesperado."""

    codigo: int
    stdout: str = ""
    stderr: str = ""
    error_inesperado: str = ""
    resultado: dict | None = None
    resultado_texto: str = ""
    traza_md: str = ""
    tiempo_texto: str = ""
    tiempo: list = field(default_factory=list)
    log: str = ""
    nombre_caso: str = ""


def ejecutar_segunda(contenido: bytes, nombre_archivo: str, *, seed: int = SEMILLA_POR_DEFECTO,
                     repeticiones: int = 5) -> EjecucionSegunda:
    """Ejecuta ``ada_g2 segunda`` sobre ``contenido``. Pos: nunca lanza; los errores quedan en el objeto."""
    nombre = Path(nombre_archivo).name or "caso.json"
    with tempfile.TemporaryDirectory(prefix="ada_g2_ui2_") as tmp:
        entrada = Path(tmp) / "entrada" / nombre
        salida = Path(tmp) / "salida"
        entrada.parent.mkdir()
        entrada.write_bytes(contenido)
        argv = ["segunda", "--input", str(entrada), "--out", str(salida), "--seed", str(seed),
                "--repeticiones", str(repeticiones)]
        out, err = io.StringIO(), io.StringIO()
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    codigo = int(cli_main(argv))
                except SystemExit as ex:
                    codigo = int(ex.code) if isinstance(ex.code, int) else 2
        except Exception as ex:                    # noqa: BLE001 - la app no debe caerse
            return EjecucionSegunda(-1, out.getvalue(), err.getvalue(), error_inesperado=f"{type(ex).__name__}: {ex}")
        ej = EjecucionSegunda(codigo, out.getvalue(), err.getvalue())
        carpetas = sorted(salida.glob("segunda_*")) if salida.exists() else []
        if carpetas:
            try:
                d = carpetas[0]
                ej.nombre_caso = d.name[len("segunda_"):]
                ej.resultado_texto = (d / "resultado.json").read_text(encoding="utf-8")
                ej.resultado = json.loads(ej.resultado_texto)
                ej.traza_md = (d / "traza.md").read_text(encoding="utf-8")
                ej.tiempo_texto = (d / "tiempo.csv").read_text(encoding="utf-8")
                ej.tiempo = list(csv.DictReader(io.StringIO(ej.tiempo_texto)))
                ej.log = (d / "log.txt").read_text(encoding="utf-8")
            except Exception as ex:                # noqa: BLE001
                ej.error_inesperado = f"No se pudieron leer los archivos de salida: {ex}"
        elif codigo in (0, 3):
            ej.error_inesperado = "El programa terminó sin escribir archivos de salida."
        return ej

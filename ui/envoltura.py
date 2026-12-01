"""Envoltura del CLI de ``ada_g2`` sin dependencia de Streamlit (se puede probar sin navegador).

Guarda el JSON recibido en una carpeta temporal conservando su nombre (el CLI nombra el caso
por el nombre del archivo), llama EN EL MISMO PROCESO a ``ada_g2.cli.main(["run", ...])``,
captura stdout/stderr y el código de salida, y lee cuatro de los cinco archivos que el CLI escribe (no lee LEEME.md).
No se recalcula nada: todo dato devuelto sale de esos archivos o de los mensajes del programa.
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
from ada_g2.rounds import POLITICAS
from ada_g2.select import MODOS

# Valores por defecto: los de los argumentos de `ada_g2 run` (cli.py). Modo, politica y semilla
# se importan del paquete; q y repeticiones solo existen como literales en cli.py.
MODO_POR_DEFECTO = "ambos"
POLITICA_POR_DEFECTO = "concentrado"
Q_POR_DEFECTO = 0.0
REPETICIONES_POR_DEFECTO = 5

CODIGOS = {
    0: "Todo cumple: restricciones y certificados verificados.",
    2: "Entrada inválida: el JSON no cumple el esquema.",
    3: "Falla alguna restricción o certificado (ver la pestaña Verificación).",
}

RAIZ = Path(__file__).resolve().parents[1]
EJEMPLO = RAIZ / "project-docs" / "entrada_G2_red_15_nodos.json"


@dataclass
class Ejecucion:
    """Resultado de una corrida del CLI.

    codigo: codigo de salida del CLI (0, 2, 3) o -1 si hubo un error inesperado.
    stdout/stderr: texto emitido por el programa. error_inesperado: descripcion, si la hubo.
    resultado, tiempo, traza_md: contenido de los archivos; traza_csv: filas (lista de dicts).
    """

    codigo: int
    stdout: str = ""
    stderr: str = ""
    error_inesperado: str = ""
    resultado: dict | None = None
    resultado_texto: str = ""
    tiempo_texto: str = ""
    tiempo: list = field(default_factory=list)
    traza_md: str = ""
    traza_csv_texto: str = ""
    traza_csv: list = field(default_factory=list)
    nombre_caso: str = ""

    @property
    def tiene_salida(self) -> bool:
        return self.resultado is not None


def _leer(ruta: Path) -> str:
    return ruta.read_text(encoding="utf-8")


def ejecutar_caso(contenido: bytes, nombre_archivo: str, *, modo: str = MODO_POR_DEFECTO,
                  politica: str = POLITICA_POR_DEFECTO, q: float = Q_POR_DEFECTO,
                  seed: int = SEMILLA_POR_DEFECTO, repeticiones: int = REPETICIONES_POR_DEFECTO) -> Ejecucion:
    """Ejecuta ``ada_g2.cli.main(["run", ...])`` sobre ``contenido`` y devuelve la ``Ejecucion``.

    T(n): la del CLI (mas O(tamano de salida) por leer los archivos).
    Pre: nombre_archivo termina en .json. Pos: nunca lanza; los errores quedan en el objeto.
    """
    nombre = Path(nombre_archivo).name or "caso.json"
    with tempfile.TemporaryDirectory(prefix="ada_g2_ui_") as tmp:
        entrada = Path(tmp) / "entrada" / nombre
        salida = Path(tmp) / "salida"
        entrada.parent.mkdir()
        entrada.write_bytes(contenido)
        argv = ["run", "--input", str(entrada), "--out", str(salida), "--modo", modo,
                "--politica", politica, "--q", str(q), "--seed", str(seed),
                "--repeticiones", str(repeticiones)]
        out, err = io.StringIO(), io.StringIO()
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    codigo = int(cli_main(argv))
                except SystemExit as ex:           # argparse rechaza un argumento
                    codigo = int(ex.code) if isinstance(ex.code, int) else 2
        except Exception as ex:                    # noqa: BLE001 - la app no debe caerse
            return Ejecucion(-1, out.getvalue(), err.getvalue(),
                             error_inesperado=f"{type(ex).__name__}: {ex}")
        ej = Ejecucion(codigo, out.getvalue(), err.getvalue())
        carpetas = sorted(salida.glob("caso_*")) if salida.exists() else []
        if carpetas:
            try:
                d = carpetas[0]
                ej.nombre_caso = d.name[len("caso_"):]
                ej.resultado_texto = _leer(d / "resultado.json")
                ej.resultado = json.loads(ej.resultado_texto)
                ej.tiempo_texto = _leer(d / "tiempo.csv")
                ej.tiempo = list(csv.DictReader(io.StringIO(ej.tiempo_texto)))
                ej.traza_md = _leer(d / "traza.md")
                ej.traza_csv_texto = _leer(d / "traza.csv")
                ej.traza_csv = list(csv.DictReader(io.StringIO(ej.traza_csv_texto)))
            except Exception as ex:                # noqa: BLE001
                ej.error_inesperado = f"No se pudieron leer los archivos de salida: {ex}"
        elif codigo in (0, 3):
            ej.error_inesperado = "El programa terminó sin escribir archivos de salida."
        return ej

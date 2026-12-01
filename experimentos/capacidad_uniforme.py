"""Capacidad de la ronda con la politica `uniforme` (mecanismo de E6, q=0, sin fallas).

Capacidad = suma de topes efectivos de los participantes; si es menor que B, sobra presupuesto: B - capacidad.
Determinista. Uso: .venv/Scripts/python.exe -m experimentos.capacidad_uniforme
"""
from __future__ import annotations

import csv
from pathlib import Path

from ada_g2.generator import generar
from ada_g2.io import desde_dict
from ada_g2.rounds import ejecutar

RONDAS, N, K, B = 6, 15, 5, 30


def filas(instancias=range(1, 31)) -> list:
    """Una fila por (instancia, ronda): capacidad, gasto y ocioso de la politica uniforme."""
    out = []
    for s in instancias:
        inst = desde_dict(generar(N, rondas=RONDAS, k=K, B=B, seed=s))
        for r in ejecutar(inst, politica="uniforme", certificar=False).rondas:
            cap, gasto = sum(r.topes[i] for i in r.S), sum(r.x.values())
            out.append({"instancia": s, "ronda": r.t, "capacidad": cap, "gasto": gasto, "ocioso": B - gasto})
    return out


def main() -> None:
    f = filas()
    destino = Path(__file__).resolve().parents[1] / "results" / "experimentos" / "E6_capacidad_uniforme_v0.1.0.csv"
    with open(destino, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(f[0]))
        w.writeheader()
        w.writerows(f)
    c = [x["capacidad"] for x in f]
    print(f"{len(f)} rondas; capacidad media {sum(c) / len(c):.2f}, max {max(c)}; "
          f"capacidad < B en {sum(x < B for x in c)}; ocioso total medio por instancia "
          f"{sum(x['ocioso'] for x in f) / len({x['instancia'] for x in f}):.1f}; "
          f"ocioso = max(0, B - capacidad) siempre: {all(x['ocioso'] == max(0, B - x['capacidad']) for x in f)}")


if __name__ == "__main__":
    main()

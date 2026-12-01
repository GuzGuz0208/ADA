"""Escritura de la variante (c): resultado.json, tiempo.csv, traza.md y LEEME.md de ``CorridaRelacionada``."""
from __future__ import annotations

import json
import platform
import shlex
import sys
from pathlib import Path

from . import __version__
from .related import CorridaRelacionada, RondaRelacionada
from .trace import _sel_dict, escribir_tiempos

ARCHIVOS = ("resultado.json", "tiempo.csv", "traza.md", "LEEME.md")


def nombre_carpeta(c: CorridaRelacionada) -> str:
    """variante_c_<relacion>_<caso>. T = O(1)."""
    return f"variante_c_{c.relacion}_{c.inst.nombre}"


def comando(c: CorridaRelacionada, archivo: str) -> str:
    """Comando que reproduce el resultado, sin rutas absolutas. T = O(1)."""
    return (f"python -m ada_g2 relacionados --input {shlex.quote(archivo)} --out <carpeta_salida> "
            f"--relacion {c.relacion} --gamma {c.gamma} --beneficiarios {c.beneficiarios} --modo {c.modo} "
            f"--politica {c.politica} --q {c.q} --seed {c.seed}")


def _por_id(c: CorridaRelacionada, r: RondaRelacionada, valores: list) -> dict:
    """Lista alineada con S -> dict id: valor. T = O(n)."""
    return {c.inst.ids[i]: valores[p] for p, i in enumerate(r.S)}


def _pasos(c: CorridaRelacionada, r: RondaRelacionada, traza: list) -> list:
    """Serializa pasos de voraz (Parte 1 o real): una unidad por fila. T = O(|traza|)."""
    return [{"unidad": p.paso, "nodo": c.inst.ids[r.S[p.nodo]], "x_antes": p.x_antes, "ganancia": p.ganancia,
             "utilidad_acum": p.utilidad_acum} for p in traza]


def _movs(c: CorridaRelacionada, r: RondaRelacionada, movs: list) -> list:
    """Serializa movimientos de la busqueda local. T = O(|movs|)."""
    def nid(p):
        return None if p is None else c.inst.ids[r.S[p]]
    return [{"it": m.it, "tipo": m.tipo, "de": nid(m.p), "a": nid(m.q), "ganancia": m.ganancia,
             "utilidad": m.utilidad} for m in movs]


def _detalle(c: CorridaRelacionada, r: RondaRelacionada) -> dict:
    """Campos propios de la relacion (incluida la traza). T = O(n + tamano de la traza)."""
    d = r.detalle
    if c.relacion == "aditiva":
        return {"grado_d_W": _por_id(c, r, d.d), "a_modificado": _por_id(c, r, d.a_mod),
                "U_agrupada": d.u_agrupada, "U_sin_agrupar": d.u_directa,
                "traza": {"reparto": _pasos(c, r, d.reparto.traza)}}
    return {"OPT_0": d.opt0, "rho": d.rho, "razon_certificada": d.razon, "arranque_ganador": d.origen,
            "candidatos": {
                "xA_voraz_parte1": {"x": _por_id(c, r, d.reparto_A.x), "U": d.u_xA},
                "xB_voraz_real": {"x": _por_id(c, r, d.xB), "U": d.u_xB},
                "yA_busqueda_desde_xA": {"x": _por_id(c, r, d.yA), "U": d.u_yA},
                "yB_busqueda_desde_xB": {"x": _por_id(c, r, d.yB), "U": d.u_yB}},
            "traza": {"voraz_parte1": _pasos(c, r, d.reparto_A.traza), "voraz_real": _pasos(c, r, d.traza_B),
                      "busqueda_desde_xA": _movs(c, r, d.movs_A), "busqueda_desde_xB": _movs(c, r, d.movs_B)}}


def a_dict(c: CorridaRelacionada, archivo: str, sha256: str) -> dict:
    """Dict JSON-able de la corrida (determinista salvo 'entorno'). T = O(T_rondas (N + traza))."""
    inst = c.inst
    rondas = []
    for r in c.rondas:
        rondas.append({
            "ronda": r.t, "disponibles": [inst.ids[i] for i in r.disponibles],
            "seleccion": [inst.ids[i] for i in r.S], "detalle_seleccion": _sel_dict(inst, r), "f": r.f,
            "costo_participacion": r.costo, "topes_antes": {inst.ids[i]: r.rem_antes[i] for i in r.S},
            "topes_efectivos": {inst.ids[i]: r.topes[i] for i in r.S},
            "reparto": {inst.ids[i]: r.x[i] for i in r.S}, "gasto_ruido": sum(r.x.values()), "U": r.utilidad,
            "reparto_parte1": {"x": _por_id(c, r, r.xP1), "U": r.u_xP1},
            **_detalle(c, r),
            "verificacion_restricciones": r.verificacion, "certificado_reparto": r.cert_reparto,
            "certificado_seleccion": r.cert_seleccion, "comparacion_exacto": r.exacto,
        })
    aditiva = c.relacion == "aditiva"
    return {
        "version": __version__, "variante": "c (nodos relacionados)", "relacion": c.relacion, "caso": inst.nombre,
        "entorno": {"python": sys.version.split()[0], "plataforma": platform.platform()},
        "procedencia": {"archivo_entrada": archivo, "sha256_entrada": sha256,
                        "comando_equivalente": comando(c, archivo), "carpeta": nombre_carpeta(c),
                        "archivos": list(ARCHIVOS)},
        "parametros": {"N": inst.N, "T": inst.T, "k": inst.k, "B": inst.B, "L": inst.L, "aristas": inst.n_aristas,
                       "gamma": c.gamma, "h": "ln(1+x)" if aditiva else None,
                       "beneficiarios": c.beneficiarios if aditiva else None,
                       "modo": c.modo, "q": c.q, "politica_gasto": c.politica, "semilla": c.seed},
        "avisos": list(inst.avisos), "rondas": rondas,
        "totales": {"suma_U": c.utilidad_total, "suma_f": sum(r.f for r in c.rondas),
                    "gasto_por_nodo": {inst.ids[i]: g for i, g in enumerate(c.gasto_total) if g > 0}},
        "verificacion_global": c.verificacion_global, "todo_cumple": bool(c.ok),
    }


def _tabla_pasos(titulo: str, filas: list) -> list:
    """Tabla Markdown de un voraz unidad a unidad. T = O(|filas|)."""
    L = [f"### {titulo}", "", "| unidad | nodo | x antes | ganancia marginal | utilidad acum. |",
         "|---|---|---|---|---|"]
    L += [f"| {f['unidad']} | {f['nodo']} | {f['x_antes']} | {f['ganancia']:.6f} | {f['utilidad_acum']:.6f} |"
          for f in filas]
    return L + [""]


def _tabla_movs(titulo: str, filas: list) -> list:
    """Tabla Markdown de movimientos de la busqueda local. T = O(|filas|)."""
    if not filas:
        return [f"### {titulo}", "", "Ningun movimiento de una unidad mejora.", ""]
    L = [f"### {titulo}", "", "| it | movimiento | de | a | ganancia | U |", "|---|---|---|---|---|---|"]
    L += [f"| {f['it']} | {f['tipo']} | {f['de'] or '-'} | {f['a'] or '-'} | {f['ganancia']:.6f} | "
          f"{f['utilidad']:.6f} |" for f in filas]
    return L + [""]


def _fmt(v) -> str:
    return "no aplica" if v is None else f"{v:.6f}"


def _md_reparto(c: CorridaRelacionada, r: RondaRelacionada) -> list:
    """Parte del reparto en traza.md. T = O(tamano de la traza)."""
    inst, det = c.inst, _detalle(c, r)
    tz = det["traza"]
    if c.relacion == "aditiva":
        L = ["### Coeficientes modificados", "", "| nodo | a | d_W | a~ = a + gamma d_W |", "|---|---|---|---|"]
        L += [f"| {inst.ids[i]} | {inst.a[i]:g} | {r.detalle.d[p]} | {r.detalle.a_mod[p]:g} |"
              for p, i in enumerate(r.S)]
        L += [""] + _tabla_pasos("Reparto voraz con a~, unidad a unidad", tz["reparto"])
        return L + [f"U agrupada = {det['U_agrupada']:.9f}; U sin agrupar = {det['U_sin_agrupar']:.9f}", ""]
    L = _tabla_pasos("x^A: voraz de la Parte 1 (ignora la competencia; ganancia y utilidad SIN competencia)",
                     tz["voraz_parte1"])
    L += _tabla_pasos("x^B: voraz por ganancia marginal real", tz["voraz_real"])
    L += _tabla_movs("Busqueda local desde x^A", tz["busqueda_desde_xA"])
    L += _tabla_movs("Busqueda local desde x^B", tz["busqueda_desde_xB"])
    L += ["### Candidatos", "", "| candidato | reparto | U |", "|---|---|---|"]
    L += [f"| {n} | {', '.join(f'{k}={v}' for k, v in d['x'].items())} | {d['U']:.6f} |"
          for n, d in det["candidatos"].items()]
    return L + ["", f"Ganador: busqueda desde {det['arranque_ganador']}. OPT_0 = {det['OPT_0']:.6f}; "
                f"rho = {_fmt(det['rho'])}; razon certificada U/OPT_0 = {_fmt(det['razon_certificada'])}", ""]


def _md_exacto(c: CorridaRelacionada, r: RondaRelacionada) -> str:
    """Linea de comparacion con el exacto en traza.md. T = O(1)."""
    if r.exacto is None:
        return "Exacto: no calculado (tamano)."
    if c.relacion == "aditiva":
        return f"Exacto (DP): {r.exacto['optimo']:.6f}; coherente = {r.exacto['coherente']}"
    return (f"Exacto: OPT_gamma = {r.exacto['OPT_gamma']:.6f}; razon real = {_fmt(r.exacto['razon_real'])}; "
            f"coherente = {r.exacto['coherente']}")


def _md_ronda(c: CorridaRelacionada, r: RondaRelacionada) -> list:
    """Seccion de traza.md de una ronda. T = O(tamano de la traza)."""
    inst, h = c.inst, r.seleccion.mejor
    L = [f"## Ronda {r.t}", "", f"Disponibles ({len(r.disponibles)}): "
         + ", ".join(inst.ids[i] for i in r.disponibles), "", "### Seleccion (Parte 2)", "",
         f"Elegida: **{h.heuristica}**, S = {{{', '.join(inst.ids[i] for i in r.S)}}}, f = {h.f:.6f}, "
         f"costo = {h.costo}", "", "| paso | elegido | ganancia marginal | f acum. |", "|---|---|---|---|"]
    L += [f"| {p.paso} | {inst.ids[p.elegido]} | {p.ganancia:.6f} | {p.f_acum:.6f} |" for p in h.pasos]
    L += ["", "Topes: " + ", ".join(f"{inst.ids[i]}={r.topes[i]}" for i in r.S), ""]
    L += _md_reparto(c, r)
    L += ["**Reparto final:** " + ", ".join(f"{inst.ids[i]}={r.x[i]}" for i in r.S) + f" | U = {r.utilidad:.6f} "
          f"(reparto de la Parte 1: U = {r.u_xP1:.6f})", "", "### Verificacion de restricciones", "",
          "| restriccion | valor | limite | aplica | cumple |", "|---|---|---|---|---|"]
    L += [f"| {ch['restriccion']} | {ch['valor']} | {ch['limite']} | {'si' if ch['aplica'] else 'no'} | "
          f"{'SI' if ch['cumple'] else 'NO'} |" for ch in r.verificacion]
    return L + ["", f"Certificado del reparto: ok = {r.cert_reparto.get('ok')}; certificado de la seleccion (LP): "
                f"ok = {r.cert_seleccion.get('ok')}", "", _md_exacto(c, r), ""]


def _md(c: CorridaRelacionada) -> str:
    """traza.md completa (determinista). T = O(tamano de la traza)."""
    p = c.inst
    L = [f"# Traza - variante (c), relacion `{c.relacion}` - caso `{p.nombre}`", "",
         f"gamma={c.gamma} | modo `{c.modo}` | N={p.N} T={p.T} k={p.k} B={p.B} L={p.L} | politica `{c.politica}` | "
         f"q={c.q} | semilla {c.seed} | version {__version__}", ""]
    for r in c.rondas:
        L += _md_ronda(c, r)
    L += ["## Verificacion global", ""] + [f"- {ch['restriccion']}: {'SI' if ch['cumple'] else 'NO'}"
                                           for ch in c.verificacion_global]
    return "\n".join(L + ["", f"Suma de U = {c.utilidad_total:.6f}; todo cumple = {c.ok}", ""])


def _leeme(c: CorridaRelacionada, archivo: str, sha256: str) -> str:
    """LEEME.md breve (determinista). T = O(1)."""
    return "\n".join([
        f"# Variante (c), relacion `{c.relacion}`: caso `{c.inst.nombre}`", "",
        f"- **Entrada:** `{archivo}` (SHA-256 `{sha256}`).",
        f"- **Parametros:** gamma={c.gamma}, beneficiarios `{c.beneficiarios}` (solo en la aditiva), modo `{c.modo}`, "
        f"politica `{c.politica}`, q={c.q}, semilla {c.seed}.",
        f"- **Comando:** `{comando(c, archivo)}` (`--input` es la ruta al archivo).",
        f"- **Verificacion:** {'TODO CUMPLE' if c.ok else 'FALLO'} (restricciones, certificados y referencia exacta "
        "si cabe).",
        "", "| archivo | contenido |", "|---|---|",
        "| `resultado.json` | Por ronda: seleccion, topes, reparto, U, certificados, comparacion con el exacto, "
        "verificacion de restricciones y traza. Determinista salvo `entorno`. |",
        "| `tiempo.csv` | Segundos por fase, UNA sola corrida sin calentamiento (no sirve para comparar tiempos); "
        "cambia en cada ejecucion. |",
        "| `traza.md` | La traza en forma legible. Determinista. |", "",
        "Modelo, algoritmos y garantias: informe, seccion `sec:vc`. La seleccion de cada ronda usa el mismo metodo "
        "que `run`; los topes restantes dependen del reparto de la variante.", ""])


def escribir(c: CorridaRelacionada, base: Path, archivo: str, sha256: str, t_exacto: float) -> Path:
    """Escribe los cuatro archivos en base/variante_c_<relacion>_<caso>/ y devuelve esa carpeta.

    Pos: los archivos previos del mismo nombre se sobrescriben. T = O(tamano de la salida).
    """
    destino = Path(base) / nombre_carpeta(c)
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "resultado.json").write_text(json.dumps(a_dict(c, archivo, sha256), indent=2, ensure_ascii=False),
                                            encoding="utf-8")
    muestras = {f: [v] for f, v in c.tiempos.items()}
    muestras["referencia_exacta"] = [t_exacto]
    escribir_tiempos(destino / "tiempo.csv", muestras, 1)
    (destino / "traza.md").write_text(_md(c), encoding="utf-8")
    (destino / "LEEME.md").write_text(_leeme(c, archivo, sha256), encoding="utf-8")
    return destino

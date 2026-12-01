"""Escritura de resultado.json, tiempo.csv, traza.md y traza.csv a partir de una ``Corrida``."""
from __future__ import annotations

import csv
import json
import platform
import shlex
import statistics
import sys
from pathlib import Path

from . import __version__
from .rounds import Corrida


def _sel_dict(inst, r) -> dict:
    return {
        "elegida": r.seleccion.mejor.heuristica,
        "alternativas": [{"heuristica": h.heuristica, "S": [inst.ids[i] for i in h.S], "f": h.f, "costo": h.costo}
                         for h in r.seleccion.alternativas],
    }


ARCHIVOS_CASO = ("resultado.json", "tiempo.csv", "traza.md", "traza.csv", "LEEME.md")


def comando_equivalente(c: Corrida, archivo_entrada: str | None = None) -> str:
    """Comando ``ada_g2 run`` que reproduce el resultado (sin rutas absolutas). T=O(1).

    Pre: corrida ejecutada. Pos: cadena con --input <nombre del archivo>, --out simbolico y las opciones que
    determinan el resultado (modo, politica, q, semilla). --repeticiones no se incluye: solo afecta tiempo.csv.
    """
    archivo = archivo_entrada or f"{c.inst.nombre}.json"
    return (f"python -m ada_g2 run --input {shlex.quote(archivo)} --out <carpeta_salida> --modo {c.modo} "
            f"--politica {c.politica} --q {c.q} --seed {c.seed}")


def procedencia(c: Corrida, archivo_entrada: str | None = None, sha256_entrada: str | None = None) -> dict:
    """Campo ``procedencia`` de resultado.json: determinista (sin fecha ni hora). T=O(1).

    Pre: corrida ejecutada; archivo_entrada = nombre del JSON (sin carpeta). Pos: dict JSON-able.
    """
    return {
        "paquete": "ada_g2", "version": __version__,
        "archivo_entrada": archivo_entrada or f"{c.inst.nombre}.json",
        "sha256_entrada": sha256_entrada,
        "comando_equivalente": comando_equivalente(c, archivo_entrada),
        "semilla": c.seed, "modo": c.modo, "politica_gasto": c.politica, "q": c.q,
        "carpeta": f"caso_{c.inst.nombre}", "archivos": list(ARCHIVOS_CASO),
        "nota": ("Archivos generados por el programa: se SOBRESCRIBEN al volver a ejecutar con el mismo --out. "
                 "Para comparar sin sobrescribir, use otro --out. resultado.json, traza.md y traza.csv son "
                 "deterministas (salvo 'entorno'); tiempo.csv cambia en cada ejecucion. Fecha, hora y protocolo "
                 "de cronometraje: LEEME.md. '--input' es la ruta al archivo indicado en 'archivo_entrada'."),
    }


def a_dict(c: Corrida, archivo_entrada: str | None = None, sha256_entrada: str | None = None) -> dict:
    """Serializa la corrida a un dict JSON-able (resultado.json). T=O(T*N)."""
    inst = c.inst
    rondas = []
    for r in c.rondas:
        rondas.append({
            "ronda": r.t,
            "disponibles": [inst.ids[i] for i in r.disponibles],
            "seleccion": [inst.ids[i] for i in r.S],
            "detalle_seleccion": _sel_dict(inst, r),
            "f": r.f, "costo_participacion": r.costo,
            "topes_antes": {inst.ids[i]: r.rem_antes[i] for i in r.S},
            "topes_efectivos": {inst.ids[i]: r.topes[i] for i in r.S},
            "reparto": {inst.ids[i]: r.x[i] for i in r.S},
            "unidades_asignadas": r.reparto.unidades, "gasto_ruido": sum(r.x.values()),
            "utilidad": r.utilidad,
            "verificacion_restricciones": r.verificacion,
            "certificado_reparto": r.cert_reparto, "certificado_seleccion": r.cert_seleccion,
            "comparacion_exacto": r.exacto,
        })
    return {
        "version": __version__, "caso": inst.nombre,
        "entorno": {"python": sys.version.split()[0], "plataforma": platform.platform()},
        "procedencia": procedencia(c, archivo_entrada, sha256_entrada),
        "parametros": {"N": inst.N, "T": inst.T, "k": inst.k, "B": inst.B, "L": inst.L, "aristas": inst.n_aristas,
                       "modo": c.modo, "q": c.q, "politica_gasto": c.politica, "semilla": c.seed},
        "avisos": list(inst.avisos),
        "rondas": rondas,
        "totales": {"suma_f": c.f_total, "suma_utilidad": c.utilidad_total,
                    "gasto_por_nodo": {inst.ids[i]: c.gasto_total[i] for i in range(inst.N)
                                       if c.gasto_total[i] > 0},
                    "presupuesto_total_nodo": {inst.ids[i]: inst.R[i] for i in range(inst.N)}},
        "verificacion_global": c.verificacion_global,
        "todo_cumple": bool(c.ok),
    }


def escribir_tiempos(path: Path, filas: dict, repeticiones: int) -> None:
    """filas: fase -> lista de muestras (s). Escribe mediana/min/max (perf_counter, D-11)."""
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["fase", "repeticiones", "mediana_s", "minimo_s", "maximo_s"])
        for fase, v in filas.items():
            w.writerow([fase, len(v), f"{statistics.median(v):.9f}", f"{min(v):.9f}", f"{max(v):.9f}"])


def _lista_eval(inst, evaluados, tope=None) -> str:
    ev = sorted(evaluados, key=lambda t: (-t[1], t[0]))
    if tope is not None and len(ev) > tope:
        return ", ".join(f"{inst.ids[i]}={g:.4f}" for i, g in ev[:tope]) + f", ... (+{len(ev) - tope})"
    return ", ".join(f"{inst.ids[i]}={g:.4f}" for i, g in ev)


def escribir_traza(c: Corrida, md: Path, csv_path: Path) -> None:
    """traza.md (legible) y traza.csv (una fila por evento). T = O(tamanio de la traza)."""
    inst = c.inst
    L = [f"# Traza - caso `{inst.nombre}`", "",
         f"Modo `{c.modo}` | N={inst.N} T={inst.T} k={inst.k} B={inst.B} L={inst.L} | politica `{c.politica}` | "
         f"q={c.q} | semilla {c.seed} | version {__version__}", ""]
    rows = []
    for r in c.rondas:
        L += [f"## Ronda {r.t}", "", f"Disponibles ({len(r.disponibles)}): "
              + ", ".join(inst.ids[i] for i in r.disponibles), ""]
        L += ["### Seleccion (Parte 2)", ""]
        for h in r.seleccion.alternativas:
            marca = " **(elegida)**" if h is r.seleccion.mejor else ""
            L += [f"**{h.heuristica}**{marca}: S = {{{', '.join(inst.ids[i] for i in h.S)}}}, "
                  f"f = {h.f:.6f}, costo = {h.costo}", ""]
            if h.pasos:
                L += ["| paso | elegido | ganancia marginal | puntaje | costo acum. | f acum. | ganancias de los candidatos factibles |",
                      "|---|---|---|---|---|---|---|"]
            for p in h.pasos:
                L.append(f"| {p.paso} | {inst.ids[p.elegido]} | {p.ganancia:.6f} | {p.puntaje:.6f} | "
                         f"{p.costo_acum} | {p.f_acum:.6f} | {_lista_eval(inst, p.evaluados, 10)} |")
                rows.append([r.t, "seleccion", h.heuristica, p.paso, inst.ids[p.elegido], f"{p.ganancia:.12g}",
                             f"costo_acum={p.costo_acum};f_acum={p.f_acum:.12g};puntaje={p.puntaje:.12g}"])
                for j, g in p.evaluados:
                    rows.append([r.t, "seleccion_candidato", h.heuristica, p.paso, inst.ids[j], f"{g:.12g}", ""])
            L.append("")
        L += ["### Reparto (Parte 1), unidad a unidad", "",
              f"Participantes: {', '.join(inst.ids[i] for i in r.S) or '(ninguno)'}; topes: "
              + ", ".join(f"{inst.ids[i]}={r.topes[i]}" for i in r.S), "",
              "| unidad | nodo | x antes | ganancia marginal | utilidad acum. |", "|---|---|---|---|---|"]
        for p in r.reparto.traza:
            nid = inst.ids[r.S[p.nodo]]
            L.append(f"| {p.paso} | {nid} | {p.x_antes} | {p.ganancia:.6f} | {p.utilidad_acum:.6f} |")
            rows.append([r.t, "reparto", "voraz_monticulo", p.paso, nid, f"{p.ganancia:.12g}",
                         f"x_antes={p.x_antes};utilidad_acum={p.utilidad_acum:.12g}"])
        L += ["", f"Reparto final: " + ", ".join(f"{inst.ids[i]}={r.x[i]}" for i in r.S)
              + f" | utilidad = {r.utilidad:.6f}", ""]
        L += ["### Verificacion de restricciones", "",
              "| restriccion | valor | limite | aplica | cumple |", "|---|---|---|---|---|"]
        for ch in r.verificacion:
            L.append(f"| {ch['restriccion']} | {ch['valor']} | {ch['limite']} | {'si' if ch['aplica'] else 'no'} | "
                     f"{'SI' if ch['cumple'] else 'NO'} |")
            rows.append([r.t, "verificacion", ch["restriccion"], "", "", ch["valor"] if not isinstance(ch["valor"], list)
                         else ";".join(map(str, ch["valor"])), f"limite={ch['limite']};aplica={ch['aplica']};cumple={ch['cumple']}"])
        cr, cs = r.cert_reparto, r.cert_seleccion
        if cr:
            L += ["", f"Certificado reparto (dualidad): lambda = {cr['lambda']:.6f}, cota = {cr['cota_superior']:.9f}, "
                  f"utilidad = {cr['utilidad']:.9f}, brecha = {cr['brecha']:.2e}, ok = {cr['ok']}"]
            rows.append([r.t, "certificado", "dualidad_reparto", "", "", f"{cr['brecha']:.3e}", f"ok={cr['ok']}"])
        if cs and cs.get("cota_superior") is not None:
            L += [f"Certificado seleccion (LP): f(S) = {cs['f_S']:.6f}, cota superior del optimo = "
                  f"{cs['cota_superior']:.6f}, razon certificada >= {cs['razon_certificada']:.6f}, ok = {cs['ok']}"]
            rows.append([r.t, "certificado", "lp_seleccion", "", "", f"{cs['razon_certificada']:.9g}", f"ok={cs['ok']}"])
        if r.exacto:
            e = r.exacto
            L += ["", f"Exacto: S* = {{{', '.join(e['seleccion_optima'])}}}, f* = {e['f_optima']:.6f}, "
                  f"razon voraz/optimo = {e['razon_voraz_sobre_optimo']:.6f} "
                  f"({e['subconjuntos_evaluados']} subconjuntos); reparto DP = {e['reparto_dp_utilidad']}"]
        L.append("")
    L += ["## Verificacion global", "", "| restriccion | cumple |", "|---|---|"]
    for ch in c.verificacion_global:
        L.append(f"| {ch['restriccion']} | {'SI' if ch['cumple'] else 'NO'} |")
        rows.append([0, "verificacion", ch["restriccion"], "", "", "", f"cumple={ch['cumple']}"])
    L += ["", f"Suma de f = {c.f_total:.6f}; suma de utilidades = {c.utilidad_total:.6f}; "
          f"todo cumple = {c.ok}", ""]
    md.write_text("\n".join(L), encoding="utf-8")
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["ronda", "fase", "heuristica_o_restriccion", "paso", "nodo", "valor", "detalle"])
        w.writerows(rows)


def escribir_json(c: Corrida, path: Path, archivo_entrada: str | None = None,
                  sha256_entrada: str | None = None) -> None:
    """Escribe resultado.json. T=O(T*N)."""
    path.write_text(json.dumps(a_dict(c, archivo_entrada, sha256_entrada), indent=2, ensure_ascii=False),
                    encoding="utf-8")


_FASES = {
    "carga_json": "leer y validar el JSON de entrada (`io.cargar`); se mide en cada una de las N repeticiones, "
                  "sin calentamiento previo",
    "seleccion": "Parte 2 (`select.seleccionar`: voraz por ganancia, por razon y mejor singleton), sumada sobre "
                 "las T rondas",
    "reparto": "Parte 1 (`allocate.asignar`: voraz con monticulo, unidad a unidad), sumada sobre las T rondas",
    "verificacion": "`rounds.verificar_ronda` (filas de verificacion de restricciones), sumada sobre las T rondas",
    "certificados": "certificado de dualidad del reparto + cota por programa lineal de la seleccion (D-14), "
                    "sumados sobre las T rondas",
    "seleccion_r<t>": "seleccion de la ronda t sola",
    "reparto_r<t>": "reparto de la ronda t sola",
    "pipeline_total": "toda la llamada a `rounds.ejecutar` (T rondas: disponibles, seleccion, reparto, "
                      "verificacion, certificados, comprobacion f incremental = f directa y verificacion global)",
    "referencia_exacta (1 corrida)": "`rounds.comparar_exacto`: fuerza bruta de la seleccion y programacion "
                                     "dinamica del reparto en las T rondas; UNA sola corrida (repeticiones = 1), "
                                     "sobre la ultima repeticion; solo se calcula si N <= 20",
}


def escribir_leeme(c: Corrida, path: Path, muestras: dict, repeticiones: int, archivo_entrada: str,
                   sha256_entrada: str | None, generado_en: str) -> None:
    """LEEME.md de la carpeta del caso: contenido, unidades, cronometraje y procedencia. T=O(#fases).

    Pre: muestras = fase -> lista de segundos (las mismas que tiempo.csv); generado_en = fecha y hora ISO.
    Pos: archivo Markdown en ``path``. Es el UNICO archivo del caso con fecha y hora (no es determinista).
    """
    inst = c.inst
    cmd = comando_equivalente(c, archivo_entrada) + f" --repeticiones {repeticiones}"
    L = [f"# Caso `{inst.nombre}`: resultados generados por `ada_g2` {__version__}", "",
         f"- **Generado:** {generado_en} (hora local de la maquina que ejecuto el programa).",
         f"- **Version del paquete:** `ada_g2` {__version__}; Python {sys.version.split()[0]} en "
         f"{platform.platform()}.",
         f"- **Entrada:** `{archivo_entrada}`" + (f" (SHA-256 `{sha256_entrada}`)." if sha256_entrada else "."),
         f"- **Parametros:** N={inst.N}, T={inst.T}, k={inst.k}, B={inst.B}, L={inst.L}; modo `{c.modo}`, politica "
         f"`{c.politica}`, q={c.q}, semilla {c.seed}.",
         f"- **Comando que genero esta carpeta:** `{cmd}` (con `<carpeta_salida>` = la carpeta padre de esta).",
         f"- **Resultado de la verificacion:** {'TODO CUMPLE' if c.ok else 'FALLO'} (restricciones y certificados).",
         "",
         "Estos archivos los escribe el programa y se **sobrescriben** cada vez que se ejecuta con el mismo `--out`.",
         "", "## Archivos", "",
         "| archivo | contenido |", "|---|---|",
         "| `resultado.json` | Resultado completo. Campos: `version`, `caso`, `entorno` (Python y plataforma; lo unico "
         "que depende de la maquina), `procedencia` (version, archivo y SHA-256 de la entrada, comando equivalente, "
         "semilla, modo, politica, q), `parametros`, `avisos`, `rondas` (por ronda: `disponibles`, `seleccion`, "
         "`detalle_seleccion` con las tres heuristicas, `f`, `costo_participacion`, `topes_antes`, "
         "`topes_efectivos`, `reparto`, `unidades_asignadas`, `gasto_ruido`, `utilidad`, "
         "`verificacion_restricciones`, `certificado_reparto`, `certificado_seleccion`, `comparacion_exacto`), "
         "`totales`, `verificacion_global`, `todo_cumple`. Determinista salvo `entorno`. |",
         "| `tiempo.csv` | Tiempos de ejecucion, **en segundos**. Columnas: `fase`, `repeticiones` (numero de "
         "muestras), `mediana_s`, `minimo_s`, `maximo_s`. Cambia en cada ejecucion. |",
         "| `traza.md` | Traza legible: por ronda, la seleccion paso a paso (ganancia marginal de cada paso y de los "
         "candidatos), el reparto unidad a unidad (ganancia marginal de cada unidad), la tabla de verificacion de "
         "restricciones, los certificados y la comparacion con el exacto. Determinista. |",
         "| `traza.csv` | La misma traza, una fila por evento. Columnas: `ronda`, `fase` (`seleccion`, "
         "`seleccion_candidato`, `reparto`, `verificacion`, `certificado`), `heuristica_o_restriccion`, `paso`, "
         "`nodo`, `valor` (ganancia marginal, valor verificado o medida del certificado), `detalle`. Determinista. |",
         "| `LEEME.md` | Este archivo (unico con fecha y hora). |",
         "", "## Verificacion de restricciones (por ronda)", "",
         "Cada fila de `verificacion_restricciones` tiene `restriccion`, `descripcion`, `valor` (lo calculado en "
         "esta ronda), `limite`, `aplica` (si el modo la declara activa) y `cumple`. Filas: `|S|<=k`, `sum c<=L`, "
         "`sum x<=B`, `x_i<=tope_i`, `x_i<=restante_i`, `x_i>=0 entero`, `x_i entero (tipo)`, "
         "`S subconjunto de disponibles`, `S sin repetidos`, `S indices validos`, `sum x = unidades de la traza`, "
         "`f incremental = f directa`. Ademas, `verificacion_global` comprueba `sum_t x_it<=R_i`.",
         "", "## Cronometraje (protocolo del codigo, `cli.py`)", "",
         f"1. `carga_json` se mide {repeticiones} veces (una por repeticion) sin calentamiento.",
         "2. Se ejecuta una vez `rounds.ejecutar` como **calentamiento, sin medir**.",
         f"3. Se ejecuta `rounds.ejecutar` {repeticiones} veces (`--repeticiones`, 5 por defecto); dentro, cada fase "
         "se mide con `time.perf_counter` (reloj monotono de alta resolucion).",
         "4. Para cada fase, `tiempo.csv` informa la mediana, el minimo y el maximo de sus muestras, en segundos. "
         "Las medianas se toman por fase de forma independiente, asi que la suma de medianas de las fases no tiene "
         "por que coincidir con la mediana de `pipeline_total`.",
         "5. `referencia_exacta (1 corrida)` se mide una sola vez, sobre la ultima repeticion.",
         "", "No se mide la escritura de archivos ni la impresion en pantalla.", "",
         "| fase | que mide |", "|---|---|"]
    L += [f"| `{f}` | {d} |" for f, d in _FASES.items()]
    L += ["", "### Tiempos de esta ejecucion (copia de `tiempo.csv`, segundos)", "",
          "| fase | repeticiones | mediana_s | minimo_s | maximo_s |", "|---|---|---|---|---|"]
    L += [f"| {f} | {len(v)} | {statistics.median(v):.9f} | {min(v):.9f} | {max(v):.9f} |"
          for f, v in muestras.items()]
    L += ["", "## Regenerar sin sobrescribir", "",
          "Desde la raiz del repositorio, con otra carpeta de salida (aqui `results_nuevo/`):", "",
          "```",
          comando_equivalente(c, archivo_entrada).replace("<carpeta_salida>", "results_nuevo/")
          + f" --repeticiones {repeticiones}",
          "```", "",
          f"(`--input` es la ruta al archivo `{archivo_entrada}`; en este repositorio el caso docente esta en "
          "`project-docs/`.) La carpeta nueva `results_nuevo/caso_" + inst.nombre + "/` se puede comparar con "
          "esta: `resultado.json`, `traza.md` y `traza.csv` deben coincidir (salvo `entorno` si cambia la "
          "maquina); `tiempo.csv` y este `LEEME.md` cambian en cada ejecucion.", ""]
    path.write_text("\n".join(L), encoding="utf-8")

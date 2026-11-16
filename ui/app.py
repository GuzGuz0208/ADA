"""Interfaz Streamlit de ADA-G2. Solo dibuja: todo numero mostrado sale de los archivos del CLI.

Abrir:  streamlit run ui/app.py   (o doble clic en Iniciar_interfaz.bat)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st  # noqa: E402

import envoltura as env  # noqa: E402

st.set_page_config(page_title="ADA-G2: reparto y selección", layout="wide")


AYUDAS = {"N": "Número de nodos de la red", "T": "Número de rondas", "k": "Cupo: máximo de participantes por ronda",
          "B": "Presupuesto de ruido (unidades) por ronda", "L": "Límite del costo de participación por ronda",
          "aristas": "Aristas de la red (influencia entre nodos)"}


def _txt(v) -> str:
    """Texto de un valor de resultado.json (listas y dicts legibles)."""
    if isinstance(v, bool):
        return "si" if v else "no"
    if isinstance(v, (list, tuple)):
        return ", ".join(_txt(x) for x in v)
    if isinstance(v, dict):
        return ", ".join(f"{k}={_txt(x)}" for k, x in v.items())
    return str(v)


def _tabla(filas, alto: int = 320):
    """Tabla con desplazamiento."""
    st.dataframe(filas, hide_index=True, use_container_width=True, height=min(alto, 38 + 35 * max(1, len(filas))))


def _lanzar(contenido: bytes, nombre: str, o: dict) -> None:
    """Ejecuta la envoltura y guarda la ejecucion en la sesion."""
    with st.spinner("Ejecutando..."):
        st.session_state["ej"] = env.ejecutar_caso(contenido, nombre, **o)
    st.session_state["origen"] = nombre


def barra_lateral() -> None:
    sb = st.sidebar
    sb.header("Caso de entrada")
    archivo = sb.file_uploader("Archivo JSON (mismo esquema que el de la profesora)", type=["json"])
    sb.header("Opciones")
    o = dict(
        modo=sb.selectbox("Modo de selección", env.MODOS, index=env.MODOS.index(env.MODO_POR_DEFECTO)),
        politica=sb.selectbox("Política de gasto (topes por nodo)", env.POLITICAS,
                              index=env.POLITICAS.index(env.POLITICA_POR_DEFECTO)),
        q=sb.number_input("q: probabilidad de falla por nodo y ronda", 0.0, 0.999, env.Q_POR_DEFECTO, 0.05),
        seed=int(sb.number_input("Semilla", value=env.SEMILLA_POR_DEFECTO, step=1)),
        repeticiones=int(sb.number_input("Repeticiones (para medir tiempo)", 1, 1000, env.REPETICIONES_POR_DEFECTO)),
    )
    sb.divider()
    if sb.button("Ejecutar el archivo cargado", type="primary", disabled=archivo is None):
        _lanzar(archivo.getvalue(), archivo.name, o)
    if sb.button("Usar el caso de ejemplo (15 nodos)"):
        if env.EJEMPLO.exists():
            _lanzar(env.EJEMPLO.read_bytes(), env.EJEMPLO.name, o)
        else:
            sb.error("No se encontró project-docs/entrada_G2_red_15_nodos.json")


def pestana_resumen(ej) -> None:
    r = ej.resultado
    if r["todo_cumple"]:
        st.success("TODO CUMPLE: restricciones y certificados verificados")
    else:
        st.error("FALLO: alguna restricción o certificado no se cumple (ver Verificación)")
    p = r["parametros"]
    st.subheader(f"Caso {r['caso']}")
    cols = st.columns(3) + st.columns(3)
    for c, (k, rot) in zip(cols, [("N", "Nodos N"), ("T", "Rondas T"), ("k", "Cupo k"),
                                  ("B", "Presupuesto B"), ("L", "Límite L"), ("aristas", "Aristas")]):
        c.metric(rot, p[k], help=AYUDAS[k])
    st.caption(f"modo `{p['modo']}` | política `{p['politica_gasto']}` | q = {p['q']} | semilla {p['semilla']}")
    t = r["totales"]
    c1, c2 = st.columns(2)
    c1.metric("Suma de f (cobertura, Parte 2)", f"{t['suma_f']:.6f}")
    c2.metric("Suma de utilidad (reparto, Parte 1)", f"{t['suma_utilidad']:.6f}")
    st.markdown("**Selección por ronda**")
    _tabla([{"ronda": x["ronda"], "selección": _txt(x["seleccion"]), "f": x["f"],
             "costo": x["costo_participacion"], "gasto": x["unidades_asignadas"],
             "utilidad": x["utilidad"]} for x in r["rondas"]])
    with st.expander("Gasto acumulado por nodo frente a su presupuesto total R_i"):
        _tabla([{"nodo": n, "gastado": t["gasto_por_nodo"].get(n, 0), "presupuesto total": R}
                for n, R in t["presupuesto_total_nodo"].items()], 400)
    if r["avisos"]:
        st.warning("Avisos del programa:\n\n" + "\n".join(f"- {a}" for a in r["avisos"]))
    if ej.codigo == 3:
        st.warning("Código de salida 3: " + env.CODIGOS[3])


def seleccion_ronda(ej, rd) -> None:
    d = rd["detalle_seleccion"]
    st.markdown(f"**Heurística elegida:** `{d['elegida']}`. Selección final: {_txt(rd['seleccion'])} "
                f"(f = {rd['f']:.6f}, costo = {rd['costo_participacion']})")
    st.markdown("Alternativas evaluadas")
    _tabla([{"heurística": a["heuristica"], "S": _txt(a["S"]), "f": a["f"], "costo": a["costo"],
             "elegida": a["heuristica"] == d["elegida"]} for a in d["alternativas"]])
    pasos = [f for f in ej.traza_csv if f["ronda"] == str(rd["ronda"]) and f["fase"] == "seleccion"]
    for h in dict.fromkeys(f["heuristica_o_restriccion"] for f in pasos):
        with st.expander(f"Pasos de {h} (ganancia marginal de cada paso)", expanded=h == d["elegida"]):
            _tabla([{"paso": f["paso"], "nodo": f["nodo"], "ganancia marginal": float(f["valor"]),
                     "detalle": f["detalle"]} for f in pasos if f["heuristica_o_restriccion"] == h], 400)


def reparto_ronda(ej, rd) -> None:
    st.markdown(f"Unidades asignadas: **{rd['unidades_asignadas']}** | utilidad: **{rd['utilidad']:.6f}** "
                f"| gasto con ruido: {rd['gasto_ruido']}")
    topes = rd["topes_efectivos"]
    _tabla([{"nodo": n, "unidades x": x, "tope": topes.get(n), "tope antes": rd["topes_antes"].get(n),
             "usa el tope": x == topes.get(n)} for n, x in rd["reparto"].items()])
    if rd["reparto"]:
        st.bar_chart(dict(rd["reparto"]), height=220)
    unidades = [f for f in ej.traza_csv if f["ronda"] == str(rd["ronda"]) and f["fase"] == "reparto"]
    with st.expander(f"Traza unidad a unidad ({len(unidades)} filas)"):
        _tabla([{"unidad": f["paso"], "nodo": f["nodo"], "ganancia marginal": float(f["valor"]),
                 "detalle": f["detalle"]} for f in unidades], 450)


def verificacion_ronda(rd) -> None:
    st.markdown("**Restricciones**")
    _tabla([{"restricción": v["restriccion"], "descripción": v["descripcion"], "valor": _txt(v["valor"]),
             "límite": _txt(v["limite"]), "aplica": v["aplica"],
             "cumple": "CUMPLE" if v["cumple"] else "FALLA"} for v in rd["verificacion_restricciones"]])
    cr, cs = rd["certificado_reparto"], rd["certificado_seleccion"]
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**Certificado del reparto** ({'ok' if cr.get('ok') else 'FALLA'})")
        _tabla([{"campo": k, "valor": _txt(v)} for k, v in cr.items()])
    with c2:
        st.markdown(f"**Certificado de la selección** ({'ok' if cs.get('ok') else 'FALLA'})")
        _tabla([{"campo": k, "valor": _txt(v)} for k, v in cs.items()])
    ce = rd.get("comparacion_exacto")
    if ce:
        st.markdown("**Comparación con el exacto** (fuerza bruta y programación dinámica)")
        _tabla([{"campo": k, "valor": _txt(v)} for k, v in ce.items()])


def pestana_rondas(ej) -> None:
    rondas = ej.resultado["rondas"]
    sel = st.radio("Ronda", [r["ronda"] for r in rondas], horizontal=True) if len(rondas) > 1 else rondas[0]["ronda"]
    rd = next(r for r in rondas if r["ronda"] == sel)
    with st.expander(f"Nodos disponibles ({len(rd['disponibles'])})"):
        st.write(_txt(rd["disponibles"]))
    t1, t2, t3 = st.tabs(["Selección", "Reparto", "Verificación"])
    with t1:
        seleccion_ronda(ej, rd)
    with t2:
        reparto_ronda(ej, rd)
    with t3:
        verificacion_ronda(rd)
    glob = ej.resultado.get("verificacion_global")
    if glob:
        st.markdown("**Verificación global (todas las rondas)**")
        _tabla([{"restricción": v["restriccion"], "descripción": v["descripcion"],
                 "cumple": "CUMPLE" if v["cumple"] else "FALLA"} for v in glob])


def resultados(ej) -> None:
    tabs = st.tabs(["Resumen", "Por ronda", "Traza completa", "Tiempos", "Descargas"])
    with tabs[0]:
        pestana_resumen(ej)
    with tabs[1]:
        pestana_rondas(ej)
    with tabs[2]:
        with st.container(height=700):
            st.markdown(ej.traza_md)
    with tabs[3]:
        st.caption("Tiempos medidos por el programa (segundos): mediana, mínimo y máximo de las repeticiones.")
        _tabla(ej.tiempo, 500)
    with tabs[4]:
        n = ej.nombre_caso
        st.download_button("resultado.json", ej.resultado_texto, f"{n}_resultado.json", "application/json")
        st.download_button("tiempo.csv", ej.tiempo_texto, f"{n}_tiempo.csv", "text/csv")
        st.download_button("traza.md", ej.traza_md, f"{n}_traza.md", "text/markdown")
        st.download_button("traza.csv", ej.traza_csv_texto, f"{n}_traza.csv", "text/csv")


def principal() -> None:
    st.title("ADA-G2: reparto de presupuesto y selección de participantes")
    barra_lateral()
    ej = st.session_state.get("ej")
    if ej is None:
        st.info("Cargue un archivo JSON en la barra lateral y pulse Ejecutar, o use el caso de ejemplo. "
                "Esta interfaz no calcula nada por su cuenta: ejecuta el programa `ada_g2` y muestra sus archivos.")
        return
    st.caption(f"Archivo: {st.session_state.get('origen', '')}")
    if ej.codigo == -1:
        st.error(f"Error inesperado: {ej.error_inesperado}")
        return
    if ej.codigo == 2:
        st.error("Entrada inválida: el JSON no cumple el esquema. Errores emitidos por el programa:")
        st.code(ej.stderr.strip() or ej.stdout.strip() or "(sin mensaje)", language="text")
        return
    if ej.error_inesperado:
        st.error(ej.error_inesperado)
        if ej.stderr:
            st.code(ej.stderr, language="text")
        return
    if ej.stderr.strip():
        st.warning(ej.stderr.strip())
    resultados(ej)


principal()

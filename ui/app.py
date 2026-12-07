"""Interfaz Streamlit de ADA-G2. Solo dibuja: todo numero mostrado sale de los archivos del CLI.

Abrir:  streamlit run ui/app.py   (o doble clic en Iniciar_interfaz.bat)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st  # noqa: E402

import envoltura as env  # noqa: E402
import envoltura_segunda as env2  # noqa: E402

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
    """Ejecuta la envoltura y guarda la ejecucion en la sesion.

    Si el JSON tiene el formato de la segunda entrega, usa ``ada_g2 segunda`` (envoltura_segunda);
    si no, ``ada_g2 run`` como siempre.
    """
    with st.spinner("Ejecutando..."):
        if env2.es_formato_segunda(contenido):
            st.session_state["ej"] = None
            st.session_state["ej2"] = env2.ejecutar_segunda(contenido, nombre, seed=o["seed"],
                                                            repeticiones=o["repeticiones"])
        else:
            st.session_state["ej2"] = None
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
    if env2.EJEMPLOS:
        sb.header("Segunda entrega")
        elegido = sb.selectbox("Datos de la profesora y control", env2.EJEMPLOS, format_func=lambda p: p.name)
        if sb.button("Ejecutar este caso de la segunda entrega"):
            _lanzar(elegido.read_bytes(), elegido.name, o)
        sb.caption("En la segunda entrega solo se usan la semilla y las repeticiones; modo, política y q "
                   "son de la primera entrega.")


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


EXPLICA = {
    "v1": "Variante 1, costos distintos: se entrega el mejor entre el voraz por razón (elementos nuevos / costo) "
          "y el mejor nodo individual. Garantía: al menos 0.316 del óptimo (Khuller, Moss y Naor 1999).",
    "v2": "Variante 2, rondas con fallas: en cada ronda se quitan los que fallan, se eligen hasta k por cobertura "
          "y el cupo de la ronda se reparte entre ellos; lo no gastado pasa a la siguiente. Se comparan dos "
          "políticas de cupo: uniforme (B/T) y concentrado al inicio (proporcional a T-t+1).",
    "aditivo": "Variante 3, caso aditivo: la utilidad se agrupa por nodo (u_j + gamma·grado·h), queda separable y "
               "cóncava, y el voraz de la Parte 1 es óptimo (se compara con programación dinámica).",
    "competencia": "Variante 3, caso competencia: lo que reciben los vecinos te quita utilidad; el voraz puede "
                   "fallar. La heurística H hace búsqueda local desde dos arranques y se compara con el óptimo.",
}


def _si_no(v) -> str:
    return "sí" if v else "no"


def resultados_segunda(ej) -> None:
    """Muestra lo que escribió ``ada_g2 segunda``: nada se calcula aquí."""
    if ej.codigo == 0:
        st.success("TODO CUMPLE: todas las comprobaciones del programa pasaron")
    elif ej.codigo == 3:
        st.error("FALLO: alguna comprobación no se cumple (ver 'cumple' en cada variante)")
    tabs = st.tabs(["Resumen", "Log", "Traza", "Tiempos", "Descargas"])
    with tabs[0]:
        for tipo, r in ej.resultado.items():
            st.subheader({"v1": "Variante 1: costos", "v2": "Variante 2: rondas", "aditivo": "Variante 3: aditivo",
                          "competencia": "Variante 3: competencia"}.get(tipo, tipo))
            st.caption(EXPLICA.get(tipo, ""))
            if tipo == "v1":
                _tabla([{"solución": k.replace("_", " "), "nodos": _txt(r[k]["A"]), "f": r[k]["f"],
                         "costo": r[k]["costo"]}
                        for k in ("voraz_razon", "mejor_individual", "salida", "optimo_fuerza_bruta") if k in r])
            elif tipo == "v2":
                c = r["comparacion"]
                a, b = st.columns(2)
                a.metric("Uniforme: utilidad total", f"{c['uniforme']:g}")
                b.metric("Concentrado: utilidad total", f"{c['concentrado']:g}")
                st.markdown(f"**Mejor política:** {c['mejor']}")
                for p, pr in r["politicas"].items():
                    st.markdown(f"Política **{p}**")
                    _tabla([{"ronda": ro["ronda"], "fallan": _txt(ro["fallan"]), "elegidos": _txt(ro["S"]),
                             "f": ro["f"], "cupo": ro["cupo"], "gastado": ro["gastado"],
                             "pasa a la siguiente": ro["pasa_a_siguiente"], "reparto": _txt(ro["x"]),
                             "utilidad": ro["utilidad"]} for ro in pr["rondas"]])
            elif tipo == "aditivo":
                a, b = st.columns(2)
                a.metric("Voraz: utilidad", f"{r['utilidad']:g}")
                b.metric("Óptimo (programación dinámica)", f"{r['optimo_dp']['utilidad']:g}")
                _tabla([{"nodo": n, "unidades": x, "grado": r["grado"][n]} for n, x in r["x"].items()])
            else:
                filas = [("voraz real", r["voraz_real"]), ("heurística H", r["heuristica_H"])]
                if "optimo_enumeracion" in r:
                    filas.append(("óptimo (enumeración)", r["optimo_enumeracion"]))
                _tabla([{"solución": n, "reparto": _txt(v["x"]), "utilidad": v["utilidad"]} for n, v in filas])
                if "optimo_enumeracion" in r:
                    st.markdown(f"¿El voraz es óptimo? **{_si_no(r['voraz_es_optimo'])}** · "
                                f"¿H es óptima? **{_si_no(r['heuristica_es_optima'])}**")
            st.markdown("Comprobaciones: " + " · ".join(f"{k}: **{_si_no(v)}**" for k, v in r["cumple"].items()))
            st.divider()
    with tabs[1]:
        st.code(ej.log, language="text")
    with tabs[2]:
        st.markdown(ej.traza_md)
    with tabs[3]:
        _tabla(ej.tiempo, 500)
    with tabs[4]:
        n = ej.nombre_caso
        st.download_button("log.txt", ej.log, f"{n}_log.txt", "text/plain")
        st.download_button("resultado.json", ej.resultado_texto, f"{n}_resultado.json", "application/json")
        st.download_button("traza.md", ej.traza_md, f"{n}_traza.md", "text/markdown")
        st.download_button("tiempo.csv", ej.tiempo_texto, f"{n}_tiempo.csv", "text/csv")


def mostrar_segunda(ej) -> None:
    st.caption(f"Archivo: {st.session_state.get('origen', '')} (formato de la segunda entrega)")
    if ej.codigo == -1 or ej.error_inesperado:
        st.error(ej.error_inesperado or "Error inesperado")
        return
    if ej.codigo == 2:
        st.error("Entrada inválida. Mensaje del programa:")
        st.code(ej.stderr.strip() or ej.stdout.strip() or "(sin mensaje)", language="text")
        return
    resultados_segunda(ej)


def principal() -> None:
    st.title("ADA-G2: reparto de presupuesto y selección de participantes")
    barra_lateral()
    ej2 = st.session_state.get("ej2")
    if ej2 is not None:
        mostrar_segunda(ej2)
        return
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

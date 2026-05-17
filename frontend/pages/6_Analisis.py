"""Análisis estadístico: gráficos de control + capacidad + diagnóstico."""
from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import api_client as api

st.set_page_config(page_title="Análisis — CEP", page_icon="📈", layout="wide")
st.title("📈 Análisis estadístico")

productos = api.list_productos()
if not productos:
    st.warning("Crea primero un producto.")
    st.stop()

nombres = {p["nombre"]: p["id"] for p in productos}
sel = st.selectbox("Producto", list(nombres.keys()))
pid = nombres[sel]

modo = st.radio("Tipo de análisis", ["Variable continua", "Atributo"], horizontal=True)

# ============================================================================
# Variable continua
# ============================================================================
if modo == "Variable continua":
    variables = api.list_variables(pid)
    if not variables:
        st.info("No hay variables.")
        st.stop()

    var_map = {v["nombre"]: v["id"] for v in variables}
    c1, c2 = st.columns(2)
    with c1:
        sel_v = st.selectbox("Variable", list(var_map.keys()))
    with c2:
        tipo = st.radio("Gráfico", ["X̄-R", "X̄-S"], horizontal=True)
    tipo_api = "XR" if tipo == "X̄-R" else "XS"

    try:
        res = api.analisis_variable(var_map[sel_v], tipo=tipo_api)
    except Exception as e:
        st.error(str(e))
        st.stop()

    desc = res["descriptiva"]
    cap = res["capacidad"]
    graf = res["grafico"]
    diag = res["diagnostico"]

    # ---- KPIs --------------------------------------------------------------
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Media", f"{desc.get('media', 0):.3f}")
    k2.metric("Desv. estándar", f"{desc.get('desviacion_estandar', 0):.3f}")
    k3.metric("Cp", f"{cap.get('Cp'):.2f}" if cap.get("Cp") is not None else "—")
    k4.metric("Cpk", f"{cap.get('Cpk'):.2f}" if cap.get("Cpk") is not None else "—")

    # ---- Estado ------------------------------------------------------------
    estado_color = {
        "Bajo control y capaz": "🟢",
        "Atención": "🟡",
        "Crítico": "🔴",
    }.get(diag["estado"], "⚪")
    st.markdown(f"### {estado_color} Estado: **{diag['estado']}**")
    if diag["alertas"]:
        st.warning("**Alertas:**\n- " + "\n- ".join(diag["alertas"]))
    if diag["recomendaciones"]:
        st.info("**Recomendaciones:**\n- " + "\n- ".join(diag["recomendaciones"]))

    # ---- Gráficos de control ----------------------------------------------
    st.markdown("### Gráficos de control")
    medias = graf.get("medias", [])
    indices = list(range(1, len(medias) + 1))
    lim_x = graf["limites_x"]

    fig_x = go.Figure()
    fig_x.add_trace(go.Scatter(x=indices, y=medias, mode="lines+markers", name="X̄"))
    fig_x.add_hline(y=lim_x["UCL"], line_dash="dash", line_color="red", annotation_text="UCL")
    fig_x.add_hline(y=lim_x["CL"],  line_dash="solid", line_color="green", annotation_text="CL")
    fig_x.add_hline(y=lim_x["LCL"], line_dash="dash", line_color="red", annotation_text="LCL")
    if graf.get("fuera_control_x"):
        fc = graf["fuera_control_x"]
        fig_x.add_trace(go.Scatter(
            x=[i + 1 for i in fc],
            y=[medias[i] for i in fc],
            mode="markers", marker=dict(color="red", size=12, symbol="x"),
            name="Fuera de control",
        ))
    fig_x.update_layout(title="Gráfico X̄", xaxis_title="Subgrupo", yaxis_title="Media", height=400)
    st.plotly_chart(fig_x, use_container_width=True)

    if tipo_api == "XR":
        rangos = graf.get("rangos", [])
        lim_r = graf["limites_r"]
        fig_r = go.Figure()
        fig_r.add_trace(go.Scatter(x=indices, y=rangos, mode="lines+markers", name="R"))
        fig_r.add_hline(y=lim_r["UCL"], line_dash="dash", line_color="red")
        fig_r.add_hline(y=lim_r["CL"],  line_dash="solid", line_color="green")
        fig_r.add_hline(y=lim_r["LCL"], line_dash="dash", line_color="red")
        fig_r.update_layout(title="Gráfico R", xaxis_title="Subgrupo", yaxis_title="Rango", height=400)
        st.plotly_chart(fig_r, use_container_width=True)
    else:
        sds = graf.get("desviaciones", [])
        lim_s = graf["limites_s"]
        fig_s = go.Figure()
        fig_s.add_trace(go.Scatter(x=indices, y=sds, mode="lines+markers", name="S"))
        fig_s.add_hline(y=lim_s["UCL"], line_dash="dash", line_color="red")
        fig_s.add_hline(y=lim_s["CL"],  line_dash="solid", line_color="green")
        fig_s.add_hline(y=lim_s["LCL"], line_dash="dash", line_color="red")
        fig_s.update_layout(title="Gráfico S", xaxis_title="Subgrupo", yaxis_title="Desv. estándar", height=400)
        st.plotly_chart(fig_s, use_container_width=True)

    # ---- Histograma --------------------------------------------------------
    st.markdown("### Distribución")
    flat: list[float] = []
    # reconstruimos los valores a partir de los subgrupos no es necesario porque
    # tenemos la descriptiva ya calculada; mostramos un histograma a partir de
    # las medias para una vista rápida del centrado.
    fig_h = px.histogram(x=medias, nbins=15, labels={"x": "Media de subgrupo"})
    fig_h.update_layout(height=350)
    st.plotly_chart(fig_h, use_container_width=True)

    # ---- Pruebas de normalidad --------------------------------------------
    norm = res.get("normalidad", {})
    st.markdown("### Pruebas de normalidad")
    rows: list[dict[str, Any]] = []
    for k, v in norm.items():
        if isinstance(v, dict) and "error" not in v:
            rows.append({
                "Prueba": k.replace("_", " ").title(),
                "Estadístico": v.get("estadistico"),
                "p-valor / Crítico": v.get("p_valor", v.get("valor_critico_5pct")),
                "¿Normal?": "✅" if v.get("normal") else "❌",
            })
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    # ---- Western Electric --------------------------------------------------
    we = res.get("western_electric", {})
    if any(we.values()):
        st.markdown("### Reglas de Western Electric (violaciones)")
        for regla, idx in we.items():
            if idx:
                st.warning(f"**{regla.replace('_', ' ')}:** subgrupos {[i+1 for i in idx]}")

# ============================================================================
# Atributo
# ============================================================================
else:
    atributos = api.list_atributos(pid)
    if not atributos:
        st.info("No hay atributos.")
        st.stop()

    a_map = {a["nombre"]: a["id"] for a in atributos}
    c1, c2 = st.columns(2)
    with c1:
        sel_a = st.selectbox("Atributo", list(a_map.keys()))
    with c2:
        tipo = st.radio("Gráfico", ["P", "NP", "C", "U"], horizontal=True)

    try:
        res = api.analisis_atributo(a_map[sel_a], tipo=tipo)
    except Exception as e:
        st.error(str(e))
        st.stop()

    g = res["grafico"]
    if "error" in g:
        st.error(g["error"])
        st.stop()

    if tipo == "P":
        y = g["proporciones"]
        cl = g["p_barra"]
    elif tipo == "NP":
        y = g["n_defectos"]
        cl = g["np_barra"]
    elif tipo == "C":
        y = g["defectos"]
        cl = g["c_barra"]
    else:
        y = g["u_i"]
        cl = g["u_barra"]

    indices = list(range(1, len(y) + 1))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=indices, y=y, mode="lines+markers", name=tipo))

    ucl = g["limites"]["UCL"]
    lcl = g["limites"]["LCL"]
    if isinstance(ucl, list):
        fig.add_trace(go.Scatter(x=indices, y=ucl, mode="lines", name="UCL", line=dict(color="red", dash="dash")))
        fig.add_trace(go.Scatter(x=indices, y=lcl, mode="lines", name="LCL", line=dict(color="red", dash="dash")))
    else:
        fig.add_hline(y=ucl, line_dash="dash", line_color="red", annotation_text="UCL")
        fig.add_hline(y=lcl, line_dash="dash", line_color="red", annotation_text="LCL")
    fig.add_hline(y=cl, line_dash="solid", line_color="green", annotation_text="CL")
    fig.update_layout(title=f"Gráfico {tipo}", xaxis_title="Subgrupo", height=420)
    st.plotly_chart(fig, use_container_width=True)

    if g.get("fuera_control"):
        st.warning(f"⚠️ Subgrupos fuera de control: {[i+1 for i in g['fuera_control']]}")
    else:
        st.success("✅ Todos los puntos dentro de los límites de control.")

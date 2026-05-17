"""CEP — Dashboard principal (Streamlit)."""
from __future__ import annotations

import pandas as pd
import streamlit as st

import api_client as api

st.set_page_config(
    page_title="CEP — Control Estadístico Agroindustrial",
    page_icon="🍌",
    layout="wide",
)

st.markdown(
    """
    <style>
    .kpi-card {
        background: #f6f9fc;
        border: 1px solid #e3e8ee;
        padding: 1rem;
        border-radius: 0.75rem;
        text-align: center;
    }
    .kpi-card h3 { margin:0; font-size: 0.85rem; color:#6b7280; font-weight:500; }
    .kpi-card p { margin:0.25rem 0 0; font-size: 1.6rem; font-weight:700; color:#111827; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🍌 Control Estadístico de Calidad — Frutas Agroindustriales")
st.caption(
    "Dashboard interactivo para monitoreo de procesos: KPIs, capacidad, "
    "puntos fuera de control y diagnóstico automático."
)

try:
    productos = api.list_productos()
except Exception as exc:
    st.error(f"No se pudo conectar al backend en {api.API_URL}\n\n{exc}")
    st.stop()

if not productos:
    st.warning("No hay productos. Crea uno desde la pestaña *Productos*.")
    st.stop()

col_select, col_refresh = st.columns([4, 1])
with col_select:
    nombres = {p["nombre"]: p["id"] for p in productos}
    seleccion = st.selectbox("Producto", list(nombres.keys()))
    pid = nombres[seleccion]
with col_refresh:
    st.write("")
    st.write("")
    if st.button("🔄 Refrescar", use_container_width=True):
        st.rerun()

dash = api.dashboard(pid)

# ----- KPIs -----------------------------------------------------------------
kpis = dash["kpis"]
c1, c2, c3, c4 = st.columns(4)
for col, label, value in [
    (c1, "Variables", kpis["n_variables"]),
    (c2, "Atributos", kpis["n_atributos"]),
    (c3, "Lotes", kpis["n_lotes"]),
    (c4, "Subgrupos", kpis["n_subgrupos"]),
]:
    col.markdown(
        f"<div class='kpi-card'><h3>{label}</h3><p>{value}</p></div>",
        unsafe_allow_html=True,
    )

st.divider()

# ----- Resumen de variables -------------------------------------------------
st.subheader("Estado de variables")

variables = dash["variables"]
if not variables:
    st.info("Este producto no tiene variables aún. Crea variables desde la página *Variables*.")
else:
    df = pd.DataFrame(variables)

    def estado_color(v: str) -> str:
        return {
            "Bajo control y capaz": "🟢",
            "Atención": "🟡",
            "Crítico": "🔴",
            "Sin datos": "⚪",
        }.get(v, "⚪")

    df["Indicador"] = df["estado"].map(estado_color)
    df_view = df[["Indicador", "nombre", "n_subgrupos", "Cp", "Cpk", "fuera_control", "estado"]].rename(
        columns={
            "nombre": "Variable",
            "n_subgrupos": "Subgrupos",
            "fuera_control": "Fuera de control",
            "estado": "Estado",
        }
    )
    st.dataframe(df_view, use_container_width=True, hide_index=True)

    fuera = sum(v.get("fuera_control") or 0 for v in variables)
    criticos = sum(1 for v in variables if v["estado"] == "Crítico")
    if criticos:
        st.error(f"⚠️ {criticos} variable(s) en estado crítico.")
    elif fuera:
        st.warning(f"⚠️ {fuera} subgrupos fuera de los límites de control.")
    else:
        st.success("✅ Sin alertas activas.")

st.divider()
st.markdown(
    "👉 Usa el menú lateral para gestionar **productos, variables, atributos, "
    "unidades**, capturar mediciones y ejecutar análisis estadísticos detallados."
)

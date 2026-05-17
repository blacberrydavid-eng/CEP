"""Gestión de unidades de medida."""
from __future__ import annotations

import pandas as pd
import streamlit as st

import api_client as api

st.set_page_config(page_title="Unidades — CEP", page_icon="📐", layout="wide")
st.title("📐 Unidades de medida")

unidades = api.list_unidades()
if unidades:
    df = pd.DataFrame(unidades)[["id", "categoria", "nombre", "simbolo"]]
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("No hay unidades.")

st.divider()
st.subheader("➕ Nueva unidad")
with st.form("crear_unidad"):
    n = st.text_input("Nombre*")
    s = st.text_input("Símbolo*")
    cat = st.selectbox("Categoría", ["fisica", "quimica", "mecanica", "ambiental", "general"])
    d = st.text_input("Descripción")
    if st.form_submit_button("Crear"):
        if not (n and s):
            st.error("Nombre y símbolo obligatorios")
        else:
            try:
                api.post("/unidades", json={"nombre": n, "simbolo": s, "categoria": cat, "descripcion": d})
                st.success("Unidad creada")
                st.rerun()
            except Exception as e:
                st.error(str(e))

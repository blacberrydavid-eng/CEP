"""Exportación de datos a CSV / Excel."""
from __future__ import annotations

import streamlit as st

import api_client as api

st.set_page_config(page_title="Exportar — CEP", page_icon="📥")
st.title("📥 Exportar datos")

productos = api.list_productos()
if not productos:
    st.warning("Crea primero un producto.")
    st.stop()

nombres = {p["nombre"]: p["id"] for p in productos}
sel = st.selectbox("Producto", list(nombres.keys()))
pid = nombres[sel]

st.write("Descarga todos los datos capturados (lotes + subgrupos + mediciones) del producto seleccionado.")

c1, c2 = st.columns(2)
with c1:
    if st.button("⬇️ Descargar CSV", use_container_width=True):
        try:
            data = api.get_bytes(f"/exportar/csv/{pid}")
            st.download_button("Guardar CSV", data=data, file_name=f"cep_{sel}.csv", mime="text/csv")
        except Exception as e:
            st.error(str(e))
with c2:
    if st.button("⬇️ Descargar Excel", use_container_width=True):
        try:
            data = api.get_bytes(f"/exportar/excel/{pid}")
            st.download_button(
                "Guardar Excel", data=data, file_name=f"cep_{sel}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        except Exception as e:
            st.error(str(e))

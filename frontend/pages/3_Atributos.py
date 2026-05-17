"""Gestión de atributos discretos."""
from __future__ import annotations

import pandas as pd
import streamlit as st

import api_client as api

st.set_page_config(page_title="Atributos — CEP", page_icon="🏷️", layout="wide")
st.title("🏷️ Atributos discretos")

TIPOS = [
    "conforme_no_conforme",
    "si_no",
    "aceptado_rechazado",
    "ordinal",
    "conteo_defectos",
]

productos = api.list_productos()
if not productos:
    st.warning("Crea primero un producto.")
    st.stop()

nombres = {p["nombre"]: p["id"] for p in productos}
sel = st.selectbox("Producto", list(nombres.keys()))
pid = nombres[sel]

atributos = api.list_atributos(pid)

if atributos:
    rows = [
        {
            "ID": a["id"],
            "Nombre": a["nombre"],
            "Tipo": a["tipo_evaluacion"],
            "Escala": ", ".join(a.get("escala") or []) if a.get("escala") else "",
        }
        for a in atributos
    ]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    with st.expander("🗑️ Eliminar atributo"):
        amap = {f"{a['nombre']} (id {a['id']})": a["id"] for a in atributos}
        if amap:
            sel_a = st.selectbox("Atributo", list(amap.keys()))
            if st.button("Eliminar", type="secondary"):
                try:
                    api.delete(f"/atributos/{amap[sel_a]}")
                    st.success("Eliminado")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
else:
    st.info("Este producto aún no tiene atributos.")

st.divider()
st.subheader("➕ Nuevo atributo")
with st.form("crear_atributo"):
    n = st.text_input("Nombre*")
    descripcion = st.text_input("Descripción")
    tipo = st.selectbox("Tipo de evaluación", TIPOS)
    escala_txt = st.text_input("Escala (solo si es ordinal, valores separados por coma)", "")
    if st.form_submit_button("Crear"):
        if not n:
            st.error("Nombre obligatorio")
        else:
            escala = [s.strip() for s in escala_txt.split(",") if s.strip()] if tipo == "ordinal" else None
            try:
                api.post(
                    f"/productos/{pid}/atributos",
                    json={"nombre": n, "descripcion": descripcion, "tipo_evaluacion": tipo, "escala": escala},
                )
                st.success(f"Atributo '{n}' creado")
                st.rerun()
            except Exception as e:
                st.error(str(e))

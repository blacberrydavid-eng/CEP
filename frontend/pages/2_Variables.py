"""Gestión de variables continuas por producto."""
from __future__ import annotations

import pandas as pd
import streamlit as st

import api_client as api

st.set_page_config(page_title="Variables — CEP", page_icon="📏", layout="wide")
st.title("📏 Variables continuas")

productos = api.list_productos()
if not productos:
    st.warning("Crea primero un producto.")
    st.stop()

nombres = {p["nombre"]: p["id"] for p in productos}
sel = st.selectbox("Producto", list(nombres.keys()))
pid = nombres[sel]

unidades = api.list_unidades()
unid_map = {f"{u['simbolo']} ({u['nombre']})": u["id"] for u in unidades}
unid_inv = {u["id"]: u["simbolo"] for u in unidades}

variables = api.list_variables(pid)

# ----- Tabla --------------------------------------------------------------
if variables:
    rows = []
    for v in variables:
        rows.append({
            "ID": v["id"],
            "Nombre": v["nombre"],
            "Unidad": (v.get("unidad") or {}).get("simbolo") or "",
            "Nominal": v.get("valor_nominal"),
            "LSL": v.get("lsl"),
            "USL": v.get("usl"),
            "n subgrupo": v.get("tamano_subgrupo"),
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    with st.expander("✏️ Editar / Eliminar variable"):
        var_map = {f"{v['nombre']} (id {v['id']})": v for v in variables}
        sel_var = st.selectbox("Variable", list(var_map.keys()), key="ed_var")
        v = var_map[sel_var]
        c1, c2, c3 = st.columns(3)
        with c1:
            n = st.text_input("Nombre", value=v["nombre"], key="n")
            nominal = st.number_input("Valor nominal", value=float(v.get("valor_nominal") or 0.0), key="nom")
        with c2:
            lsl = st.number_input("LSL", value=float(v.get("lsl") or 0.0), key="lsl")
            usl = st.number_input("USL", value=float(v.get("usl") or 0.0), key="usl")
        with c3:
            n_sub = st.number_input("Tamaño subgrupo", min_value=2, max_value=25, value=int(v.get("tamano_subgrupo") or 5))
            unidad_actual = (v.get("unidad") or {}).get("id")
            unid_keys = list(unid_map.keys())
            idx = 0
            if unidad_actual:
                for i, k in enumerate(unid_keys):
                    if unid_map[k] == unidad_actual:
                        idx = i
                        break
            unidad_sel = st.selectbox("Unidad", unid_keys, index=idx)
        cc1, cc2 = st.columns(2)
        with cc1:
            if st.button("💾 Guardar cambios"):
                try:
                    api.patch(f"/variables/{v['id']}", json={
                        "nombre": n, "valor_nominal": nominal, "lsl": lsl, "usl": usl,
                        "tamano_subgrupo": int(n_sub), "unidad_id": unid_map[unidad_sel],
                    })
                    st.success("Actualizado")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
        with cc2:
            if st.button("🗑️ Eliminar", type="secondary"):
                try:
                    api.delete(f"/variables/{v['id']}")
                    st.success("Eliminada")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
else:
    st.info("Este producto aún no tiene variables.")

st.divider()
st.subheader("➕ Nueva variable")
with st.form("crear_variable"):
    n = st.text_input("Nombre*")
    descripcion = st.text_input("Descripción")
    c1, c2, c3 = st.columns(3)
    with c1:
        nominal = st.number_input("Valor nominal", value=0.0)
        n_sub = st.number_input("Tamaño subgrupo", min_value=2, max_value=25, value=5)
    with c2:
        lsl = st.number_input("LSL", value=0.0)
        usl = st.number_input("USL", value=0.0)
    with c3:
        unidad = st.selectbox("Unidad", list(unid_map.keys()))
        frecuencia = st.text_input("Frecuencia", value="Por lote")
    if st.form_submit_button("Crear"):
        if not n:
            st.error("Nombre obligatorio")
        else:
            try:
                api.post(f"/productos/{pid}/variables", json={
                    "nombre": n, "descripcion": descripcion,
                    "valor_nominal": nominal, "lsl": lsl, "usl": usl,
                    "tamano_subgrupo": int(n_sub), "frecuencia_muestreo": frecuencia,
                    "unidad_id": unid_map[unidad],
                })
                st.success(f"Variable '{n}' creada")
                st.rerun()
            except Exception as e:
                st.error(str(e))

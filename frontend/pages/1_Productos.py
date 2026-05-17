"""Gestión de productos: crear, editar, eliminar, duplicar."""
from __future__ import annotations

import streamlit as st

import api_client as api

st.set_page_config(page_title="Productos — CEP", page_icon="📦", layout="wide")
st.title("📦 Productos")

try:
    productos = api.list_productos()
except Exception as exc:
    st.error(f"Error: {exc}")
    st.stop()

# ----- Tabla de productos ---------------------------------------------------
if productos:
    st.subheader("Productos registrados")
    for p in productos:
        with st.expander(f"🍃 {p['nombre']} — {p['categoria']}"):
            st.markdown(f"**Descripción:** {p.get('descripcion') or '_sin descripción_'}")
            st.markdown(f"**Variables:** {len(p['variables'])}  •  **Atributos:** {len(p['atributos'])}")

            c1, c2, c3 = st.columns(3)
            with c1:
                with st.popover("✏️ Editar"):
                    n = st.text_input("Nombre", value=p["nombre"], key=f"n{p['id']}")
                    c = st.text_input("Categoría", value=p["categoria"], key=f"c{p['id']}")
                    d = st.text_area("Descripción", value=p.get("descripcion") or "", key=f"d{p['id']}")
                    if st.button("Guardar", key=f"save{p['id']}"):
                        try:
                            api.patch(f"/productos/{p['id']}", json={"nombre": n, "categoria": c, "descripcion": d})
                            st.success("Actualizado")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))
            with c2:
                with st.popover("📑 Duplicar"):
                    nuevo = st.text_input("Nuevo nombre", key=f"dup{p['id']}")
                    if st.button("Duplicar", key=f"dupbtn{p['id']}") and nuevo:
                        try:
                            api.post(f"/productos/{p['id']}/duplicar", params={"nuevo_nombre": nuevo})
                            st.success("Duplicado")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))
            with c3:
                with st.popover("🗑️ Eliminar"):
                    st.warning(f"¿Eliminar '{p['nombre']}' y todos sus datos?")
                    if st.button("Confirmar", key=f"del{p['id']}"):
                        try:
                            api.delete(f"/productos/{p['id']}")
                            st.success("Eliminado")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))
else:
    st.info("Aún no hay productos.")

st.divider()

# ----- Crear nuevo producto -------------------------------------------------
st.subheader("➕ Crear nuevo producto")
with st.form("nuevo_producto"):
    nombre = st.text_input("Nombre*")
    categoria = st.text_input("Categoría", value="Fruta")
    descripcion = st.text_area("Descripción")
    submitted = st.form_submit_button("Crear")
    if submitted:
        if not nombre:
            st.error("El nombre es obligatorio")
        else:
            try:
                api.post(
                    "/productos",
                    json={"nombre": nombre, "categoria": categoria, "descripcion": descripcion},
                )
                st.success(f"Producto '{nombre}' creado")
                st.rerun()
            except Exception as e:
                st.error(str(e))

"""Captura de datos: lotes y subgrupos con trazabilidad completa."""
from __future__ import annotations

import streamlit as st

import api_client as api

st.set_page_config(page_title="Captura — CEP", page_icon="📝", layout="wide")
st.title("📝 Captura de mediciones")

productos = api.list_productos()
if not productos:
    st.warning("Crea primero un producto.")
    st.stop()

nombres = {p["nombre"]: p["id"] for p in productos}
sel = st.selectbox("Producto", list(nombres.keys()))
pid = nombres[sel]

variables = api.list_variables(pid)
atributos = api.list_atributos(pid)

# ----- Crear lote -----------------------------------------------------------
st.subheader("1️⃣  Lote")
lotes = api.list_lotes(pid)
lote_map = {f"{l['codigo']} ({l['fecha'][:10]})": l["id"] for l in lotes}
opcion = st.radio("Acción", ["Usar lote existente", "Crear nuevo lote"], horizontal=True)

lote_id: int | None = None
if opcion == "Crear nuevo lote":
    with st.form("nuevo_lote"):
        codigo = st.text_input("Código*")
        finca = st.text_input("Finca / proveedor")
        ubicacion = st.text_input("Ubicación")
        observaciones = st.text_area("Observaciones")
        if st.form_submit_button("Crear lote"):
            if not codigo:
                st.error("Código requerido")
            else:
                try:
                    nuevo = api.post(f"/productos/{pid}/lotes", json={
                        "codigo": codigo, "finca_proveedor": finca,
                        "ubicacion": ubicacion, "observaciones": observaciones,
                    })
                    st.success(f"Lote '{nuevo['codigo']}' creado")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
else:
    if lote_map:
        sel_lote = st.selectbox("Lote", list(lote_map.keys()))
        lote_id = lote_map[sel_lote]
    else:
        st.info("Aún no hay lotes para este producto.")

# ----- Crear subgrupo + mediciones -----------------------------------------
if lote_id:
    st.subheader("2️⃣  Subgrupo y mediciones")
    subgrupos_existentes = api.list_subgrupos(lote_id)
    siguiente_n = (max((s["numero"] for s in subgrupos_existentes), default=0) or 0) + 1

    with st.form("nuevo_subgrupo"):
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            numero = st.number_input("# Subgrupo", min_value=1, value=siguiente_n)
        with c2:
            analista = st.text_input("Analista")
        with c3:
            codigo_muestra = st.text_input("Código muestra")
        with c4:
            n_size = st.number_input("Tamaño n", min_value=1, max_value=25, value=5)

        observaciones = st.text_area("Observaciones del subgrupo")

        st.markdown("##### Variables (continuas)")
        mediciones: list[dict] = []
        if not variables:
            st.caption("Este producto no tiene variables continuas.")
        else:
            for v in variables:
                st.markdown(f"**{v['nombre']}** {(v.get('unidad') or {}).get('simbolo') or ''}")
                cols = st.columns(int(n_size))
                for i in range(int(n_size)):
                    with cols[i]:
                        val = st.number_input(
                            f"x{i+1}", value=float(v.get("valor_nominal") or 0.0),
                            key=f"v{v['id']}_{i}", label_visibility="collapsed",
                            placeholder=f"x{i+1}",
                        )
                        if val is not None:
                            mediciones.append({"variable_id": v["id"], "valor": float(val)})

        st.markdown("##### Atributos (discretos)")
        obs_atrib: list[dict] = []
        if not atributos:
            st.caption("Sin atributos.")
        else:
            for a in atributos:
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.markdown(f"**{a['nombre']}**  \n_{a['tipo_evaluacion']}_")
                with c2:
                    n_insp = st.number_input(
                        f"Inspeccionados ({a['nombre']})", min_value=0, value=int(n_size), key=f"ni{a['id']}"
                    )
                with c3:
                    n_def = st.number_input(
                        f"Defectos ({a['nombre']})", min_value=0, value=0, key=f"nd{a['id']}"
                    )
                obs_atrib.append({
                    "atributo_id": a["id"],
                    "n_inspeccionados": int(n_insp),
                    "n_defectos": int(n_def),
                })

        if st.form_submit_button("💾 Guardar subgrupo"):
            payload = {
                "lote_id": lote_id, "numero": int(numero),
                "analista": analista, "codigo_muestra": codigo_muestra,
                "observaciones": observaciones,
                "mediciones": mediciones,
                "observaciones_atributos": obs_atrib,
            }
            try:
                api.post("/subgrupos", json=payload)
                st.success(f"Subgrupo #{int(numero)} guardado")
                st.rerun()
            except Exception as e:
                st.error(str(e))

    if subgrupos_existentes:
        st.markdown("##### Subgrupos ya capturados en este lote")
        st.dataframe(
            [{"#": s["numero"], "Analista": s["analista"], "Fecha": s["fecha"][:19]} for s in subgrupos_existentes],
            use_container_width=True, hide_index=True,
        )

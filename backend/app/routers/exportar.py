"""Exportación de datos en CSV y Excel."""
from __future__ import annotations

import io

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from .. import models
from ..database import get_db

router = APIRouter(prefix="/exportar", tags=["exportar"])


def _build_dataframe(db: Session, producto_id: int) -> pd.DataFrame:
    rows = []
    q = (
        db.query(
            models.Lote, models.Subgrupo, models.Medicion, models.Variable, models.Unidad
        )
        .join(models.Subgrupo, models.Subgrupo.lote_id == models.Lote.id)
        .join(models.Medicion, models.Medicion.subgrupo_id == models.Subgrupo.id)
        .join(models.Variable, models.Variable.id == models.Medicion.variable_id)
        .outerjoin(models.Unidad, models.Unidad.id == models.Variable.unidad_id)
        .filter(models.Lote.producto_id == producto_id)
        .order_by(models.Subgrupo.fecha, models.Subgrupo.numero)
    )
    for lote, sub, med, var, uni in q.all():
        rows.append({
            "lote": lote.codigo,
            "finca": lote.finca_proveedor,
            "ubicacion": lote.ubicacion,
            "subgrupo": sub.numero,
            "codigo_muestra": sub.codigo_muestra,
            "analista": sub.analista,
            "fecha": sub.fecha,
            "variable": var.nombre,
            "unidad": uni.simbolo if uni else "",
            "valor": med.valor,
        })
    return pd.DataFrame(rows)


@router.get("/csv/{producto_id}")
def exportar_csv(producto_id: int, db: Session = Depends(get_db)) -> StreamingResponse:
    if not db.get(models.Producto, producto_id):
        raise HTTPException(404, "Producto no encontrado")
    df = _build_dataframe(db, producto_id)
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=cep_{producto_id}.csv"},
    )


@router.get("/excel/{producto_id}")
def exportar_excel(producto_id: int, db: Session = Depends(get_db)) -> StreamingResponse:
    if not db.get(models.Producto, producto_id):
        raise HTTPException(404, "Producto no encontrado")
    df = _build_dataframe(db, producto_id)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Mediciones", index=False)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=cep_{producto_id}.xlsx"},
    )

"""Lotes, subgrupos y mediciones (captura de datos con trazabilidad)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(tags=["mediciones"])


# ---------------- Lotes ----------------------------------------------------
@router.post(
    "/productos/{producto_id}/lotes",
    response_model=schemas.LoteOut,
    status_code=status.HTTP_201_CREATED,
)
def crear_lote(
    producto_id: int,
    payload: schemas.LoteCreate,
    db: Session = Depends(get_db),
) -> models.Lote:
    if not db.get(models.Producto, producto_id):
        raise HTTPException(404, "Producto no encontrado")
    if (
        db.query(models.Lote)
        .filter_by(producto_id=producto_id, codigo=payload.codigo)
        .first()
    ):
        raise HTTPException(409, "Ya existe un lote con ese código para este producto")
    lote = models.Lote(producto_id=producto_id, **payload.model_dump())
    db.add(lote)
    db.commit()
    db.refresh(lote)
    return lote


@router.get("/productos/{producto_id}/lotes", response_model=list[schemas.LoteOut])
def listar_lotes(producto_id: int, db: Session = Depends(get_db)) -> list[models.Lote]:
    return (
        db.query(models.Lote)
        .filter_by(producto_id=producto_id)
        .order_by(models.Lote.fecha.desc())
        .all()
    )


# ---------------- Subgrupos -----------------------------------------------
@router.post(
    "/subgrupos",
    response_model=schemas.SubgrupoOut,
    status_code=status.HTTP_201_CREATED,
)
def crear_subgrupo(
    payload: schemas.SubgrupoCreate,
    db: Session = Depends(get_db),
) -> models.Subgrupo:
    lote = db.get(models.Lote, payload.lote_id)
    if not lote:
        raise HTTPException(404, "Lote no encontrado")

    sub = models.Subgrupo(
        lote_id=payload.lote_id,
        numero=payload.numero,
        analista=payload.analista,
        codigo_muestra=payload.codigo_muestra,
        observaciones=payload.observaciones,
    )
    db.add(sub)
    db.flush()

    for m in payload.mediciones:
        db.add(
            models.Medicion(
                subgrupo_id=sub.id, variable_id=m.variable_id, valor=m.valor
            )
        )
    for o in payload.observaciones_atributos:
        db.add(
            models.ObservacionAtributo(
                subgrupo_id=sub.id,
                atributo_id=o.atributo_id,
                n_inspeccionados=o.n_inspeccionados,
                n_defectos=o.n_defectos,
                valor_categorico=o.valor_categorico,
            )
        )
    db.commit()
    db.refresh(sub)
    return sub


@router.get("/lotes/{lote_id}/subgrupos", response_model=list[schemas.SubgrupoOut])
def listar_subgrupos(lote_id: int, db: Session = Depends(get_db)) -> list[models.Subgrupo]:
    return (
        db.query(models.Subgrupo)
        .filter_by(lote_id=lote_id)
        .order_by(models.Subgrupo.numero)
        .all()
    )


@router.delete("/subgrupos/{subgrupo_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_subgrupo(subgrupo_id: int, db: Session = Depends(get_db)) -> None:
    s = db.get(models.Subgrupo, subgrupo_id)
    if not s:
        raise HTTPException(404, "Subgrupo no encontrado")
    db.delete(s)
    db.commit()

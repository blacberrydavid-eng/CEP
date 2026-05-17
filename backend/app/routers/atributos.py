"""CRUD de atributos discretos."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(tags=["atributos"])


@router.get("/productos/{producto_id}/atributos", response_model=list[schemas.AtributoOut])
def listar(producto_id: int, db: Session = Depends(get_db)) -> list[models.Atributo]:
    if not db.get(models.Producto, producto_id):
        raise HTTPException(404, "Producto no encontrado")
    return (
        db.query(models.Atributo)
        .filter_by(producto_id=producto_id)
        .order_by(models.Atributo.nombre)
        .all()
    )


@router.post(
    "/productos/{producto_id}/atributos",
    response_model=schemas.AtributoOut,
    status_code=status.HTTP_201_CREATED,
)
def crear(
    producto_id: int,
    payload: schemas.AtributoCreate,
    db: Session = Depends(get_db),
) -> models.Atributo:
    if not db.get(models.Producto, producto_id):
        raise HTTPException(404, "Producto no encontrado")
    a = models.Atributo(producto_id=producto_id, **payload.model_dump())
    db.add(a)
    db.commit()
    db.refresh(a)
    return a


@router.patch("/atributos/{atributo_id}", response_model=schemas.AtributoOut)
def actualizar(
    atributo_id: int,
    payload: schemas.AtributoUpdate,
    db: Session = Depends(get_db),
) -> models.Atributo:
    a = db.get(models.Atributo, atributo_id)
    if not a:
        raise HTTPException(404, "Atributo no encontrado")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(a, k, v)
    db.commit()
    db.refresh(a)
    return a


@router.delete("/atributos/{atributo_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(atributo_id: int, db: Session = Depends(get_db)) -> None:
    a = db.get(models.Atributo, atributo_id)
    if not a:
        raise HTTPException(404, "Atributo no encontrado")
    db.delete(a)
    db.commit()

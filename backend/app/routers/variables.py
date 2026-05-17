"""CRUD de variables continuas asociadas a un producto."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(tags=["variables"])


@router.get("/productos/{producto_id}/variables", response_model=list[schemas.VariableOut])
def listar(producto_id: int, db: Session = Depends(get_db)) -> list[models.Variable]:
    if not db.get(models.Producto, producto_id):
        raise HTTPException(404, "Producto no encontrado")
    return (
        db.query(models.Variable)
        .filter_by(producto_id=producto_id)
        .order_by(models.Variable.nombre)
        .all()
    )


@router.post(
    "/productos/{producto_id}/variables",
    response_model=schemas.VariableOut,
    status_code=status.HTTP_201_CREATED,
)
def crear(
    producto_id: int,
    payload: schemas.VariableCreate,
    db: Session = Depends(get_db),
) -> models.Variable:
    if not db.get(models.Producto, producto_id):
        raise HTTPException(404, "Producto no encontrado")
    v = models.Variable(producto_id=producto_id, **payload.model_dump())
    db.add(v)
    db.commit()
    db.refresh(v)
    return v


@router.patch("/variables/{variable_id}", response_model=schemas.VariableOut)
def actualizar(
    variable_id: int,
    payload: schemas.VariableUpdate,
    db: Session = Depends(get_db),
) -> models.Variable:
    v = db.get(models.Variable, variable_id)
    if not v:
        raise HTTPException(404, "Variable no encontrada")
    for k, val in payload.model_dump(exclude_unset=True).items():
        setattr(v, k, val)
    db.commit()
    db.refresh(v)
    return v


@router.delete("/variables/{variable_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(variable_id: int, db: Session = Depends(get_db)) -> None:
    v = db.get(models.Variable, variable_id)
    if not v:
        raise HTTPException(404, "Variable no encontrada")
    db.delete(v)
    db.commit()

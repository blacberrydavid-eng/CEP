"""Endpoints CRUD para unidades."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/unidades", tags=["unidades"])


@router.get("", response_model=list[schemas.UnidadOut])
def listar(db: Session = Depends(get_db)) -> list[models.Unidad]:
    return db.query(models.Unidad).order_by(models.Unidad.categoria, models.Unidad.nombre).all()


@router.post("", response_model=schemas.UnidadOut, status_code=status.HTTP_201_CREATED)
def crear(payload: schemas.UnidadCreate, db: Session = Depends(get_db)) -> models.Unidad:
    if db.query(models.Unidad).filter_by(nombre=payload.nombre).first():
        raise HTTPException(409, "Ya existe una unidad con ese nombre")
    u = models.Unidad(**payload.model_dump())
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


@router.delete("/{unidad_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(unidad_id: int, db: Session = Depends(get_db)) -> None:
    u = db.get(models.Unidad, unidad_id)
    if not u:
        raise HTTPException(404, "Unidad no encontrada")
    db.delete(u)
    db.commit()

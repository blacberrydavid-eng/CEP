"""Endpoints CRUD para productos (con duplicación de configuración)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/productos", tags=["productos"])


@router.get("", response_model=list[schemas.ProductoOut])
def listar(db: Session = Depends(get_db)) -> list[models.Producto]:
    return db.query(models.Producto).order_by(models.Producto.nombre).all()


@router.get("/{producto_id}", response_model=schemas.ProductoOut)
def obtener(producto_id: int, db: Session = Depends(get_db)) -> models.Producto:
    p = db.get(models.Producto, producto_id)
    if not p:
        raise HTTPException(404, "Producto no encontrado")
    return p


@router.post("", response_model=schemas.ProductoOut, status_code=status.HTTP_201_CREATED)
def crear(payload: schemas.ProductoCreate, db: Session = Depends(get_db)) -> models.Producto:
    if db.query(models.Producto).filter_by(nombre=payload.nombre).first():
        raise HTTPException(409, "Producto ya existe")
    p = models.Producto(**payload.model_dump())
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


@router.patch("/{producto_id}", response_model=schemas.ProductoOut)
def actualizar(
    producto_id: int,
    payload: schemas.ProductoUpdate,
    db: Session = Depends(get_db),
) -> models.Producto:
    p = db.get(models.Producto, producto_id)
    if not p:
        raise HTTPException(404, "Producto no encontrado")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(p, k, v)
    db.commit()
    db.refresh(p)
    return p


@router.delete("/{producto_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(producto_id: int, db: Session = Depends(get_db)) -> None:
    p = db.get(models.Producto, producto_id)
    if not p:
        raise HTTPException(404, "Producto no encontrado")
    db.delete(p)
    db.commit()


@router.post("/{producto_id}/duplicar", response_model=schemas.ProductoOut)
def duplicar(
    producto_id: int,
    nuevo_nombre: str,
    db: Session = Depends(get_db),
) -> models.Producto:
    """Duplica configuración (variables y atributos) en un producto nuevo."""
    base = db.get(models.Producto, producto_id)
    if not base:
        raise HTTPException(404, "Producto no encontrado")
    if db.query(models.Producto).filter_by(nombre=nuevo_nombre).first():
        raise HTTPException(409, "Ya existe un producto con ese nombre")

    nuevo = models.Producto(
        nombre=nuevo_nombre,
        categoria=base.categoria,
        descripcion=f"Copiado de {base.nombre}",
    )
    db.add(nuevo)
    db.flush()

    for v in base.variables:
        db.add(
            models.Variable(
                producto_id=nuevo.id,
                nombre=v.nombre,
                descripcion=v.descripcion,
                tipo_estadistico=v.tipo_estadistico,
                valor_nominal=v.valor_nominal,
                lsl=v.lsl,
                usl=v.usl,
                tamano_subgrupo=v.tamano_subgrupo,
                frecuencia_muestreo=v.frecuencia_muestreo,
                unidad_id=v.unidad_id,
            )
        )
    for a in base.atributos:
        db.add(
            models.Atributo(
                producto_id=nuevo.id,
                nombre=a.nombre,
                descripcion=a.descripcion,
                tipo_evaluacion=a.tipo_evaluacion,
                escala=a.escala,
            )
        )
    db.commit()
    db.refresh(nuevo)
    return nuevo

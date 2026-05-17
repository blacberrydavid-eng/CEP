"""Pydantic schemas for request / response payloads."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


# ---------- Unidades ---------------------------------------------------------
class UnidadBase(BaseModel):
    nombre: str
    simbolo: str
    categoria: str = "general"
    descripcion: str | None = None


class UnidadCreate(UnidadBase):
    pass


class UnidadOut(UnidadBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# ---------- Variables --------------------------------------------------------
class VariableBase(BaseModel):
    nombre: str
    descripcion: str | None = None
    tipo_estadistico: str = "continua"
    valor_nominal: float | None = None
    lsl: float | None = None
    usl: float | None = None
    tamano_subgrupo: int = 5
    frecuencia_muestreo: str | None = None
    unidad_id: int | None = None


class VariableCreate(VariableBase):
    pass


class VariableUpdate(BaseModel):
    nombre: str | None = None
    descripcion: str | None = None
    tipo_estadistico: str | None = None
    valor_nominal: float | None = None
    lsl: float | None = None
    usl: float | None = None
    tamano_subgrupo: int | None = None
    frecuencia_muestreo: str | None = None
    unidad_id: int | None = None


class VariableOut(VariableBase):
    id: int
    producto_id: int
    unidad: UnidadOut | None = None
    model_config = ConfigDict(from_attributes=True)


# ---------- Atributos --------------------------------------------------------
class AtributoBase(BaseModel):
    nombre: str
    descripcion: str | None = None
    tipo_evaluacion: str = "conforme_no_conforme"
    escala: list[Any] | None = None


class AtributoCreate(AtributoBase):
    pass


class AtributoUpdate(BaseModel):
    nombre: str | None = None
    descripcion: str | None = None
    tipo_evaluacion: str | None = None
    escala: list[Any] | None = None


class AtributoOut(AtributoBase):
    id: int
    producto_id: int
    model_config = ConfigDict(from_attributes=True)


# ---------- Productos --------------------------------------------------------
class ProductoBase(BaseModel):
    nombre: str
    categoria: str = "Fruta"
    descripcion: str | None = None
    imagen_url: str | None = None


class ProductoCreate(ProductoBase):
    pass


class ProductoUpdate(BaseModel):
    nombre: str | None = None
    categoria: str | None = None
    descripcion: str | None = None
    imagen_url: str | None = None


class ProductoOut(ProductoBase):
    id: int
    fecha_creacion: datetime
    variables: list[VariableOut] = []
    atributos: list[AtributoOut] = []
    model_config = ConfigDict(from_attributes=True)


# ---------- Lotes / Subgrupos / Mediciones -----------------------------------
class LoteBase(BaseModel):
    codigo: str
    finca_proveedor: str | None = None
    ubicacion: str | None = None
    observaciones: str | None = None


class LoteCreate(LoteBase):
    pass


class LoteOut(LoteBase):
    id: int
    producto_id: int
    fecha: datetime
    model_config = ConfigDict(from_attributes=True)


class MedicionIn(BaseModel):
    variable_id: int
    valor: float


class ObservacionAtributoIn(BaseModel):
    atributo_id: int
    n_inspeccionados: int = 0
    n_defectos: int = 0
    valor_categorico: str | None = None


class SubgrupoCreate(BaseModel):
    lote_id: int
    numero: int = Field(ge=1)
    analista: str | None = None
    codigo_muestra: str | None = None
    observaciones: str | None = None
    mediciones: list[MedicionIn] = []
    observaciones_atributos: list[ObservacionAtributoIn] = []


class MedicionOut(BaseModel):
    id: int
    variable_id: int
    valor: float
    model_config = ConfigDict(from_attributes=True)


class ObservacionAtributoOut(BaseModel):
    id: int
    atributo_id: int
    n_inspeccionados: int
    n_defectos: int
    valor_categorico: str | None
    model_config = ConfigDict(from_attributes=True)


class SubgrupoOut(BaseModel):
    id: int
    lote_id: int
    numero: int
    analista: str | None
    fecha: datetime
    codigo_muestra: str | None
    observaciones: str | None
    mediciones: list[MedicionOut] = []
    observaciones_atributos: list[ObservacionAtributoOut] = []
    model_config = ConfigDict(from_attributes=True)

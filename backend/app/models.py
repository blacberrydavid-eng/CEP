"""ORM models for the CEP application.

The schema is intentionally generic so users can add new products,
variables, attributes and units dynamically from the UI without
modifying the source code.
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    JSON,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Unidad(Base):
    """Unit of measurement (g, kg, °Brix, kgf, ...)."""

    __tablename__ = "unidades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    simbolo: Mapped[str] = mapped_column(String(20), nullable=False)
    categoria: Mapped[str] = mapped_column(String(40), default="general")  # física, química, mecánica, ambiental
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)


class Producto(Base):
    """Agricultural product (Banano, Mango Tommy, etc.)."""

    __tablename__ = "productos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    categoria: Mapped[str] = mapped_column(String(80), default="Fruta")
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    imagen_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    variables: Mapped[list["Variable"]] = relationship(
        back_populates="producto", cascade="all, delete-orphan"
    )
    atributos: Mapped[list["Atributo"]] = relationship(
        back_populates="producto", cascade="all, delete-orphan"
    )
    lotes: Mapped[list["Lote"]] = relationship(
        back_populates="producto", cascade="all, delete-orphan"
    )


class Variable(Base):
    """Continuous (quantitative) quality variable for a product."""

    __tablename__ = "variables"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    producto_id: Mapped[int] = mapped_column(ForeignKey("productos.id", ondelete="CASCADE"))
    unidad_id: Mapped[int | None] = mapped_column(ForeignKey("unidades.id"), nullable=True)

    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    tipo_estadistico: Mapped[str] = mapped_column(String(40), default="continua")
    valor_nominal: Mapped[float | None] = mapped_column(Float, nullable=True)
    lsl: Mapped[float | None] = mapped_column(Float, nullable=True)  # Lower Spec Limit
    usl: Mapped[float | None] = mapped_column(Float, nullable=True)  # Upper Spec Limit
    tamano_subgrupo: Mapped[int] = mapped_column(Integer, default=5)
    frecuencia_muestreo: Mapped[str | None] = mapped_column(String(60), nullable=True)

    producto: Mapped["Producto"] = relationship(back_populates="variables")
    unidad: Mapped["Unidad | None"] = relationship()
    mediciones: Mapped[list["Medicion"]] = relationship(
        back_populates="variable", cascade="all, delete-orphan"
    )

    __table_args__ = (UniqueConstraint("producto_id", "nombre", name="uq_var_prod_nombre"),)


class Atributo(Base):
    """Discrete / qualitative attribute for a product."""

    __tablename__ = "atributos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    producto_id: Mapped[int] = mapped_column(ForeignKey("productos.id", ondelete="CASCADE"))

    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Tipos: conforme_no_conforme, si_no, aceptado_rechazado, ordinal, conteo_defectos
    tipo_evaluacion: Mapped[str] = mapped_column(String(40), default="conforme_no_conforme")
    # Para escala ordinal personalizada o categorías permitidas
    escala: Mapped[list | None] = mapped_column(JSON, nullable=True)

    producto: Mapped["Producto"] = relationship(back_populates="atributos")
    observaciones: Mapped[list["ObservacionAtributo"]] = relationship(
        back_populates="atributo", cascade="all, delete-orphan"
    )

    __table_args__ = (UniqueConstraint("producto_id", "nombre", name="uq_atr_prod_nombre"),)


class Lote(Base):
    """Production / inspection batch (trazabilidad)."""

    __tablename__ = "lotes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    producto_id: Mapped[int] = mapped_column(ForeignKey("productos.id", ondelete="CASCADE"))

    codigo: Mapped[str] = mapped_column(String(60), nullable=False)
    finca_proveedor: Mapped[str | None] = mapped_column(String(120), nullable=True)
    ubicacion: Mapped[str | None] = mapped_column(String(120), nullable=True)
    fecha: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)

    producto: Mapped["Producto"] = relationship(back_populates="lotes")
    subgrupos: Mapped[list["Subgrupo"]] = relationship(
        back_populates="lote", cascade="all, delete-orphan"
    )

    __table_args__ = (UniqueConstraint("producto_id", "codigo", name="uq_lote_prod_codigo"),)


class Subgrupo(Base):
    """Subgroup (rational subgroup) within a lote."""

    __tablename__ = "subgrupos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    lote_id: Mapped[int] = mapped_column(ForeignKey("lotes.id", ondelete="CASCADE"))
    numero: Mapped[int] = mapped_column(Integer, nullable=False)
    analista: Mapped[str | None] = mapped_column(String(120), nullable=True)
    fecha: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    codigo_muestra: Mapped[str | None] = mapped_column(String(80), nullable=True)
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)

    lote: Mapped["Lote"] = relationship(back_populates="subgrupos")
    mediciones: Mapped[list["Medicion"]] = relationship(
        back_populates="subgrupo", cascade="all, delete-orphan"
    )
    observaciones_atributos: Mapped[list["ObservacionAtributo"]] = relationship(
        back_populates="subgrupo", cascade="all, delete-orphan"
    )


class Medicion(Base):
    """A single measurement of a continuous variable in a subgroup."""

    __tablename__ = "mediciones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    subgrupo_id: Mapped[int] = mapped_column(ForeignKey("subgrupos.id", ondelete="CASCADE"))
    variable_id: Mapped[int] = mapped_column(ForeignKey("variables.id", ondelete="CASCADE"))
    valor: Mapped[float] = mapped_column(Float, nullable=False)

    subgrupo: Mapped["Subgrupo"] = relationship(back_populates="mediciones")
    variable: Mapped["Variable"] = relationship(back_populates="mediciones")


class ObservacionAtributo(Base):
    """Discrete attribute observation in a subgroup (count of defects, conforme/no, etc.)."""

    __tablename__ = "observaciones_atributos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    subgrupo_id: Mapped[int] = mapped_column(ForeignKey("subgrupos.id", ondelete="CASCADE"))
    atributo_id: Mapped[int] = mapped_column(ForeignKey("atributos.id", ondelete="CASCADE"))

    n_inspeccionados: Mapped[int] = mapped_column(Integer, default=0)  # tamaño de muestra
    n_defectos: Mapped[int] = mapped_column(Integer, default=0)        # disconformes / defectos
    valor_categorico: Mapped[str | None] = mapped_column(String(80), nullable=True)

    subgrupo: Mapped["Subgrupo"] = relationship(back_populates="observaciones_atributos")
    atributo: Mapped["Atributo"] = relationship(back_populates="observaciones")

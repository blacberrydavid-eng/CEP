"""Initial seed data: units, fruits, variables and attributes.

Idempotent: running it multiple times will not duplicate rows.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from . import models


# ---------------------------------------------------------------------------
# Unidades (físicas, químicas, mecánicas, ambientales)
# ---------------------------------------------------------------------------
UNIDADES_BASE: list[dict] = [
    # Físicas
    {"nombre": "gramo", "simbolo": "g", "categoria": "fisica"},
    {"nombre": "kilogramo", "simbolo": "kg", "categoria": "fisica"},
    {"nombre": "centimetro", "simbolo": "cm", "categoria": "fisica"},
    {"nombre": "milimetro", "simbolo": "mm", "categoria": "fisica"},
    {"nombre": "centimetro cuadrado", "simbolo": "cm²", "categoria": "fisica"},
    {"nombre": "centimetro cubico", "simbolo": "cm³", "categoria": "fisica"},
    {"nombre": "mililitro", "simbolo": "mL", "categoria": "fisica"},
    {"nombre": "litro", "simbolo": "L", "categoria": "fisica"},
    # Químicas
    {"nombre": "grados Brix", "simbolo": "°Brix", "categoria": "quimica"},
    {"nombre": "pH", "simbolo": "pH", "categoria": "quimica"},
    {"nombre": "porcentaje humedad", "simbolo": "% HR", "categoria": "quimica"},
    {"nombre": "porcentaje acidez", "simbolo": "% acidez", "categoria": "quimica"},
    {"nombre": "miligramo por gramo", "simbolo": "mg/g", "categoria": "quimica"},
    {"nombre": "partes por millon", "simbolo": "ppm", "categoria": "quimica"},
    # Mecánicas
    {"nombre": "kilogramo-fuerza", "simbolo": "kgf", "categoria": "mecanica"},
    {"nombre": "newton", "simbolo": "N", "categoria": "mecanica"},
    # Ambientales
    {"nombre": "grados Celsius", "simbolo": "°C", "categoria": "ambiental"},
    {"nombre": "humedad relativa", "simbolo": "HR %", "categoria": "ambiental"},
    # Adimensional
    {"nombre": "porcentaje", "simbolo": "%", "categoria": "general"},
    {"nombre": "adimensional", "simbolo": "—", "categoria": "general"},
]


# ---------------------------------------------------------------------------
# Productos: variables (continuas) y atributos (discretos)
# Rangos nominales aproximados para frutas frescas (referencia académica).
# ---------------------------------------------------------------------------
PRODUCTOS_BASE: list[dict] = [
    {
        "nombre": "Banano",
        "categoria": "Fruta",
        "descripcion": "Banano de exportación (Cavendish).",
        "variables": [
            {"nombre": "Peso", "unidad": "g", "lsl": 120, "usl": 200, "valor_nominal": 160},
            {"nombre": "Longitud", "unidad": "cm", "lsl": 18, "usl": 25, "valor_nominal": 21.5},
            {"nombre": "Diametro", "unidad": "cm", "lsl": 3, "usl": 4, "valor_nominal": 3.5},
            {"nombre": "Brix", "unidad": "°Brix", "lsl": 18, "usl": 22, "valor_nominal": 20},
            {"nombre": "Firmeza", "unidad": "kgf", "lsl": 3, "usl": 6, "valor_nominal": 4.5},
        ],
        "atributos": [
            {"nombre": "Magulladuras", "tipo_evaluacion": "conteo_defectos"},
            {"nombre": "Danos por insectos", "tipo_evaluacion": "conteo_defectos"},
            {"nombre": "Manchas negras", "tipo_evaluacion": "conteo_defectos"},
            {"nombre": "Uniformidad", "tipo_evaluacion": "conforme_no_conforme"},
        ],
    },
    {
        "nombre": "Mango Tommy Atkins",
        "categoria": "Fruta",
        "descripcion": "Mango variedad Tommy Atkins.",
        "variables": [
            {"nombre": "Peso", "unidad": "g", "lsl": 300, "usl": 700, "valor_nominal": 500},
            {"nombre": "Brix", "unidad": "°Brix", "lsl": 12, "usl": 18, "valor_nominal": 15},
            {"nombre": "pH", "unidad": "pH", "lsl": 3.4, "usl": 4.8, "valor_nominal": 4.1},
            {"nombre": "Firmeza", "unidad": "kgf", "lsl": 2, "usl": 8, "valor_nominal": 5},
        ],
        "atributos": [
            {"nombre": "Fibrosidad", "tipo_evaluacion": "ordinal", "escala": ["Baja", "Media", "Alta"]},
            {"nombre": "Manchas", "tipo_evaluacion": "conteo_defectos"},
            {"nombre": "Danos mecanicos", "tipo_evaluacion": "conteo_defectos"},
            {"nombre": "Pudricion", "tipo_evaluacion": "si_no"},
        ],
    },
    {
        "nombre": "Aguacate Hass",
        "categoria": "Fruta",
        "descripcion": "Aguacate variedad Hass.",
        "variables": [
            {"nombre": "Peso", "unidad": "g", "lsl": 180, "usl": 350, "valor_nominal": 250},
            {"nombre": "Materia seca", "unidad": "%", "lsl": 21, "usl": 30, "valor_nominal": 24},
            {"nombre": "pH", "unidad": "pH", "lsl": 6.2, "usl": 6.8, "valor_nominal": 6.5},
            {"nombre": "Firmeza", "unidad": "kgf", "lsl": 3, "usl": 10, "valor_nominal": 6},
            {"nombre": "Contenido de aceite", "unidad": "%", "lsl": 10, "usl": 25, "valor_nominal": 18},
        ],
        "atributos": [
            {"nombre": "Dano interno", "tipo_evaluacion": "conforme_no_conforme"},
            {"nombre": "Maduracion irregular", "tipo_evaluacion": "si_no"},
            {"nombre": "Defectos de cascara", "tipo_evaluacion": "conteo_defectos"},
        ],
    },
    {
        "nombre": "Limon Tahiti",
        "categoria": "Fruta",
        "descripcion": "Limón Tahití (Persa).",
        "variables": [
            {"nombre": "Peso", "unidad": "g", "lsl": 70, "usl": 120, "valor_nominal": 95},
            {"nombre": "Diametro", "unidad": "cm", "lsl": 4, "usl": 6, "valor_nominal": 5},
            {"nombre": "Brix", "unidad": "°Brix", "lsl": 7, "usl": 10, "valor_nominal": 8.5},
            {"nombre": "Acidez titulable", "unidad": "% acidez", "lsl": 5, "usl": 8, "valor_nominal": 6.5},
            {"nombre": "Rendimiento de jugo", "unidad": "%", "lsl": 30, "usl": 55, "valor_nominal": 42},
        ],
        "atributos": [
            {"nombre": "Color", "tipo_evaluacion": "ordinal", "escala": ["Verde intenso", "Verde claro", "Amarillento"]},
            {"nombre": "Danos mecanicos", "tipo_evaluacion": "conteo_defectos"},
            {"nombre": "Presencia de hongos", "tipo_evaluacion": "si_no"},
        ],
    },
    {
        "nombre": "Naranja Valencia",
        "categoria": "Fruta",
        "descripcion": "Naranja variedad Valencia.",
        "variables": [
            {"nombre": "Peso", "unidad": "g", "lsl": 180, "usl": 300, "valor_nominal": 240},
            {"nombre": "Diametro", "unidad": "cm", "lsl": 6, "usl": 8, "valor_nominal": 7},
            {"nombre": "Brix", "unidad": "°Brix", "lsl": 10, "usl": 14, "valor_nominal": 12},
            {"nombre": "Acidez", "unidad": "% acidez", "lsl": 0.7, "usl": 1.3, "valor_nominal": 1.0},
            {"nombre": "Relacion azucar/acidez", "unidad": "—", "lsl": 8, "usl": 18, "valor_nominal": 12},
        ],
        "atributos": [
            {"nombre": "Uniformidad", "tipo_evaluacion": "conforme_no_conforme"},
            {"nombre": "Danos", "tipo_evaluacion": "conteo_defectos"},
            {"nombre": "Calidad visual", "tipo_evaluacion": "ordinal", "escala": ["Excelente", "Buena", "Regular", "Mala"]},
        ],
    },
]


def seed_unidades(db: Session) -> dict[str, models.Unidad]:
    existentes = {u.simbolo: u for u in db.query(models.Unidad).all()}
    for data in UNIDADES_BASE:
        if data["simbolo"] not in existentes:
            u = models.Unidad(**data)
            db.add(u)
            existentes[data["simbolo"]] = u
    db.commit()
    return existentes


def seed_productos(db: Session, unidades: dict[str, models.Unidad]) -> None:
    for prod_data in PRODUCTOS_BASE:
        prod = db.query(models.Producto).filter_by(nombre=prod_data["nombre"]).first()
        if prod is None:
            prod = models.Producto(
                nombre=prod_data["nombre"],
                categoria=prod_data["categoria"],
                descripcion=prod_data["descripcion"],
            )
            db.add(prod)
            db.flush()  # para tener prod.id

        # Variables
        for var in prod_data.get("variables", []):
            existing = (
                db.query(models.Variable)
                .filter_by(producto_id=prod.id, nombre=var["nombre"])
                .first()
            )
            if existing:
                continue
            unidad_obj = unidades.get(var.get("unidad", ""))
            db.add(
                models.Variable(
                    producto_id=prod.id,
                    nombre=var["nombre"],
                    valor_nominal=var.get("valor_nominal"),
                    lsl=var.get("lsl"),
                    usl=var.get("usl"),
                    tamano_subgrupo=var.get("tamano_subgrupo", 5),
                    unidad_id=unidad_obj.id if unidad_obj else None,
                )
            )

        # Atributos
        for atr in prod_data.get("atributos", []):
            existing = (
                db.query(models.Atributo)
                .filter_by(producto_id=prod.id, nombre=atr["nombre"])
                .first()
            )
            if existing:
                continue
            db.add(
                models.Atributo(
                    producto_id=prod.id,
                    nombre=atr["nombre"],
                    tipo_evaluacion=atr.get("tipo_evaluacion", "conforme_no_conforme"),
                    escala=atr.get("escala"),
                )
            )
    db.commit()


def run_seed(db: Session) -> None:
    """Entry point used during application startup."""
    unidades = seed_unidades(db)
    seed_productos(db, unidades)

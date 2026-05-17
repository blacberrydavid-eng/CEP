"""Análisis estadístico: descriptiva, normalidad, gráficos y capacidad."""
from __future__ import annotations

from collections import defaultdict
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models
from ..database import get_db
from ..services import capacidad, control, estadistica, reglas

router = APIRouter(prefix="/analisis", tags=["analisis"])


def _get_subgrupos_variable(
    db: Session, producto_id: int, variable_id: int, lote_id: int | None
) -> list[list[float]]:
    q = (
        db.query(models.Medicion, models.Subgrupo)
        .join(models.Subgrupo, models.Medicion.subgrupo_id == models.Subgrupo.id)
        .join(models.Lote, models.Subgrupo.lote_id == models.Lote.id)
        .filter(models.Lote.producto_id == producto_id)
        .filter(models.Medicion.variable_id == variable_id)
    )
    if lote_id:
        q = q.filter(models.Subgrupo.lote_id == lote_id)
    q = q.order_by(models.Subgrupo.fecha, models.Subgrupo.numero, models.Medicion.id)

    grupos: dict[int, list[float]] = defaultdict(list)
    for med, sub in q.all():
        grupos[sub.id].append(med.valor)
    # mantener orden por id (que sigue el orden cronológico)
    return [grupos[sid] for sid in sorted(grupos.keys())]


@router.get("/variable/{variable_id}")
def analizar_variable(
    variable_id: int,
    lote_id: int | None = Query(None),
    tipo_grafico: str = Query("XR", pattern="^(XR|XS)$"),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Análisis completo de una variable continua."""
    var = db.get(models.Variable, variable_id)
    if not var:
        raise HTTPException(404, "Variable no encontrada")

    subgrupos = _get_subgrupos_variable(db, var.producto_id, variable_id, lote_id)
    if not subgrupos:
        raise HTTPException(404, "No hay mediciones para esta variable")

    flat = [v for s in subgrupos for v in s]

    desc = estadistica.descriptiva(flat)
    norm = estadistica.pruebas_normalidad(flat)
    outliers = estadistica.detectar_outliers_iqr(flat)

    grafico = control.grafico_x_r(subgrupos) if tipo_grafico == "XR" else control.grafico_x_s(subgrupos)
    cap = capacidad.capacidad(subgrupos, var.lsl, var.usl)

    medias = grafico.get("medias", [])
    cl = grafico.get("limites_x", {}).get("CL", 0)
    ucl = grafico.get("limites_x", {}).get("UCL", 0)
    lcl = grafico.get("limites_x", {}).get("LCL", 0)
    we = reglas.reglas_western_electric(medias, cl, ucl, lcl) if medias else {}

    diag = reglas.diagnostico_proceso(
        capacidad=cap,
        fuera_control=grafico.get("fuera_control_x", []),
        normalidad=norm,
    )

    return {
        "variable": {
            "id": var.id,
            "nombre": var.nombre,
            "lsl": var.lsl,
            "usl": var.usl,
            "valor_nominal": var.valor_nominal,
            "unidad": var.unidad.simbolo if var.unidad else None,
        },
        "descriptiva": desc,
        "normalidad": norm,
        "outliers_iqr": outliers,
        "grafico": grafico,
        "capacidad": cap,
        "western_electric": we,
        "diagnostico": diag,
    }


@router.get("/atributo/{atributo_id}")
def analizar_atributo(
    atributo_id: int,
    tipo_grafico: str = Query("P", pattern="^(P|NP|C|U)$"),
    lote_id: int | None = Query(None),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Análisis estadístico de un atributo (P, NP, C, U)."""
    atr = db.get(models.Atributo, atributo_id)
    if not atr:
        raise HTTPException(404, "Atributo no encontrado")

    q = (
        db.query(models.ObservacionAtributo, models.Subgrupo)
        .join(models.Subgrupo, models.ObservacionAtributo.subgrupo_id == models.Subgrupo.id)
        .join(models.Lote, models.Subgrupo.lote_id == models.Lote.id)
        .filter(models.Lote.producto_id == atr.producto_id)
        .filter(models.ObservacionAtributo.atributo_id == atributo_id)
    )
    if lote_id:
        q = q.filter(models.Subgrupo.lote_id == lote_id)
    q = q.order_by(models.Subgrupo.fecha, models.Subgrupo.numero)

    obs = q.all()
    if not obs:
        raise HTTPException(404, "No hay observaciones para este atributo")

    n_insp = [o.ObservacionAtributo.n_inspeccionados for o in obs]
    n_def = [o.ObservacionAtributo.n_defectos for o in obs]

    if tipo_grafico == "P":
        grafico = control.grafico_p(n_insp, n_def)
    elif tipo_grafico == "NP":
        n = int(round(sum(n_insp) / len(n_insp))) if n_insp else 0
        grafico = control.grafico_np(n, n_def)
    elif tipo_grafico == "C":
        grafico = control.grafico_c(n_def)
    else:  # U
        grafico = control.grafico_u(n_insp, n_def)

    return {
        "atributo": {"id": atr.id, "nombre": atr.nombre, "tipo_evaluacion": atr.tipo_evaluacion},
        "grafico": grafico,
    }


@router.get("/dashboard/{producto_id}")
def dashboard(producto_id: int, db: Session = Depends(get_db)) -> dict[str, Any]:
    """Resumen ejecutivo del producto: KPIs y estado de variables."""
    prod = db.get(models.Producto, producto_id)
    if not prod:
        raise HTTPException(404, "Producto no encontrado")

    variables_resumen: list[dict[str, Any]] = []
    for v in prod.variables:
        subgrupos = _get_subgrupos_variable(db, producto_id, v.id, None)
        if not subgrupos:
            variables_resumen.append({
                "variable_id": v.id,
                "nombre": v.nombre,
                "n_subgrupos": 0,
                "estado": "Sin datos",
            })
            continue
        graf = control.grafico_x_r(subgrupos)
        cap = capacidad.capacidad(subgrupos, v.lsl, v.usl)
        diag = reglas.diagnostico_proceso(cap, graf.get("fuera_control_x", []))
        variables_resumen.append({
            "variable_id": v.id,
            "nombre": v.nombre,
            "n_subgrupos": graf.get("k", 0),
            "Cp": cap.get("Cp"),
            "Cpk": cap.get("Cpk"),
            "fuera_control": len(graf.get("fuera_control_x", [])),
            "estado": diag["estado"],
        })

    n_lotes = db.query(models.Lote).filter_by(producto_id=producto_id).count()
    n_subgrupos = (
        db.query(models.Subgrupo)
        .join(models.Lote)
        .filter(models.Lote.producto_id == producto_id)
        .count()
    )

    return {
        "producto": {"id": prod.id, "nombre": prod.nombre},
        "kpis": {
            "n_variables": len(prod.variables),
            "n_atributos": len(prod.atributos),
            "n_lotes": n_lotes,
            "n_subgrupos": n_subgrupos,
        },
        "variables": variables_resumen,
    }

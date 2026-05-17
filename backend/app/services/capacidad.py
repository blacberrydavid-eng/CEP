"""Process capability indices: Cp, Cpk, Pp, Ppk."""
from __future__ import annotations

from typing import Any

import numpy as np

from .control import _const


def capacidad(
    subgrupos: list[list[float]],
    lsl: float | None,
    usl: float | None,
) -> dict[str, Any]:
    """Compute Cp/Cpk (within) and Pp/Ppk (overall)."""
    if not subgrupos:
        return {"error": "Sin datos"}

    flat = np.concatenate([np.asarray(s, dtype=float) for s in subgrupos if len(s) > 0])
    if flat.size < 2:
        return {"error": "Datos insuficientes"}

    media = float(flat.mean())
    sigma_total = float(flat.std(ddof=1))

    # Sigma "within" (estimación a partir del rango promedio)
    rangos = [float(np.ptp(s)) for s in subgrupos if len(s) > 1]
    n = int(np.median([len(s) for s in subgrupos if len(s) > 0]))
    c = _const(n)
    sigma_dentro = (np.mean(rangos) / c["d2"]) if rangos and c["d2"] else sigma_total

    res: dict[str, Any] = {
        "media": media,
        "sigma_dentro": float(sigma_dentro),
        "sigma_total": sigma_total,
        "lsl": lsl,
        "usl": usl,
    }

    # Cp / Cpk requieren ambos límites para Cp
    if lsl is not None and usl is not None and sigma_dentro > 0:
        res["Cp"] = (usl - lsl) / (6 * sigma_dentro)
        res["Cpk"] = min(
            (usl - media) / (3 * sigma_dentro),
            (media - lsl) / (3 * sigma_dentro),
        )
    elif sigma_dentro > 0:
        # Capacidad unilateral
        if usl is not None:
            res["Cpk"] = (usl - media) / (3 * sigma_dentro)
        if lsl is not None:
            res["Cpk"] = (media - lsl) / (3 * sigma_dentro)

    if lsl is not None and usl is not None and sigma_total > 0:
        res["Pp"] = (usl - lsl) / (6 * sigma_total)
        res["Ppk"] = min(
            (usl - media) / (3 * sigma_total),
            (media - lsl) / (3 * sigma_total),
        )

    # Interpretación
    cpk = res.get("Cpk")
    if cpk is not None:
        if cpk < 1:
            res["interpretacion"] = "Proceso NO capaz (Cpk < 1)."
        elif cpk < 1.33:
            res["interpretacion"] = "Proceso marginalmente capaz."
        elif cpk < 1.67:
            res["interpretacion"] = "Proceso capaz."
        else:
            res["interpretacion"] = "Proceso altamente capaz."

    return res

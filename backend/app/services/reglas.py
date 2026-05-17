"""Western Electric rules for SPC + automatic diagnostics."""
from __future__ import annotations

from typing import Any

import numpy as np


def reglas_western_electric(
    valores: list[float],
    cl: float,
    ucl: float,
    lcl: float,
) -> dict[str, list[int]]:
    """Apply the four classic Western Electric rules.

    Returns a dict mapping rule name to indices (0-based) of points that
    violate that rule.
    """
    arr = np.asarray(valores, dtype=float)
    if arr.size == 0:
        return {}
    sigma = (ucl - cl) / 3.0 if ucl > cl else 1.0

    # Zonas
    z_a_sup = (cl + 2 * sigma, ucl)        # 2σ-3σ por encima
    z_a_inf = (lcl, cl - 2 * sigma)        # 2σ-3σ por debajo
    z_b_sup = (cl + sigma, cl + 2 * sigma)
    z_b_inf = (cl - 2 * sigma, cl - sigma)

    def in_range(x: float, lo: float, hi: float) -> bool:
        return lo <= x <= hi

    # Regla 1: 1 punto fuera de los límites de control
    r1 = [i for i, x in enumerate(arr) if x > ucl or x < lcl]

    # Regla 2: 9 puntos consecutivos del mismo lado de la línea central
    r2: list[int] = []
    if arr.size >= 9:
        for i in range(arr.size - 8):
            window = arr[i : i + 9]
            if np.all(window > cl) or np.all(window < cl):
                r2.append(i + 8)

    # Regla 3: 6 puntos consecutivos en aumento o disminución
    r3: list[int] = []
    if arr.size >= 6:
        for i in range(arr.size - 5):
            window = arr[i : i + 6]
            diffs = np.diff(window)
            if np.all(diffs > 0) or np.all(diffs < 0):
                r3.append(i + 5)

    # Regla 4: 2 de 3 puntos consecutivos en zona A (más allá de 2σ del mismo lado)
    r4: list[int] = []
    if arr.size >= 3:
        for i in range(arr.size - 2):
            window = arr[i : i + 3]
            sup = sum(in_range(x, *z_a_sup) for x in window)
            inf = sum(in_range(x, *z_a_inf) for x in window)
            if sup >= 2 or inf >= 2:
                r4.append(i + 2)

    return {
        "regla_1_fuera_limites": r1,
        "regla_2_nueve_mismo_lado": r2,
        "regla_3_seis_tendencia": r3,
        "regla_4_dos_de_tres_zona_a": r4,
    }


def diagnostico_proceso(
    capacidad: dict[str, Any],
    fuera_control: list[int],
    normalidad: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Combine capability + control + normality into a process diagnosis."""
    alertas: list[str] = []
    recomendaciones: list[str] = []

    cpk = capacidad.get("Cpk")
    cp = capacidad.get("Cp")
    if cp is not None and cp < 1:
        alertas.append("Cp < 1: variación mayor que la tolerancia.")
        recomendaciones.append("Reducir la variabilidad del proceso (causas comunes).")
    if cpk is not None and cpk < 1:
        alertas.append("Cpk < 1: el proceso NO es capaz.")
        recomendaciones.append("Revisar centrado del proceso y especificaciones.")
    elif cpk is not None and cpk < 1.33:
        alertas.append("Cpk marginal (1 ≤ Cpk < 1.33).")
        recomendaciones.append("Iniciar plan de mejora.")

    if fuera_control:
        alertas.append(f"{len(fuera_control)} subgrupos fuera de los límites de control.")
        recomendaciones.append(
            "Investigar causas asignables en los puntos fuera de control."
        )

    if normalidad:
        sw = normalidad.get("shapiro_wilk", {})
        if sw and sw.get("normal") is False:
            alertas.append("Datos NO siguen una distribución normal (Shapiro-Wilk).")
            recomendaciones.append(
                "Considerar transformaciones (Box-Cox) o gráficos no paramétricos."
            )

    if not alertas:
        estado = "Bajo control y capaz"
    elif cpk is not None and cpk < 1:
        estado = "Crítico"
    else:
        estado = "Atención"

    return {
        "estado": estado,
        "alertas": alertas,
        "recomendaciones": recomendaciones,
    }

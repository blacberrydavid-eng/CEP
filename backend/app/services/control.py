"""Statistical control charts: X̄-R, X̄-S, P, NP, C, U.

Uses the standard SPC constants (A2, A3, B3, B4, c4, d2, d3, D3, D4)
for subgroup sizes from 2 up to 25.
"""
from __future__ import annotations

from typing import Any

import numpy as np

# Standard SPC constants by subgroup size n
# Source: AIAG SPC manual / Montgomery (commonly tabulated values)
SPC_CONSTANTS: dict[int, dict[str, float]] = {
    2:  {"A2": 1.880, "A3": 2.659, "d2": 1.128, "d3": 0.853, "D3": 0.000, "D4": 3.267, "B3": 0.000, "B4": 3.267, "c4": 0.7979},
    3:  {"A2": 1.023, "A3": 1.954, "d2": 1.693, "d3": 0.888, "D3": 0.000, "D4": 2.574, "B3": 0.000, "B4": 2.568, "c4": 0.8862},
    4:  {"A2": 0.729, "A3": 1.628, "d2": 2.059, "d3": 0.880, "D3": 0.000, "D4": 2.282, "B3": 0.000, "B4": 2.266, "c4": 0.9213},
    5:  {"A2": 0.577, "A3": 1.427, "d2": 2.326, "d3": 0.864, "D3": 0.000, "D4": 2.114, "B3": 0.000, "B4": 2.089, "c4": 0.9400},
    6:  {"A2": 0.483, "A3": 1.287, "d2": 2.534, "d3": 0.848, "D3": 0.000, "D4": 2.004, "B3": 0.030, "B4": 1.970, "c4": 0.9515},
    7:  {"A2": 0.419, "A3": 1.182, "d2": 2.704, "d3": 0.833, "D3": 0.076, "D4": 1.924, "B3": 0.118, "B4": 1.882, "c4": 0.9594},
    8:  {"A2": 0.373, "A3": 1.099, "d2": 2.847, "d3": 0.820, "D3": 0.136, "D4": 1.864, "B3": 0.185, "B4": 1.815, "c4": 0.9650},
    9:  {"A2": 0.337, "A3": 1.032, "d2": 2.970, "d3": 0.808, "D3": 0.184, "D4": 1.816, "B3": 0.239, "B4": 1.761, "c4": 0.9693},
    10: {"A2": 0.308, "A3": 0.975, "d2": 3.078, "d3": 0.797, "D3": 0.223, "D4": 1.777, "B3": 0.284, "B4": 1.716, "c4": 0.9727},
    11: {"A2": 0.285, "A3": 0.927, "d2": 3.173, "d3": 0.787, "D3": 0.256, "D4": 1.744, "B3": 0.321, "B4": 1.679, "c4": 0.9754},
    12: {"A2": 0.266, "A3": 0.886, "d2": 3.258, "d3": 0.778, "D3": 0.283, "D4": 1.717, "B3": 0.354, "B4": 1.646, "c4": 0.9776},
    15: {"A2": 0.223, "A3": 0.789, "d2": 3.472, "d3": 0.756, "D3": 0.347, "D4": 1.653, "B3": 0.428, "B4": 1.572, "c4": 0.9823},
    20: {"A2": 0.180, "A3": 0.680, "d2": 3.735, "d3": 0.729, "D3": 0.415, "D4": 1.585, "B3": 0.510, "B4": 1.490, "c4": 0.9869},
    25: {"A2": 0.153, "A3": 0.606, "d2": 3.931, "d3": 0.708, "D3": 0.459, "D4": 1.541, "B3": 0.565, "B4": 1.435, "c4": 0.9896},
}


def _const(n: int) -> dict[str, float]:
    """Return SPC constants for subgroup size n (uses nearest tabulated)."""
    if n in SPC_CONSTANTS:
        return SPC_CONSTANTS[n]
    keys = sorted(SPC_CONSTANTS.keys())
    nearest = min(keys, key=lambda k: abs(k - n))
    return SPC_CONSTANTS[nearest]


# ---------------------------------------------------------------------------
# Variables: X̄-R y X̄-S
# ---------------------------------------------------------------------------
def grafico_x_r(subgrupos: list[list[float]]) -> dict[str, Any]:
    """X̄-R chart. Each element of subgrupos is a list of measurements."""
    if not subgrupos:
        return {"error": "Sin subgrupos"}
    arr = [np.asarray(s, dtype=float) for s in subgrupos if len(s) > 0]
    if not arr:
        return {"error": "Sin subgrupos"}

    n = int(np.median([len(s) for s in arr]))
    k = len(arr)
    medias = [float(s.mean()) for s in arr]
    rangos = [float(s.max() - s.min()) for s in arr]

    x_dbar = float(np.mean(medias))
    r_bar = float(np.mean(rangos))
    c = _const(n)

    ucl_x = x_dbar + c["A2"] * r_bar
    lcl_x = x_dbar - c["A2"] * r_bar
    ucl_r = c["D4"] * r_bar
    lcl_r = c["D3"] * r_bar

    return {
        "tipo": "X-R",
        "n": n,
        "k": k,
        "medias": medias,
        "rangos": rangos,
        "x_doble_barra": x_dbar,
        "r_barra": r_bar,
        "limites_x": {"LCL": lcl_x, "CL": x_dbar, "UCL": ucl_x},
        "limites_r": {"LCL": lcl_r, "CL": r_bar, "UCL": ucl_r},
        "fuera_control_x": [i for i, m in enumerate(medias) if m > ucl_x or m < lcl_x],
        "fuera_control_r": [i for i, r in enumerate(rangos) if r > ucl_r or r < lcl_r],
        "sigma_estimada": r_bar / c["d2"] if c["d2"] else None,
    }


def grafico_x_s(subgrupos: list[list[float]]) -> dict[str, Any]:
    """X̄-S chart (preferred for n > 10)."""
    if not subgrupos:
        return {"error": "Sin subgrupos"}
    arr = [np.asarray(s, dtype=float) for s in subgrupos if len(s) > 1]
    if not arr:
        return {"error": "Subgrupos demasiado pequeños"}

    n = int(np.median([len(s) for s in arr]))
    k = len(arr)
    medias = [float(s.mean()) for s in arr]
    sds = [float(s.std(ddof=1)) for s in arr]

    x_dbar = float(np.mean(medias))
    s_bar = float(np.mean(sds))
    c = _const(n)

    ucl_x = x_dbar + c["A3"] * s_bar
    lcl_x = x_dbar - c["A3"] * s_bar
    ucl_s = c["B4"] * s_bar
    lcl_s = c["B3"] * s_bar

    return {
        "tipo": "X-S",
        "n": n,
        "k": k,
        "medias": medias,
        "desviaciones": sds,
        "x_doble_barra": x_dbar,
        "s_barra": s_bar,
        "limites_x": {"LCL": lcl_x, "CL": x_dbar, "UCL": ucl_x},
        "limites_s": {"LCL": lcl_s, "CL": s_bar, "UCL": ucl_s},
        "fuera_control_x": [i for i, m in enumerate(medias) if m > ucl_x or m < lcl_x],
        "fuera_control_s": [i for i, sd in enumerate(sds) if sd > ucl_s or sd < lcl_s],
        "sigma_estimada": s_bar / c["c4"] if c["c4"] else None,
    }


# ---------------------------------------------------------------------------
# Atributos: P, NP, C, U
# ---------------------------------------------------------------------------
def grafico_p(n_inspeccionados: list[int], n_defectos: list[int]) -> dict[str, Any]:
    """P chart — proporción de no conformes (n puede variar)."""
    n_arr = np.asarray(n_inspeccionados, dtype=float)
    d_arr = np.asarray(n_defectos, dtype=float)
    if n_arr.size == 0 or n_arr.sum() == 0:
        return {"error": "Sin datos"}

    proporciones = np.where(n_arr > 0, d_arr / n_arr, 0.0)
    p_bar = float(d_arr.sum() / n_arr.sum())
    sigma_p = np.sqrt(p_bar * (1 - p_bar) / n_arr)

    ucl = np.clip(p_bar + 3 * sigma_p, 0, 1)
    lcl = np.clip(p_bar - 3 * sigma_p, 0, 1)

    return {
        "tipo": "P",
        "k": int(n_arr.size),
        "proporciones": proporciones.tolist(),
        "p_barra": p_bar,
        "limites": {"LCL": lcl.tolist(), "CL": p_bar, "UCL": ucl.tolist()},
        "fuera_control": [
            i for i, p in enumerate(proporciones) if p > ucl[i] or p < lcl[i]
        ],
    }


def grafico_np(n: int, n_defectos: list[int]) -> dict[str, Any]:
    """NP chart — número de no conformes (n constante)."""
    if n <= 0 or not n_defectos:
        return {"error": "Sin datos"}
    d_arr = np.asarray(n_defectos, dtype=float)
    p_bar = float(d_arr.mean() / n)
    np_bar = float(d_arr.mean())
    sigma = np.sqrt(n * p_bar * (1 - p_bar))

    ucl = max(0.0, np_bar + 3 * sigma)
    lcl = max(0.0, np_bar - 3 * sigma)

    return {
        "tipo": "NP",
        "k": int(d_arr.size),
        "n_defectos": d_arr.tolist(),
        "np_barra": np_bar,
        "limites": {"LCL": lcl, "CL": np_bar, "UCL": ucl},
        "fuera_control": [i for i, x in enumerate(d_arr) if x > ucl or x < lcl],
    }


def grafico_c(defectos_por_unidad: list[int]) -> dict[str, Any]:
    """C chart — defectos por unidad (tamaño de muestra constante)."""
    if not defectos_por_unidad:
        return {"error": "Sin datos"}
    arr = np.asarray(defectos_por_unidad, dtype=float)
    c_bar = float(arr.mean())
    sigma = np.sqrt(c_bar)

    ucl = max(0.0, c_bar + 3 * sigma)
    lcl = max(0.0, c_bar - 3 * sigma)

    return {
        "tipo": "C",
        "k": int(arr.size),
        "defectos": arr.tolist(),
        "c_barra": c_bar,
        "limites": {"LCL": lcl, "CL": c_bar, "UCL": ucl},
        "fuera_control": [i for i, x in enumerate(arr) if x > ucl or x < lcl],
    }


def grafico_u(n_inspeccionados: list[int], n_defectos: list[int]) -> dict[str, Any]:
    """U chart — defectos por unidad (tamaño de muestra variable)."""
    n_arr = np.asarray(n_inspeccionados, dtype=float)
    d_arr = np.asarray(n_defectos, dtype=float)
    if n_arr.size == 0 or n_arr.sum() == 0:
        return {"error": "Sin datos"}

    u_i = np.where(n_arr > 0, d_arr / n_arr, 0.0)
    u_bar = float(d_arr.sum() / n_arr.sum())
    sigma_u = np.sqrt(u_bar / n_arr)

    ucl = np.maximum(0.0, u_bar + 3 * sigma_u)
    lcl = np.maximum(0.0, u_bar - 3 * sigma_u)

    return {
        "tipo": "U",
        "k": int(n_arr.size),
        "u_i": u_i.tolist(),
        "u_barra": u_bar,
        "limites": {"LCL": lcl.tolist(), "CL": u_bar, "UCL": ucl.tolist()},
        "fuera_control": [
            i for i, u in enumerate(u_i) if u > ucl[i] or u < lcl[i]
        ],
    }

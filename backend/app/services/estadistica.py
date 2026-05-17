"""Descriptive statistics and normality tests."""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy import stats


def descriptiva(valores: list[float]) -> dict[str, float | int | None]:
    """Return descriptive statistics for a 1D series."""
    s = pd.Series(valores, dtype=float).dropna()
    n = int(s.size)
    if n == 0:
        return {"n": 0}

    moda_vals = s.mode()
    moda = float(moda_vals.iloc[0]) if not moda_vals.empty else None
    media = float(s.mean())
    std = float(s.std(ddof=1)) if n > 1 else 0.0

    return {
        "n": n,
        "media": media,
        "mediana": float(s.median()),
        "moda": moda,
        "desviacion_estandar": std,
        "varianza": float(s.var(ddof=1)) if n > 1 else 0.0,
        "minimo": float(s.min()),
        "maximo": float(s.max()),
        "rango": float(s.max() - s.min()),
        "coef_variacion": float(std / media) if media else 0.0,
        "q1": float(s.quantile(0.25)),
        "q3": float(s.quantile(0.75)),
    }


def detectar_outliers_iqr(valores: list[float]) -> list[float]:
    """Return outliers based on the 1.5*IQR rule."""
    s = pd.Series(valores, dtype=float).dropna()
    if s.size < 4:
        return []
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return s[(s < low) | (s > high)].tolist()


def pruebas_normalidad(valores: list[float]) -> dict[str, dict[str, Any]]:
    """Apply Shapiro-Wilk, Anderson-Darling and Kolmogorov-Smirnov.

    All tests use alpha = 0.05.
    """
    arr = np.asarray(valores, dtype=float)
    arr = arr[~np.isnan(arr)]
    if arr.size < 3:
        return {"error": {"mensaje": "Se requieren al menos 3 datos."}}

    out: dict[str, dict[str, Any]] = {}

    # Shapiro-Wilk (recommended n <= 5000)
    try:
        sw_stat, sw_p = stats.shapiro(arr)
        out["shapiro_wilk"] = {
            "estadistico": float(sw_stat),
            "p_valor": float(sw_p),
            "normal": bool(sw_p > 0.05),
        }
    except Exception as e:  # pragma: no cover
        out["shapiro_wilk"] = {"error": str(e)}

    # Anderson-Darling
    try:
        ad = stats.anderson(arr, dist="norm")
        # critical value at significance 5% is index 2 in scipy
        critico_5 = float(ad.critical_values[2])
        out["anderson_darling"] = {
            "estadistico": float(ad.statistic),
            "valor_critico_5pct": critico_5,
            "normal": bool(ad.statistic < critico_5),
        }
    except Exception as e:  # pragma: no cover
        out["anderson_darling"] = {"error": str(e)}

    # Kolmogorov-Smirnov vs N(media, std)
    try:
        mu, sigma = float(arr.mean()), float(arr.std(ddof=1))
        if sigma > 0:
            ks_stat, ks_p = stats.kstest(arr, "norm", args=(mu, sigma))
            out["kolmogorov_smirnov"] = {
                "estadistico": float(ks_stat),
                "p_valor": float(ks_p),
                "normal": bool(ks_p > 0.05),
            }
        else:
            out["kolmogorov_smirnov"] = {"error": "Desviación estándar = 0"}
    except Exception as e:  # pragma: no cover
        out["kolmogorov_smirnov"] = {"error": str(e)}

    return out

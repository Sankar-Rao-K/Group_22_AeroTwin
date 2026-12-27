"""Helpers for evaluating 1D thermal penetration depth vs conductivity."""
from __future__ import annotations

import numpy as np
from math import erfc


def penetration_mm(x_m: np.ndarray, temp_k: np.ndarray, threshold_k: float = 1.0) -> float:
    t_base = float(temp_k[-1])
    warmed = x_m[temp_k >= t_base + threshold_k]
    if warmed.size == 0:
        return 0.0
    return float(warmed[-1] * 1000.0)


def _semi_infinite_temp(x_m: np.ndarray, t_s: float, t_init: float, t_hot: float, alpha: float) -> np.ndarray:
    denom = 2.0 * np.sqrt(alpha * t_s)
    return t_init + (t_hot - t_init) * np.array([erfc(float(xi) / denom) for xi in x_m])


def rod_bracket(config: dict, k_800k: float) -> dict[str, dict]:
    mat = config["material"]
    rho = float(mat["density"])
    cp = float(
        mat.get("specific_heat")
        or mat.get("specific_heat_capacity")
        or mat.get("heat_capacity")
        or mat.get("cp")
        or 435.0
    )
    k_21c = float(mat["thermal_conductivity"])
    bc = config.get("boundary_conditions", {})
    t_init = float(config.get("initial_conditions", {}).get("T_init", bc.get("cold_boundary_temperature", 300.0)))
    t_hot = float(bc.get("hot_boundary_temperature", bc.get("T_hot", 800.0)))

    x_m = np.linspace(0.0, 0.05, 501)
    t_s = 10.0

    results = {}
    for label, k_val in [("k_21C", k_21c), ("k_800K", k_800k)]:
        alpha = k_val / (rho * cp)
        temps = _semi_infinite_temp(x_m, t_s, t_init, t_hot, alpha)
        idx_4mm = int(np.argmin(np.abs(x_m - 0.004)))
        results[label] = {
            "warmed_by_1K_reaches_mm": penetration_mm(x_m, temps, threshold_k=1.0),
            "T_at_10s_K": {
                "4 mm": float(temps[idx_4mm]),
            },
        }
    return results

"""Temperature-dependent thermal conductivity table (SMC-045 / Inconel 718 reference)."""
from __future__ import annotations

import numpy as np

# 1 Btu·in / (ft²·h·°F) = 0.144227889 W/(m·K)
BTU_IN_PER_FT2_H_F = 0.144227889

# Column 2 temperatures (°F) and thermal conductivity (Btu·in/(ft²·h·°F))
_TEMP_F = np.array([70.0, 200.0, 400.0, 600.0, 800.0, 1000.0, 1200.0, 1400.0, 1600.0, 1800.0, 2000.0])
_K_COL2_BTU = np.array([79.0, 88.0, 101.0, 114.0, 127.0, 136.0, 151.0, 163.0, 175.0, 187.0, 199.0])


def fahrenheit_to_kelvin(t_f: float | np.ndarray) -> float | np.ndarray:
    return (t_f - 32.0) * (5.0 / 9.0) + 273.15


def kelvin_to_fahrenheit(t_k: float | np.ndarray) -> float | np.ndarray:
    return (t_k - 273.15) * (9.0 / 5.0) + 32.0


def load_table(column: int = 2) -> tuple[np.ndarray, np.ndarray]:
    if column != 2:
        raise ValueError(f"Unsupported table column: {column}. Only column 2 is available.")
    t_k = fahrenheit_to_kelvin(_TEMP_F)
    k_w_mk = _K_COL2_BTU * BTU_IN_PER_FT2_H_F
    return t_k, k_w_mk


def conductivity(temp_k: float, column: int = 2) -> float:
    t_k, k_w_mk = load_table(column)
    if temp_k < t_k[0] or temp_k > t_k[-1]:
        raise ValueError(f"Temperature {temp_k} K is outside table bounds [{t_k[0]:.3f}, {t_k[-1]:.3f}] K.")
    return float(np.interp(temp_k, t_k, k_w_mk))


def range_summary(config: dict) -> dict[str, float]:
    t_init = float(config.get("initial_conditions", {}).get("T_init", 294.261))
    t_hot = float(config.get("boundary_conditions", {}).get("T_hot", 800.0))
    t_k, _ = load_table(2)
    k_low = conductivity(max(t_init, float(t_k[0])))
    k_high = conductivity(min(t_hot, float(t_k[-1])))
    k_ratio = k_high / k_low
    return {
        "k_low_W_mK": k_low,
        "k_high_W_mK": k_high,
        "k_ratio": k_ratio,
        "depth_ratio_sqrt": k_ratio ** 0.5,
    }

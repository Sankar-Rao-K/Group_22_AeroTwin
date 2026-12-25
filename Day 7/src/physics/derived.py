"""Quantities derived from the config (Ritika, 12 Dec 2026).

alpha tells how fast temperature changes spread; the others turn it into
distances and times we can compare with the 10 s window and the 0.1 m rod.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.special import erfcinv


def alpha(config: dict) -> float:
    """Thermal diffusivity alpha = k / (rho * cp) in m^2/s."""
    m = config["material"]
    return float(m["thermal_conductivity"]) / (float(m["density"]) * float(m["specific_heat_capacity"]))


def diffusion_length(alpha_value: float, t: float) -> float:
    """sqrt(alpha * t) in metres: the typical distance heat spreads in time t."""
    return math.sqrt(alpha_value * max(t, 0.0))


def heated_depth(alpha_value: float, t: float, share: float = 0.01) -> float:
    """Depth where a sudden surface rise has reached `share` of its size (thick body).

    Solves erfc(x / (2 sqrt(alpha t))) = share; for share = 1 % this is about 3.64 sqrt(alpha t).
    """
    if not 0 < share < 1:
        raise ValueError("share must be between 0 and 1")
    return 2.0 * diffusion_length(alpha_value, t) * float(erfcinv(share))


def fourier_number(alpha_value: float, t: float, length: float) -> float:
    """alpha * t / L^2: below about 0.05, heat has not crossed the length L."""
    return alpha_value * t / length**2


def time_to_cross(length: float, alpha_value: float) -> float:
    """L^2 / alpha in seconds: time scale for heat to cross the length L."""
    return length**2 / alpha_value


def ramp(t, ramp_seconds: float):
    """Heating ramp: 0 at t = 0, rising linearly to 1 at ramp_seconds, then 1."""
    return np.clip(np.asarray(t, dtype=float) / ramp_seconds, 0.0, 1.0)


def hot_temperature(config: dict, t):
    """Temperature of the heated edge at time t (K)."""
    c = config["conditions"]
    t0, th = float(c["initial_temperature"]), float(c["hot_boundary_temperature"])
    return t0 + (th - t0) * ramp(t, float(c["heating_ramp_seconds"]))


def summary(config: dict) -> dict:
    a = alpha(config)
    d = float(config["simulation"]["duration"])
    L = float(config["geometry"]["length"])
    W = float(config["geometry"]["width"])
    return {
        "alpha_m2_per_s": a,
        "diffusion_length_mm": 1000 * diffusion_length(a, d),
        "heated_depth_1pct_mm": 1000 * heated_depth(a, d),
        "fourier_number_rod": fourier_number(a, d, L),
        "fourier_number_plate_width": fourier_number(a, d, W),
        "time_to_cross_rod_s": time_to_cross(L, a),
    }


if __name__ == "__main__":
    from .config import load_config
    for k, v in summary(load_config()).items():
        print(f"{k:28s} {v:.4g}")

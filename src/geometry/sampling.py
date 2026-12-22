"""Point sampling for the PINN: interior, surface (with normals), caps (owners: Ritika, Shankar).

All points are (x, y, z) in metres. The NACA 00xx blade is described exactly
by |y| <= y_t(x), 0 <= x <= c, 0 <= z <= span, so no mesh queries are needed.
"""

from __future__ import annotations

import numpy as np

from .naca import half_thickness, parse_code


def half_thickness_slope(x, chord: float, t_ratio: float):
    """Analytic dy_t/dx for the symmetric NACA thickness curve."""
    s = np.clip(np.asarray(x, dtype=float) / chord, 1e-12, 1.0)
    return 5.0 * t_ratio * (0.14845 / np.sqrt(s) - 0.1260 - 0.7032*s + 0.8529*s**2 - 0.4144*s**3)


def _blade_dims(spec: dict):
    return float(spec["chord"]), float(spec["span"]), parse_code(spec.get("profile", "NACA 0012"))


def blade_interior(spec: dict, n: int, rng: np.random.Generator, le_fraction: float = 0.0,
                   le_scale: float = 0.3) -> np.ndarray:
    """Uniform interior points; `le_fraction` of them packed towards the leading edge.

    Leading-edge points use x = c * le_scale * u^2, so they crowd where heat enters.
    """
    c, s, t = _blade_dims(spec)
    n_le = int(round(le_fraction * n))
    n_uni = n - n_le
    pts = []
    have = 0
    while have < n_uni:
        m = max(2 * (n_uni - have), 1000)
        x = rng.uniform(0, c, m)
        y = rng.uniform(-0.5 * t * c, 0.5 * t * c, m)
        z = rng.uniform(0, s, m)
        keep = np.abs(y) <= half_thickness(x, c, t)
        block = np.column_stack((x, y, z))[keep]
        pts.append(block)
        have += len(block)
    uni = np.vstack(pts)[:n_uni] if n_uni else np.empty((0, 3))
    if n_le:
        x = c * le_scale * rng.uniform(0, 1, n_le) ** 2
        y = rng.uniform(-1, 1, n_le) * half_thickness(x, c, t)
        z = rng.uniform(0, s, n_le)
        uni = np.vstack((uni, np.column_stack((x, y, z))))
    return uni


def _arc_table(c: float, t: float, m: int = 4000):
    beta = np.linspace(0, np.pi, m)
    x = 0.5 * c * (1 - np.cos(beta))
    y = half_thickness(x, c, t)
    ds = np.hypot(np.diff(x), np.diff(y))
    cum = np.concatenate(([0.0], np.cumsum(ds)))
    return x, cum


def blade_side_surface(spec: dict, n: int, rng: np.random.Generator,
                       x_range: tuple[float, float] | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Points on the curved side surface, uniform by area; returns (points, outward normals).

    x_range = (x_min, x_max) in metres keeps only that chord band (by arc length).
    """
    c, s, t = _blade_dims(spec)
    x_tab, cum = _arc_table(c, t)
    lo, hi = (0.0, c) if x_range is None else x_range
    a_lo, a_hi = np.interp([lo, hi], x_tab, cum)
    arc = rng.uniform(a_lo, a_hi, n)
    x = np.interp(arc, cum, x_tab)
    side = np.where(rng.uniform(0, 1, n) < 0.5, 1.0, -1.0)
    y = side * half_thickness(x, c, t)
    z = rng.uniform(0, s, n)
    slope = half_thickness_slope(x, c, t)
    nx_, ny_ = -slope, side * np.ones(n)
    norm = np.hypot(nx_, ny_)
    normals = np.column_stack((nx_ / norm, ny_ / norm, np.zeros(n)))
    return np.column_stack((x, y, z)), normals


def blade_caps(spec: dict, n: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Points on the root (z = 0) and tip (z = span) caps with outward normals."""
    c, s, t = _blade_dims(spec)
    pts = []
    have = 0
    while have < n:
        m = max(2 * (n - have), 500)
        x = rng.uniform(0, c, m)
        y = rng.uniform(-0.5 * t * c, 0.5 * t * c, m)
        keep = np.abs(y) <= half_thickness(x, c, t)
        pts.append(np.column_stack((x, y))[keep])
        have += int(keep.sum())
    xy = np.vstack(pts)[:n]
    top = rng.uniform(0, 1, n) < 0.5
    z = np.where(top, s, 0.0)
    normals = np.column_stack((np.zeros(n), np.zeros(n), np.where(top, 1.0, -1.0)))
    return np.column_stack((xy, z)), normals


def plate_front_weighted(config: dict, n: int, rng: np.random.Generator, front_fraction: float = 0.5,
                         depth_factor: float = 4.0) -> np.ndarray:
    """2D (x, y, t) interior points; a share packed into the heated band 4*sqrt(alpha*t_end)."""
    from ..physics.derived import alpha
    L, W = float(config["geometry"]["length"]), float(config["geometry"]["width"])
    T = float(config["simulation"]["duration"])
    band = min(L, depth_factor * np.sqrt(alpha(config) * T))
    nf = int(round(front_fraction * n))
    x = np.concatenate((rng.uniform(0, L, n - nf), rng.uniform(0, band, nf)))
    y = rng.uniform(0, W, n)
    t = rng.uniform(0, T, n)
    return np.column_stack((x, y, t))

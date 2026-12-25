from __future__ import annotations

import numpy as np


def plate_sensor_grid(
    x_bounds: tuple[float, float],
    y_bounds: tuple[float, float],
    nx: int = 5,
    ny: int = 4,
    margin_fraction: float = 0.05,
) -> np.ndarray:
    """Return an (nx * ny, 2) uniform interior sensor grid strictly inside bounds."""
    if nx < 1 or ny < 1:
        raise ValueError("nx and ny must be >= 1")
    if not (0.0 <= margin_fraction < 0.5):
        raise ValueError("margin_fraction must be in [0, 0.5)")

    x0, x1 = x_bounds
    y0, y1 = y_bounds
    dx = (x1 - x0) * margin_fraction
    dy = (y1 - y0) * margin_fraction

    xs = np.linspace(x0 + dx, x1 - dx, nx) if nx > 1 else np.array([(x0 + x1) / 2.0])
    ys = np.linspace(y0 + dy, y1 - dy, ny) if ny > 1 else np.array([(y0 + y1) / 2.0])

    xx, yy = np.meshgrid(xs, ys, indexing="xy")
    return np.column_stack([xx.ravel(), yy.ravel()])


def leading_edge_packed_sensors(
    x_bounds: tuple[float, float],
    y_bounds: tuple[float, float],
    n_sensors: int = 20,
    front_band_m: float = 0.0226,
    front_fraction: float = 0.6,
    seed: int = 2026,
) -> np.ndarray:
    """Sample deterministic sensor locations with front_fraction packed near x_bounds[0]."""
    if n_sensors < 1:
        raise ValueError("n_sensors must be >= 1")
    if not (0.0 <= front_fraction <= 1.0):
        raise ValueError("front_fraction must be in [0, 1]")

    x0, x1 = x_bounds
    y0, y1 = y_bounds
    band_hi = min(x0 + front_band_m, x1)

    rng = np.random.default_rng(seed)
    n_front = int(round(n_sensors * front_fraction))
    n_back = n_sensors - n_front

    parts = []
    if n_front > 0:
        xf = rng.uniform(x0, band_hi, size=n_front)
        yf = rng.uniform(y0, y1, size=n_front)
        parts.append(np.column_stack([xf, yf]))
    if n_back > 0:
        xb = rng.uniform(band_hi, x1, size=n_back)
        yb = rng.uniform(y0, y1, size=n_back)
        parts.append(np.column_stack([xb, yb]))

    return np.vstack(parts)

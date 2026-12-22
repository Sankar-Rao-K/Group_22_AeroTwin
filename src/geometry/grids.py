"""Structured grids, the shared row rule and 3D node IDs (Shankar, 11-12 Dec 2026).

Conventions (docs/conventions.md):
  * input order (x, y, t): time last
  * arrays stored as (t, x) or (t, y, x): x changes fastest
  * flattened row (2D) = (n * ny + j) * nx + i
  * 3D node id = i + nx * (j + ny * k)
"""

from __future__ import annotations

import numpy as np


def axis(length: float, points: int) -> np.ndarray:
    """Evenly spaced points from 0 to length, both ends included."""
    if points < 2 or length <= 0:
        raise ValueError("need length > 0 and at least 2 points")
    return np.linspace(0.0, float(length), int(points))


def time_levels(duration: float, dt: float) -> np.ndarray:
    """Equal steps no larger than dt covering [0, duration], both ends included."""
    if duration <= 0 or dt <= 0:
        raise ValueError("duration and dt must be positive")
    steps = max(1, int(np.ceil(duration / dt - 1e-12)))
    return np.linspace(0.0, float(duration), steps + 1)


def rod_grid(config: dict, nx: int = 51) -> np.ndarray:
    return axis(config["geometry"]["length"], nx)


def plate_grid(config: dict, nx: int = 51, ny: int = 26) -> tuple[np.ndarray, np.ndarray]:
    return axis(config["geometry"]["length"], nx), axis(config["geometry"]["width"], ny)


def row_index(n, j, i, nx: int, ny: int):
    """Flattened row of node (n, j, i) for arrays shaped (nt, ny, nx)."""
    return (np.asarray(n) * ny + np.asarray(j)) * nx + np.asarray(i)


def unflatten_row(row, nx: int, ny: int):
    """Inverse of row_index: returns (n, j, i)."""
    row = np.asarray(row)
    return row // (nx * ny), (row // nx) % ny, row % nx


def space_time_points(x, t, y=None) -> np.ndarray:
    """Every (x, [y], t) combination, ordered time first, then y, then x (same order as the CSV files)."""
    if y is None:
        T, X = np.meshgrid(t, x, indexing="ij")
        return np.column_stack((X.ravel(), T.ravel()))
    T, Y, X = np.meshgrid(t, y, x, indexing="ij")
    return np.column_stack((X.ravel(), Y.ravel(), T.ravel()))


# --------------------------------------------------------------------------- 3D (Day 3)

def node_id(i, j, k, nx: int, ny: int):
    """3D node ID from (i, j, k): id = i + nx * (j + ny * k), x fastest (docs/conventions.md)."""
    return np.asarray(i) + nx * (np.asarray(j) + ny * np.asarray(k))


def ijk(node, nx: int, ny: int):
    """Inverse of node_id: returns (i, j, k)."""
    node = np.asarray(node)
    return node % nx, (node // nx) % ny, node // (nx * ny)


def box_grid(extent, shape) -> np.ndarray:
    """(nz * ny * nx, 3) points in (x, y, z) order with x fastest.

    extent = (length_x, length_y, length_z) in metres, shape = (nx, ny, nz).
    Row number of point (i, j, k) equals node_id(i, j, k, nx, ny).
    """
    if len(extent) != 3 or len(shape) != 3:
        raise ValueError("extent and shape need three values each")
    xs = [axis(e, n) for e, n in zip(extent, shape)]
    Z, Y, X = np.meshgrid(xs[2], xs[1], xs[0], indexing="ij")
    return np.column_stack((X.ravel(), Y.ravel(), Z.ravel()))


def memory_bytes(nodes: int, time_levels_count: int, bytes_per_value: int = 8) -> int:
    """Memory for one stored field: nodes x time levels x bytes per value."""
    return int(nodes) * int(time_levels_count) * bytes_per_value

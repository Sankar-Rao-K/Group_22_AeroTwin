"""Test-only subset of Shankar's grids.py at branch Sankar, commit f757702.
Production code imports src.geometry.grids; this snapshot is for explicit fixture runs.
"""
import numpy as np


def axis(length, points):
    if points < 2 or length <= 0:
        raise ValueError("need length > 0 and at least 2 points")
    return np.linspace(0.0, float(length), int(points))


def time_levels(duration, dt):
    if duration <= 0 or dt <= 0:
        raise ValueError("duration and dt must be positive")
    steps = max(1, int(np.ceil(duration / dt - 1e-12)))
    return np.linspace(0.0, float(duration), steps + 1)


def rod_grid(config, nx=51):
    return axis(config["geometry"]["length"], nx)


def plate_grid(config, nx=51, ny=26):
    return axis(config["geometry"]["length"], nx), axis(config["geometry"]["width"], ny)

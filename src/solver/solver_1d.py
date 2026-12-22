"""Constant-diffusivity transient rod solver using Shankar's shared grids."""
import math
import numpy as np
from .stability import stable_dt


def thermal_diffusivity(config):
    m = config['material']
    values = [m[k] for k in ("thermal_conductivity", "density", "specific_heat_capacity")]
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > 0 for v in values):
        raise ValueError("Material properties must be finite and positive")
    alpha = values[0] / (values[1] * values[2])
    if not math.isfinite(alpha) or alpha <= 0:
        raise ValueError('Thermal diffusivity must be finite and positive')
    return alpha


def hot_boundary(conditions, t):
    start = conditions['initial_temperature']
    ramp = conditions['heating_ramp_seconds']
    if not math.isfinite(ramp) or ramp <= 0:
        raise ValueError('Heating ramp must be finite and positive')
    return start + (conditions['hot_boundary_temperature'] - start) * np.clip(t / ramp, 0, 1)


def step_1d(old, r, left, right):
    new = old.copy()
    new[1:-1] = old[1:-1] + r * (old[2:] - 2 * old[1:-1] + old[:-2])
    new[0], new[-1] = left, right
    return new


def rod_time_grid(config, nx, requested_dt, *, grid_api=None):
    # Shared geometry interface lives on Shankar's branch until merged.
    if grid_api is None:
        from src.geometry import grids as grid_api
    if not isinstance(nx, int) or isinstance(nx, bool) or nx < 3:
        raise ValueError('At least three rod nodes required')
    alpha = thermal_diffusivity(config)
    x = grid_api.rod_grid(config, nx)
    dx = x[1] - x[0]
    cap = stable_dt(requested_dt, alpha, dx)
    duration = config['simulation']['duration']
    if math.ceil(duration / cap + 1) * nx > 10_000_000:
        raise ValueError('Temperature history exceeds prototype memory limit')
    t = grid_api.time_levels(duration, cap)
    return x, t, alpha * (t[1] - t[0]) / dx**2


def solve_1d(config, nx=51, requested_dt=.1, *, grid_api=None):
    """Accept a config validated by src.physics.config; return x,t,H[t,x]."""
    x, t, r = rod_time_grid(config, nx, requested_dt, grid_api=grid_api)
    c = config['conditions']
    if c['cold_boundary_temperature'] != c['initial_temperature']:
        raise ValueError('Cold boundary must equal initial temperature')
    if c['hot_boundary_temperature'] < c['initial_temperature']:
        raise ValueError('Hot boundary must not be colder than initial')
    history = np.empty((len(t), len(x)), dtype=np.float64)
    history[0] = c['initial_temperature']
    for n in range(1, len(t)):
        history[n] = step_1d(history[n-1], r, hot_boundary(c, t[n]), c['cold_boundary_temperature'])
    return x, t, history

"""Reference-solver evaluation helpers for forward PINN outputs."""
from __future__ import annotations

import numpy as np

from ..geometry.grids import space_time_points
from ..solver.solver_1d import solve_1d
from .train import error_metrics


def evaluate_rod(model, config: dict, nx: int = 101, requested_dt: float = 0.1) -> dict:
    """Evaluate model temperatures against the 1D finite-difference field in kelvin."""
    x, times, reference = solve_1d(config, nx=nx, requested_dt=requested_dt)
    inputs = space_time_points(x, times)
    prediction = np.asarray(model.predict(inputs)).reshape(reference.shape)
    metrics = error_metrics(prediction, reference, t0=float(config['conditions']['initial_temperature']))
    metrics.update({'shape':list(reference.shape),'nx':int(nx),'nt':int(len(times)),
                    'max_time_s':float(times[-1]),'alpha_m2_s':float(config['material']['thermal_conductivity']) /
                    (float(config['material']['density'])*float(config['material']['specific_heat_capacity']))})
    return {'metrics':metrics,'x_m':x,'time_s':times,'reference_K':reference,'prediction_K':prediction}

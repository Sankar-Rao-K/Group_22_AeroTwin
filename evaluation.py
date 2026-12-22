"""Compare PINN predictions with Babur's finite-difference reference (Pavan, 19-20 Dec 2026).

Errors are in kelvin. Most of the domain stays at 300 K for the whole 10 s, so an error averaged over
every node looks small even when the heated region is wrong. Each evaluation therefore also reports
the same metrics over the "warmed" nodes only (reference above T0 + 1 K).
"""
from __future__ import annotations

import numpy as np

from ..geometry.grids import space_time_points
from ..physics.derived import alpha as alpha_of
from ..solver.solver_1d import solve_1d
from ..solver.solver_2d import solve_2d
from .train import error_metrics


def _metrics(prediction, reference, t0: float) -> dict:
    out = error_metrics(prediction, reference, t0=t0)
    warm = reference > t0 + 1.0
    out["warmed_share"] = float(warm.mean())
    if warm.any():
        out.update({f"warmed_{k}": v for k, v in error_metrics(prediction[warm], reference[warm], t0=t0).items()})
    out.update({f"final_{k}": v for k, v in error_metrics(prediction[-1], reference[-1], t0=t0).items()})
    return out


def evaluate_rod(model, config: dict, nx: int = 101, requested_dt: float = 0.1) -> dict:
    """Evaluate model temperatures against the 1D finite-difference field in kelvin."""
    x, times, reference = solve_1d(config, nx=nx, requested_dt=requested_dt)
    prediction = np.asarray(model.predict(space_time_points(x, times))).reshape(reference.shape)
    t0 = float(config["conditions"]["initial_temperature"])
    metrics = _metrics(prediction, reference, t0)
    metrics.update({"shape": list(reference.shape), "nx": int(nx), "nt": int(len(times)),
                    "max_time_s": float(times[-1]), "alpha_m2_s": alpha_of(config)})
    return {"metrics": metrics, "x_m": x, "time_s": times, "reference_K": reference, "prediction_K": prediction}


def evaluate_plate(model, config: dict, nx: int = 51, ny: int = 26, requested_dt: float = 0.1,
                   partial: dict | None = None) -> dict:
    """Evaluate a plate model (inputs x, y, t) against Babur's 2D solver.

    partial defaults to config["boundaries"]["plate_partial"] (the true 2D case); pass {} for the
    whole-edge case.
    """
    if partial is None:
        partial = config["boundaries"]["plate_partial"]
    x, y, times, reference = solve_2d(config, nx, ny, requested_dt, partial=partial or None)
    prediction = np.asarray(model.predict(space_time_points(x, times, y=y))).reshape(reference.shape)
    t0 = float(config["conditions"]["initial_temperature"])
    metrics = _metrics(prediction, reference, t0)
    metrics.update({"shape": list(reference.shape), "nx": int(nx), "ny": int(ny), "nt": int(len(times)),
                    "max_time_s": float(times[-1]), "alpha_m2_s": alpha_of(config),
                    "case": "plate_partial_2d" if partial else "plate_default_2d"})
    return {"metrics": metrics, "x_m": x, "y_m": y, "time_s": times, "reference_K": reference,
            "prediction_K": prediction}

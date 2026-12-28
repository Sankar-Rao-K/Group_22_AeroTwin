"""Evaluate forward PINN predictions against Babur's numerical reference.

Duck-typed model.predict(X) returns kelvin. No training framework is imported.
Preserves Pavan's evaluate_rod/evaluate_plate result contract.
"""
from __future__ import annotations

import hashlib
import json

import numpy as np

from ..geometry.grids import space_time_points
from ..solver.solver_1d import solve_1d, thermal_diffusivity
from ..solver.solver_2d import solve_2d


def error_metrics(prediction, reference, t0=300.0):
    pred, ref = np.asarray(prediction, dtype=float), np.asarray(reference, dtype=float)
    if pred.shape != ref.shape or not pred.size:
        raise ValueError("prediction and reference must have equal nonempty shapes")
    if not np.isfinite(pred).all() or not np.isfinite(ref).all() or not np.isfinite(t0):
        raise ValueError("prediction, reference and baseline must be finite")
    err = pred - ref
    norm = np.linalg.norm(ref - t0)
    return {"max_abs_K": float(np.max(np.abs(err))),
            "mae_K": float(np.mean(np.abs(err))),
            "rmse_K": float(np.sqrt(np.mean(err**2))),
            "rel_l2_rise": float(np.linalg.norm(err) / norm) if norm > 1e-12 else None}


def _metrics(prediction, reference, t0):
    out = error_metrics(prediction, reference, t0)
    warm = reference > t0 + 1.0
    out["warmed_share"] = float(warm.mean())
    if warm.any():
        out.update({f"warmed_{k}": v for k,v in error_metrics(prediction[warm],reference[warm],t0).items()})
    else:
        out.update({f"warmed_{k}": None for k in error_metrics(prediction,reference,t0)})
    out.update({f"final_{k}": v for k,v in error_metrics(prediction[-1],reference[-1],t0).items()})
    return out


def _predict(model, points, shape, batch_size=8192):
    if batch_size < 1:
        raise ValueError("batch_size must be positive")
    parts = []
    for start in range(0,len(points),batch_size):
        X = points[start:start+batch_size]
        p = np.asarray(model.predict(X), dtype=float)
        if p.shape not in {(len(X),),(len(X),1)}:
            raise ValueError("predict must return one temperature in kelvin per coordinate")
        if not np.isfinite(p).all():
            raise ValueError("model returned nonfinite predictions")
        parts.append(p.reshape(-1))
    return np.concatenate(parts).reshape(shape)


def _metadata(config, case, x, times, reference, y=None):
    metrics = {"case": case, "shape": list(reference.shape), "nx": int(len(x)),
               "nt": int(len(times)), "max_time_s": float(times[-1]),
               "dt_s": float(times[1]-times[0]),
               "alpha_m2_s": thermal_diffusivity(config),
               "config_sha256": hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest(),
               "reference_sha256": hashlib.sha256(np.ascontiguousarray(reference,dtype="<f8").tobytes()).hexdigest()}
    if y is not None:
        metrics["ny"] = int(len(y))
    return metrics


def evaluate_rod(model, config, nx=101, requested_dt=.1, *, batch_size=8192):
    x,t,ref = solve_1d(config,nx,requested_dt)
    pred = _predict(model,space_time_points(x,t),ref.shape,batch_size)
    m = _metrics(pred,ref,float(config["conditions"]["initial_temperature"]))
    m.update(_metadata(config,"rod_1d",x,t,ref))
    return {"metrics":m,"x_m":x,"time_s":t,"reference_K":ref,"prediction_K":pred}


def evaluate_plate(model,config,nx=51,ny=26,requested_dt=.1,partial=None,*,batch_size=8192):
    """Default: partial heating. Explicit partial={} selects full left edge."""
    if partial is None:
        partial = config["boundaries"]["plate_partial"]
    x,y,t,ref = solve_2d(config,nx,ny,requested_dt,partial=partial or None)
    pred = _predict(model,space_time_points(x,t,y=y),ref.shape,batch_size)
    m = _metrics(pred,ref,float(config["conditions"]["initial_temperature"]))
    m.update(_metadata(config,"plate_partial_2d" if partial else "plate_default_2d",x,t,ref,y))
    if partial:
        m["heated_band_m"] = [partial["heated_y_min_m"],partial["heated_y_max_m"]]
    return {"metrics":m,"x_m":x,"y_m":y,"time_s":t,"reference_K":ref,"prediction_K":pred}


def junction_distance(x, y, config):
    """Euclidean distance (m) to the two boundary-type junctions at x=0."""
    p = config["boundaries"]["plate_partial"]
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("coordinates must be finite")
    return np.minimum(np.hypot(x, y-p["heated_y_min_m"]),
                      np.hypot(x, y-p["heated_y_max_m"]))


def evaluate_plate_aligned(model, config, *, max_spacing_m=.0005,
                           requested_dt=.00625, sample_times=None,
                           exclusion_m=.005, batch_size=8192):
    """Score kelvin predictions on the aligned partial-heating reference.

    Only selected time snapshots are stored. Near means distance < exclusion_m;
    away includes the threshold. Empty subsets produce null error metrics.
    """
    from ..solver.plate_refinement import aligned_plate_counts, solve_partial_snapshots

    if not np.isfinite(exclusion_m) or exclusion_m < 0:
        raise ValueError("exclusion_m must be finite and nonnegative")
    if sample_times is None:
        duration = float(config["simulation"]["duration"])
        sample_times = sorted(set([s for s in (1., 2., 5., 10.) if s <= duration]+[duration]))
    nx, ny = aligned_plate_counts(config, max_spacing_m)
    x, y, t, ref, grid = solve_partial_snapshots(config, nx, ny, requested_dt, sample_times)
    pred = _predict(model, space_time_points(x, t, y=y), ref.shape, batch_size)
    t0 = float(config["conditions"]["initial_temperature"])
    metrics = _metrics(pred, ref, t0)
    X, Y = np.meshgrid(x, y, indexing="xy")
    near = junction_distance(X, Y, config) < exclusion_m
    for name, mask in (("near", near), ("away", ~near)):
        subset = error_metrics(pred[:, mask], ref[:, mask], t0) if mask.any() else {
            k: None for k in error_metrics(pred, ref, t0)}
        metrics.update({f"{name}_{k}": v for k, v in subset.items()})
        metrics[f"{name}_node_fraction"] = float(mask.mean())
        metrics[f"{name}_sample_count"] = int(mask.sum()*len(t))
    p = config["boundaries"]["plate_partial"]
    metrics.update(grid)
    metrics.update({"case": "plate_partial_2d", "evaluation_grid": "aligned",
                    "shape": list(ref.shape), "nt": len(t), "sample_times_s": t.tolist(),
                    "max_time_s": float(t[-1]), "exclusion_m": float(exclusion_m),
                    "heated_band_m": [p["heated_y_min_m"], p["heated_y_max_m"]],
                    "alpha_m2_s": thermal_diffusivity(config),
                    "config_sha256": hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest(),
                    "reference_sha256": hashlib.sha256(np.ascontiguousarray(ref, dtype="<f8").tobytes()).hexdigest()})
    return {"metrics": metrics, "x_m": x, "y_m": y, "time_s": t,
            "reference_K": ref, "prediction_K": pred}

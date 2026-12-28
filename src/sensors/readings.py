"""Deterministic synthetic sensors from the aligned partial-plate reference."""
from __future__ import annotations

import hashlib
import json
import math
import numpy as np

from src.physics.config import validate_config
from src.solver.plate_refinement import aligned_plate_counts, solve_partial_snapshots

COLUMNS = ("sensor", "x_m", "y_m", "t_s", "T_K", "T_clean_K")
MAX_READINGS = 100_000


def _finite(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return float(value)


def layout_points(layout, config):
    """Validate the shared millimetre layout and return IDs, metres, seconds."""
    validate_config(config)
    if not isinstance(layout, dict) or layout.get("plate_case") != "partial":
        raise ValueError("layout must specify plate_case=partial")
    sensors = layout.get("sensors")
    if not isinstance(sensors, list) or not sensors:
        raise ValueError("layout needs a nonempty sensors list")
    if len(sensors) > MAX_READINGS:
        raise ValueError("too many sensors")
    ids, points = [], []
    L, W = config["geometry"]["length"], config["geometry"]["width"]
    for s in sensors:
        if not isinstance(s, dict) or not isinstance(s.get("id"), str) or not s["id"].strip() or s["id"] in ids:
            raise ValueError("sensor IDs must be unique nonempty strings")
        x = _finite(s.get("x_mm"), "x_mm") / 1000
        y = _finite(s.get("y_mm"), "y_mm") / 1000
        if not (0 <= x <= L and 0 <= y <= W):
            raise ValueError("sensor outside the plate")
        ids.append(s["id"])
        points.append([x,y])
    first = _finite(layout.get("first_sample_s"), "first_sample_s")
    interval = _finite(layout.get("sample_interval_s"), "sample_interval_s")
    duration = config["simulation"]["duration"]
    if not 0 < first <= duration or interval <= 0:
        raise ValueError("sampling must start within simulation with positive interval")
    count = (duration-first)/interval
    if not math.isfinite(count) or (count+1)*len(ids) > MAX_READINGS+1:
        raise ValueError("too many readings")
    n = math.floor(count+1e-10)+1
    if n*len(ids) > MAX_READINGS:
        raise ValueError("too many readings")
    times = first+np.arange(n)*interval
    times = np.minimum(times, duration)
    if np.any(np.diff(times)<=0):
        raise ValueError("sampling interval is too small")
    return ids, np.asarray(points), times


def bilinear_samples(x, y, fields, points):
    """Sample each (time,y,x) field at paired physical (x,y) coordinates."""
    x, y, fields, points = map(lambda a: np.asarray(a, dtype=float),(x,y,fields,points))
    if (x.ndim!=1 or y.ndim!=1 or min(len(x),len(y))<2 or
        not np.isfinite(x).all() or not np.isfinite(y).all() or
        np.any(np.diff(x)<=0) or np.any(np.diff(y)<=0)):
        raise ValueError("axes must be finite and strictly increasing")
    if fields.ndim!=3 or fields.shape[1:]!=(len(y),len(x)) or not np.isfinite(fields).all():
        raise ValueError("field must be finite with shape (time,y,x)")
    if (points.ndim!=2 or points.shape[1]!=2 or not len(points) or
        not np.isfinite(points).all() or np.any(points[:,0]<x[0]) or
        np.any(points[:,0]>x[-1]) or np.any(points[:,1]<y[0]) or np.any(points[:,1]>y[-1])):
        raise ValueError("points must lie on the plate")
    px, py = points.T
    i = np.clip(np.searchsorted(x,px,side="right")-1,0,len(x)-2)
    j = np.clip(np.searchsorted(y,py,side="right")-1,0,len(y)-2)
    wx = (px-x[i])/(x[i+1]-x[i])
    wy = (py-y[j])/(y[j+1]-y[j])
    return ((1-wx)*(1-wy)*fields[:,j,i]+wx*(1-wy)*fields[:,j,i+1]
            +(1-wx)*wy*fields[:,j+1,i]+wx*wy*fields[:,j+1,i+1])


def _sample_grid(config, points, times, spacing, legacy=False):
    nx, ny = (51,26) if legacy else aligned_plate_counts(config, spacing)
    dt = .1 if legacy else .1*(spacing/.002)**2
    x,y,t,field,meta = solve_partial_snapshots(config,nx,ny,dt,times)
    return bilinear_samples(x,y,field,points), meta


def generate_readings(config, layout, *, seed=2026, noise_std_K=None, check=False):
    """Use 0.25 mm aligned snapshots; compare coarser fields only in check mode."""
    ids, points, times = layout_points(layout, config)
    sigma = _finite(layout.get("noise_std_K") if noise_std_K is None else noise_std_K,"noise_std_K")
    if sigma<0 or type(seed) is not int or seed<0:
        raise ValueError("noise must be nonnegative and seed a nonnegative integer")
    clean, grid = _sample_grid(config,points,times,.00025)
    noisy = clean + np.random.default_rng(seed).normal(0,sigma,clean.shape)
    if not np.isfinite(noisy).all():
        raise ValueError("noise produced a nonfinite reading")
    rows = [{ "sensor":sid, "x_m":float(p[0]), "y_m":float(p[1]), "t_s":float(t),
              "T_K":float(noisy[i,j]), "T_clean_K":float(clean[i,j])}
            for i,t in enumerate(times) for j,(sid,p) in enumerate(zip(ids,points))]
    metadata = {"provenance":"synthetic finite-difference readings; not physical sensor observations",
                "layout_sha256":hashlib.sha256(json.dumps(layout,sort_keys=True).encode()).hexdigest(),
                "config_sha256":hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest(),
                "reference_grid":grid,"sensor_count":len(ids),"sample_times_s":times.tolist(),
                "reading_count":len(rows),"seed":seed,"noise_std_K":sigma,
                "observed_noise_rmse_K":float(np.sqrt(np.mean((noisy-clean)**2))),
                "interpolation":"bilinear spatial; linear temporal"}
    if check:
        metadata["grid_discrepancies"] = {}
        for name, spacing, legacy in (("legacy_2mm",.002,True),("aligned_1mm",.001,False),
                                      ("aligned_0.5mm",.0005,False)):
            approx, meta = _sample_grid(config,points,times,spacing,legacy)
            err = approx-clean
            i,j = np.unravel_index(np.abs(err).argmax(),err.shape)
            metadata["grid_discrepancies"][name] = {
                "grid":meta,"max_abs_K":float(np.abs(err).max()),
                "rmse_K":float(np.sqrt(np.mean(err**2))),
                "peak_sensor":ids[j],"peak_time_s":float(times[i])}
    return rows, metadata

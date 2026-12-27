"""Boundary-aligned partial-plate reference and memory-bounded grid refinement.

The original 2 mm plate remains available for compatibility. This module aligns
both changes in boundary type to actual y nodes, then reuses the FTCS kernel.
A mixed Dirichlet/Neumann junction may remain locally mesh sensitive; the study
reports both full-domain and away-from-junction discrepancies.
"""
from __future__ import annotations

import hashlib
import json
import math

import numpy as np

from src.geometry.grids import plate_grid, time_levels
from src.physics.config import validate_config
from .solver_1d import hot_boundary, thermal_diffusivity
from .solver_2d import heated_mask, solve_2d, step_2d
from .stability import stable_dt

MAX_AXIS_INTERVALS = 2000
MAX_NODE_UPDATES = 650_000_000
MAX_SNAPSHOT_VALUES = 10_000_000


def aligned_plate_counts(config, max_spacing_m=.001):
    """Smallest uniform counts not exceeding spacing, with both band ends on y nodes.

    Unalignable geometry within the bounded search raises instead of silently
    moving a boundary. The chosen counts are configuration dependent.
    """
    validate_config(config)
    if not math.isfinite(max_spacing_m) or max_spacing_m <= 0:
        raise ValueError("max_spacing_m must be positive and finite")
    g, p = config["geometry"], config["boundaries"]["plate_partial"]
    L, W = float(g["length"]), float(g["width"])
    lo, hi = float(p["heated_y_min_m"]), float(p["heated_y_max_m"])
    nx_intervals = max(2, math.ceil(L / max_spacing_m - 1e-12))
    ny_start = max(2, math.ceil(W / max_spacing_m - 1e-12))
    if max(nx_intervals, ny_start) > MAX_AXIS_INTERVALS:
        raise ValueError("spacing exceeds bounded grid size")
    for n in range(ny_start, MAX_AXIS_INTERVALS + 1):
        dy = W / n
        if all(abs(v - round(v / dy) * dy) <= 1e-12 * W for v in (lo, hi)):
            return nx_intervals + 1, n + 1
    raise ValueError("heated band endpoints cannot align on a uniform grid within the interval limit")


def solve_aligned_plate(config, max_spacing_m=.001, requested_dt=.025):
    """Full-history aligned reference for API/model consumers (legacy solver memory cap applies)."""
    nx, ny = aligned_plate_counts(config, max_spacing_m)
    return solve_2d(config, nx=nx, ny=ny, requested_dt=requested_dt,
                    partial=config["boundaries"]["plate_partial"])


def solve_partial_snapshots(config, nx, ny, requested_dt, sample_times):
    """Same FTCS update as solve_2d, retain only selected physical times.

    Interpolate between adjacent steps if a requested time is off-grid.
    Check work and output allocations before entering the time loop.
    """
    validate_config(config)
    if any(type(n) is not int or not 3 <= n <= MAX_AXIS_INTERVALS + 1 for n in (nx, ny)):
        raise ValueError("invalid grid node count")
    duration = float(config["simulation"]["duration"])
    samples = np.asarray(sample_times, dtype=float)
    if (samples.ndim != 1 or not samples.size or not np.isfinite(samples).all()
            or samples[0] < 0 or samples[-1] > duration
            or np.any(np.diff(samples) <= 0)):
        raise ValueError("sample times must be finite, increasing and within simulation")
    if samples.size * nx * ny > MAX_SNAPSHOT_VALUES:
        raise ValueError("snapshot output exceeds memory limit")
    x, y = plate_grid(config, nx, ny)
    dx, dy = float(x[1]-x[0]), float(y[1]-y[0])
    alpha = thermal_diffusivity(config)
    cap = stable_dt(requested_dt, alpha, dx, dy)
    # Match time_levels rounding, but reject unreasonable work before allocating.
    ratio = duration / cap
    if not math.isfinite(ratio) or ratio * nx * ny > MAX_NODE_UPDATES:
        raise ValueError("grid refinement exceeds node-update work limit")
    steps = max(1, math.ceil(ratio - 1e-12))
    if steps * nx * ny > MAX_NODE_UPDATES:
        raise ValueError("grid refinement exceeds node-update work limit")
    t = time_levels(duration, cap)
    dt = float(t[1] - t[0])
    rx, ry = alpha * dt / dx**2, alpha * dt / dy**2

    c = config["conditions"]
    p = config["boundaries"]["plate_partial"]
    mask = heated_mask(y, p)
    old = np.full((ny, nx), float(c["initial_temperature"]), dtype=np.float64)
    result = np.empty((len(samples), ny, nx), dtype=np.float64)
    j = 0
    if samples[0] == 0:
        result[0] = old
        j = 1
    for i in range(1, len(t)):
        if j == len(samples):
            break
        new = step_2d(old, rx, ry, hot_boundary(c, t[i]), c["cold_boundary_temperature"], mask)
        while j < len(samples) and samples[j] <= t[i]:
            w = (samples[j] - t[i-1]) / dt
            result[j] = (1-w)*old + w*new
            j += 1
        old = new
    if j != len(samples) or not np.isfinite(result).all():
        raise RuntimeError("snapshot generation failed")
    metadata = {"nx": nx, "ny": ny, "dx_m": dx, "dy_m": dy,
                "dt_s": dt, "time_steps": len(t)-1,
                "diffusion_number_sum": float(rx+ry),
                "heated_node_count": int(mask.sum()),
                "heated_node_min_m": float(y[mask][0]),
                "heated_node_max_m": float(y[mask][-1]),
                "boundary_aligned": bool(np.any(np.isclose(y,p["heated_y_min_m"],rtol=0,atol=1e-12*y[-1]))
                    and np.any(np.isclose(y,p["heated_y_max_m"],rtol=0,atol=1e-12*y[-1])))}
    return x, y, samples, result, metadata


def _error(a, b):
    diff = np.asarray(a)-np.asarray(b)
    if not diff.size:
        return {"max_abs_K": None, "rmse_K": None, "mae_K": None}
    return {"max_abs_K": float(np.abs(diff).max()),
            "rmse_K": float(np.sqrt(np.mean(diff**2))),
            "mae_K": float(np.mean(np.abs(diff)))}


def _compare(coarse, fine, config, exclusion_m):
    x,y,t,H,meta = coarse
    xf,yf,tf,Hf,mf = fine
    sx, sy = (len(xf)-1)//(len(x)-1), (len(yf)-1)//(len(y)-1)
    if (sx < 1 or sy < 1 or not np.array_equal(t,tf)
            or xf[::sx].shape!=x.shape or yf[::sy].shape!=y.shape
            or not np.allclose(x,xf[::sx],rtol=0,atol=1e-12)
            or not np.allclose(y,yf[::sy],rtol=0,atol=1e-12)):
        raise ValueError("comparison requires nested identical physical sample coordinates")
    fine_on_coarse=Hf[:,::sy,::sx]
    p=config["boundaries"]["plate_partial"]
    X,Y=np.meshgrid(x,y,indexing="xy")
    dist=np.minimum(np.hypot(X,Y-p["heated_y_min_m"]),
                    np.hypot(X,Y-p["heated_y_max_m"]))
    away=dist>=exclusion_m
    warm=fine_on_coarse > config["conditions"]["initial_temperature"]+1
    error=np.abs(H-fine_on_coarse)
    k,j,i=np.unravel_index(error.argmax(),error.shape)
    return {"coarse":meta,"fine":mf,
            "sample_times_s":t.tolist(),"all":_error(H,fine_on_coarse),
            "away_from_junction":_error(H[:,away],fine_on_coarse[:,away]),
            "warmed":_error(H[warm],fine_on_coarse[warm]),
            "away_node_fraction":float(away.mean()),
            "peak":{"time_s":float(t[k]),"x_m":float(x[i]),"y_m":float(y[j]),
                    "coarse_K":float(H[k,j,i]),"fine_K":float(fine_on_coarse[k,j,i])},
            "by_time":[{"time_s":float(s),"all":_error(a,b),
                        "away_from_junction":_error(a[away],b[away])}
                       for s,a,b in zip(t,H,fine_on_coarse)]}


def refinement_study(config, *, levels=3, max_spacing_m=.001, base_dt=.025,
                     sample_times=None, exclusion_m=.005, include_legacy=True):
    """Compare successive aligned grids, not a claim of absolute error.

    Default levels: 1, .5, .25 mm on the current config. Legacy 2 mm is
    compared only when it nests in the aligned base grid.
    """
    if type(levels) is not int or not 2<=levels<=4:
        raise ValueError("levels must be an integer from 2 to 4")
    if not math.isfinite(exclusion_m) or exclusion_m<0:
        raise ValueError("exclusion_m must be finite and nonnegative")
    if sample_times is None:
        duration=float(config["simulation"]["duration"])
        sample_times=sorted(set([s for s in [1.,2.,5.,10.] if s<=duration]+[duration]))
    nx,ny=aligned_plate_counts(config,max_spacing_m)
    previous=None
    comparisons=[]
    legacy=None
    grids=[]
    for level in range(levels):
        stride=2**level
        current=solve_partial_snapshots(config,(nx-1)*stride+1,(ny-1)*stride+1,
                                        base_dt/4**level,sample_times)
        grids.append(current[-1])
        if level==0 and include_legacy:
            # Fixed Day 7 grid is a compatibility comparison, not the aligned policy.
            if (nx-1)%50==0 and (ny-1)%25==0:
                old=solve_partial_snapshots(config,51,26,.1,sample_times)
                legacy=_compare(old,current,config,exclusion_m)
        if previous is not None:
            comparisons.append(_compare(previous,current,config,exclusion_m))
        previous=current
    return {"method":"successive-grid discrepancy, not exact-solution error",
            "config_sha256":hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest(),
            "alpha_m2_s":thermal_diffusivity(config),
            "heated_band_m":[config["boundaries"]["plate_partial"]["heated_y_min_m"],
                             config["boundaries"]["plate_partial"]["heated_y_max_m"]],
            "junction_exclusion_m":float(exclusion_m),"levels":grids,
            "legacy_vs_aligned":legacy,"aligned_comparisons":comparisons,
            "acceptance_status":"review_required; compare full and away-from-junction values"}

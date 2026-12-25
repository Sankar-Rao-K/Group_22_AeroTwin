"""Inverse problem: estimate the thermal diffusivity alpha from sensor readings on the partial plate (Pavan, 25 Dec 2026).

The forward PINN is given alpha and learns T(x, y, t). Here alpha is unknown: it becomes a trainable parameter
(log alpha, so it stays positive), and a data term ties the network to the readings. Training itself is train() from
train.py with learn_alpha=True; this module prepares the data and reports the result.

Readings are a CSV with at least the columns sensor, x_m, y_m, t_s, T_K (Babur's generator also writes T_clean_K,
which is ignored here: the network only sees the noisy values).

With temperature boundary conditions and insulated edges, the temperatures depend on alpha alone, not on k, rho and
cp separately. So the readings can give alpha, and k only if rho and cp are taken as known (k = alpha * rho * cp).
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np

from ..physics.derived import alpha as alpha_of
from .problems import PlatePartial2D, Sizes
from .train import TrainConfig, train

REQUIRED_COLUMNS = ("sensor", "x_m", "y_m", "t_s", "T_K")


def load_readings(path: str | Path) -> list[dict]:
    """Rows of a readings CSV, with the numeric columns as floats."""
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"readings file lacks columns {missing}")
        return [{"sensor": r["sensor"], **{c: float(r[c]) for c in REQUIRED_COLUMNS[1:]}} for r in reader]


def readings_to_data(rows: list[dict], config: dict) -> tuple[np.ndarray, np.ndarray]:
    """(X, T) for train(): X columns are (x, y, t) in metres and seconds, T in kelvin.

    Refuses readings outside the plate or the run, at t = 0 (the initial condition is already built into the
    network), or not finite, instead of quietly dropping them.
    """
    if not rows:
        raise ValueError("no readings")
    L, W = float(config["geometry"]["length"]), float(config["geometry"]["width"])
    duration = float(config["simulation"]["duration"])
    X = np.array([[r["x_m"], r["y_m"], r["t_s"]] for r in rows], dtype=float)
    T = np.array([r["T_K"] for r in rows], dtype=float)
    if not (np.isfinite(X).all() and np.isfinite(T).all()):
        raise ValueError("readings contain values that are not finite")
    inside = (X[:, 0] >= 0) & (X[:, 0] <= L) & (X[:, 1] >= 0) & (X[:, 1] <= W) & (X[:, 2] > 0) & (X[:, 2] <= duration)
    if not inside.all():
        bad = rows[int(np.argmin(inside))]
        raise ValueError(f"reading outside the plate or the run: {bad}")
    return X, T


def _plate_problem(config: dict, sizes: Sizes | None, focus: str) -> PlatePartial2D:
    if focus == "band":
        return PlatePartial2D(config, sizes)       # the default; works whether or not the focus option is on the branch
    try:
        return PlatePartial2D(config, sizes, focus=focus)
    except TypeError as e:
        raise ValueError(f"focus={focus!r} needs Ritika's point packing in src/pinn/problems.py (Days 11-12)") from e


def estimate_alpha(config: dict, data: tuple[np.ndarray, np.ndarray], cfg: TrainConfig | None = None,
                   alpha_factor: float = 2.0, sizes: Sizes | None = None, focus: str = "band") -> dict:
    """Train the plate PINN with alpha unknown, starting from alpha_factor times the configured value.

    alpha_factor = 2 is a choice: far enough from the answer that recovering it means something.
    """
    if not (math.isfinite(alpha_factor) and alpha_factor > 0):
        raise ValueError("alpha_factor must be positive")
    cfg = cfg or TrainConfig()
    problem = _plate_problem(config, sizes, focus)
    true_alpha = alpha_of(config)
    start = alpha_factor * true_alpha
    res = train(problem, cfg, data=data, learn_alpha=True, alpha_init=start)
    est = res.alpha
    m = config["material"]
    rho_cp = float(m["density"]) * float(m["specific_heat_capacity"])
    return {
        "case": problem.name, "focus": focus, "seed": cfg.seed, "adam_steps": cfg.adam_steps,
        "lbfgs_steps": cfg.lbfgs_steps, "w_data": cfg.w_data, "readings": int(len(data[1])),
        "alpha_configured": true_alpha, "alpha_initial": start, "alpha_estimated": est,
        "alpha_error_pct": 100.0 * (est - true_alpha) / true_alpha,
        "k_if_rho_cp_known_W_mK": est * rho_cp, "k_configured_W_mK": float(m["thermal_conductivity"]),
        "alpha_history": [list(p) for p in res.alpha_history], "history": res.history,
        "train_seconds": res.seconds, "model": res.model,
    }

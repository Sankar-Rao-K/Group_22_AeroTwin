"""Benchmark inverse thermal conductivity (k) estimation across mock sensor layouts and noise levels."""
from __future__ import annotations

import csv
import json
from math import erfc
from pathlib import Path
import sys

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.physics.config import load_config


def load_sensor_csv(csv_path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    xs, t_clean, t_obs = [], [], []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            xs.append(float(row["x_m"]))
            t_clean.append(float(row["T_clean_K"]))
            t_obs.append(float(row["T_observed_K"]))
    return np.array(xs), np.array(t_clean), np.array(t_obs)


def predict_semi_infinite(x_m: np.ndarray, k_w_mk: float, rho: float, cp: float, t_s: float, t_init: float, t_hot: float) -> np.ndarray:
    alpha = k_w_mk / (rho * cp)
    denom = 2.0 * np.sqrt(alpha * t_s)
    return t_init + (t_hot - t_init) * np.array([erfc(float(xi) / denom) for xi in x_m])


def fit_inverse_k(
    x_m: np.ndarray,
    t_obs: np.ndarray,
    rho: float,
    cp: float,
    t_s: float,
    t_init: float,
    t_hot: float,
    k_bounds: tuple[float, float] = (5.0, 35.0),
) -> tuple[float, float]:
    """Coarse-to-fine 1D search for thermal conductivity k that minimizes temperature RMSE."""
    k_grid = np.linspace(k_bounds[0], k_bounds[1], 301)
    best_k = float(k_grid[0])
    best_rmse = float("inf")
    for k in k_grid:
        pred = predict_semi_infinite(x_m, float(k), rho, cp, t_s, t_init, t_hot)
        rmse = float(np.sqrt(np.mean((pred - t_obs) ** 2)))
        if rmse < best_rmse:
            best_rmse = rmse
            best_k = float(k)

    # Local refinement around coarse minimum
    step = (k_bounds[1] - k_bounds[0]) / 300.0
    fine_grid = np.linspace(max(k_bounds[0], best_k - step), min(k_bounds[1], best_k + step), 201)
    for k in fine_grid:
        pred = predict_semi_infinite(x_m, float(k), rho, cp, t_s, t_init, t_hot)
        rmse = float(np.sqrt(np.mean((pred - t_obs) ** 2)))
        if rmse < best_rmse:
            best_rmse = rmse
            best_k = float(k)

    return best_k, best_rmse


def main() -> None:
    cfg = load_config()
    mat = cfg["material"]
    bc = cfg.get("boundary_conditions", {})
    k_true = float(mat["thermal_conductivity"])
    rho = float(mat["density"])
    cp = float(
        mat.get("specific_heat")
        or mat.get("specific_heat_capacity")
        or mat.get("heat_capacity")
        or mat.get("cp")
        or 435.0
    )
    t_init = float(cfg.get("initial_conditions", {}).get("T_init", bc.get("cold_boundary_temperature", 300.0)))
    t_hot = float(bc.get("hot_boundary_temperature", bc.get("T_hot", 800.0)))

    meta_path = REPO_ROOT / "data" / "mock_sensors" / "metadata.json"
    manifest = json.loads(meta_path.read_text(encoding="utf-8"))

    results = []
    print(f"\nTrue k = {k_true:.4f} W/(m·K) | rho = {rho} | cp = {cp} | T_init = {t_init} K | T_hot = {t_hot} K\n")
    print(f"{'Layout':<24} {'Noise':>6} {'k_est':>8} {'Abs Err':>8} {'Rel Err %':>10} {'RMSE (K)':>9}")
    print("-" * 72)

    for entry in manifest:
        csv_path = REPO_ROOT / entry["file"]
        t_s = float(entry.get("time_s", 10.0))
        x_m, _, t_obs = load_sensor_csv(csv_path)
        k_est, rmse = fit_inverse_k(x_m, t_obs, rho, cp, t_s, t_init, t_hot)
        abs_err = abs(k_est - k_true)
        rel_err_pct = (abs_err / k_true) * 100.0
        noise_pct = f"{int(round(entry['noise_level'] * 100))}%"

        print(f"{entry['layout']:<24} {noise_pct:>6} {k_est:>8.3f} {abs_err:>8.3f} {rel_err_pct:>9.2f}% {rmse:>9.2f}")
        results.append(
            {
                "layout": entry["layout"],
                "noise_level": entry["noise_level"],
                "time_s": t_s,
                "k_true_W_mK": k_true,
                "k_est_W_mK": round(k_est, 4),
                "abs_error_W_mK": round(abs_err, 4),
                "rel_error_pct": round(rel_err_pct, 2),
                "temp_rmse_K": round(rmse, 3),
            }
        )

    out_path = REPO_ROOT / "data" / "mock_sensors" / "inverse_k_benchmark.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nSaved benchmark results to {out_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()

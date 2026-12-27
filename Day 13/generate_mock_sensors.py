from __future__ import annotations

import csv
import json
from pathlib import Path
import sys

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.sensors import (
    generate_mock_observations,
    leading_edge_packed_sensors,
    plate_sensor_grid,
)


def synthetic_plate_temperature(coords: np.ndarray, t_hot: float = 1100.0, t_cold: float = 300.0) -> np.ndarray:
    """Smooth analytical thermal decay profile for quick mock sensor verification.

    Replace this with interpolated 2D reference solver temperatures once wired
    to data/reference_2d_default_sample.csv.
    """
    x = coords[:, 0]
    x_max = max(float(np.max(x)), 1e-9)
    return t_cold + (t_hot - t_cold) * np.exp(-3.0 * (x / x_max))


def write_csv(path: Path, obs: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["x_m", "y_m", "T_clean_K", "T_observed_K", "noise_level", "seed"])
        for (x, y), t_clean, t_obs in zip(
            obs["coords"], obs["clean_temperature"], obs["observed_temperature"]
        ):
            writer.writerow([f"{x:.6f}", f"{y:.6f}", f"{t_clean:.4f}", f"{t_obs:.4f}", obs["noise_level"], obs["seed"]])


def main() -> None:
    out_dir = REPO_ROOT / "data" / "mock_sensors"
    x_bounds = (0.0, 0.1)
    y_bounds = (0.0, 0.05)
    noise_levels = [0.0, 0.01, 0.05]
    seed = 2026

    layouts = {
        "uniform_5x4": plate_sensor_grid(x_bounds, y_bounds, nx=5, ny=4, margin_fraction=0.05),
        "leading_edge_packed_20": leading_edge_packed_sensors(
            x_bounds, y_bounds, n_sensors=20, front_band_m=0.0226, front_fraction=0.6, seed=seed
        ),
    }

    manifest: list[dict] = []
    for layout_name, coords in layouts.items():
        clean = synthetic_plate_temperature(coords)
        for nl in noise_levels:
            obs = generate_mock_observations(coords, clean, noise_level=nl, seed=seed)
            tag = f"{int(round(nl * 100))}pct"
            csv_path = out_dir / f"{layout_name}_noise_{tag}.csv"
            write_csv(csv_path, obs)
            manifest.append(
                {
                    "file": str(csv_path.relative_to(REPO_ROOT)),
                    "layout": layout_name,
                    "n_sensors": int(coords.shape[0]),
                    "noise_level": nl,
                    "seed": seed,
                }
            )

    (out_dir / "metadata.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Generated {len(manifest)} mock sensor datasets in {out_dir}")


if __name__ == "__main__":
    main()

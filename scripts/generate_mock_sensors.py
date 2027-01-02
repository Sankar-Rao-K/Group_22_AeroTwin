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


def load_reference_2d_snapshot(csv_path: Path, target_time_s: float | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """Load a single time snapshot from reference_2d_default_sample.csv as a 2D grid."""
    rows: list[tuple[float, float, float, float]] = []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append((float(r["x_m"]), float(r["y_m"]), float(r["time_s"]), float(r["temperature_K"])))

    if not rows:
        raise ValueError(f"No data rows found in {csv_path}")

    arr = np.array(rows, dtype=float)
    times = np.unique(arr[:, 2])
    chosen_t = float(times[-1]) if target_time_s is None else float(times[np.argmin(np.abs(times - target_time_s))])

    snap = arr[np.isclose(arr[:, 2], chosen_t)]
    xs = np.unique(snap[:, 0])
    ys = np.unique(snap[:, 1])

    grid = np.empty((ys.size, xs.size), dtype=float)
    x_idx = {x: i for i, x in enumerate(xs)}
    y_idx = {y: j for j, y in enumerate(ys)}
    for x, y, _, temp in snap:
        grid[y_idx[y], x_idx[x]] = temp

    return xs, ys, grid, chosen_t


def interpolate_2d_temperatures(coords: np.ndarray, xs: np.ndarray, ys: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """Bilinear interpolation of 2D solver temperatures at sensor (x, y) coordinates."""
    temps = np.empty(coords.shape[0], dtype=float)
    for k, (x, y) in enumerate(coords):
        xc = float(np.clip(x, xs[0], xs[-1]))
        yc = float(np.clip(y, ys[0], ys[-1]))

        i1 = int(np.searchsorted(xs, xc, side="right"))
        i0 = max(i1 - 1, 0)
        i1 = min(i1, xs.size - 1)

        j1 = int(np.searchsorted(ys, yc, side="right"))
        j0 = max(j1 - 1, 0)
        j1 = min(j1, ys.size - 1)

        tx = 0.0 if xs[i1] == xs[i0] else (xc - xs[i0]) / (xs[i1] - xs[i0])
        ty = 0.0 if ys[j1] == ys[j0] else (yc - ys[j0]) / (ys[j1] - ys[j0])

        t00 = grid[j0, i0]
        t10 = grid[j0, i1]
        t01 = grid[j1, i0]
        t11 = grid[j1, i1]

        temps[k] = (
            (1.0 - tx) * (1.0 - ty) * t00
            + tx * (1.0 - ty) * t10
            + (1.0 - tx) * ty * t01
            + tx * ty * t11
        )
    return temps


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
    ref_csv = REPO_ROOT / "data" / "reference_2d_default_sample.csv"
    out_dir = REPO_ROOT / "data" / "mock_sensors"
    xs, ys, grid, chosen_t = load_reference_2d_snapshot(ref_csv)

    x_bounds = (float(xs[0]), float(xs[-1]))
    y_bounds = (float(ys[0]), float(ys[-1]))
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
        clean = interpolate_2d_temperatures(coords, xs, ys, grid)
        for nl in noise_levels:
            obs = generate_mock_observations(coords, clean, noise_level=nl, seed=seed)
            tag = f"{int(round(nl * 100))}pct"
            csv_path = out_dir / f"{layout_name}_noise_{tag}.csv"
            write_csv(csv_path, obs)
            manifest.append(
                {
                    "file": csv_path.relative_to(REPO_ROOT).as_posix(),
                    "layout": layout_name,
                    "n_sensors": int(coords.shape[0]),
                    "noise_level": nl,
                    "seed": seed,
                    "source": ref_csv.relative_to(REPO_ROOT).as_posix(),
                    "time_s": chosen_t,
                }
            )

    (out_dir / "metadata.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Generated {len(manifest)} mock sensor datasets from {ref_csv.name} (t={chosen_t:.3f}s) in {out_dir}")


if __name__ == "__main__":
    main()

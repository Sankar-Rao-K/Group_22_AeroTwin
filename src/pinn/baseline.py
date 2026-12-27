"""Train a data-only 1D temperature baseline on Babur's reference NPZ.

This module intentionally adds no heat-equation loss. It is a supervised
baseline for comparison with the physics-informed model planned for Week 2.
The training run is started only when this module is executed as a script.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch

from .model import TemperatureNet


DEFAULT_SEED = 2026
DEFAULT_STEPS = 3000
LEARNING_RATE = 1e-3
T0_K = 300.0
DT_K = 500.0


@dataclass(frozen=True)
class Reference1D:
    x_m: np.ndarray
    time_s: np.ndarray
    temperature_K: np.ndarray


def load_reference(path: str | Path) -> Reference1D:
    """Load and validate the reference solver's documented 1D NPZ fields."""
    with np.load(Path(path), allow_pickle=False) as data:
        missing = {"x_m", "time_s", "temperature_K"} - set(data.files)
        if missing:
            raise ValueError(f"reference NPZ is missing keys: {sorted(missing)}")
        x = np.asarray(data["x_m"], dtype=np.float64)
        time = np.asarray(data["time_s"], dtype=np.float64)
        temperature = np.asarray(data["temperature_K"], dtype=np.float64)

    if x.ndim != 1 or time.ndim != 1 or x.size < 2 or time.size < 2:
        raise ValueError("x_m and time_s must be 1D arrays with at least two points")
    if temperature.shape != (time.size, x.size):
        raise ValueError(
            "temperature_K must have shape (len(time_s), len(x_m)); "
            f"got {temperature.shape}"
        )
    if not all(np.isfinite(a).all() for a in (x, time, temperature)):
        raise ValueError("reference arrays must contain only finite values")
    if np.any(np.diff(x) <= 0) or np.any(np.diff(time) <= 0):
        raise ValueError("x_m and time_s must be strictly increasing")
    if not np.allclose(temperature[0], T0_K, atol=1e-8):
        raise ValueError("the Day 6 baseline expects the 300 K uniform initial condition")
    if float(temperature.max()) <= T0_K:
        raise ValueError("temperature field must rise above the initial temperature")
    return Reference1D(x, time, temperature)


def split_indices(count: int, train_fraction: float = 0.8, seed: int = DEFAULT_SEED):
    """Return deterministic, disjoint train/test indices in sorted order."""
    if count < 2:
        raise ValueError("at least two indices are needed for a train/test split")
    if not 0.0 < train_fraction < 1.0:
        raise ValueError("train_fraction must be strictly between 0 and 1")
    order = np.random.default_rng(seed).permutation(count)
    n_train = min(count - 1, max(1, int(round(count * train_fraction))))
    train = np.sort(order[:n_train])
    test = np.sort(order[n_train:])
    return train, test


def make_split(data: Reference1D, axis: str, train_fraction: float = 0.8, seed: int = DEFAULT_SEED):
    """Build flattened (x, t) inputs and kelvin targets for one holdout axis."""
    if axis == "time":
        train_ids, test_ids = split_indices(len(data.time_s), train_fraction, seed)
        train_t, test_t = data.time_s[train_ids], data.time_s[test_ids]
        Xtr, Ttr = np.meshgrid(data.x_m, train_t, indexing="xy")
        Xte, Tte = np.meshgrid(data.x_m, test_t, indexing="xy")
        y_train = data.temperature_K[train_ids].reshape(-1)
        y_test = data.temperature_K[test_ids].reshape(-1)
    elif axis == "x":
        train_ids, test_ids = split_indices(len(data.x_m), train_fraction, seed)
        train_x, test_x = data.x_m[train_ids], data.x_m[test_ids]
        Xtr, Ttr = np.meshgrid(train_x, data.time_s, indexing="xy")
        Xte, Tte = np.meshgrid(test_x, data.time_s, indexing="xy")
        y_train = data.temperature_K[:, train_ids].reshape(-1)
        y_test = data.temperature_K[:, test_ids].reshape(-1)
    else:
        raise ValueError("axis must be 'time' or 'x'")
    x_train = np.column_stack((Xtr.reshape(-1), Ttr.reshape(-1)))
    x_test = np.column_stack((Xte.reshape(-1), Tte.reshape(-1)))
    return x_train, y_train, x_test, y_test


def error_metrics(predicted_K, actual_K) -> dict[str, float]:
    """Return errors in kelvin, not in the normalized training scale."""
    predicted = np.asarray(predicted_K, dtype=np.float64).reshape(-1)
    actual = np.asarray(actual_K, dtype=np.float64).reshape(-1)
    if predicted.shape != actual.shape or predicted.size == 0:
        raise ValueError("predicted and actual values must be non-empty arrays of equal shape")
    if not np.isfinite(predicted).all() or not np.isfinite(actual).all():
        raise ValueError("predicted and actual values must be finite")
    error = predicted - actual
    return {"rmse_K": float(np.sqrt(np.mean(error**2))), "max_abs_error_K": float(np.max(np.abs(error)))}


def fit_baseline(data: Reference1D, axis: str, steps: int = DEFAULT_STEPS, seed: int = DEFAULT_SEED):
    """Fit one supervised split and return model, history, and held-out metrics."""
    if steps < 1:
        raise ValueError("steps must be positive")
    torch.manual_seed(seed)
    x_train, y_train, x_test, y_test = make_split(data, axis, seed=seed)
    model = TemperatureNet(
        lower=[float(data.x_m[0]), float(data.time_s[0])],
        upper=[float(data.x_m[-1]), float(data.time_s[-1])],
        t0=T0_K,
        dT=DT_K,
    )
    inputs = torch.as_tensor(x_train, dtype=torch.float32)
    targets = torch.as_tensor(((y_train - T0_K) / DT_K)[:, None], dtype=torch.float32)
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)
    losses = []
    model.train()
    for _ in range(steps):
        optimizer.zero_grad(set_to_none=True)
        loss = torch.mean((model.theta(inputs) - targets) ** 2)
        loss.backward()
        optimizer.step()
        losses.append(float(loss.detach()))
    model.eval()
    with torch.no_grad():
        predicted = model(torch.as_tensor(x_test, dtype=torch.float32)).squeeze(1).cpu().numpy()
    return model, losses, error_metrics(predicted, y_test)


def run(data_path: Path, output: Path, steps: int, seed: int) -> dict:
    data = load_reference(data_path)
    output.mkdir(parents=True, exist_ok=True)
    results = {}
    models = {}
    losses_by_axis = {}
    for axis in ("time", "x"):
        model, losses, metrics = fit_baseline(data, axis, steps=steps, seed=seed)
        models[axis], losses_by_axis[axis] = model, losses
        results[axis] = metrics

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    for axis, losses in losses_by_axis.items():
        ax.semilogy(np.arange(1, len(losses) + 1), losses, label=f"held-out {axis}")
    ax.set(xlabel="Adam step", ylabel="training MSE on normalized temperature", title="Data-only baseline training loss")
    ax.legend()
    fig.savefig(output / "baseline_loss.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    for target_time in (2.0, 5.0, 10.0):
        n = int(np.argmin(np.abs(data.time_s - target_time)) )
        coords = np.column_stack((data.x_m, np.full_like(data.x_m, data.time_s[n])))
        prediction = models["time"].predict(coords)
        ax.plot(data.x_m * 1000, data.temperature_K[n], label=f"reference, t={data.time_s[n]:g} s")
        ax.plot(data.x_m * 1000, prediction, "--", label=f"baseline, t={data.time_s[n]:g} s")
    ax.set(xlabel="x (mm)", ylabel="Temperature (K)", title="Held-out-time profiles")
    ax.grid(alpha=0.25)
    ax.legend(ncol=2, fontsize=8)
    fig.savefig(output / "baseline_profiles.png", dpi=150)
    plt.close(fig)

    report = {
        "data": str(data_path),
        "shape_time_x": list(data.temperature_K.shape),
        "seed": seed,
        "steps": steps,
        "learning_rate": LEARNING_RATE,
        "train_fraction": 0.8,
        "metrics": results,
        "note": "Supervised baseline only; no heat-equation residual was used.",
    }
    (output / "baseline_metrics.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/reference_1d.npz"))
    parser.add_argument("--output", type=Path, default=Path("docs/daily/2026-12-16"))
    parser.add_argument("--steps", type=int, default=DEFAULT_STEPS)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()
    print(json.dumps(run(args.data, args.output, args.steps, args.seed), indent=2))


if __name__ == "__main__":
    main()

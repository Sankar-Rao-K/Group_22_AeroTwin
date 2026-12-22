"""Week 2: the partially heated plate solved with DeepXDE (PyTorch backend), for comparison
with our own training loop (owner: Pavan; Day 11 fixes 21 Dec 2026).

Same physics, same network size, same hard initial condition and same loss scaling
as src/pinn/train.py; DeepXDE handles sampling, boundary residuals and optimisation.

    python -m src.pinn.deepxde_plate --iterations 50                 # smoke run, a few seconds
    python -m src.pinn.deepxde_plate --iterations 6000 --seed 2026   # full run, several minutes on CPU
    python -m src.pinn.deepxde_plate --iterations 6000 --lbfgs 500   # add L-BFGS fine-tuning

Day 11: the result is now judged exactly like our own plate PINN, by evaluate_plate() on Babur's
2 mm grid, with warmed-region and final-time errors. The old check asked the solver for a
201 x 101 grid, which its memory guard refuses, so the run crashed after training.
Writes results/day11/deepxde_plate_2d.json (metrics and loss history).
Day 12: run(..., return_model=True) also hands back the trained model, for scripts/compare_plate_runs.py.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

os.environ.setdefault("DDE_BACKEND", "pytorch")

import numpy as np


def run(iterations: int = 6000, lbfgs_iterations: int = 0, seed: int = 2026, out_dir="results/day11",
        return_model: bool = False):
    """Train and score. With return_model=True, returns (metrics, model) so other scorers can be used too."""
    try:
        import deepxde as dde
    except ImportError as exc:
        raise RuntimeError("DeepXDE is not installed; install the project requirements and set DDE_BACKEND=pytorch") from exc
    import torch

    from ..geometry.sampling import plate_front_weighted
    from ..physics.config import load_config
    from ..physics.derived import alpha as alpha_of
    from .evaluation import evaluate_plate

    dde.config.set_random_seed(seed)
    config = load_config()
    a = alpha_of(config)
    L, W = float(config["geometry"]["length"]), float(config["geometry"]["width"])
    T_end = float(config["simulation"]["duration"])
    ramp_s = float(config["conditions"]["heating_ramp_seconds"])
    partial = config["boundaries"]["plate_partial"]
    y0, y1 = (float(partial[k]) for k in ("heated_y_min_m", "heated_y_max_m"))
    ell2 = a * T_end  # Neumann residual scale squared, as in train.py

    geom = dde.geometry.GeometryXTime(dde.geometry.Rectangle([0, 0], [L, W]), dde.geometry.TimeDomain(0, T_end))

    def pde(x, u):
        u_t = dde.grad.jacobian(u, x, i=0, j=2)
        u_xx = dde.grad.hessian(u, x, i=0, j=0)
        u_yy = dde.grad.hessian(u, x, i=1, j=1)
        return (u_t - a * (u_xx + u_yy)) * T_end

    def on_hot(x, on_b):
        return on_b and np.isclose(x[0], 0.0) and y0 <= x[1] <= y1

    def on_left_insulated(x, on_b):
        return on_b and np.isclose(x[0], 0.0) and not (y0 <= x[1] <= y1)

    def on_right(x, on_b):
        return on_b and np.isclose(x[0], L)

    def on_top_bottom(x, on_b):
        return on_b and (np.isclose(x[1], 0.0) or np.isclose(x[1], W)) and not np.isclose(x[0], 0.0)

    bcs = [
        dde.icbc.DirichletBC(geom, lambda x: np.clip(x[:, 2:3] / ramp_s, 0, 1), on_hot),
        dde.icbc.DirichletBC(geom, lambda x: np.zeros((len(x), 1)), on_right),
        dde.icbc.NeumannBC(geom, lambda x: np.zeros((len(x), 1)), on_left_insulated),
        dde.icbc.NeumannBC(geom, lambda x: np.zeros((len(x), 1)), on_top_bottom),
    ]
    rng = np.random.default_rng(seed)
    anchors = plate_front_weighted(config, 1500, rng, front_fraction=1.0)  # same focus on the heated band
    data = dde.data.TimePDE(geom, pde, bcs, num_domain=3000, num_boundary=1000, num_initial=0,
                            anchors=anchors, train_distribution="pseudo")

    lo = torch.tensor([0.0, 0.0, 0.0])
    hi = torch.tensor([L, W, T_end])
    net = dde.nn.FNN([3] + [64] * 4 + [1], "tanh", "Glorot normal")
    net.apply_feature_transform(lambda x: 2 * (x - lo) / (hi - lo) - 1)
    net.apply_output_transform(lambda x, u: (x[:, 2:3] / T_end) * u)   # theta = 0 at t = 0
    model = dde.Model(data, net)
    weights = [1.0, 20.0, 20.0, ell2, ell2]
    model.compile("adam", lr=2e-3, loss_weights=weights,
                  decay=("exponential", (2e-4 / 2e-3) ** (1 / iterations)))
    start = time.perf_counter()
    losshistory, _ = model.train(iterations=iterations, display_every=500,
                                 callbacks=[dde.callbacks.PDEPointResampler(period=100)], verbose=0)
    if lbfgs_iterations > 0:
        dde.optimizers.config.set_LBFGS_options(maxiter=lbfgs_iterations)
        model.compile("L-BFGS", loss_weights=weights)
        losshistory, _ = model.train(verbose=0)
    seconds = time.perf_counter() - start

    class Kelvin:                    # evaluate_plate expects predict(X) -> temperatures in K
        def predict(self, X):
            return 300.0 + 500.0 * np.asarray(model.predict(np.asarray(X, dtype=np.float32))).ravel()

    metrics = evaluate_plate(Kelvin(), config)["metrics"]
    metrics.update({"case": "deepxde_plate_2d", "deepxde_version": dde.__version__,
                    "backend": dde.backend.backend_name, "train_seconds": seconds, "seed": seed,
                    "iterations_adam": iterations, "iterations_lbfgs": lbfgs_iterations,
                    "status": "smoke" if iterations < 1000 else "training run; review before reporting"})
    steps = [int(s) for s in losshistory.steps]
    hist = [{"step": s, "total": float(np.sum(l))} for s, l in zip(steps, losshistory.loss_train)]
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "deepxde_plate_2d.json").write_text(json.dumps({"metrics": metrics, "history": hist}, indent=2,
                                                          default=float), encoding="utf-8")
    return (metrics, Kelvin()) if return_model else metrics


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="Train the plate PINN with DeepXDE.")
    p.add_argument("--iterations", type=int, default=6000, help="Adam iterations")
    p.add_argument("--lbfgs", type=int, default=0, help="optional L-BFGS iterations afterwards (can be slow on CPU)")
    p.add_argument("--seed", type=int, default=2026)
    p.add_argument("--output", default="results/day11")
    a = p.parse_args()
    if a.iterations < 1 or a.lbfgs < 0:
        p.error("--iterations must be positive and --lbfgs not negative")
    print(json.dumps(run(a.iterations, a.lbfgs, a.seed, a.output), indent=2, default=float))


"""Week 2: the partially heated plate solved with DeepXDE (PyTorch backend), for comparison
with our own training loop (owner: Pavan).

Same physics, same network size, same hard initial condition and same loss scaling
as src/pinn/train.py; DeepXDE handles sampling, boundary residuals and optimisation.

    python -m src.pinn.deepxde_plate                 # 6000 Adam iterations, about 8 minutes on 2 CPU cores
    python -m src.pinn.deepxde_plate --lbfgs 500     # add L-BFGS fine-tuning
"""

from __future__ import annotations

import os
import time

os.environ.setdefault("DDE_BACKEND", "pytorch")

import numpy as np


def run(iterations: int = 6000, lbfgs_iterations: int = 0, seed: int = 0) -> dict:
    try:
        import deepxde as dde
    except ImportError as exc:
        raise RuntimeError("DeepXDE is not installed; install the project requirements and set DDE_BACKEND=pytorch") from exc
    import torch

    from ..geometry.grids import space_time_points
    from ..geometry.sampling import plate_front_weighted
    from ..physics.config import load_config
    from ..physics.derived import alpha as alpha_of
    from ..solver.solver_2d import solve_2d
    from .train import error_metrics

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

    x_ref, y_ref, t_ref, fields = solve_2d(config, nx=201, ny=101, requested_dt=0.1, partial=partial)
    X = space_time_points(x_ref, t_ref, y_ref)
    pred = 300.0 + 500.0 * model.predict(X).reshape(fields.shape)
    metrics = {"case": "deepxde_plate_2d", "deepxde_version": dde.__version__, "train_seconds": seconds,
               "iterations_adam": iterations, "iterations_lbfgs": lbfgs_iterations,
               **error_metrics(pred, fields)}
    steps = [int(s) for s in losshistory.steps]
    hist = [{"step": s, "total": float(np.sum(l))} for s, l in zip(steps, losshistory.loss_train)]
    out_dir = os.environ.get("AEROTWIN_RESULTS_DIR", "results")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "deepxde_plate_2d.json"), "w", encoding="utf-8") as f:
        import json
        json.dump({"metrics": metrics, "history": hist}, f, indent=2)
    return metrics


if __name__ == "__main__":
    import argparse
    import json
    p = argparse.ArgumentParser(description="Train the plate PINN with DeepXDE.")
    p.add_argument("--iterations", type=int, default=6000, help="Adam iterations (about 80 ms each on 2 CPU cores)")
    p.add_argument("--lbfgs", type=int, default=0, help="optional L-BFGS iterations afterwards (can be slow on CPU)")
    a = p.parse_args()
    print(json.dumps(run(a.iterations, a.lbfgs), indent=2, default=float))


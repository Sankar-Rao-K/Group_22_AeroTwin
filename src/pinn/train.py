"""Training loop for forward and inverse PINNs (owner: Pavan).

Loss = w_pde * mean(R^2) + w_dir * mean((theta - target)^2)
     + w_neu * mean((l * n.grad theta)^2) + w_data * mean((theta - theta_obs)^2)
with R = (d theta/dt - alpha * Laplacian(theta)) * t_end (dimensionless) and
l = sqrt(alpha * t_end). Adam with fresh points every step, then optional L-BFGS
on one fixed batch. Runs on CUDA when available (Week 4), otherwise CPU.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

import numpy as np
import torch

from .derivatives import gradient, heat_residual
from .model import TemperatureNet
from .problems import Problem


def pick_device(prefer: str | None = None) -> torch.device:
    if prefer:
        return torch.device(prefer)
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


@dataclass
class TrainConfig:
    adam_steps: int = 3000
    lr: float = 2e-3
    lr_final: float = 2e-4
    lbfgs_steps: int = 0
    w_pde: float = 1.0
    w_dir: float = 20.0
    w_neu: float = 1.0
    w_data: float = 20.0
    log_every: int = 100
    seed: int = 0
    width: int = 64
    depth: int = 4
    device: str | None = None


@dataclass
class TrainResult:
    model: TemperatureNet
    history: list = field(default_factory=list)
    seconds: float = 0.0
    alpha_history: list = field(default_factory=list)
    log_alpha: torch.Tensor | None = None

    @property
    def alpha(self) -> float | None:
        return None if self.log_alpha is None else float(torch.exp(self.log_alpha).item())


def _t(a, device):
    return torch.as_tensor(a, dtype=torch.float32, device=device)


def compute_losses(model: TemperatureNet, problem: Problem, batch: dict, alpha_t, device,
                   data: tuple | None = None) -> dict:
    out = {}
    X = _t(batch["pde"], device).requires_grad_(True)
    th = model.theta(X)
    R = heat_residual(th, X, alpha_t, problem.spatial_dims) * problem.duration
    out["pde"] = torch.mean(R**2)
    if "dirichlet" in batch:
        Xd, target = batch["dirichlet"]
        out["dirichlet"] = torch.mean((model.theta(_t(Xd, device)).squeeze(1) - _t(target, device)) ** 2)
    if "neumann" in batch:
        Xn, normals = batch["neumann"]
        Xn = _t(Xn, device).requires_grad_(True)
        g = gradient(model.theta(Xn), Xn)[:, :problem.spatial_dims]
        flux = torch.sum(g * _t(normals, device), dim=1) * problem.length_scale
        out["neumann"] = torch.mean(flux**2)
    if data is not None:
        Xo, theta_obs = data
        out["data"] = torch.mean((model.theta(Xo).squeeze(1) - theta_obs) ** 2)
    return out


def train(problem: Problem, cfg: TrainConfig | None = None, data: tuple | None = None,
          learn_alpha: bool = False, alpha_init: float | None = None, verbose: bool = False) -> TrainResult:
    """Train a PINN. With learn_alpha=True, alpha becomes a trainable parameter (inverse problem).

    data = (X_obs (N, d) numpy, T_obs (N,) numpy kelvin) adds a data-misfit term.
    """
    cfg = cfg or TrainConfig()
    torch.manual_seed(cfg.seed)
    rng = np.random.default_rng(cfg.seed)
    device = pick_device(cfg.device)
    model = TemperatureNet(problem.lower, problem.upper, problem.t0, problem.dT, cfg.width, cfg.depth).to(device)
    params = list(model.parameters())
    log_alpha = None
    if learn_alpha:
        a0 = alpha_init if alpha_init is not None else 2 * problem.alpha
        log_alpha = torch.nn.Parameter(torch.tensor(math.log(a0), dtype=torch.float32, device=device))
        params.append(log_alpha)
    data_t = None
    if data is not None:
        data_t = (_t(data[0], device), _t((np.asarray(data[1]) - problem.t0) / problem.dT, device))

    def alpha_now():
        return torch.exp(log_alpha) if learn_alpha else torch.tensor(problem.alpha, device=device)

    weights = {"pde": cfg.w_pde, "dirichlet": cfg.w_dir, "neumann": cfg.w_neu, "data": cfg.w_data}
    opt = torch.optim.Adam(params, lr=cfg.lr)
    gamma = (cfg.lr_final / cfg.lr) ** (1.0 / max(cfg.adam_steps, 1))
    sched = torch.optim.lr_scheduler.ExponentialLR(opt, gamma)
    result = TrainResult(model, log_alpha=log_alpha)
    start = time.perf_counter()

    for step in range(1, cfg.adam_steps + 1):
        batch = problem.batch(rng)
        losses = compute_losses(model, problem, batch, alpha_now(), device, data_t)
        total = sum(weights[k] * v for k, v in losses.items())
        opt.zero_grad(set_to_none=True)
        total.backward()
        opt.step()
        sched.step()
        if step % cfg.log_every == 0 or step == 1:
            rec = {"step": step, "phase": "adam", "total": total.item(), **{k: v.item() for k, v in losses.items()},
                   "seconds": time.perf_counter() - start}
            if learn_alpha:
                rec["alpha"] = alpha_now().item()
                result.alpha_history.append((step, rec["alpha"]))
            result.history.append(rec)
            if verbose:
                print({k: (round(v, 6) if isinstance(v, float) else v) for k, v in rec.items()}, flush=True)

    if cfg.lbfgs_steps > 0:
        batch = problem.batch(rng)
        lbfgs = torch.optim.LBFGS(params, lr=1.0, max_iter=cfg.lbfgs_steps, history_size=50,
                                  line_search_fn="strong_wolfe", tolerance_grad=1e-9, tolerance_change=1e-12)
        state = {"it": 0}

        def closure():
            lbfgs.zero_grad(set_to_none=True)
            losses_ = compute_losses(model, problem, batch, alpha_now(), device, data_t)
            tot = sum(weights[k] * v for k, v in losses_.items())
            tot.backward()
            state["it"] += 1
            if state["it"] % cfg.log_every == 0:
                rec = {"step": cfg.adam_steps + state["it"], "phase": "lbfgs", "total": tot.item(),
                       **{k: v.item() for k, v in losses_.items()}, "seconds": time.perf_counter() - start}
                if learn_alpha:
                    rec["alpha"] = alpha_now().item()
                    result.alpha_history.append((rec["step"], rec["alpha"]))
                result.history.append(rec)
                if verbose:
                    print(rec, flush=True)
            return tot

        lbfgs.step(closure)

    result.seconds = time.perf_counter() - start
    model.eval()
    return result


def relative_l2(pred, ref) -> float:
    pred, ref = np.asarray(pred, float), np.asarray(ref, float)
    return float(np.linalg.norm(pred - ref) / np.linalg.norm(ref))


def error_metrics(pred, ref, t0: float = 300.0) -> dict:
    """Errors in kelvin, plus relative L2 of the temperature rise (T - T0)."""
    pred, ref = np.asarray(pred, float), np.asarray(ref, float)
    err = pred - ref
    rise = ref - t0
    return {
        "max_abs_K": float(np.max(np.abs(err))),
        "mae_K": float(np.mean(np.abs(err))),
        "rmse_K": float(np.sqrt(np.mean(err**2))),
        "rel_l2_rise": float(np.linalg.norm(err) / max(np.linalg.norm(rise), 1e-12)),
    }

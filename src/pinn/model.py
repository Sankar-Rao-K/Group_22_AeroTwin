"""Temperature network T(x, [y], [z], t) (Pavan, 13 Dec 2026).

* inputs are physical SI coordinates, time last (docs/conventions.md)
* each input is scaled to [-1, 1] inside the network from the domain bounds
* tanh activations: smooth, so second derivatives (the Laplacian) exist
* output theta = (T - T0) / (Th - T0); with hard_ic=True the network output is
  multiplied by the scaled time, so T = T0 exactly at t = 0 (initial condition built in)

Example (untrained, so the values mean nothing yet; only the shapes and units):

    >>> import torch
    >>> from src.pinn.model import TemperatureNet
    >>> net = TemperatureNet.for_case({"geometry": {"length": 0.1, "width": 0.05},
    ...                                "simulation": {"duration": 10.0}}, "plate")
    >>> X = torch.rand(1000, 3) * torch.tensor([0.1, 0.05, 10.0])
    >>> T = net(X)                       # (1000, 1) kelvin
    >>> print(T.min().item(), T.max().item())
"""

from __future__ import annotations

from typing import Sequence

import torch
import torch.nn as nn


class TemperatureNet(nn.Module):
    """Fully connected tanh network: width x depth hidden layers, Xavier initialisation."""

    def __init__(self, lower: Sequence[float], upper: Sequence[float], t0: float = 300.0, dT: float = 500.0,
                 width: int = 64, depth: int = 4, hard_ic: bool = True):
        super().__init__()
        lower_t = torch.as_tensor(lower, dtype=torch.float32)
        upper_t = torch.as_tensor(upper, dtype=torch.float32)
        if lower_t.shape != upper_t.shape or lower_t.ndim != 1 or len(lower_t) < 2:
            raise ValueError("lower and upper must be 1D with the same length (at least x and t)")
        if torch.any(upper_t <= lower_t):
            raise ValueError("every upper bound must exceed its lower bound")
        self.in_dim = len(lower_t)
        self.register_buffer("lower", lower_t)
        self.register_buffer("upper", upper_t)
        self.t0, self.dT, self.hard_ic = float(t0), float(dT), bool(hard_ic)
        layers: list[nn.Module] = []
        d = self.in_dim
        for _ in range(depth):
            lin = nn.Linear(d, width)
            nn.init.xavier_normal_(lin.weight)
            nn.init.zeros_(lin.bias)
            layers += [lin, nn.Tanh()]
            d = width
        out = nn.Linear(d, 1)
        nn.init.xavier_normal_(out.weight)
        nn.init.zeros_(out.bias)
        layers.append(out)
        self.net = nn.Sequential(*layers)

    @classmethod
    def for_case(cls, config: dict, case: str, **kwargs) -> "TemperatureNet":
        """Bounds from the config: 'rod' -> (x, t), 'plate' -> (x, y, t). T0 and dT from the conditions if given."""
        g, duration = config["geometry"], float(config["simulation"]["duration"])
        if case == "rod":
            lower, upper = [0.0, 0.0], [float(g["length"]), duration]
        elif case == "plate":
            lower, upper = [0.0, 0.0, 0.0], [float(g["length"]), float(g["width"]), duration]
        else:
            raise ValueError(f"unknown case {case!r}: use 'rod' or 'plate' (the blade comes with its spec)")
        c = config.get("conditions", {})
        if "initial_temperature" in c and "hot_boundary_temperature" in c:
            kwargs.setdefault("t0", float(c["initial_temperature"]))
            kwargs.setdefault("dT", float(c["hot_boundary_temperature"]) - float(c["initial_temperature"]))
        return cls(lower, upper, **kwargs)

    def scale(self, X: torch.Tensor) -> torch.Tensor:
        """Physical inputs -> [-1, 1] per column (docs/conventions.md)."""
        return 2.0 * (X - self.lower) / (self.upper - self.lower) - 1.0

    def theta(self, X: torch.Tensor) -> torch.Tensor:
        if X.ndim != 2 or X.shape[1] != self.in_dim:
            raise ValueError(f"expected input of shape (N, {self.in_dim}), got {tuple(X.shape)}")
        out = self.net(self.scale(X))
        if self.hard_ic:
            t_hat = (X[:, -1:] - self.lower[-1]) / (self.upper[-1] - self.lower[-1])
            out = t_hat * out
        return out

    def forward(self, X: torch.Tensor) -> torch.Tensor:
        """Temperature in kelvin, shape (N, 1)."""
        return self.t0 + self.dT * self.theta(X)

    @torch.no_grad()
    def predict(self, X, batch_size: int = 262_144, device: str | None = None):
        """Batched inference on a numpy array or tensor; returns numpy (N,) kelvin."""
        import numpy as np
        dev = device or next(self.parameters()).device
        X = torch.as_tensor(X, dtype=torch.float32)
        out = []
        for i in range(0, len(X), batch_size):
            out.append(self.forward(X[i:i + batch_size].to(dev)).squeeze(1).cpu())
        return np.concatenate([o.numpy() for o in out]) if out else np.empty(0)

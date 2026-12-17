"""Autograd derivative helpers, checked against known answers (Pavan, 15 Dec 2026)."""
import math

import pytest
import torch

from src.pinn.derivatives import gradient, heat_residual, second_derivative
from src.pinn.model import TemperatureNet

F64 = torch.float64
L, W, DURATION = 0.1, 0.05, 10.0

# alpha = k / (rho * cp). INCONEL 718 at 21 C from Ritika's config/material_config.json (SMC-045),
# and the old provisional values from Day 2, to show the check does not depend on the material.
ALPHAS = {"inconel_718": 11.4 / (8190 * 435), "provisional_day2": 20 / (8200 * 500)}


def points(n, *upper, seed=0):
    g = torch.Generator().manual_seed(seed)
    X = torch.rand(n, len(upper), generator=g, dtype=F64) * torch.tensor(upper, dtype=F64)
    return X.requires_grad_(True)


def test_sin_gives_cos_and_minus_sin():
    X = torch.linspace(-2 * math.pi, 2 * math.pi, 401, dtype=F64).reshape(-1, 1).requires_grad_(True)
    u = torch.sin(X)
    assert torch.allclose(gradient(u, X), torch.cos(X), atol=1e-14)
    assert torch.allclose(second_derivative(u, X, 0), -torch.sin(X), atol=1e-14)


def test_cube_gives_3x2_and_6x():
    X = torch.linspace(-3, 3, 301, dtype=F64).reshape(-1, 1).requires_grad_(True)
    u = X**3
    assert torch.allclose(gradient(u, X), 3 * X**2, atol=1e-12)
    assert torch.allclose(second_derivative(u, X, 0), 6 * X, atol=1e-12)


def test_each_column_separately():
    X = points(200, 2.0, 1.0, 3.0)                        # columns (x, y, t)
    x, y, t = X[:, :1], X[:, 1:2], X[:, 2:]
    u = torch.sin(x) * y**2 + t**3
    du = gradient(u, X)
    assert torch.allclose(du, torch.cat([torch.cos(x) * y**2, 2 * y * torch.sin(x), 3 * t**2], 1), atol=1e-12)
    assert torch.allclose(second_derivative(u, X, 0, du), -torch.sin(x) * y**2, atol=1e-12)
    assert torch.allclose(second_derivative(u, X, 1, du), 2 * torch.sin(x), atol=1e-12)
    assert torch.allclose(second_derivative(u, X, 2, du), 6 * t, atol=1e-12)


@pytest.mark.parametrize("alpha", ALPHAS.values(), ids=ALPHAS.keys())
def test_exact_1d_heat_solution_has_zero_residual(alpha):
    # T = 300 + 500 sin(pi x / L) exp(-alpha (pi / L)^2 t), in kelvin
    X = points(2000, L, DURATION)
    x, t = X[:, :1], X[:, 1:]
    T = 300 + 500 * torch.sin(math.pi * x / L) * torch.exp(-alpha * (math.pi / L) ** 2 * t)
    assert heat_residual(T, X, alpha).abs().max() < 1e-10


@pytest.mark.parametrize("alpha", ALPHAS.values(), ids=ALPHAS.keys())
def test_exact_2d_plate_mode_has_zero_residual(alpha):
    # Babur's 2D check: sin(pi x / L) cos(pi y / W) exp(-alpha pi^2 (1/L^2 + 1/W^2) t)
    X = points(2000, L, W, DURATION)
    x, y, t = X[:, :1], X[:, 1:2], X[:, 2:]
    T = 300 + 500 * torch.sin(math.pi * x / L) * torch.cos(math.pi * y / W) * torch.exp(
        -alpha * math.pi**2 * (1 / L**2 + 1 / W**2) * t)
    assert heat_residual(T, X, alpha).abs().max() < 1e-10


def test_wrong_solution_is_caught():
    # same shape, decay rate doubled: no longer a solution, so the residual must be large
    alpha = ALPHAS["inconel_718"]
    X = points(500, L, DURATION)
    x, t = X[:, :1], X[:, 1:]
    T = 300 + 500 * torch.sin(math.pi * x / L) * torch.exp(-2 * alpha * (math.pi / L) ** 2 * t)
    assert heat_residual(T, X, alpha).abs().max() > 1e-3


@pytest.mark.parametrize("dtype", [torch.float32, F64])
def test_helpers_run_on_the_untrained_network(dtype):
    # shapes only: the values mean nothing until the network is trained
    torch.manual_seed(0)
    net = TemperatureNet([0.0, 0.0, 0.0], [L, W, DURATION]).to(dtype)
    X = points(256, L, W, DURATION).detach().to(dtype).requires_grad_(True)
    T = net(X)
    du = gradient(T, X)
    r = heat_residual(T, X, ALPHAS["inconel_718"])
    assert du.shape == (256, 3) and r.shape == (256, 1)
    assert torch.isfinite(r).all()
    r.pow(2).mean().backward()                            # the residual can be trained on
    assert all(p.grad is not None for p in net.parameters())


def test_clear_errors():
    X = torch.rand(10, 2, dtype=F64)
    with pytest.raises(ValueError, match="requires_grad"):
        gradient(X[:, :1] ** 2, X)
    X.requires_grad_(True)
    with pytest.raises(ValueError):
        gradient(X ** 2, X)                                # u must be (N, 1)
    with pytest.raises(ValueError):
        second_derivative(X[:, :1] ** 2, X, 2)
    with pytest.raises(ValueError):
        heat_residual(X[:, :1] ** 2, X, 1.0, spatial_dims=2)

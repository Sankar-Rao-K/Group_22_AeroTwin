"""Autograd derivatives for the physics loss (Pavan, 15 Dec 2026).

The network takes X with columns (x, [y], [z], t), time last (docs/conventions.md), and returns
u with shape (N, 1). Everything here keeps the autograd graph (create_graph=True), because the
Week 2 loss has to be differentiated again with respect to the network weights.

    >>> import torch
    >>> from src.pinn.derivatives import gradient, second_derivative, heat_residual
    >>> X = torch.rand(100, 2, dtype=torch.float64, requires_grad=True)   # columns (x, t)
    >>> u = torch.sin(X[:, :1]) * torch.exp(-X[:, 1:])
    >>> du = gradient(u, X)                  # (100, 2): du/dx, du/dt
    >>> uxx = second_derivative(u, X, 0)     # (100, 1): d2u/dx2
    >>> r = heat_residual(u, X, alpha=1.0)   # du/dt - alpha * d2u/dx2, zero for this u
"""

from __future__ import annotations

import torch


def _check(u: torch.Tensor, X: torch.Tensor) -> None:
    if not X.requires_grad:
        raise ValueError("X needs requires_grad=True before the forward pass, or there is nothing to differentiate")
    if u.ndim != 2 or u.shape[1] != 1 or u.shape[0] != X.shape[0]:
        raise ValueError(f"u must have shape (N, 1) with N = {X.shape[0]}, got {tuple(u.shape)}")


def gradient(u: torch.Tensor, X: torch.Tensor) -> torch.Tensor:
    """du/dX for every input column, shape (N, d).

    grad_outputs=ones works because row k of u depends only on row k of X, so the gradient of
    sum(u) is the per-point derivative.
    """
    _check(u, X)
    return torch.autograd.grad(u, X, grad_outputs=torch.ones_like(u), create_graph=True)[0]


def second_derivative(u: torch.Tensor, X: torch.Tensor, dim: int, du: torch.Tensor | None = None) -> torch.Tensor:
    """d2u/dX[:, dim]2, shape (N, 1). Pass du from gradient() to avoid computing it twice."""
    if not 0 <= dim < X.shape[1]:
        raise ValueError(f"dim must be between 0 and {X.shape[1] - 1}, got {dim}")
    du = gradient(u, X) if du is None else du
    first = du[:, dim:dim + 1]
    return torch.autograd.grad(first, X, grad_outputs=torch.ones_like(first), create_graph=True)[0][:, dim:dim + 1]


def heat_residual(u: torch.Tensor, X: torch.Tensor, alpha: float, spatial_dims: int | None = None) -> torch.Tensor:
    """du/dt - alpha * (d2u/dx2 [+ d2u/dy2] [+ d2u/dz2]), shape (N, 1).

    Time is the last column; the columns before it are space (default: all of them).
    """
    spatial_dims = X.shape[1] - 1 if spatial_dims is None else spatial_dims
    if not 1 <= spatial_dims <= X.shape[1] - 1:
        raise ValueError("need at least one space column before the time column")
    du = gradient(u, X)
    laplacian = sum(second_derivative(u, X, d, du) for d in range(spatial_dims))
    return du[:, -1:] - alpha * laplacian

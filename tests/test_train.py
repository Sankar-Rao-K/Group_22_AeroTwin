"""Physics-informed loss and training loop, on tiny settings (Pavan, 20 Dec 2026).

These check the code path only (a few optimiser steps); they say nothing about accuracy.
"""
import numpy as np
import pytest
import torch

from src.physics.config import load_config
from src.pinn.model import TemperatureNet
from src.pinn.problems import PlatePartial2D, Rod1D, Sizes
from src.pinn.train import TrainConfig, compute_losses, error_metrics, train

TINY = Sizes(pde=64, boundary=32)


@pytest.fixture(scope="module")
def config():
    return load_config()


def net_for(problem):
    torch.manual_seed(0)
    return TemperatureNet(problem.lower, problem.upper, problem.t0, problem.dT, width=16, depth=2)


@pytest.mark.parametrize("make,keys", [(Rod1D, {"pde", "dirichlet"}), (PlatePartial2D, {"pde", "dirichlet", "neumann"})])
def test_loss_terms_are_finite_scalars(config, make, keys):
    problem = make(config, TINY)
    losses = compute_losses(net_for(problem), problem, problem.batch(np.random.default_rng(0)),
                            torch.tensor(problem.alpha), "cpu")
    assert set(losses) == keys
    assert all(v.ndim == 0 and torch.isfinite(v) and v >= 0 for v in losses.values())


def test_every_loss_term_reaches_the_weights(config):
    problem = PlatePartial2D(config, TINY)
    model = net_for(problem)
    batch = problem.batch(np.random.default_rng(1))
    for name, value in compute_losses(model, problem, batch, torch.tensor(problem.alpha), "cpu").items():
        model.zero_grad()
        value.backward()
        grads = [p.grad for p in model.parameters()]
        assert all(g is not None for g in grads), name
        assert sum(float(g.abs().sum()) for g in grads) > 0, name


def test_seeded_training_is_reproducible_and_changes_the_weights(config):
    problem = Rod1D(config, TINY)
    cfg = TrainConfig(adam_steps=3, log_every=1, width=16, depth=2, seed=11)
    a, b = train(problem, cfg), train(problem, cfg)
    assert [h["total"] for h in a.history] == [h["total"] for h in b.history]
    torch.manual_seed(11)                                   # the same start as train() with seed 11
    fresh = TemperatureNet(problem.lower, problem.upper, problem.t0, problem.dT, 16, 2)
    changed = any(not torch.equal(p, q) for p, q in zip(a.model.parameters(), fresh.parameters()))
    assert changed


def test_learned_alpha_is_tracked(config):
    problem = Rod1D(config, TINY)
    result = train(problem, TrainConfig(adam_steps=2, log_every=1, width=16, depth=2), learn_alpha=True)
    assert result.alpha is not None and result.alpha > 0 and len(result.alpha_history) == 2


def test_error_metrics_in_kelvin():
    ref = np.array([300.0, 400.0, 800.0])
    assert error_metrics(ref, ref) == {"max_abs_K": 0.0, "mae_K": 0.0, "rmse_K": 0.0, "rel_l2_rise": 0.0}
    m = error_metrics(ref + 2.0, ref)
    assert m["max_abs_K"] == pytest.approx(2) and m["mae_K"] == pytest.approx(2) and m["rmse_K"] == pytest.approx(2)
    assert m["rel_l2_rise"] == pytest.approx(np.linalg.norm([2, 2, 2]) / np.linalg.norm([0, 100, 500]))

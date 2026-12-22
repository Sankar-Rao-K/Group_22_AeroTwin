"""Basic PyTorch network (Pavan, 13 Dec 2026)."""
import time

import numpy as np
import pytest
import torch

from src.pinn.model import TemperatureNet

ROD = ([0.0, 0.0], [0.1, 10.0])                                  # (x, t)
PLATE = ([0.0, 0.0, 0.0], [0.1, 0.05, 10.0])                     # (x, y, t)
BLADE = ([0.0, -0.0026, 0.0, 0.0], [0.0424, 0.0026, 0.0628, 10.0])   # (x, y, z, t), box around Ritika's blade spec (Day 4)


@pytest.mark.parametrize("bounds", [ROD, PLATE, BLADE])
def test_output_shape_for_1d_2d_3d(bounds):
    lo, hi = bounds
    net = TemperatureNet(lo, hi)
    X = torch.rand(64, len(lo))
    assert net(X).shape == (64, 1)


def test_bounds_from_the_config():
    config = {"geometry": {"length": 0.1, "width": 0.05}, "simulation": {"duration": 10.0},
              "conditions": {"initial_temperature": 300.0, "hot_boundary_temperature": 800.0}}
    rod = TemperatureNet.for_case(config, "rod")
    plate = TemperatureNet.for_case(config, "plate")
    assert rod.in_dim == 2 and plate.in_dim == 3
    assert torch.allclose(plate.upper, torch.tensor([0.1, 0.05, 10.0]))
    assert (plate.t0, plate.dT) == (300.0, 500.0)
    with pytest.raises(ValueError):
        TemperatureNet.for_case(config, "blade")


def test_inputs_are_scaled_to_minus_one_one():
    net = TemperatureNet(*PLATE)
    corners = torch.tensor([PLATE[0], PLATE[1]])
    assert torch.allclose(net.scale(corners), torch.tensor([[-1.0, -1.0, -1.0], [1.0, 1.0, 1.0]]))


def test_initial_condition_is_built_in():
    net = TemperatureNet(*ROD)
    X = torch.rand(100, 2) * torch.tensor([0.1, 0.0])           # t = 0 everywhere
    assert torch.allclose(net(X), torch.full((100, 1), 300.0))


def test_output_is_kelvin_from_theta():
    net = TemperatureNet(*ROD, t0=300.0, dT=500.0)
    X = torch.tensor([[0.05, 5.0]])
    assert torch.allclose(net(X), 300.0 + 500.0 * net.theta(X))


def test_gradients_reach_every_parameter():
    net = TemperatureNet(*PLATE)
    net(torch.rand(32, 3)).sum().backward()
    assert all(p.grad is not None and torch.any(p.grad != 0) for p in net.parameters())


def test_same_seed_same_network():
    torch.manual_seed(0)
    a = TemperatureNet(*ROD)
    torch.manual_seed(0)
    b = TemperatureNet(*ROD)
    X = torch.rand(10, 2) * torch.tensor([0.1, 10.0])
    assert torch.equal(a(X), b(X))


def test_tanh_gives_a_second_derivative():
    # Week 2 needs d2T/dx2; tanh keeps it non-zero (ReLU would give zero almost everywhere)
    net = TemperatureNet(*ROD)
    X = torch.tensor([[0.02, 5.0]], requires_grad=True)
    T = net(X)
    g = torch.autograd.grad(T, X, create_graph=True)[0]
    g2 = torch.autograd.grad(g[:, 0].sum(), X)[0]
    assert torch.isfinite(g2).all() and g2[0, 0] != 0


def test_wrong_input_width_or_bounds_rejected():
    net = TemperatureNet(*ROD)
    with pytest.raises(ValueError):
        net(torch.rand(5, 3))
    with pytest.raises(ValueError):
        TemperatureNet([0.0, 1.0], [1.0, 1.0])


def test_batched_predict_on_numpy():
    net = TemperatureNet(*BLADE)
    out = net.predict(np.zeros((1000, 4)), batch_size=256)
    assert out.shape == (1000,) and np.allclose(out, 300.0)


def test_forward_pass_is_fast():
    net = TemperatureNet(*BLADE)
    X = torch.rand(10_000, 4)
    start = time.perf_counter()
    with torch.no_grad():
        net(X)
    assert time.perf_counter() - start < 1.0

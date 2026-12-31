"""Timing script plumbing (Pavan, 31 Dec 2026). Three training steps at most: checks the wiring only."""
import pytest
import torch

from scripts.timing_run import hardware, projection, time_problem
from src.physics.config import load_config
from src.pinn.problems import Sizes
from src.pinn.train import pick_device


def test_projection_arithmetic():
    p = projection(10.0, 200)
    assert p["seconds_per_step"] == pytest.approx(0.05)
    assert p["minutes_for_3000_steps"] == pytest.approx(2.5)
    assert p["minutes_for_6000_steps"] == pytest.approx(5.0)
    with pytest.raises(ValueError):
        projection(1.0, 0)


def test_device_choice_and_hardware_report():
    assert pick_device("cpu").type == "cpu"
    assert pick_device(None).type == ("cuda" if torch.cuda.is_available() else "cpu")
    info = hardware(torch.device("cpu"))
    assert info["device"] == "cpu" and info["cpu_threads"] >= 1 and "gpu" not in info


def test_a_few_steps_are_timed():
    row = time_problem("rod", load_config(), 3, "cpu", Sizes(pde=100, boundary=20))
    assert row["steps"] == 3 and row["seconds"] >= 0 and row["minutes_for_6000_steps"] >= 0

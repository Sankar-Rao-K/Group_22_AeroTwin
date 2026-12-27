import numpy as np
import pytest

from src.sensors import (
    add_gaussian_noise,
    generate_mock_observations,
    leading_edge_packed_sensors,
    plate_sensor_grid,
)


def test_plate_sensor_grid_shape_and_bounds():
    pts = plate_sensor_grid((0.0, 0.1), (0.0, 0.05), nx=5, ny=4, margin_fraction=0.05)
    assert pts.shape == (20, 2)
    assert np.all(pts[:, 0] > 0.0) and np.all(pts[:, 0] < 0.1)
    assert np.all(pts[:, 1] > 0.0) and np.all(pts[:, 1] < 0.05)


def test_leading_edge_packed_sensors_reproducible_and_fraction():
    p1 = leading_edge_packed_sensors((0.0, 0.1), (0.0, 0.05), n_sensors=20, front_band_m=0.0226, seed=2026)
    p2 = leading_edge_packed_sensors((0.0, 0.1), (0.0, 0.05), n_sensors=20, front_band_m=0.0226, seed=2026)
    p3 = leading_edge_packed_sensors((0.0, 0.1), (0.0, 0.05), n_sensors=20, front_band_m=0.0226, seed=99)
    assert np.array_equal(p1, p2)
    assert not np.array_equal(p1, p3)
    assert np.sum(p1[:, 0] <= 0.0226) == 12


def test_add_gaussian_noise_zero_and_seeded():
    temps = np.linspace(300.0, 900.0, 50)
    assert np.array_equal(add_gaussian_noise(temps, noise_level=0.0), temps)
    n1 = add_gaussian_noise(temps, noise_level=0.02, seed=2026)
    n2 = add_gaussian_noise(temps, noise_level=0.02, seed=2026)
    assert np.array_equal(n1, n2)
    assert not np.array_equal(n1, temps)


def test_generate_mock_observations_validates_length():
    pts = np.zeros((5, 2))
    temps = np.zeros(4)
    with pytest.raises(ValueError):
        generate_mock_observations(pts, temps)

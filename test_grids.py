"""Tests for the shared grids (Shankar, 11 Dec 2026)."""
import numpy as np
import pytest

from src.geometry import grids

CONFIG = {"geometry": {"length": 0.1, "width": 0.05}}


def test_spacing_is_2_mm():
    x = grids.rod_grid(CONFIG)
    xp, yp = grids.plate_grid(CONFIG)
    assert len(x) == 51 and x[0] == 0 and x[-1] == pytest.approx(0.1)
    assert np.allclose(np.diff(xp), 0.002) and np.allclose(np.diff(yp), 0.002)
    assert len(yp) == 26


def test_time_levels_never_exceed_requested_step():
    t = grids.time_levels(10.0, 0.1)
    assert len(t) == 101 and t[-1] == 10.0
    t2 = grids.time_levels(10.0, 0.3)
    assert np.all(np.diff(t2) <= 0.3 + 1e-12) and t2[-1] == 10.0


def test_row_rule_matches_numpy_and_round_trips():
    nx, ny, nt = 51, 26, 101
    field = np.arange(nt * ny * nx).reshape(nt, ny, nx)
    for n, j, i in [(0, 0, 0), (3, 2, 7), (100, 25, 50)]:
        r = grids.row_index(n, j, i, nx, ny)
        assert field.ravel()[r] == field[n, j, i]
        assert tuple(int(v) for v in grids.unflatten_row(r, nx, ny)) == (n, j, i)
    assert grids.row_index(3, 2, 7, nx, ny) == 4087


def test_points_come_out_x_fastest_time_last():
    pts = grids.space_time_points(np.array([0.0, 1.0, 2.0]), np.array([0.0, 5.0]), np.array([0.0, 4.0]))
    assert pts.shape == (12, 3)
    assert pts[:3, 0].tolist() == [0.0, 1.0, 2.0]       # x moves first
    assert pts[:6, 2].tolist() == [0.0] * 6              # whole first time level before the next
    rod = grids.space_time_points(np.array([0.0, 1.0]), np.array([0.0, 5.0]))
    assert rod.tolist() == [[0.0, 0.0], [1.0, 0.0], [0.0, 5.0], [1.0, 5.0]]


@pytest.mark.parametrize("length,points", [(0.0, 10), (0.1, 1), (-1.0, 5)])
def test_bad_axis_rejected(length, points):
    with pytest.raises(ValueError):
        grids.axis(length, points)

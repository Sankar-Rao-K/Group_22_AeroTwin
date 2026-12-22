"""Checks for the rules in docs/conventions.md (Pavan, 11 Dec 2026).

If these pass, everyone who flattens a (t, y, x) array and everyone who
reads a CSV row is talking about the same node.
"""
import numpy as np
import pytest

NX, NY, NT = 51, 26, 101


def row(n, j, i, nx=NX, ny=NY):
    return (n * ny + j) * nx + i


@pytest.mark.parametrize("n,j,i", [(0, 0, 0), (3, 2, 7), (50, 13, 25), (100, 25, 50), (7, 25, 0)])
def test_row_rule_matches_numpy_flattening(n, j, i):
    field = np.arange(NT * NY * NX).reshape(NT, NY, NX)
    assert field.ravel()[row(n, j, i)] == field[n, j, i]


def test_worked_example_from_day_1():
    # x = 14 mm, y = 4 mm, t = 0.3 s on the 2 mm / 0.1 s grid
    assert row(3, 2, 7) == 4087


def test_x_changes_fastest():
    field = np.arange(2 * 3 * 4).reshape(2, 3, 4)
    flat = field.ravel()
    assert list(flat[:4]) == list(field[0, 0, :])   # first four values walk along x


def test_node_id_3d_round_trip():
    nx, ny, nz = 5, 4, 3
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                node = i + nx * (j + ny * k)
                assert (node % nx, (node // nx) % ny, node // (nx * ny)) == (i, j, k)


def test_scaled_output_range():
    t0, dT = 300.0, 500.0
    assert (300.0 - t0) / dT == 0.0 and (800.0 - t0) / dT == 1.0

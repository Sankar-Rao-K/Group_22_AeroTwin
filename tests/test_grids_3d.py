"""Tests for the 3D grid and node IDs (Shankar, 12 Dec 2026)."""
import numpy as np
import pytest

from src.geometry import grids


def test_node_id_round_trip_every_node():
    nx, ny, nz = 7, 5, 4
    ids = np.arange(nx * ny * nz)
    i, j, k = grids.ijk(ids, nx, ny)
    assert np.array_equal(grids.node_id(i, j, k, nx, ny), ids)


def test_node_id_matches_numpy_ravel_of_z_y_x():
    nx, ny, nz = 6, 4, 3
    cube = np.arange(nz * ny * nx).reshape(nz, ny, nx)      # stored as (z, y, x)
    for i, j, k in [(0, 0, 0), (5, 3, 2), (2, 1, 1)]:
        assert cube.ravel()[grids.node_id(i, j, k, nx, ny)] == cube[k, j, i]


def test_formula_from_conventions():
    # Pavan's conventions: id = i + nx * (j + ny * k)
    assert grids.node_id(2, 3, 1, 51, 26) == 2 + 51 * (3 + 26 * 1)


def test_box_grid_rows_are_node_ids():
    nx, ny, nz = 5, 4, 3
    pts = grids.box_grid((0.04, 0.03, 0.02), (nx, ny, nz))
    assert pts.shape == (nx * ny * nz, 3)
    i, j, k = 4, 2, 1
    assert np.allclose(pts[grids.node_id(i, j, k, nx, ny)], [0.04, 0.02, 0.01])
    assert pts[:nx, 1].tolist() == [0.0] * nx and np.all(np.diff(pts[:nx, 0]) > 0)   # x fastest


def test_memory_of_day1_example():
    # Day 1 table: 51 x 26 x 26 box, 101 time levels, float64
    nodes = 51 * 26 * 26
    assert nodes == 34_476
    assert grids.memory_bytes(nodes, 101) == 3_482_076 * 8
    assert grids.memory_bytes(nodes, 101) / 1e6 == pytest.approx(27.86, abs=0.01)


def test_box_grid_rejects_bad_input():
    with pytest.raises(ValueError):
        grids.box_grid((0.1, 0.1), (5, 5))

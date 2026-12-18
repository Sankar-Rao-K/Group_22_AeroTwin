"""Mesh pipeline on a rectangle and on a polygon (Shankar, 13 Dec 2026)."""
import numpy as np
import pytest

trimesh = pytest.importorskip("trimesh")

from src.geometry.blade_mesh import (PLACEHOLDER, export_mesh, extrude_profile, mesh_checks,
                                     rectangle_outline, signed_area)


@pytest.fixture
def box():
    p = PLACEHOLDER
    return extrude_profile(rectangle_outline(p["chord"], p["thickness"]), p["span"], n_span=11)


def test_counts_and_vertex_order(box):
    v, f = box
    assert v.shape == (4 * 11 + 2, 3)
    assert f.shape == (2 * 4 * 10 + 2 * 4, 3)                 # 2 triangles per edge per band + 2 caps
    assert np.allclose(v[3 * 4 + 2], [0.040, 0.004, 0.018])   # outline point 2 on station 3 -> 3 * N + 2
    assert v[-2, 2] == 0.0 and v[-1, 2] == pytest.approx(0.060)


def test_box_is_closed_with_the_right_volume_and_size(box):
    c = mesh_checks(*box)
    assert c["watertight"] and c["winding_consistent"]
    assert c["volume"] == pytest.approx(0.040 * 0.008 * 0.060, rel=1e-9)   # positive: normals point out
    assert np.allclose(c["size_xyz"], [0.040, 0.008, 0.060])


def test_polygon_volume_is_area_times_span():
    angles = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    outline = np.column_stack((0.01 * np.cos(angles), 0.005 * np.sin(angles)))   # ellipse-like polygon
    v, f = extrude_profile(outline, 0.05, n_span=6)
    c = mesh_checks(v, f)
    assert c["watertight"]
    assert c["volume"] == pytest.approx(signed_area(outline) * 0.05, rel=1e-9)


def test_bad_inputs_rejected():
    rect = rectangle_outline(0.04, 0.008)
    with pytest.raises(ValueError):
        extrude_profile(rect[::-1], 0.06)          # clockwise
    with pytest.raises(ValueError):
        extrude_profile(rect[:2], 0.06)            # too few points
    with pytest.raises(ValueError):
        extrude_profile(rect, 0.0)
    with pytest.raises(ValueError):
        extrude_profile(rect, 0.06, n_span=1)


def test_stl_export_round_trip_in_mm(box, tmp_path):
    path = export_mesh(*box, tmp_path / "box.stl", scale=1000.0)
    back = trimesh.load(path)
    assert back.is_watertight
    assert np.allclose(back.extents, [40.0, 8.0, 60.0], atol=1e-6)
    assert back.volume == pytest.approx(40 * 8 * 60, rel=1e-6)

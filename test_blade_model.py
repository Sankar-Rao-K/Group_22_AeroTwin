"""The blade mesh the viewer loads (Shankar, 15 Dec 2026)."""
import json
from pathlib import Path

import numpy as np
import pytest

trimesh = pytest.importorskip("trimesh")

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "dashboard" / "public" / "models"


@pytest.fixture(scope="module")
def blade():
    return trimesh.load(MODELS / "blade.stl")


@pytest.fixture(scope="module")
def info():
    return json.loads((MODELS / "blade.json").read_text())


def test_closed_and_outward(blade):
    assert blade.is_watertight and blade.is_winding_consistent
    assert blade.volume > 0


def test_size_in_the_blade_frame_mm(blade, info):
    lo, hi = blade.bounds
    assert np.allclose(lo, [0.0, -info["max_thickness_mm"] / 2, 0.0], atol=0.01)        # leading edge at x = 0, root at z = 0
    assert np.allclose(blade.extents, [info["chord_mm"], info["max_thickness_mm"], info["span_mm"]], atol=0.01)
    assert (info["chord_mm"], info["span_mm"]) == (42.4, 62.8)


def test_volume_is_section_area_times_span(blade, info):
    assert blade.volume == pytest.approx(info["section_area_mm2"] * info["span_mm"], rel=1e-6)
    # NACA 00xx section area is about 0.685 t c^2 (t = 0.12 here)
    assert info["section_area_mm2"] == pytest.approx(0.685 * 0.12 * info["chord_mm"] ** 2, rel=0.015)


def test_info_matches_the_file(blade, info):
    assert len(blade.faces) == info["faces"] == 2 * 160 * 20 + 2 * 160
    assert len(blade.vertices) == info["vertices"] == 160 * 21 + 2
    assert info["watertight"] and info["winding_consistent"]
    assert "NASA CR-165608" in info["size_source"]


def test_file_is_up_to_date_with_ritikas_spec(blade):
    # runs after the merge, when Ritika's naca.py and blade_spec.json are on the same branch
    if not (ROOT / "src" / "geometry" / "naca.py").exists() or not (ROOT / "config" / "blade_spec.json").exists():
        pytest.skip("Ritika's naca.py and blade_spec.json are not merged into this branch yet")
    from src.geometry.build_blade import build_blade, read_spec
    vertices, faces, _, _ = build_blade(read_spec())
    rebuilt = trimesh.Trimesh(vertices * 1000, faces)
    assert np.allclose(np.sort(rebuilt.vertices, axis=0), np.sort(blade.vertices, axis=0), atol=1e-3)

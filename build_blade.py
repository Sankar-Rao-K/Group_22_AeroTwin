"""Build the Week 1 blade mesh for the viewer (Shankar, 15 Dec 2026).

    python -m src.geometry.build_blade

Ritika's NACA outline (src/geometry/naca.py) and blade size (config/blade_spec.json) go through
extrude_profile() from blade_mesh.py. Writes, in millimetres:
    dashboard/public/models/blade.stl    the surface
    dashboard/public/models/blade.json   size, mesh checks and source, read by the viewer's label
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .blade_mesh import export_mesh, extrude_profile, mesh_checks

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "config" / "blade_spec.json"
MODELS = ROOT / "dashboard" / "public" / "models"


def read_spec(path: Path = SPEC) -> dict:
    if not path.exists():
        raise SystemExit(f"{path} not found: Ritika's blade spec arrives with her branch (see HOW_TO_COMMIT.md)")
    return json.loads(path.read_text(encoding="utf-8"))


def build_blade(spec: dict, n_points: int = 81, n_span: int = 21):
    """Vertices (m) and faces of the blade: NACA outline extruded along the span."""
    try:
        from .naca import naca4_profile, parse_code
    except ImportError as exc:
        raise SystemExit("src/geometry/naca.py (Ritika) is not on this branch yet (see HOW_TO_COMMIT.md)") from exc
    outline = naca4_profile(spec["profile"], float(spec["chord"]), n_points)
    vertices, faces = extrude_profile(outline, float(spec["span"]), n_span)
    thickness = parse_code(spec["profile"]) * float(spec["chord"])
    return vertices, faces, outline, thickness


def blade_info(spec: dict, vertices, faces, outline, thickness: float) -> dict:
    checks = mesh_checks(vertices, faces)
    x, y = outline[:, 0], outline[:, 1]
    area = 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
    return {
        "profile": spec["profile"],
        "chord_mm": round(float(spec["chord"]) * 1000, 3),
        "span_mm": round(float(spec["span"]) * 1000, 3),
        "max_thickness_mm": round(thickness * 1000, 3),
        "size_xyz_mm": [round(v * 1000, 3) for v in checks["size_xyz"]],
        "section_area_mm2": round(area * 1e6, 3),
        "volume_mm3": round(checks["volume"] * 1e9, 3),
        "vertices": checks["vertices"],
        "faces": checks["faces"],
        "watertight": checks["watertight"],
        "winding_consistent": checks["winding_consistent"],
        "frame": "x chord from the leading edge, y thickness, z span from the root (mm)",
        "label": "Week 1 geometry: simplified blade (symmetric NACA section, constant chord, no twist)",
        "size_source": "config/blade_spec.json (Ritika), from NASA CR-165608",
    }


def main():
    spec = read_spec()
    vertices, faces, outline, thickness = build_blade(spec)
    info = blade_info(spec, vertices, faces, outline, thickness)
    if not (info["watertight"] and info["winding_consistent"] and info["volume_mm3"] > 0):
        raise SystemExit(f"mesh checks failed: {info}")
    MODELS.mkdir(parents=True, exist_ok=True)
    export_mesh(vertices, faces, MODELS / "blade.stl", scale=1000.0)
    (MODELS / "blade.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()

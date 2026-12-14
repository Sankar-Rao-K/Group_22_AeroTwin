"""Closed 3D surface from a 2D outline (Shankar, 13 Dec 2026).

Pipeline: outline (x, y) -> copy it to span stations along z -> join neighbouring stations
with two triangles per edge -> close the root (z = 0) and the tip (z = span) with flat caps.

Vertex order is fixed, so temperature arrays can line up with it later:
    side vertex (outline point i, span station k) -> k * N + i      (N outline points)
    then the root-cap centre (index N * n_span), then the tip-cap centre (N * n_span + 1).

Today it is tested on a rectangle (a box), because the true outline is Ritika's NACA profile on
her branch. After the merge, build_blade() is just extrude_profile(naca4_profile(...), span).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

# NOT the blade size: a box to test the pipeline and the viewer (mm in the viewer, m here).
PLACEHOLDER = {"chord": 0.040, "thickness": 0.008, "span": 0.060}


def signed_area(outline_xy) -> float:
    """Shoelace formula: positive for a counter-clockwise outline."""
    p = np.asarray(outline_xy, dtype=float)
    x, y = p[:, 0], p[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def rectangle_outline(chord: float, thickness: float) -> np.ndarray:
    """Counter-clockwise rectangle, x from 0 to chord, y centred on 0 (same frame as the blade)."""
    h = thickness / 2
    return np.array([[0.0, -h], [chord, -h], [chord, h], [0.0, h]])


def extrude_profile(outline_xy, span: float, n_span: int = 11) -> tuple[np.ndarray, np.ndarray]:
    """Extrude a closed counter-clockwise outline along +z. Returns (vertices (V, 3), faces (F, 3)).

    Face winding is chosen so every normal points out of the solid.
    """
    outline = np.asarray(outline_xy, dtype=float)
    N = len(outline)
    if outline.ndim != 2 or outline.shape[1] != 2 or N < 3:
        raise ValueError("outline must be an (N, 2) array with N >= 3")
    if n_span < 2 or span <= 0:
        raise ValueError("need n_span >= 2 and span > 0")
    if signed_area(outline) <= 0:
        raise ValueError("outline must be counter-clockwise (positive signed area)")

    z = np.linspace(0.0, span, n_span)
    side = np.vstack([np.column_stack((outline, np.full(N, zk))) for zk in z])
    cx, cy = outline.mean(axis=0)
    vertices = np.vstack((side, [[cx, cy, 0.0]], [[cx, cy, span]]))
    root, tip = N * n_span, N * n_span + 1

    i = np.arange(N)
    nxt = (i + 1) % N
    faces = []
    for k in range(n_span - 1):
        a, b = k * N + i, k * N + nxt                     # edge on station k
        c, d = (k + 1) * N + nxt, (k + 1) * N + i         # same edge on station k + 1
        faces += [np.column_stack((a, b, c)), np.column_stack((a, c, d))]
    last = (n_span - 1) * N
    faces.append(np.column_stack((np.full(N, root), nxt, i)))              # root cap, normal -z
    faces.append(np.column_stack((np.full(N, tip), last + i, last + nxt)))  # tip cap, normal +z
    return vertices, np.vstack(faces).astype(np.int64)


def mesh_checks(vertices, faces) -> dict:
    """Checks with trimesh: closed, consistent winding, positive volume, bounding box."""
    import trimesh
    tm = trimesh.Trimesh(vertices, faces, process=False)
    lo, hi = tm.bounds
    return {
        "vertices": int(len(vertices)),
        "faces": int(len(faces)),
        "watertight": bool(tm.is_watertight),
        "winding_consistent": bool(tm.is_winding_consistent),
        "volume": float(tm.volume),
        "size_xyz": [float(v) for v in hi - lo],
    }


def export_mesh(vertices, faces, path, scale: float = 1.0) -> Path:
    """Write the mesh; the format comes from the extension (.stl, .glb, .obj). scale=1000 writes mm."""
    import trimesh
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    trimesh.Trimesh(np.asarray(vertices) * scale, faces, process=False).export(path)
    return path


def main():
    """Export the placeholder box for the viewer: dashboard/public/models/placeholder_box.stl (mm)."""
    p = PLACEHOLDER
    v, f = extrude_profile(rectangle_outline(p["chord"], p["thickness"]), p["span"])
    out = Path(__file__).resolve().parents[2] / "dashboard" / "public" / "models" / "placeholder_box.stl"
    export_mesh(v, f, out, scale=1000.0)
    print(out, mesh_checks(v, f))


if __name__ == "__main__":
    main()

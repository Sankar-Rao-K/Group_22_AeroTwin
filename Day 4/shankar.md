# Day 4 (Sun 13 Dec 2026): Shankar

**Role:** geometry, grids and visualisation
**Today:** the mesh pipeline, from a 2D outline to a closed 3D surface, and loading the mesh file in the viewer

## What I did

**Extrusion.** `extrude_profile(outline, span, n_span)` in `src/geometry/blade_mesh.py`:

- copies the outline to `n_span` stations along z
- joins each edge of the outline to the next station with two triangles
- closes the root (z = 0) and the tip (z = span) with a fan of triangles around the centre point

The vertex order is fixed: outline point i on station k is vertex k·N + i, followed by the root centre and the tip
centre. That way temperatures can be matched to vertices later. The outline has to be counter-clockwise (positive
shoelace area), otherwise the function refuses it, because the triangles would face inwards.

**Checks.** `mesh_checks()` uses trimesh to report:

- whether the surface is closed (watertight)
- whether all triangles are wound the same way
- the volume, which is only positive when the normals point outwards
- the bounding-box size

**Export.** `export_mesh()` writes STL, GLB or OBJ, chosen by the file extension; `scale=1000` writes millimetres for
the viewer. Running `python -m src.geometry.blade_mesh` writes `dashboard/public/models/placeholder_box.stl`.

**Tests** (`tests/test_blade_mesh.py`, 5 tests), on a 40 × 8 × 60 mm box, which is still the placeholder and not
the blade:

- vertex and face counts, and the vertex numbering
- watertight, consistent winding, volume = 40 × 8 × 60 mm³ exactly, correct size
- a 40-sided polygon: volume = shoelace area × span
- clockwise outlines, too few points, zero span and one station are rejected
- the STL file reads back watertight, in mm

**Viewer.** The canvas no longer draws a `boxGeometry`. It loads the STL with `STLLoader` through `useLoader`, inside
the same −90° blade-frame rotation as Day 3. A wireframe on top shows the triangles.

![dashboard on day 4](dashboard_day4.png)

## Files

| File | Purpose |
| --- | --- |
| `src/geometry/blade_mesh.py` | `extrude_profile`, `rectangle_outline`, `mesh_checks`, `export_mesh` |
| `tests/test_blade_mesh.py` | 5 tests |
| `dashboard/public/models/placeholder_box.stl` | exported box, mm |
| `dashboard/src/App.jsx` | loads the mesh file instead of drawing a box |

## How to check

```bash
pip install trimesh
python -m pytest tests
python -m src.geometry.blade_mesh
cd dashboard
npm run build
npm run dev
```

Expected: 18 passed (7 grid + 6 grid-3D + 5 mesh), the mesh checks printed with `watertight: True`, and the box in
the browser with its triangles visible.

## Open points

- The real outline is Ritika's `naca4_profile` with her `config/blade_spec.json`, which are on her branch. Tomorrow I
  need them merged, or copied to my branch, to build the blade.
- Chord, span and thickness have to be checked with Ritika against her spec once the blade is built.
- `trimesh` is in Pavan's `requirements.txt`, but not on my branch until the merge.

## In my own words

_(Write this yourself: why a clockwise outline would give a negative volume, and what "watertight" means for the
mesh.)_

## Tomorrow (Day 5)

The real blade: Ritika's NACA outline through `extrude_profile`, exported for the viewer and shown with the label
"Week 1 geometry, assumed dimensions", plus the mesh checks.

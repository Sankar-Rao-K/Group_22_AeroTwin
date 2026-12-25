# Day 5 (Tue 15 Dec 2026): Shankar

**Role:** geometry, grids and visualisation
**Today:** the real blade, Ritika's NACA outline through my extrusion, rendered and rotatable in the React viewer

## What I did

**Build script** (`src/geometry/build_blade.py`):

- reads Ritika's `config/blade_spec.json`: NACA 0012, chord 42.4 mm, span 62.8 mm (sizes from NASA CR-165608)
- takes her `naca4_profile()` outline (81 stations, so 160 points) and passes it through my `extrude_profile()` from
  Day 4, with 21 stations along the span
- runs the mesh checks and refuses to write anything if the surface isn't closed, consistently wound and of positive
  volume
- writes `dashboard/public/models/blade.stl` (mm) and `blade.json` (size, mesh checks, source) for the viewer's
  label

`python -m src.geometry.build_blade` printed:

| Check | Value |
| --- | --- |
| chord × thickness × span (bounding box) | 42.4 × 5.087 × 62.8 mm |
| max thickness from the spec (12 % of 42.4 mm) | 5.088 mm (the outline points just miss the exact maximum) |
| section area | 146.85 mm² (about 0.685·t·c², as expected for a NACA 00xx section) |
| volume | 9222 mm³ = area × span |
| vertices / triangles | 3362 / 6720 |
| watertight, consistent winding | yes, yes |

**Tests** (`tests/test_blade_model.py`, 5 tests) check the committed file itself:

- it's closed with outward normals
- the leading edge is at x = 0 and the root at z = 0, and the size matches `blade.json`
- the volume equals section area × span
- the counts match 160 × 21 + 2 vertices
- after the merge, a rebuild from Ritika's spec gives the same vertices. Until her files are on my branch, that
  test is skipped and says why.

**Viewer:**

- `dashboard/src/BladeModel.jsx` loads the STL with `STLLoader` through `useLoader`. STL keeps one normal per
  triangle, which makes the curved surface look faceted, so I use creased normals: smooth across the surface, but
  the trailing edge and the root and tip edges stay sharp.
- `App.jsx` keeps the Day 3 rotation (span up). drei's `<Bounds fit clip observe>` fits the camera to the model, so
  the view no longer depends on hand-picked numbers. Two directional lights plus a hemisphere light; the axes are
  drawn on top so they show where they run inside the blade.
- The label in the corner reads `blade.json`: "Week 1 geometry · simplified shape", the profile, the sizes and
  where they come from, and the mesh counts.

The Day 4 placeholder box is gone: `placeholder_box.stl` is deleted, and `blade_mesh.py` no longer exports it.

![dashboard on day 5](dashboard_day5.png)

## Files

| File | Purpose |
| --- | --- |
| `src/geometry/build_blade.py` | builds and checks the blade, writes STL and JSON |
| `src/geometry/blade_mesh.py` | placeholder export removed |
| `tests/test_blade_model.py` | 5 tests |
| `dashboard/public/models/blade.stl`, `blade.json` | the mesh and its info |
| `dashboard/src/BladeModel.jsx` | loads and shades the mesh |
| `dashboard/src/App.jsx`, `dashboard/src/index.css` | camera fit, lights, label |
| `dashboard/public/models/placeholder_box.stl` | deleted |

## How to check

```bash
python -m pytest tests
cd dashboard
npm run build
npm run dev
```

Expected: 22 passed and 1 skipped before the merge (23 passed once Ritika's files are in). In the browser the blade
stands upright and turns with the mouse.

## Open points

- The build needs Ritika's `src/geometry/naca.py` and `config/blade_spec.json`. I used them from her branch to build
  the mesh but don't commit them; they arrive with the merge.
- Confirm with Ritika: chord 42.4, span 62.8 and thickness 5.09 mm, as listed above.
- Day 6 colours the blade by temperature. Ritika's Day 5 boundary conditions say the hot strip is x ≤ 4.24 mm
  (0.1 × chord).

## In my own words

_(Write this yourself: why creased normals instead of plain smooth normals, and what `Bounds` does to the camera.)_

## Tomorrow (Day 6)

Colour the blade from a temperature field, with a fixed 300–800 K scale and a legend.

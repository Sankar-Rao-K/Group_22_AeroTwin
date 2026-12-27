# Day 10 (Sun 20 Dec 2026): Sankar

**Role:** geometry, grids and visualisation
**Today:** clean the branch, test the blade training-point sampler, and show the training points in the dashboard

## What I did

**Branch clean-up.** My 17 Dec web upload put 14 files at the top of the repository instead of in their folders:

- `blade.json`, `blade.stl`, `blade_mesh.py`, `build_blade.py`, `grids.py`
- `integration.md`, `package.json`, `package-lock.json`
- `profile_10s.csv`, `profile_metadata.json`, `sankar.md`
- `test_blade_mesh.py`, `test_blade_model.py`, `test_grids.py`

I checked each one against the properly placed file; every one is a duplicate. They're deleted today, together with
`dashboard/public/models/placeholder_box.stl`, which nothing uses since Day 5. Running `pytest` from the repo root
used to stop with 3 errors because of the stray test files.

**Sampler tests** (`tests/test_sampling.py`, 6 tests). My Day 8 blade sampler had no tests. They check:

- interior points are inside the NACA blade and within the span
- the leading-edge focus really packs points near x = 0
- side points lie exactly on the surface, and each normal has unit length and points outwards. A 0.02 mm step
  along the normal leaves the blade; a step against it goes in.
- points asked for the heated strip stay in x ≤ 4.24 mm
- cap points sit at the root or the tip, with normals −z and +z
- the same seed gives the same points

**Training points in the dashboard.** `scripts/export_blade_points.py` writes one seeded batch to
`dashboard/public/data/blade_points.json`, in mm, with the same proportions as the blade PINN case:

- 1500 interior points (half packed towards the leading edge)
- 300 on the heated strip
- 300 on the insulated side surface
- 150 on the caps

It's 47 kB. In the dashboard, a switch at the bottom left changes between the Day 6 **temperature demo** and the
**training points** view. The points view shows the blade see-through, with one colour per point set and a legend
with the counts. `src/points.js` reads and checks the file, and `src/points.test.js` has 3 tests for it.

![training points](dashboard_day10_points.png)

`dashboard/README.md` was still the Day 2 text; it now explains both views, the tests and where each data file comes
from.

## Files

| File | Purpose |
| --- | --- |
| `tests/test_sampling.py` | 6 tests for the blade sampler |
| `scripts/export_blade_points.py` | writes `dashboard/public/data/blade_points.json` |
| `dashboard/public/data/blade_points.json` | one seeded batch (seed 2026), mm |
| `dashboard/src/points.js`, `points.test.js` | read and check the point file; 3 tests |
| `dashboard/src/PointsLayer.jsx`, `PointsLegend.jsx` | point clouds and their legend |
| `dashboard/src/App.jsx`, `BladeModel.jsx`, `index.css` | view switch, see-through blade |
| `dashboard/package.json`, `dashboard/README.md` | `npm test` runs both test files; README updated |
| 14 root files + `placeholder_box.stl` | deleted |

## How to check

```bash
python -m pytest tests
python -m scripts.export_blade_points --seed 2026
cd dashboard
npm test
npm run build
npm run dev
```

Expected: 29 Python tests passed; 7 JavaScript tests passed; the build succeeds; "Training points" in the browser
shows the coloured points inside the see-through blade.

## Open points

- The blade PINN itself (Ritika's `Blade3D`) crashed on a missing thickness field. Ritika fixes it on her branch
  today; after the merge, the same points come from `problems.py`.
- The dashboard still reads static files. Babur's new API has `/reference/rod/profile`; switching the temperature
  demo to it is a small next step.
- My branch has no commit on 13 Dec. I'm committing every day.

## In my own words

_(Write this yourself: why the sampler needs outward normals, and what the points view shows about where the network
is trained.)_

## Tomorrow (Day 11)

Read the rod profile from Babur's API instead of the static CSV, with the CSV as a fallback.

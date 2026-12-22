# Day 3 (Sat 12 Dec 2026): Shankar

**Role:** geometry, grids and visualisation
**Today:** the 3D grid with node IDs, and the axis decision in the viewer

## What I did

**3D grid.** I added four functions to `src/geometry/grids.py`:

- `node_id(i, j, k) = i + nx·(j + ny·k)`, the formula in Pavan's conventions
- `ijk()`, which goes back from an ID to (i, j, k)
- `box_grid()`, which lists (x, y, z) points with x fastest, so the row number of each point equals its node ID
- `memory_bytes()`, for sizing

The tests check:

- every node of a small grid round-trips
- `node_id` gives the same position as numpy's flattening of a (z, y, x) array
- the formula matches the conventions
- `box_grid` rows match node IDs
- my Day 1 memory example: 34,476 nodes × 101 levels × 8 bytes ≈ 27.9 MB

**Axis decision.** Three.js treats y as "up", but our blade's span runs along z. I kept the blade's own frame
(x chord, y thickness, z span) and turned the whole blade group −90° about x. This one rotation puts the span on
the screen's vertical axis, and the data never needs reordering. The axes in the scene show the blade frame.

**Placeholder box.** There is a grey box in the scene for checking the lights and camera. It is deliberately labelled
as not the blade size, which comes from Ritika's `config/blade_spec.json` on Day 4.

![dashboard on day 3](dashboard_day3.png)

## Files

| File | Purpose |
| --- | --- |
| `src/geometry/grids.py` | added `node_id`, `ijk`, `box_grid`, `memory_bytes` |
| `tests/test_grids_3d.py` | 6 tests for the 3D functions |
| `dashboard/src/App.jsx` | blade-frame rotation, placeholder box, lights, camera |

## How to check

```bash
python -m pytest tests
cd dashboard
npm run build
npm run dev
```

Expected: 13 passed, and an upright box you can rotate.

## Open points

- The blade size comes on Day 4 (Ritika). I build the mesh on Day 4 and show it on Day 5.
- Once branches are merged, Pavan's conventions test should call my `row_index` and `node_id` so the rules exist in
  one place.

## In my own words

_(Write this yourself: why rows of `box_grid` equal node IDs, and what the −90° rotation does to the blade's z axis.)_

## Tomorrow (Day 4)

The mesh pipeline: extrude a 2D outline into a closed 3D surface with end caps, check it's watertight, and export it
for the viewer.

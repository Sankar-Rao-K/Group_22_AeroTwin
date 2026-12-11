# Day 2 (Fri 11 Dec 2026): Shankar

**Role:** geometry, grids and visualisation
**Today:** the shared grid functions, and the React app with an empty 3D scene

## What I did

**Grids.** `src/geometry/grids.py` turns my Day 1 notes into code:

- `rod_grid()` and `plate_grid()`: `numpy.linspace` with both ends included, giving 2 mm spacing (51 points over
  0.1 m, 26 over 0.05 m)
- `time_levels()`: equal steps no larger than the requested step, covering 0–10 s
- `row_index()` and `unflatten_row()`: the row rule in `docs/conventions.md`, (n·ny + j)·nx + i, in both
  directions
- `space_time_points()`: every (x, [y], t) point in the same order as the CSV files (time, then y, then x)

The functions only need a small dict with the lengths, so they don't depend on anyone else's code yet.

**React app.** `dashboard/` is a Vite + React app with Three.js through react-three-fiber and drei. It shows an
empty scene: a canvas with orbit controls, axes and a ground grid, in millimetres. `npm run lint` and
`npm run build` pass.

![dashboard on day 2](dashboard_day2.png)

## Files

| File | Purpose |
| --- | --- |
| `src/geometry/grids.py` | rod/plate grids, time levels, row rule, point lists |
| `tests/test_grids.py` | tests for spacing, order, the row rule and bad input |
| `dashboard/` (`package.json`, `package-lock.json`, `src/App.jsx`, `src/index.css`, ...) | React + Three.js app with the empty scene |

## How to check

```bash
python -m pytest tests/test_grids.py
cd dashboard
npm install
npm run build
npm run dev
```

Expected: 7 passed, and a scene you can rotate and zoom.

## Open points

- **Axes.** Three.js treats y as "up", but our blade's span runs along z. Before the blade goes in, we need to decide
  whether to rotate the blade so the span points up, or keep the blade frame and move the camera instead.
- **Blade size.** The blade's size is not decided. It comes from `config/blade_spec.json` (Ritika, Day 4).
- **Row rule.** Pavan's conventions test has its own copy of the row rule. After merging, it should call my
  `row_index` so the two can't drift apart.

## In my own words

_(Write this yourself after running it: why `meshgrid(..., indexing="ij")` in the order (t, y, x) gives x-fastest
points, and what OrbitControls lets you do in the scene.)_

## Tomorrow (Day 3)

3D grid and node-ID mapping (i + nx·(j + ny·k)) with tests both ways, and a simple box in the scene to check
lighting and camera fit.

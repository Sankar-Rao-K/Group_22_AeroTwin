# Conventions

Proposed by Pavan on 11 Dec 2026. Final once all four of us have confirmed them (note the date of confirmation here).

| Rule | Value |
| --- | --- |
| Units | SI only: m, s, K, W/(m·K), kg/m³, J/(kg·K), m²/s. The dashboard displays mm. |
| Network input order | (x, t), (x, y, t), (x, y, z, t): time last |
| Array order | (t, x), (t, y, x), (t, z, y, x): x changes fastest |
| Flattened 2D row | row = (n·ny + j)·nx + i (0-based). Example: n = 3, j = 2, i = 7, nx = 51, ny = 26 → 4087 |
| 3D node ID | id = i + nx·(j + ny·k) |
| Blade frame | x along the chord from the leading edge, y across the thickness, z along the span from the root |
| Scaled inputs | each input mapped to [−1, 1] from the domain bounds, inside the network |
| Scaled output | θ = (T − 300 K) / 500 K |
| Colour scale | fixed 300–800 K for every frame; error 0–50 K |
| Config | `config/material_config.json` is the only source of numbers; blade settings are added on Day 4 |

Tested in `tests/test_conventions.py` (row rule, node ID, scaling). Shankar's `tests/test_grids.py` checks the same row rule in `src/geometry/grids.py`.

# Day 4 — 2D solver and a true 2D case

Babur Reyan | 13 December 2026

## Implementation

- FTCS in x and y with the Day 2 stability rule; reflected ghost nodes enforce homogeneous Neumann conditions on the top and bottom. The right edge is fixed cold. Full-edge heating uses the same ramp as the rod. Partial-edge heating imposes the ramp only on selected left-edge nodes, reflecting ghosts on the rest of the left edge (including the insulated left corners).
- `config/partial_heating_proposal.json` records the team PDF's example limits 0.015–0.035 m; Ritika's approval is pending. With 2 mm spacing, 10 nodes at y=0.016–0.034 m are heated. No changes to Ritika's material config or Shankar's production grid module.
- The runner generates `data/reference_2d_default.npz` and `data/reference_2d_partial.npz` with x_m, y_m, time_s and temperature_K in (time,y,x) order; CSV samples use time levels 0, 5 and 10 s and x fastest. Full fields are git-ignored. `data/metadata.json` records both cases and their validation.

## Local verification (provisional fixture)

| Check | Result |
|---|---:|
| All Day 2–4 solver tests | 22 passed (10 new Day 4 tests) |
| Shape, each case | (101,26,51) |
| Values, each case | 133,926 |
| Actual dt | 0.1 s |
| Temperature range, both cases | 300–800 K |
| Default maximum y spread | 0.0 K |
| Partial maximum y spread over all x,t | 499.999970 K |
| Partial maximum midline symmetry error | 0.0 K |
| 2D manufactured sine/cosine mode maximum error | 0.001605657 K |
| 2D manufactured sine/cosine mode RMSE | 0.000810061 K |

The partial-case variation also occurs at interior x nodes; it is not just a boundary effect. The exact-mode test verifies the stepping kernel with fixed x and insulated y boundaries, not the partial-ramp solution or real turbine accuracy.

![Default case at 10 s](temperature_2d_default.png)

![Partial case at 10 s](temperature_2d_partial.png)

## Handoff and remaining dependencies

Pavan and Shankar: load `reference_2d_default.npz` and `reference_2d_partial.npz` with `numpy.load(..., allow_pickle=False)`; see the CSV samples and metadata. Regenerate using `python -m scripts.run_reference_2d --fixture --config tests/fixtures/baseline_material_config.json` after the Day 3 runner. Production integration awaits the shared config and grids; team confirmation of file loading and the heated segment is pending. Day 5 ramp convergence validation remains separate.

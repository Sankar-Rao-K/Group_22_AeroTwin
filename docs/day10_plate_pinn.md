# Day 10: forward PINN for the partly heated plate

Pavan, 20 Dec 2026. Follows `docs/day9_validation_protocol.md` (rod) for the true 2D case.

## What is trained

`PlatePartial2D` (Ritika's point sets) on 0 ≤ x ≤ 0.1 m, 0 ≤ y ≤ 0.05 m, 0 ≤ t ≤ 10 s:

- the ramp on x = 0 for 15 ≤ y ≤ 35 mm
- 300 K on x = L
- insulated everywhere else
- T = 300 K at t = 0, built into the network

Loss (`src/pinn/train.py`): PDE residual scaled by the 10 s duration + 20 × Dirichlet + 1 × Neumann. Fresh points
every Adam step (3000 PDE, 600 boundary per set), then optional L-BFGS on one fixed batch. α comes from the config
(INCONEL 718, 3.20 × 10⁻⁶ m²/s).

## How it is judged

`evaluate_plate()` runs Babur's `solve_2d` on the 2 mm grid with the same band and compares every node at every
0.1 s time level (101 × 26 × 51 values). Reported, all in kelvin:

| Metric | Over |
| --- | --- |
| `max_abs_K`, `mae_K`, `rmse_K`, `rel_l2_rise` | every node and time |
| `warmed_*` | only nodes where the reference is above 301 K |
| `final_*` | the last time level (10 s) only |

The `warmed_*` numbers matter most. Only 12.8 % of the plate's node-times ever warm by more than 1 K, so the error
averaged over everything hides errors in the region that matters. A model that never heats at all (300 K
everywhere) scores an RMSE of 56 K over all nodes, but 158 K over the warmed nodes.

Babur's Day 5 validation shows the reference itself is good to about 6 K next to the heated edge at t = 1 s and
below 0.5 K at 10 s (1D, same grid). Differences smaller than that near the edge at early times are not
meaningful.

## Commands

```powershell
python -m scripts.train_day10_plate --steps 500 --seed 2026                 # smoke run
python -m scripts.train_day10_plate --steps 6000 --lbfgs 500 --seed 2026    # full run
```

Each run writes `results/day10/day10_plate.pt` and `results/day10/day10_plate.json` (metrics and loss history).
`results/` is not committed. Copy the metrics you report into the table below, with the seed and the step counts.
Once Babur's API is merged, `POST /runs/pinn` with the JSON file stores the run in the database.

## Results

| Run | Steps | Seed | rmse_K | warmed_rmse_K | final_max_abs_K | rel_l2_rise | time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| _(to fill in after the run)_ | | | | | | | |

## Status

Tests pass (`tests/test_train.py`, `tests/test_evaluation.py`). Only a few optimiser steps were run, to check the
code. No training result is claimed.

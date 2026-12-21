# Week 2 — Day 8: PINN architecture and collocation

## Objective
Start the forward PINN phase using the existing Week 1 model, autograd helpers, physical config, and finite-difference reference solver. Day 8 introduces the training data contract and loss path; it does not claim a trained or validated PINN.

## Implemented

- `src/pinn/train.py` defines a composite loss for the heat-equation residual, prescribed-temperature boundary values, insulated boundaries, and optional observations. It uses the existing PyTorch derivative helpers and samples a fresh batch each optimizer step.
- `src/pinn/problems.py` defines rod, partially heated plate, and blade batches. Coordinate order follows the project convention (space first, time last).
- `src/geometry/sampling.py` generates interior/front-weighted points and blade interior/surface/cap points with surface normals.
- `src/pinn/deepxde_plate.py` provides an optional DeepXDE/PyTorch plate comparison and uses the integrated `solve_2d` solver for reference metrics.
- `scripts/preview_collocation.py` prints point counts and coordinate bounds, and optionally saves a reproducible NPZ batch.

## Run commands

```powershell
python -m scripts.preview_collocation --case plate --count 3000 --seed 2026
python -m scripts.preview_collocation --case blade --count 3000 --seed 2026
```

To save one batch, add `--output results/day8_plate_points.npz`. The default command writes no generated files.

After installing project dependencies and selecting the PyTorch backend, the DeepXDE comparison can be run with:

```powershell
python -m src.pinn.deepxde_plate --iterations 100
```

The short iteration count is a smoke configuration only; it is not an accuracy result. The default run uses 6000 Adam steps.

## Acceptance criteria

- Same seed and configuration produce the same point batches.
- PDE points have the coordinate dimension expected for the chosen case, lie inside the configured domain, and include front-focused samples.
- Dirichlet samples carry target normalized temperature values; Neumann samples carry outward normals.
- The loss function can backpropagate through the PDE residual to network parameters.
- DeepXDE is optional at import time and produces a clear install/backend message when unavailable.
- No training score is reported until an actual training run finishes and is compared with the finite-difference reference.

## Environment status

The local environment inspected for this work does not have DeepXDE installed, so the DeepXDE training entry point was not executed. No training was run and no collocation NPZ was generated.

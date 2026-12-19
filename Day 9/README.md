# Day 9 — forward PINN smoke workflow

## Goal

Use the Day 8 collocation/loss scaffold for a small 1D forward PINN run, make comparison with Babur’s finite-difference reference repeatable, audit the plate sample batches, and provide a guarded export path for Sankar’s dashboard.

## New files

- `scripts/train_day9.py` trains the 1D rod problem with a fixed seed, evaluates the result on the same coordinates as the reference solution, and saves a checkpoint and JSON metrics/history under `results/day9/`.
- `src/pinn/evaluation.py` compares a model with the 1D finite-difference field and reports kelvin metrics.
- `scripts/audit_day9_points.py` reports seeded plate batch shapes, bounds, and the fraction of PDE points in the configured front band.
- `scripts/export_day9_profile.py` turns a trained checkpoint into a 10 s rod profile and metadata, labelled as a 1D prediction rather than a blade solution.

## Commands

```powershell
python -m scripts.audit_day9_points --count 3000 --seed 2026
python -m scripts.train_day9 --steps 500 --seed 2026
python -m scripts.export_day9_profile --checkpoint results/day9/day9_rod.pt
```

The 500-step setting is a smoke run only. Review the JSON and compare the error with the project’s acceptance targets before describing model accuracy. For a longer run, increase `--steps`; keep its seed and configuration with the results.

## Status and limits

Training was not run in the current environment. A direct PyTorch import raised an OpenMP duplicate-runtime initialization error, so no checkpoint, metrics, or trained profile is included. The scripts create those files only when run successfully. No tests were added or run for Day 9. The dashboard remains on its existing demo profile until a trained profile is reviewed and deliberately selected.

The workflow trains only the 1D rod case. It does not establish a trained plate or 3D blade PINN.

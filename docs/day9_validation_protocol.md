# Day 9 forward PINN validation protocol

## Scope

The Day 9 workflow trains the configured 1D rod problem for a short, seeded run and evaluates it against the existing finite-difference solution on matching space-time coordinates. The plate point audit is a sampling diagnostic. The dashboard profile exporter is only for a reviewed 1D rod prediction.

## Commands

```powershell
python -m scripts.audit_day9_points --count 3000 --seed 2026
python -m scripts.train_day9 --steps 500 --seed 2026
python -m scripts.export_day9_profile --checkpoint results/day9/day9_rod.pt
```

The last command should run only after a checkpoint is produced and reviewed. The export defaults to `dashboard/public/data/profile_day9.csv`, so it does not replace the existing demo input.

## Review criteria

- Keep seed, step count, material config, and reference grid with the run.
- Inspect loss history for finite values and a downward trend.
- Review MAE, RMSE, maximum absolute error, and relative L2 error of temperature rise against `src/solver/solver_1d.py` output.
- Treat 500 steps as a pipeline smoke run; it is not expected to establish final model accuracy.
- Do not interpret the 1D profile as a 3D blade temperature solution.

## Current execution status

No training metrics, checkpoint, or profile are included. A direct PyTorch import raised an OpenMP duplicate-runtime initialization error in the available environment. No tests were run for Day 9.

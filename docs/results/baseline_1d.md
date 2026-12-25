# Day 6: 1D data-only baseline

## Purpose

This is a supervised baseline for the 1D reference field. It trains `TemperatureNet` on solver temperatures only. There is no heat-equation residual or physics loss in this experiment; that comparison belongs to the later PINN work.

## Data and splits

The script reads `data/reference_1d.npz` with arrays `x_m`, `time_s`, and `temperature_K`. The expected temperature shape is `(time, x)`, which is `(101, 51)` for the default reference grid.

Two holdout checks are run independently:

1. **Held-out time levels:** randomly select 80% of time levels for training and score the remaining 20% across all x positions.
2. **Held-out x positions:** randomly select 80% of x positions for training and score the remaining positions across all time levels.

Both splits use a fixed seed. The model inputs are `(x, t)`, its output is scaled to temperature rise relative to 300 K over a 500 K range, and the loss is mean squared error on that normalized output.

## Training setup

- Optimizer: Adam
- Learning rate: `1e-3`
- Default steps: `3000`
- Seed: `2026`
- Reported metrics: RMSE and maximum absolute error in kelvin

No training run was performed while preparing this pack. The plots and metrics are generated when the owner runs:

```powershell
python -m src.pinn.baseline --data data/reference_1d.npz --output "docs/daily/2026-12-16"
```

The command writes `baseline_loss.png`, `baseline_profiles.png`, and `baseline_metrics.json`. Add the resulting metrics and a short observation about where the error is largest after reviewing those outputs. Do not fill this section with guessed values.

## Results

Pending the owner's training run. Record both holdout scores here:

| Holdout | RMSE (K) | Maximum absolute error (K) |
|---|---:|---:|
| Time levels | pending | pending |
| x positions | pending | pending |

The profile figure includes the reference and model curves at the nearest available times to 2, 5, and 10 seconds.

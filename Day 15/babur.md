# Day 15 — Synthetic sensor readings

Prepared on 28 December 2026 from the Day 15 instructions (originally scheduled
25 December).

The generator samples the shared partial-plate heat equation on the 0.25 mm
boundary-aligned reference. It retains selected times, bilinearly interpolates
at sensor coordinates, adds independent Gaussian noise with a reproducible
seed, and exports `sensor,x_m,y_m,t_s,T_K,T_clean_K`. The CSV is synthetic
data for inverse-PINN development, not real sensor measurements.

The example uses six provisional sensor locations and 20 sample times from
0.5 to 10 s (120 readings), seed 2026 and noise standard deviation 1 K.
The 0.25 mm grid has 401 × 201 nodes with a 0.0015625 s time step.

| Grid compared against 0.25 mm | Maximum discrepancy (K) | RMSE (K) |
|---|---:|---:|
| Legacy 2 mm | 11.536 | 3.726 |
| Aligned 1 mm | 4.226 | 1.348 |
| Aligned 0.5 mm | 1.414 | 0.444 |

The diagnostic's example positions differ from the illustrative positions
behind the plan's approximately 24 K and 8 K figures; these are actual
recomputed discrepancies for the included layout, not copied targets.
Even 1 mm discretization discrepancies can exceed the assumed 1 K sensor
noise; the fine grid reduces that source of bias. It is a numerical candidate
reference, not exact physical ground truth. Six new sensor tests passed.

Next: rerun on Ritika's merged, approved layout when available; connect the
result to the inverse PINN and review whether a sensor-readings API is needed.

## Final regression verification (28 December)

After Days 12–15: **230 passed**, 3 subtests passed, 2 dependency deprecation
warnings. The full suite used CPU PyTorch and DeepXDE with the PyTorch
backend. All 17 newly added tests are included in that total. No production
deployment or real inverse-model training was performed.

# Day 5 — heating-ramp validation

This study validates the existing Day 3 FTCS rod solver for the project's actual ramp-and-hold boundary, not only the manufactured sine mode. It does not validate a turbine blade, a PINN, or temperature-dependent material physics.

## Method

The initial temperature and the cold right edge are fixed at the same value. The left temperature increases linearly to the hot temperature over the configured ramp time, then remains fixed. For constant diffusivity α = k/(ρ cp), the semi-infinite solid step response is erfc(x/(2√(αt))). Its time integral is

```text
η = x/(2√(αs))
F(x,s) = s [(1+2η²) erfc(η) − (2η/√π) exp(−η²)], s > 0
F(x,s) = 0, s ≤ 0
T(x,t) = T_initial + (T_hot−T_initial)/τ [F(x,t) − F(x,t−τ)]
```

Here τ is ramp duration. At x=0, F(0,s)=max(s,0), so the boundary is satisfied exactly. The delayed term stops the temperature increase after τ. The implementation uses SciPy's erfc and is independently checked by quadrature of the step response.

The right boundary is at L=0.1 m; the full instantaneous hot step gives a conservative upper bound on the semi-infinite temperature rise at L through 10 s, and by the maximum principle on the difference from the finite-rod solution. It is far below numerical error for both configurations below. Do not assume this holds for a shorter rod, longer duration, or higher diffusivity; check the bound reported in JSON.

## Nested grids and observed order

Use Δx=4, 2, 1, 0.5 mm and Δt=0.2, 0.05, 0.0125, 0.003125 s. The newer Day 5 instructions use these time-aligned steps rather than insisting on the original plan's r=0.25. They place 1, 2, 5, and 10 s and the ramp end on every time grid, and retain constant r within each material. All r values are below the existing stability margin. Interpolation is supported for user-specified off-grid sample times; the default runs require none.

FTCS is first order in time and second order in space, so quartering Δt each time Δx is halved yields an expected second-order trend for smooth portions. The leading spatial truncation contribution in the modified equation is α Δx² (1/12 − r/2) T_xxxx, proportional to (1/6 − r). The cancellation at r=1/6 does not guarantee globally higher order, especially near ramp onset and completion. Avoid selecting r just to make the error look smaller.

The maximum error is measured over all x nodes and the four sample times. For comparison to the finest numerical grid, restrict its values to the nested coarser spatial nodes. The finest grid's self-error is not an independent accuracy measurement and is not reported. Observed order is log₂(E_coarse/E_fine); order against the finite finest reference can be biased. Exact-reference errors are the primary accuracy evidence.

## Provisional fixture

Material inputs: k=20 W/(m·K), ρ=8200 kg/m³, cp=500 J/(kg·K); α=4.8780488e-06 m²/s. Right-edge mismatch upper bound: 2.16e-21 K.

| Δx (mm) | Δt (s) | r | Max exact error (K) | Exact order | Max finest-grid error (K) | Finest-grid order |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.200000 | 0.06098 | 14.6719 | — | 14.3681 | — |
| 2 | 0.050000 | 0.06098 | 4.5957 | 1.6747 | 4.2918 | 1.7432 |
| 1 | 0.012500 | 0.06098 | 1.3042 | 1.8171 | 0.9773 | 2.1348 |
| 0.5 | 0.003125 | 0.06098 | 0.3269 | 1.9962 | — | — |

Per-time maximum errors (K), **exact / finest numerical**:

| Δx (mm) | 1 s | 2 s | 5 s | 10 s |
|---:|---:|---:|---:|---:|
| 4 | 14.6719 / 14.3681 | 7.5413 / 7.4037 | 3.1659 / 3.1177 | 1.4333 / 1.4107 |
| 2 | 4.5957 / 4.2918 | 2.1865 / 2.0581 | 0.7799 / 0.7317 | 0.3714 / 0.3483 |
| 1 | 1.3042 / 0.9773 | 0.5854 / 0.4395 | 0.1958 / 0.1469 | 0.0927 / 0.0695 |
| 0.5 | 0.3269 / — | 0.1458 / — | 0.0489 / — | 0.0232 / — |

![Convergence plot: Provisional fixture](daily/2026-12-15/ramp_convergence_fixture.png)

## INCONEL 718 material-value override

Material inputs: k=11.4 W/(m·K), ρ=8190.0 kg/m³, cp=435.0 J/(kg·K); α=3.1998653e-06 m²/s. Right-edge mismatch upper bound: 3.72e-33 K.

| Δx (mm) | Δt (s) | r | Max exact error (K) | Exact order | Max finest-grid error (K) | Finest-grid order |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.200000 | 0.04000 | 18.4480 | — | 18.0042 | — |
| 2 | 0.050000 | 0.04000 | 9.0000 | 1.0355 | 8.4289 | 1.0949 |
| 1 | 0.012500 | 0.04000 | 2.2868 | 1.9766 | 1.7156 | 2.2966 |
| 0.5 | 0.003125 | 0.04000 | 0.5978 | 1.9357 | — | — |

Per-time maximum errors (K), **exact / finest numerical**:

| Δx (mm) | 1 s | 2 s | 5 s | 10 s |
|---:|---:|---:|---:|---:|
| 4 | 18.4480 / 18.0042 | 13.5475 / 13.4014 | 4.9842 / 4.9175 | 2.6033 / 2.5617 |
| 2 | 9.0000 / 8.4289 | 4.0910 / 3.8262 | 1.4352 / 1.3461 | 0.6679 / 0.6265 |
| 1 | 2.2868 / 1.7156 | 1.0558 / 0.7909 | 0.3572 / 0.2680 | 0.1698 / 0.1274 |
| 0.5 | 0.5978 / — | 0.2649 / — | 0.0894 / — | 0.0424 / — |

![Convergence plot: INCONEL 718 material-value override](daily/2026-12-15/ramp_convergence_inconel.png)

## Unchanged production grid (2 mm, 0.1 s)

| Material values | Maximum error (K) | RMSE (K) | Final-time max error (K) |
|---|---:|---:|---:|
| Provisional fixture | 1.8816 | 0.2295 | 0.1581 |
| INCONEL 718 override | 6.1359 | 0.6141 | 0.4589 |

## Conclusion and limits

Both materials show strictly decreasing exact error at every sampled time as the grid is refined. The last observed maximum-error orders are 1.996 (fixture) and 1.936 (INCONEL override): close to second order. Coarse-grid orders are lower, so do not claim a uniform factor of four at every level. The fine grids attain sub-kelvin maximum error in this experiment; the original production grid is less accurate near t=1 s, particularly for the INCONEL override. This quantifies reference discretization error for Pavan's PINN comparisons; it is not a universal error tolerance.

The INCONEL run uses the supplied three numerical material values on the Day 2 fixture geometry and boundaries, not a verified merged material configuration. Final shared-config regeneration remains Day 7 work. The 2D runner now prefers `boundaries.plate_partial` when it exists, falling back to the existing proposal until integration; the ramp analytical check itself is 1D.

## Reproduce

From the repository root:

```sh
python -m pip install numpy scipy matplotlib pytest
python -m pytest tests
python -m scripts.run_validation --fixture --config tests/fixtures/baseline_material_config.json --label "Day 2 provisional fixture" --name ramp_convergence_fixture
python -m scripts.run_validation --fixture --config tests/fixtures/baseline_material_config.json --material 11.4 8190 435 --label "INCONEL 718 (Ritika's config values)" --name ramp_convergence_inconel
```

The two commands produce JSON and plots under `docs/daily/2026-12-15/`. Run without `--fixture` only after the team's shared config and grids are available on the branch. See [Day 5 daily report](daily/2026-12-15/babur.md).

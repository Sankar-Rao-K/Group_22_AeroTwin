# Day 6 — exploratory analysis of reference temperatures

Babur Reyan | Week 1 | EDA completed 21 December 2026 (assigned 15 December).
The Day 5 note in this same date directory is preserved; this is the separate Day 6 report.
AI-assisted implementation and analysis; inspect the notebook and add your own explanation before submission.

## Work completed

- Checked the live Babur branch: Day 5 was already pushed at `8aeb116`, so no Day 5 files were reapplied.
- Created [notebooks/eda_reference.ipynb](../../../notebooks/eda_reference.ipynb). All six code cells ran in order in an in-process IPython session in both fixture and temporary shared-config integration modes. A separate Jupyter kernel could not start in the restricted execution environment; in-process execution verified the actual notebook cells and captured their outputs.
- Regenerated the rod, the uniformly heated plate and the partially heated plate using the existing Day 3–5 solver. Validated NPZ keys, axes, shape, dtype, values and fixed boundary conditions after reload. Full fields are regenerated locally, never included in the submission ZIP.
- Computed distribution counts, 2/10/20 mm probe histories, a reproducible heat-front threshold, and four time-slice partial-plate maps. Recorded results, provenance and units in two JSON summaries.
- Updated the [data contract](../../data_contract.md). No PINN training or canonical Day 7 regeneration was performed.

## Configuration and reproducibility

The **shared** run used a temporary integration copy of the shared config and grid module present on Sankar's branch at `44914d3d91618c48d7bebcca41e9acb40578a46f`:

- `config/material_config.json` (blob `3823941fb6985c167ce9fb2e8f6019e2ae87a491`): INCONEL 718, k=11.4 W/(m·K), ρ=8190 kg/m³, cp=435 J/(kg·K).
- `src/physics/config.py` and `src/geometry/grids.py` (grid blob `946449291c8575919d697dd3a664cdd1ec495584`).
- The material source and partial-edge limits are recorded in that configuration; the constant properties are at 21 °C and remain a modelling assumption across 300–800 K. The boundary block is explicitly proposed. Neither approval nor integration with main is claimed.

The **fixture** run used the Day 2 baseline k=20, ρ=8200, cp=500 and the frozen shared-grid snapshot; this is reproducible on Babur's branch without other team modules. Shared files were not copied into the submission. Both cases have a 100 × 50 mm rectangle, 2 mm spatial step, 0.1 s time step and 10 s duration, with 1 s heating ramp from 300 to 800 K.

## 1. Cold-value imbalance

The values in these tables are counts of stored space–time samples (including t=0 and boundaries). Exactly initial temperature is a numerical equality count; the 0.01 K tolerance is a descriptive analysis choice, not measurement accuracy. Normalization or stratified error reporting should not discard physically useful cool samples.

### Shared integration — INCONEL 718

| Case | Values | Exactly at 300 K | Within 0.01 K of 300 K | P90 (K) |
|---|---:|---:|---:|---:|
| rod | 5,151 | 2,773 (53.83%) | 3,965 (76.98%) | 333.28 |
| plate default | 133,926 | 72,098 (53.83%) | 103,090 (76.98%) | 333.28 |
| plate partial | 133,926 | 75,414 (56.31%) | 107,222 (80.06%) | 304.00 |

### Historical fixture

| Case | Values | Exactly at 300 K | Within 0.01 K of 300 K | P90 (K) |
|---|---:|---:|---:|---:|
| rod | 5,151 | 2,415 (46.88%) | 3,738 (72.57%) | 366.06 |
| plate default | 133,926 | 62,790 (46.88%) | 97,188 (72.57%) | 366.06 |
| plate partial | 133,926 | 65,892 (49.20%) | 100,974 (75.40%) | 312.58 |

The uniform plate repeats the rod across y, giving effectively the same distribution. In the shared run only 13.84% of rod samples and 9.51% of partial-plate samples are at or above 305 K. A low overall mean error can mask errors in the much smaller hot region. Both fields span 300–800 K. 

![Shared temperature distribution and three rod histories](day6/shared/temperature_distribution_histories.png)

## 2. Rod temperature histories

Shared INCONEL run, temperatures in K (linear interpolation to the physical probe positions and times):

| Position | 1 s | 2 s | 5 s | 10 s |
|---|---:|---:|---:|---:|
| 2 mm | 424.11 | 555.81 | 654.11 | 698.61 |
| 10 mm | 300.02 | 301.38 | 332.22 | 400.02 |
| 20 mm | 300.00 | 300.00 | 300.16 | 305.47 |

The 2 mm probe responds strongly by 1 s; at 20 mm the temperature remains near initial until late in the run. Lower diffusivity in the shared material run produces a smaller penetration depth than the provisional run.

## 3. Heat-front position

The front is defined operationally as the furthest position where T ≥ 305 K, i.e. 1% of the complete 500 K rise. Interpolate between grid nodes; no crossing is recorded before the boundary reaches the threshold. The fit starts at the ramp end (1 s).

| Time | Shared front (mm) | Fixture front (mm) |
|---|---:|---:|
| 1 s | 5.802 | 6.909 |
| 2 s | 8.734 | 10.274 |
| 5 s | 14.111 | 17.369 |
| 10 s | 20.329 | 25.007 |

For the shared run the post-ramp relation is approximately x_front(mm) = 6.6960 √t − 0.7795, R² = 0.999572. This is a descriptive fit, not proof of a physical sharp front. The dashed instantaneous-step formula is a comparison only; the actual surface ramps. The lower diffusivity (3.199865e-6 vs 4.878049e-6 m²/s) explains the shallower shared front.

![Shared heat-front depth versus square root of time](day6/shared/heat_front_sqrt_time.png)

## 4. Partial-heating plate

The shared boundary definition specifies the middle 15–35 mm segment of the left edge; the 2 mm grid heats 10 nodes from 16 to 34 mm. All four plotted panels use the same 300–800 K scale.

| Check | Shared integration | Fixture |
|---|---:|---:|
| Uniform plate maximum y spread | 0.0 K | 0.0 K |
| Partial plate maximum interior y spread | 381.496 K | 382.708 K |
| Midline symmetry maximum discrepancy | 0 K | 0 K |

![Shared partial plate at 1, 2, 5 and 10 s](day6/shared/partial_plate_timesteps.png)

The interior y spread proves that the partial case is not just an imposed boundary pattern: variation is present inside the plate.

## 5. Results and team handoff

- [Shared summary](day6/shared/eda_summary.json) · [Fixture summary](day6/fixture/eda_summary.json)
- Fixture plots: [distribution and histories](day6/fixture/temperature_distribution_histories.png) · [front](day6/fixture/heat_front_sqrt_time.png) · [partial plate](day6/fixture/partial_plate_timesteps.png)
- Pavan: use stratified error metrics (heated vs cool region) alongside overall metrics when assessing the PINN. Do not infer good hot-region accuracy from a low global RMSE.
- Ritika: compare sensitivity of the 1%-rise heated depth and probe temperatures using the same threshold and grid; confirm whether constant room-temperature properties should be retained.
- Shankar: use the shared field shapes, units and times from the data contract; do not present this rectangular plate as actual 3D blade data.
- The discussion and sign-off with Ritika remain pending. Day 7 remains separate.

## How to verify

From the repository root:

```sh
python3 -m pip install numpy scipy matplotlib pytest nbconvert ipykernel
python3 -m pytest tests
AEROTWIN_EDA_MODE=fixture python3 -m nbconvert --to notebook --execute --output-dir /tmp --output eda_reference_fixture.ipynb notebooks/eda_reference.ipynb
```

Expected solver result: **35 passed**. Fixture figures and JSON go under `docs/daily/2026-12-15/day6/fixture/`; shared results stay untouched. Use `AEROTWIN_EDA_MODE=shared` only after the compatible config, physics loader and shared grid module are present; recompare the JSON. The checked-in notebook outputs are the temporary integration run, and the checked-in fixture outputs reproduce directly on the current branch.

## In my own words — Babur to complete

After reviewing the notebook, explain (1) why a cold-dominated distribution can conceal heated-region error, (2) what the 305 K threshold represents, and (3) how the partial-edge pattern verifies genuine y dependence. Add your own observations and record Ritika's actual feedback before mentor review.

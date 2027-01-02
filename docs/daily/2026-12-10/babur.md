# Reference Solver: Data and File-Format Inspection

**Babur Reyan**  
**AeroTwin | Week 1, Day 1 | 10 December 2026**  
**Focus:** What the reference solver calculates and how it stores its results

> Historical review of the original reference solver, not the newly ported team-repository implementation. See the 12 December entry for the port and current limitations.

## Why I did this review

The other parts of AeroTwin will rely on the numerical solver as a reference. Before they use it, we need to know what it calculates, what its arrays and output files look like, and what limits apply to the time step. I reviewed the existing solver and recorded those details without changing its code.

## 1. Quick map of the solver

| File | Role | Lines noted in the review |
|---|---|---:|
| `config_loader.py` | Loads the JSON configuration, checks the values, and calculates thermal diffusivity | 41 |
| `discretization.py` | Builds evenly spaced spatial and time grids, including both spatial endpoints | 18 |
| `stability.py` | Calculates the largest allowed time step for the explicit method, with a 0.9 safety factor | 14 |
| `solver_1d.py` | Solves the rod problem with forward-time, centered-space stepping | 34 |
| `solver_2d.py` | Solves the plate problem; insulated edges in `y` are represented with reflected ghost nodes | 34 |
| `validation.py` | Compares the stepping code with exact sine-wave solutions | 43 |
| `export.py` | Writes two CSV files and `metadata.json` | 24 |
| `main.py` | Runs the workflow and creates the two plots | 48 |
| `tests/test_numerical_solver.py` | Contains eight automated tests; the review reports all passing | 71 |

## 2. How the solver advances temperature

The rod is divided into points separated by `Δx`, and time is divided into steps of `Δt`. At each step, every interior point moves toward the average of its neighbors. The explicit update rule is:

```text
T_i^(n+1) = T_i^n + r (T_(i+1)^n - 2T_i^n + T_(i-1)^n)
r = α Δt / Δx²
```

Here, `i` identifies a position and `n` identifies a time step. The quantity `r` is the diffusion number. For the explicit method, the stability condition is `r <= 0.5` in 1D. In 2D, the sum of the diffusion-number ratios in each direction must be no greater than `0.5`.

The solver's `stable_dt()` function selects the smaller of the requested time step and 90% of the calculated limit. This safety factor leaves some margin below the stability threshold.

### Default grid and time-step checks

| Quantity | Value recorded in the review |
|---|---:|
| `Δx = Δy` | `2 mm` |
| Requested and used `Δt` | `0.1 s` |
| Maximum stable `Δt` in 1D | `0.410 s` |
| Maximum stable `Δt` in 2D | `0.205 s` |
| 1D diffusion number `r` | `0.1220` (limit: `0.5`) |
| 3D limit at the same spacing | `0.1367 s`; `0.1 s` remains within the 0.9 safety margin (`0.123 s`) |

The review also notes that the 2D plate uses reflected ghost nodes to represent insulated edges in the `y` direction.

## 3. What the program writes

The solver stores temperature in arrays and exports the results to CSV, alongside metadata and plots.

| Output | Size or shape | Columns or order |
|---|---|---|
| `reference_1d.csv` | 5,151 rows (`101` time levels × `51` points) | `x_m`, `time_s`, `temperature_K`; time is slowest-changing and `x` fastest-changing |
| `reference_2d.csv` | 133,926 rows (`101 × 26 × 51`) | `x_m`, `y_m`, `time_s`, `temperature_K`; order is time, then `y`, then `x` |
| `metadata.json` | About 1.4 KB | Configuration, diffusivity, grid sizes, time steps, array shapes, and validation errors |
| `temperature_1d.png`, `temperature_2d.png` | Plots | Visual summaries of the results |
| 1D in-memory array | Shape `(101, 51)` | `H[time, x]` |
| 2D in-memory array | Shape `(101, 26, 51)` | `H[time, y, x]` |

The review estimates the 1D CSV at about 154 KB and the 2D CSV at about 5 MB. In the default run, time goes from 0 to 10 seconds in 0.1-second steps, and position runs from 0 to 0.1 metres in 2 mm steps. Temperatures range from 300 K to 800 K, with no NaN or infinite values reported. The heated left boundary follows `300 + 500 · min(t, 1)` K, as expected from the boundary condition and tests.

The plots show that temperature changes are concentrated near the heated left edge over the simulated time window. In the 2D default case, the temperature is identical across all `y` rows. That is consistent with this setup, but it also means the default run does not test a genuinely two-dimensional temperature pattern.

## 4. What has been validated

The review reports maximum errors against exact sine-wave solutions of about `0.0004 K` in 1D and `0.0016 K` in 2D on the default grid. It also reports that the errors become about four times smaller when the number of grid points is doubled, and that all eight automated tests pass.

These checks support the correctness of the numerical stepping kernel for the tested cases. They do not validate a turbine-blade model or prove that the solver captures every physical effect in the project. The repository README describes the solver as part of a starting scaffold, rather than a validated turbine simulator.

## 5. Findings and practical implications

| Finding | Why it matters | Suggested follow-up |
|---|---|---|
| The default 2D case does not vary across `y`; the largest row-to-row difference is `0.0 K`. | It repeats the 1D behavior across 26 rows, so it cannot check how the PINN handles a true 2D temperature field. | Add a case with a spatially varying boundary, such as heating only part of the `x = 0` edge. |
| `validation.py` hard-codes `α = 20/(8200·500)`, a length of `0.1 m`, and a duration of `10 s`. | Changing the shared configuration may leave validation using the old material and dimensions, allowing tests to pass against the wrong setup. | Pass the configuration into the analytical tests. |
| The heating-ramp case has no exact solution comparison in the reviewed tests. | The sine-wave checks validate the stepping kernel, but not the exact heating case used by the project. | Compare ramp-case results under grid refinement, for example by halving `Δx`. |
| The 2D CSV is about 5 MB and contains many repeated values. | Large files are slower to load and awkward to commit. | Keep a compact `.npz` for the full field and small CSV samples for sharing. |
| The tests expect the provisional baseline values. | They may fail when Ritika confirms updated material properties. | Move the baseline into a fixed test fixture so configuration changes do not alter the expected test data. |
| The README misspells the names “Pavan” and “Babar.” | It looks careless in a mentor review. | Correct the spellings. |

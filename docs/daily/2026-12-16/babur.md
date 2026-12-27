# Day 7 — sourced configuration regeneration and Week 1 handoff

Babur Reyan | Week 1 | Day 7 deliverable completed and tested on 21 December 2026 (assigned 16 December).
AI-assisted implementation and report; review the results and complete the personal explanation before mentor submission.

## Work completed

1. Verified the live personal branch was at Day 6 (`a9ddcfa9`); Days 1–6 were not reapplied.
2. Imported the identical shared sourced material config and loader present on Pavan's and Sankar's branches, plus Sankar's grid module and empty package marker. Copied those files byte-for-byte, with original attribution unchanged. No changes were made to either contributor's branches.
3. Built the production regeneration and verification runner, and generated all three canonical reference fields, small CSV samples, final-time profiles, maps and provenance-linked metadata.
4. Added seven production-path automated tests; all 42 tests passed.
5. Updated the solver README and data contract, and prepared the five-minute Week 1 demo outline below.

## Source and assumptions

The verified shared config and loader exist on both Pavan's and Sankar's branches. Source grid files are from Sankar's branch. The separate `Ritika.B/material_config.json` file is the older provisional configuration; it was not used for production data.

| Imported path | Verified source Git blob |
|---|---|
| `config/material_config.json` | `3823941fb6985c167ce9fb2e8f6019e2ae87a491` |
| `src/physics/config.py` | `92fc3fe1fa1646e0f74f169af9c8607d3d5011cc` |
| `src/geometry/grids.py` | `946449291c8575919d697dd3a664cdd1ec495584` |
| `src/geometry/__init__.py` | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` |

The configuration lists INCONEL alloy 718, room-temperature k=11.4 W/(m·K), density 8190 kg/m³, cp=435 J/(kg·K), and a manufacturer's technical bulletin as source. These values are taken from the team's source file, not independently re-sourced in this work. The material status is `sourced`, while the boundary block is still marked as proposed by Ritika. Treat this as the shared sourced candidate for config v1, not formal approval. Constant properties across 300–800 K and the proposed partial-edge boundary require team review.

## Regenerated results

For the shared config, α = 3.1998652688e-6 m²/s. Requested and actual dt=0.1 s; dx=dy=0.002 m. All fields are finite float64 values in [300,800] K.

| Reference | Shape | Full values | CSV rows (no header) | Diffusion-number sum |
|---|---|---:|---:|---:|
| 1D rod | (101,51) | 5,151 | 561 | 0.079997 |
| 2D uniform plate | (101,26,51) | 133,926 | 3,978 | 0.159993 |
| 2D partial plate | (101,26,51) | 133,926 | 3,978 | 0.159993 |

The three fields total 273,003 values. The uniform plate's y spread is 0 K and it matches the rod to 1.14e-13 K. The partial case heats 10 grid nodes (16–34 mm) inside the specified 15–35 mm segment. The maximum interior y spread over the run is 381.496 K, and the midline symmetry discrepancy is 0 K.

![Uniform plate at 10 s](../../../data/temperature_2d_default.png)

![Partial plate at 10 s](../../../data/temperature_2d_partial.png)

## Validation

| Check | Actual result |
|---|---:|
| Automated tests | 42 passed (35 existing, 7 new) |
| 1D manufactured sine-mode max error | 0.000523583 K |
| 1D refined sine-mode max error | 0.000130880 K |
| 2D manufactured mode max error | 0.004441690 K |
| 1D ramp max error, production grid | 6.135920 K |
| 1D production ramp final-time max error | 0.458919 K |
| 1D ramp max error, finest refinement grid | 0.597761 K |
| Finest observed order | 1.935674 |
| Semi-infinite right-boundary mismatch upper bound | 3.72e-33 K |

The production-grid ramp error at t=1 s is significantly larger than the manufactured-mode errors. This is a quantified discretization limitation, not a reason to claim the reference is exact. The current evidence validates the 1D/2D numerical cases under idealized assumptions; it does not establish real-blade or PINN accuracy.

The added audit verifies shared config status, axes, grid endpoints/dtype, finite values, physical boundary temperatures, diffusion-number margin, sample row ordering and agreement with the full arrays, final-profile consistency, and SHA-256 provenance. New tests also demonstrate rejection of the historical fixture and detection of altered samples or provenance; a shortened run with changed material and geometry verifies that physical inputs are not embedded in the solver.

## Hard-coded value review

| Category | Finding / action |
|---|---|
| Material, domain dimensions, initial/cold/hot temperatures, ramp duration, simulation duration | Read from shared config in the production path; no provisional values in the production stepping kernel. |
| Partial heated segment | Read from the shared boundary block; proposal fallback remains available only for the older fixture workflow. |
| Grid counts 51/26, requested dt=0.1 s | Intentional numerical defaults, configurable by CLI; safety cap and actual grid spacing are computed from inputs. |
| Manufactured mode amplitude, refinement spacing, diagnostic sample times | Numerical/test choices, not material constants. Day 7 uses the in-range diagnostic times and always includes the configured final time. |
| Legacy 10-second profile name | Preserved for Shankar's dashboard only for a true 10-second run. Added the generic `profile_final.csv`; sampled rod exports now always include the final time. |
| Historical fixture/test expectations | Deliberate fixed regression fixture; not used by the production runner. |

## Reproduce and hand off

```sh
python3 -m pip install numpy scipy matplotlib pytest
python3 -m pytest tests
python3 -m scripts.regenerate_reference
python3 -m scripts.regenerate_reference --verify-only
```

[Solver README](../../../src/solver/README.md) · [Metadata](../../../data/metadata.json) · [Data contract](../../data_contract.md).

Full NPZ fields are generated locally and git-ignored. Commit the small samples, metadata and figures and share NPZs separately with matching metadata. Pavan can use `reference_1d.npz`, `reference_2d_default.npz` and `reference_2d_partial.npz` as numerical answers for his baseline; no PINN training was performed in this contribution. Shankar can use the final rod profile with the correct coordinate/time metadata. Ritika should confirm the constant material-property assumption and proposed boundary case before the configuration is called final.

## Five-minute Week 1 review outline (prepared, not presented)

- **0:00–0:45:** Define the heat equation, shared material/domain/boundary inputs and synthetic numerical reference purpose.
- **0:45–1:30:** Explain FTCS, explicit stability and the two plate boundary conditions.
- **1:30–2:20:** Show the three output shapes and data contract; demonstrate the regeneration and audit commands.
- **2:20–3:15:** Compare manufactured-mode and actual-ramp errors; explain why refinement supports near-second-order convergence but the production grid is not exact.
- **3:15–4:15:** Show Day 6 distributions, probe histories and heat-front/partial-plate maps; explain why hot-region PINN metrics matter.
- **4:15–5:00:** Handoff the reference arrays, samples and metadata; request confirmation from Ritika and review from Pavan and Shankar. State the remaining integration, PINN training and 3D model work.

## In my own words — Babur to complete

After running the commands and inspecting the output, describe why sourced-config regeneration is necessary, why the numerical reference is not exact, and how the PINN baseline should consume the exported data. Record actual team feedback and meeting outcome after they occur.

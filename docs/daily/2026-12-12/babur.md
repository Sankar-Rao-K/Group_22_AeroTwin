# Day 3 — Configuration-driven 1D reference solver

Babur Reyan | scheduled 12 December 2026; implementation rechecked 13 December.

- Implemented the FTCS rod solver, using the configuration for material properties, length, temperatures, ramp and duration. The production grid interface is Shankar's `src.geometry.grids` and the production runner calls Ritika's `src.physics.config.load_config`.
- Generated `data/reference_1d.npz` (x_m, time_s, temperature_K), `data/reference_1d_sample.csv`, `data/profile_10s.csv` and `data/metadata.json`. The full NPZ is ignored by Git; regenerate with the runner.
- Local verification: 12 tests passed (8 Day 2 stability tests + 4 Day 3 tests). Shape (101,51), 5,151 finite temperatures, range 300–800 K, dt 0.1 s. The exact sine-mode maximum error is 0.000405145863 K at 2 mm and 0.000101253752 K at 1 mm with dt/4, a ratio of approximately 4.0013. These errors refer to the manufactured solution, not the heating ramp.
- Reproduce: `python -m pytest tests/test_stability.py tests/test_solver_1d.py` then `python -m scripts.run_reference --fixture --config tests/fixtures/baseline_material_config.json`.
- Blockers: shared configuration loader and grid module are not merged into the team main or this branch. The local tests use the explicitly identified historical provisional JSON and a test-only snapshot of Shankar's grid functions from commit f757702; production code uses the shared modules without silent fallback. Pavan's actual load confirmation and Shankar's profile acceptance are pending.
- Handoff: Pavan gets the full NPZ, Shankar gets the 10-second profile CSV. Next: 2D full-edge and partial-edge heating.

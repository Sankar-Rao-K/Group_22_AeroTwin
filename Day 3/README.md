# Day 3 — Babur Reyan

12 December 2026 — Configuration-driven 1D reference solver.

[Daily report](../docs/daily/2026-12-12/babur.md) · [Solver](../src/solver/solver_1d.py) · [Tests](../tests/test_solver_1d.py)

Run from the repository root after Day 2:

```sh
python -m pip install numpy pytest
python -m pytest tests/test_stability.py tests/test_solver_1d.py
python -m scripts.run_reference --fixture --config tests/fixtures/baseline_material_config.json
```

The explicit fixture run is provisional and uses a test-only snapshot of Shankar's grid functions. Once Ritika's and Shankar's modules are merged, run `python -m scripts.run_reference` to use the shared production config and grids. Full NPZ is generated locally, not committed.

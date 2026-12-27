# Day 5 — Babur Reyan

Grid-refinement validation of the actual heating ramp (Week 1).

[Daily report](../docs/daily/2026-12-15/babur.md) · [Method and results](../docs/solver_validation.md) · [Implementation](../src/solver/validation.py) · [Tests](../tests/test_solver_validation.py)

## Deliverables

- Analytical ramp-and-hold solution with finite-rod applicability bound.
- 4, 2, 1 and 0.5 mm refinement, four physical sample times, exact and finest-grid comparisons.
- Reproducible fixture and INCONEL material-override plots and JSON.
- 35 tests passed, including 13 new cases; final convergence orders 1.996 and 1.936.

## Run from the repository root

```sh
python -m pip install numpy scipy matplotlib pytest
python -m pytest tests
python -m scripts.run_validation --fixture --config tests/fixtures/baseline_material_config.json --label "Day 2 provisional fixture" --name ramp_convergence_fixture
python -m scripts.run_validation --fixture --config tests/fixtures/baseline_material_config.json --material 11.4 8190 435 --label "INCONEL 718 (Ritika's config values)" --name ramp_convergence_inconel
```

The shared production config remains a team integration dependency. Keep full reference NPZ fields out of git.

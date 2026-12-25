# Day 4 — Babur Reyan

13 December 2026 — 2D solver with insulated edges and partial heating.

[Daily report and heatmaps](../docs/daily/2026-12-13/babur.md) · [Solver](../src/solver/solver_2d.py) · [Tests](../tests/test_solver_2d.py)

Apply this contribution after Day 3. The Day 4 ZIP intentionally updates `src/solver/export.py`, `src/solver/validation.py` and `data/metadata.json`.

```sh
python -m pip install numpy pytest matplotlib
python -m pytest tests/test_stability.py tests/test_solver_1d.py tests/test_solver_2d.py
python -m scripts.run_reference --fixture --config tests/fixtures/baseline_material_config.json
python -m scripts.run_reference_2d --fixture --config tests/fixtures/baseline_material_config.json
```

Production mode: omit `--fixture` and use Ritika's merged `config/material_config.json` and Shankar's merged `src/geometry/grids.py`. The separate partial-heating proposal uses the example from the team PDF (15–35 mm); confirm with Ritika before treating it as final. Do not commit full NPZ files.

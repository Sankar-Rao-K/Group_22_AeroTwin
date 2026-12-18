# Week 2 — Day 8 integration note

Day 8 starts the forward PINN phase from the integrated Week 1 repository. The work adds a reusable PyTorch training/loss path, configuration-driven rod/plate/blade point batches, a reproducible collocation preview command, and an optional DeepXDE plate comparison.

## Team files

- Pavan: `src/pinn/train.py`, `src/pinn/deepxde_plate.py` — custom autograd loss and optional DeepXDE comparison.
- Ritika: `src/pinn/problems.py`, `src/geometry/sampling.py` — seeded PDE and boundary batches, including front-focused plate points.
- Babur: `scripts/preview_collocation.py` — inspect batch shapes/bounds or save a reproducible NPZ batch.
- Sankar: `src/geometry/sampling.py` — geometry-aware blade interior, side-surface, and cap points with outward normals.

## Validation status

No training was run. DeepXDE is part of `requirements.txt` but is not installed in the available environment. The preview script writes no data unless `--output` is provided. Run the commands in `docs/week2_day8.md` after installing dependencies and inspect the acceptance criteria before starting full training.

This is the Day 8 scaffold; it does not claim trained PINN performance or a DeepXDE comparison result.

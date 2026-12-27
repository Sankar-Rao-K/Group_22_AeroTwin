# DeepXDE: install, backend, and the plate comparison

Pavan, 21 Dec 2026. This closes an item that has been open since the Day 2 review: nobody had actually installed
DeepXDE from `requirements.txt` and run it with the PyTorch backend.

## Install and choose the backend

```powershell
python -m pip install -r requirements.txt          # includes deepxde>=1.11 and torch
$env:DDE_BACKEND = "pytorch"                       # this terminal only (bash: export DDE_BACKEND=pytorch)
python -m deepxde.backend.set_default_backend pytorch   # or make it permanent for your user
python -c "import deepxde as dde; print(dde.__version__, dde.backend.backend_name)"
```

The last line should print the version and `pytorch`. `src/pinn/deepxde_plate.py` also sets `DDE_BACKEND=pytorch`
itself before importing DeepXDE, so the script works even if the default was never changed.

**What was actually tested:** on Linux, Python 3.13, DeepXDE 1.15.1, PyTorch 2.15 (CPU). `tests/test_deepxde_plate.py`
checks the backend and runs a 5-iteration plate end to end. A 100-iteration run took 4.7 s on two CPU cores (about
47 ms per iteration), so the full 6000 iterations should take roughly 5 minutes on a similar machine. **Still to
do:** the same check on our Windows laptops. If `import deepxde` prints a message about TensorFlow or Paddle, the
backend isn't set.

## The bug fixed today

After training, the old script compared its result with Babur's solver on a fine 201 × 101 grid. His solver refuses
grids that large (it has a memory guard), so every run crashed at the very end, after minutes of training, and saved
nothing. The script now uses `evaluate_plate()`, the same evaluation as our own plate PINN: Babur's 2 mm grid,
101 × 26 × 51 values, with the warmed-region and final-time errors. That also makes the two results directly
comparable.

## Running the comparison

```powershell
python -m src.pinn.deepxde_plate --iterations 50                     # smoke run, a few seconds
python -m src.pinn.deepxde_plate --iterations 6000 --seed 2026       # full run
python -m scripts.train_day10_plate --steps 6000 --seed 2026         # our own loop, same problem
```

| Run | Steps | Seed | rmse_K | warmed_rmse_K | final_max_abs_K | train time |
| --- | --- | --- | --- | --- | --- | --- |
| DeepXDE | | | | | | |
| our loop | | | | | | |

_(Fill this in from `results/day11/deepxde_plate_2d.json` and `results/day10/day10_plate.json` after the runs.
Smoke runs aren't results.)_

# Day 9 — Pavan: seeded forward training

The 1D forward PINN command is `python -m scripts.train_day9 --steps 500 --seed 2026`. It uses the existing Day 8 autograd loss and rod collocation problem, compares the prediction against the finite-difference field, and saves a checkpoint plus loss history and metrics under `results/day9/`.

This run was not executed here because PyTorch failed to initialize its OpenMP runtime. No score or model checkpoint is claimed.

## In my own words

_(After running the smoke configuration, explain what the loss history and reference error tell you.)_

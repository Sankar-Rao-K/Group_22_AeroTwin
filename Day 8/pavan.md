# Day 8 — Pavan: physics-informed training core

## Goal
Connect PyTorch autograd derivatives to a reusable physics-informed loss for the rod, plate, and blade problem definitions.

## Work included
`src/pinn/train.py` combines PDE, Dirichlet, Neumann, and optional observation losses; it supports seeded Adam training and optional L-BFGS. `src/pinn/deepxde_plate.py` adds the Week 2 DeepXDE/PyTorch plate comparison and evaluates it against the existing 2D reference solver.

## Scope and evidence
The code is integrated with the current `TemperatureNet`, derivative helpers, and config. DeepXDE is listed in project requirements but is not installed in this environment. No PINN training or accuracy claims are included.

## Next
Install dependencies, run the small DeepXDE smoke command in `docs/week2_day8.md`, then validate any completed training against the reference before reporting metrics.

## In my own words
_(Explain how the PDE residual contributes to the loss and what evidence is still needed.)_

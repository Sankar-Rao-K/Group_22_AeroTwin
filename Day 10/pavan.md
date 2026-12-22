# Day 10 (Sun 20 Dec 2026): Pavan

**Role:** team lead, governing equations and PINN
**Today:** the plate PINN run and its evaluation, tests for the Week 2 training code, the branch clean-up, and
merging everyone into `main`

## What I did

**Plate PINN workflow.** `scripts/train_day10_plate.py` trains the partly heated plate (the true 2D case) with
the Day 8 loss and Ritika's plate point sets. It then compares the result with Babur's 2D reference and saves the
weights and a JSON of metrics and loss history in `results/day10/`.

`src/pinn/evaluation.py` gains `evaluate_plate()`. Both evaluations now also report:

- **warmed-region metrics**: errors only where the reference is above 301 K
- **final-time metrics**: errors at 10 s only

Only 12.8 % of the plate's node-times ever warm, so errors averaged over everything look better than they are. A
model stuck at 300 K has an RMSE of 56 K overall, but 158 K in the warmed region.

**Tests for the Week 2 code.** `train.py`, `problems.py` and `evaluation.py` came in on Days 8–9 with no tests.
I added 10, using tiny settings (a few optimiser steps), so they check the code, not accuracy.

- `tests/test_train.py`:
  - every loss term is a finite scalar
  - every term sends gradients to the weights
  - seeded training repeats exactly
  - the learned-α option is tracked
  - the error metrics are correct in kelvin
- `tests/test_evaluation.py`:
  - a stand-in model that returns the reference gives zero error, for the rod and the plate
  - a model stuck at 300 K gets 500 K maximum error and a much larger warmed-region error
  - the whole-edge case can be selected

**Branch clean-up (corrected 21 Dec).** This was meant to go in with the code:

- delete `README.md`
- add `.gitignore`, the merged `Readme.md`, and a `.gitattributes` that stores text with Linux line endings

It didn't happen. The Day 10 upload put all the files at the top of the repository instead of in their folders, and
`.gitignore` arrived as a file called `download`. Day 11 moves everything into place and does the clean-up.

**Correction.** My Day 6 log said the clean-up was done. It wasn't, and that paragraph now says so.

## Files

| File | Purpose |
| --- | --- |
| `scripts/train_day10_plate.py` | seeded plate training, evaluation, saved results |
| `src/pinn/evaluation.py` | `evaluate_plate()`, warmed and final-time metrics |
| `tests/test_train.py`, `tests/test_evaluation.py` | 10 tests |
| `docs/day10_plate_pinn.md` | what is trained, how it's judged, results table to fill in |
| `.gitignore`, `.gitattributes`, `Readme.md` | added; `README.md` deleted |
| `Day 6/pavan.md` | corrected clean-up paragraph |

## How to check

```powershell
python -m pytest
python -m scripts.train_day10_plate --steps 500 --seed 2026
```

Expected: 56 passed. The smoke run takes about 20 s on two CPU cores and writes `results/day10/`. Don't report
those numbers as results.

## Open points

- The full training run is mine to do: 6000 Adam steps plus 500 L-BFGS. Then fill in the results table in
  `docs/day10_plate_pinn.md`.
- Ritika's audit shows that most plate training points sit where nothing has warmed yet. She proposes packing by
  depth over time. I'd like a side-by-side run with the same seed before switching.
- Merge into `main` once Ritika, Babur and Shankar have pushed their Day 10 work. The steps and expected result are
  in my commit guide.
- Still open: whether the material values should change with temperature; the mentor questions; the conventions
  sign-off.

## In my own words

_(Write this yourself: why the warmed-region error matters more than the average, and what the plate run shows
about the training points.)_

## Tomorrow (Day 11)

Run the plate training, report the numbers, and compare against Ritika's depth-based point packing with the same
seed.

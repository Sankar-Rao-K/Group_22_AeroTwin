# Day 15 (Fri 25 Dec 2026): Pavan

**Role:** team lead, governing equations and PINN
**Today:** the start of Week 3: code that estimates α from sensor readings, and a
proposed plan for the week.

## Syncing with main

Pull request #2 was still open on Day 15, so my branch couldn't be synced that day. My branch also can't be synced
on the website: one of my uploads had changed the top-level copy of `deepxde_plate.py`, which `main` had moved into
`src/pinn/`, and GitHub's editor can't resolve that kind of conflict.

On 27 Dec, Shankar merged Days 1–11 into `main` through a fresh pull request that replaced #2. He also prepared a
branch, `pavan-sync`, that:

- deletes the stray top-level copy
- keeps my Day 12 version in `src/pinn/`

I checked its changes and merged it into my branch the same day. _(This section was corrected on 27 Dec: the first
version said the sync happened on Day 15.)_

## Inverse problem

The forward PINN is told α and learns the temperature. The Week 3 question is the reverse: from a few noisy
temperatures, can it work out α as well? Most of the machinery has been in `train.py` since Day 8 (`learn_alpha`, a
data term), but nothing fed it readings.

- **`src/pinn/inverse.py`:**
  - reads a readings CSV and checks every reading is inside the plate and the run
  - turns the readings into training data
  - trains the plate PINN with α unknown, starting at twice the configured value
  - reports α, its error, and k = α ρ c<sub>p</sub> (only if ρ and c<sub>p</sub> are taken as known)
- **`scripts/run_inverse.py`:** runs it on a readings file. `--smoke` is 30 steps and is labelled as meaningless.
- **`tests/test_inverse.py`:** 8 tests, four training steps at most. They use clean values from Babur's 2 mm
  reference at grid nodes.
- **`docs/inverse_problem.md`:** the formulation, what to check in a run, and what a result can't show.

The point I most want on record: **the readings can only give α, not k.** The boundary conditions are temperatures
and zero flux, so doubling k and ρc<sub>p</sub> together changes nothing. A second point: the readings come from the
same model the PINN assumes, so a good result proves the method, not INCONEL's real α at temperature.

## Week 3 plan

`docs/week3_plan.md` sets out who does what this week. It's a proposal for the team to change, not an agreement.

## Files

| File | What |
| --- | --- |
| `src/pinn/inverse.py` | new |
| `scripts/run_inverse.py` | new |
| `tests/test_inverse.py` | 8 tests (new) |
| `docs/inverse_problem.md` | new |
| `docs/week3_plan.md` | new, proposed |
| `Day 15/pavan.md` | this log |

## Open points

- The inverse runs themselves, in the order the doc suggests.
- Storing inverse results needs a new case in Babur's API (`validate_payload` knows only forward cases).
- The note to the mentor still needs sending.

## In my own words

_(Write this yourself: why temperature readings can give α but not k, and what "twin experiment" means for how far
a good result goes.)_

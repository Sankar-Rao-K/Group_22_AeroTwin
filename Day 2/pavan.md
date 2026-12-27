# Day 2 (Fri 11 Dec 2026): Pavan

**Role:** team lead, governing equations and PINN
**Today:** repo layout, requirements, and the conventions everyone codes against

## What I did

Today is the first day of real code, so I set up a common structure before the others start adding files.
I created the folder layout from our Week 1 plan, with a short README in the folders nobody else fills today.
I also added:

- `requirements.txt`, which now includes PyTorch (I flagged that it was missing on Day 1)
- `pytest.ini`
- a `.gitignore` that keeps `.venv`, `node_modules`, large data files and model checkpoints out of git

I wrote the conventions we need to share into `docs/conventions.md`:

- input order (x, y, z, t), with time last
- arrays stored as (t, y, x), so x changes fastest
- CSV row = (n·ny + j)·nx + i
- 3D node ID = i + nx·(j + ny·k)
- SI units in code
- scaled output θ = (T − 300)/500

They are marked as proposed until Ritika, Babur and Shankar confirm them.

`tests/test_conventions.py` checks the rules in code. It flattens an array the shape of our plate data the way
numpy does and checks that the row formula picks the same value. My Day 1 example (n = 3, j = 2, i = 7 → row 4087)
is one of the cases.

## Files

| File | Purpose |
| --- | --- |
| `README.md` | project summary, folder owners, setup |
| `CONTRIBUTING.md` | branches, daily commits, what stays out of git |
| `requirements.txt`, `pytest.ini`, `.gitignore` | same environment and test setup for everyone |
| `docs/conventions.md` | shared index, unit and scaling rules (proposed) |
| `tests/test_conventions.py` | tests for the row rule, node ID and scaling |
| `src/pinn/`, `src/sensors/`, `api/`, `scripts/`, `notebooks/`, `data/`, `models/`, `results/` | empty folders with READMEs |

## How to check

```bash
python -m pytest tests/test_conventions.py
```

Expected: 9 passed.

## Open points

- The conventions need a yes from all four of us. I'll record the date in `docs/conventions.md`.
- My Day 1 notes planned the heat-equation document for today. It moves to Day 3.
- Shankar's `row_index` and my test use the same formula but separate code. After merging, my test should call
  his function so there is only one version.

## In my own words

_(Write this yourself after running the tests: why "x changes fastest" matches numpy's default, and what the
row rule gives for one node you pick.)_

## Tomorrow (Day 3)

The governing equations document: the heat equation in 1D/2D/3D, initial and boundary conditions from Ritika's
config, the non-dimensional form, and the residual we'll train on in Week 2. Tonight I merge Shankar's and
Ritika's pull requests so Babur can use them.

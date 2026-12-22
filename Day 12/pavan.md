# Day 12 (Tue 22 Dec 2026): Pavan

**Role:** team lead, governing equations and PINN
**Today:** `main` finally has everyone's work, and the plate comparison became one command

## The merge

Shankar put all four branches together on an `integration` branch and opened a pull request into `main`. I went
through it before merging:

- the list of merged commits
- the conflict choices: Babur's `evaluation.py` (it keeps my Day 10 functions and adds input checks), Babur's
  `problems.py` (Ritika's file plus his two Day 8 fixes), the shared `.gitignore`
- the files moved out of the top level, including my Day 10 and 11 files that had landed there
- the test run in the description

Then I merged it. After that I brought `main` into my own branch, so its top level is clean for the first time since
Day 7.

## The comparison script

`scripts/compare_plate_runs.py` trains the partly heated plate three ways with the same seed and step count:

- our loop with Ritika's original packing
- our loop with her depth packing
- DeepXDE

It scores each one twice: the Day 10 score on the 2 mm grid, and Babur's new aligned score on the 0.5 mm grid, with
errors split near and away from the band ends. Everything goes into `results/day12/`, including a `summary.md` table
I can paste into `docs/day12_plate_comparison.md`.

Two small things made this possible:

- `deepxde_plate.run()` can now hand back the trained model (`return_model=True`), so DeepXDE gets the same aligned
  score as our loop.
- If Ritika's depth packing or Babur's aligned scoring isn't on the branch yet, the script skips that part and the
  table says why, instead of crashing.

`tests/test_compare_plate_runs.py` has 6 tests on tiny settings (3 steps). They check the plumbing in either
situation, with or without the other two Day 12 changes. A 30-step smoke run of all three variants took a few seconds.
Its numbers mean nothing yet.

## Files

| File | What changed |
| --- | --- |
| `scripts/compare_plate_runs.py` | new: three variants, two scores, one table |
| `src/pinn/deepxde_plate.py` | `return_model=True` option |
| `tests/test_compare_plate_runs.py` | 6 tests |
| `docs/day12_plate_comparison.md` | why, how to run, results table to fill |

## How to check

```powershell
python -m pytest
python -m scripts.compare_plate_runs --smoke
```

The full suite passes (219 tests on `main` plus today's files), and the smoke run prints a table with three rows.

## Open points

- The full run (`--steps 6000`) is the next step. It's the first time we'll have real plate numbers.
- I've drafted a status note to the mentor (not committed). It covers where we are, why two branches are short of
  commit days, and our three open questions.
- The material temperature question is still open.

## In my own words

_(Write this yourself: why the aligned away-from-junction error is the fairest headline number, and what you checked
in the pull request before merging.)_

## Tomorrow (Day 13)

Run the full comparison and write up the results with Ritika and Babur.

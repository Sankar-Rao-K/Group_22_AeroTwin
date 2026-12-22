# Day 11 (Mon 21 Dec 2026): Pavan

**Role:** team lead, governing equations and PINN
**Today:** get my branch into a clean state, fix the DeepXDE comparison so it can finish a run, and merge everyone
into `main`

## First, tidying up my own mess

My Day 10 upload went wrong. All seven files landed at the top of the repository instead of in `src/`, `tests/`,
`scripts/` and `docs/`, and `.gitignore` arrived as a file called `download`. The tests in `tests/` still passed, but
only because the new ones weren't being run at all. This time I'm using GitHub Desktop instead of the upload page, so
the folders stay as they are. Today's commit:

- removes the seven stray files at the top level, and `README.md`
- puts the Day 10 files where they belong (`src/pinn/evaluation.py`, `scripts/train_day10_plate.py`, both test
  files, `docs/day10_plate_pinn.md`, `Day 10/pavan.md`), and corrects the Day 10 log
- adds `.gitignore` (the combined version that all four branches now share), `.gitattributes` and the merged `Readme.md`
- saves 23 files that were stored with Windows line endings again with Linux line endings. The content is identical,
  but the line endings alone were enough to make every merge with Shankar's and Babur's branches report conflicts.

## The DeepXDE fix

The DeepXDE version of the plate (`src/pinn/deepxde_plate.py`, from Day 8) had never been run to the end. When I ran
it, training worked, but the evaluation afterwards asked Babur's solver for a 201 × 101 grid. His solver refuses that
size, so the script crashed after all the training and saved nothing.

It now uses the same `evaluate_plate()` as our own plate PINN, so both are judged on exactly the same grid with the
same errors, including the warmed-region ones. I also added a `--seed` and an `--output` folder.

`tests/test_deepxde_plate.py` checks that the backend really is PyTorch and runs five iterations end to end (it's
skipped on a machine without DeepXDE). `docs/deepxde_setup.md` explains how to install it and choose the backend. It
also says plainly what has been tested (Linux) and what hasn't yet (our Windows laptops).

## Merging into `main`

`main` still has nothing but the first commit from 10 Dec, and the mid review looks at it. After everyone has pushed
today, I merge my branch, Shankar's and Babur's, and Ritika's once hers is in. The steps are in my commit guide. With
the line endings fixed, there should be only one or two real conflicts, and the guide says which version to keep.

## Files

| File | What changed |
| --- | --- |
| `src/pinn/deepxde_plate.py` | evaluation through `evaluate_plate()`; `--seed`, `--output` |
| `tests/test_deepxde_plate.py` | 2 tests (skipped without DeepXDE) |
| `docs/deepxde_setup.md` | install, backend, what's tested, results table to fill |
| Day 10 files | moved into their folders; Day 10 log corrected |
| `.gitignore`, `.gitattributes`, `Readme.md` | added; `README.md` and 7 stray files removed |
| 23 existing files | same content, Linux line endings |

## How to check

```powershell
python -m pytest
python -m src.pinn.deepxde_plate --iterations 50
```

Expected: 58 passed (the 10 Day 10 tests finally run, plus the 2 new ones). The smoke run finishes in a few seconds
and writes `results/day11/deepxde_plate_2d.json`.

## Open points

- The full training runs are still to do: our plate PINN (6000 steps) and DeepXDE (6000 iterations), same seed.
  Then fill in the table in `docs/deepxde_setup.md`.
- Ritika asks for a third run with her new `focus="depth"` packing, to see whether the extra points in the warmed
  region help.
- Ritika and Babur can't reach ten commit days before the mid review. I need to tell the mentor in writing.
- Ritika's fix for the blade case (`problems.py`) only reaches `main` when her branch is merged.

## In my own words

_(Write this yourself: why the DeepXDE run crashed at the end, and why both PINNs must be judged on the same grid.)_

## Tomorrow (Day 12)

Run both plate PINNs and the depth-packing variant, and report the three results side by side.

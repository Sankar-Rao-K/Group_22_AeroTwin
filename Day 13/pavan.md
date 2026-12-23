# Day 13 (Wed 23 Dec 2026): Pavan

**Role:** team lead, governing equations and PINN
**Today:** merged everyone's work into `main`, brought it into my branch, and made training results storable in the database

## Merging pull request #2

Shankar's pull request #2 brings all four branches (Days 1–11) into `main`. I checked its description against the
"Files changed" tab, including:

- the conflict choices
- that my Day 10 and 11 files were moved into `src/pinn/`, `tests/` and `docs/`, not deleted

Then I merged it with **Create a merge commit**. `main` now holds the whole project for the first time.

## Bringing main into my branch

My branch had Day 12 files on top of the old top-level layout, so the sync had one conflict, in
`src/pinn/deepxde_plate.py`:

- My Day 12 upload had changed an older copy of the file in `src/pinn/`.
- `main` had meanwhile moved my Day 11 version there.

The Day 12 version is the Day 11 version plus the `return_model` option, so I kept it (three small blocks in the
web conflict editor). After the merge, my branch's top level is clean.

I also corrected my Day 12 log. It said I had merged the pull request on Day 12, which wasn't true.

## Storing results

The comparison script from Day 12 writes results to files. The API (Babur) can keep runs in its SQLite database, and
the dashboard (Shankar, Day 13) shows what is stored there. Today I connected the two:

- **`src/pinn/run_records.py`** turns one result file into the record the API expects:
  - required metrics (case, MAE, RMSE, max error, relative L2, seed, steps)
  - the loss history
  - variant, status, aligned scores and source
- **`scripts/submit_runs.py`** checks each record with the API's own `validate_payload()`, then sends it with
  `POST /runs/pinn`. `--dry-run` only checks.
- **`scripts/compare_plate_runs.py`** now keeps every legacy metric. On Day 12 it kept only four, and the API needs
  `mae_K`, `rel_l2_rise` and `case` as well.

Two problems came up while wiring it:

- DeepXDE logs its loss at step 0, before training, but the API wants steps from 1. That record is now dropped.
- A 30-step smoke run must never look like a result in the dashboard. Smoke runs are refused unless `--allow-smoke`
  is given, and they stay labelled `smoke` in the database.

With a 30-step smoke comparison (scratch folder, deleted afterwards), the dry run reports all three variants (band,
depth, DeepXDE) as valid records. Without `--allow-smoke`, all three are refused as smoke runs, which is the intended
behaviour.

## Files

| File | What changed |
| --- | --- |
| `src/pinn/run_records.py` | new: result file → API record, history cleaning, smoke guard |
| `scripts/submit_runs.py` | new: check and send results to `POST /runs/pinn` |
| `scripts/compare_plate_runs.py` | keeps every legacy metric; DeepXDE history included |
| `tests/test_submit_runs.py` | new, 6 tests, including end to end into a temporary database |
| `tests/test_compare_plate_runs.py` | expects the fuller metrics |
| `docs/day12_plate_comparison.md` | how to store results |
| `Day 12/pavan.md` | corrected: the pull request wasn't merged on Day 12 |

## How to check

```powershell
python -m pytest
python -m scripts.compare_plate_runs --smoke --output $env:TEMP\smoke
python -m scripts.submit_runs $env:TEMP\smoke --dry-run --allow-smoke
```

The last command should print "valid (dry run, not sent)" three times.

## Open points

- The full comparison run (`--steps 6000`), then `submit_runs` to store it.
- A second integration pull request (Day 12–13 work into `main`) at the end of the week.
- The mentor note from Day 12 is still a draft. Ritika's Day 13 conductivity numbers would strengthen its material
  question.

## In my own words

_(Write this yourself: why a smoke run must never be stored as a result, and what you checked before merging the
pull request.)_

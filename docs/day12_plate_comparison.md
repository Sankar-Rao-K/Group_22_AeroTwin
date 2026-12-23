# Day 12: one command for the plate comparison

Pavan, 22 Dec 2026. `scripts/compare_plate_runs.py`

## Why

There are now three ways to train the partly heated plate, and two ways to score it.

**Training:**

- our loop with Ritika's original packing (`band`)
- our loop with her depth packing (`depth`)
- DeepXDE

**Scoring:**

- the Day 10 score on Babur's 2 mm grid (`legacy`)
- Babur's Day 12 score on the 0.5 mm grid, where the band ends sit on nodes (`aligned`)

Running these by hand with matching seeds and step counts is easy to get wrong, so one script now does all of it
and writes a single table.

Babur's Day 12 diagnostics are the reason to report both scores. A model that matched the 2 mm reference exactly
would still be up to 202 K off the aligned grid at the band ends. So I report the aligned **away-from-junction**
error as the headline, and the near-junction error next to it.

## Run it

```powershell
python -m scripts.compare_plate_runs --smoke                     # 30 steps each, a few seconds: checks everything runs
python -m scripts.compare_plate_runs --steps 6000 --seed 2026    # the real comparison
python -m scripts.compare_plate_runs --variants band,depth       # skip DeepXDE
```

Output in `results/day12/`:

- one JSON per variant, with the loss history
- `summary.json`
- `summary.md`, the table below

If Ritika's depth packing or Babur's aligned scoring aren't on the branch yet, that part is skipped and the table
says why.

## Results

| Variant | Steps | Seed | train s | legacy RMSE | legacy warmed RMSE | aligned away RMSE | aligned away max | aligned near-junction max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| _(paste `results/day12/summary.md` here after the full run)_ | | | | | | | | |

All errors are in kelvin. Smoke-run numbers are not results.

## What to look for

- **band vs depth:** does depth packing lower the aligned away-from-junction error, not just the audit share Ritika
  measured? If it does, it should become the default (her Day 13).
- **ours vs DeepXDE:** with the same network size, loss weights and seed, the two should land in the same range. A
  big gap would point at a difference in sampling or optimisation that we should understand before Week 3.
- **near-junction errors** will be large for everyone. They show where the problem is hardest, not which model is best.

## Day 13: storing the results

After the full run, the results can go into the API's database, where the dashboard's Runs view shows them:

```powershell
uvicorn api.main:app                                   # in another window
python -m scripts.submit_runs results/day12 --dry-run  # checks every record with the API's own validator
python -m scripts.submit_runs results/day12            # stores band, depth and deepxde
```

- The variant files now keep every legacy metric, including `mae_K`, `rel_l2_rise` and `case`, because the API
  requires them.
- DeepXDE's loss history starts at step 0, which the API rejects (steps start at 1), so that record is dropped.
- Smoke runs (fewer than 1000 steps) are refused unless `--allow-smoke` is given. That flag is for demos and tests
  only, so a 30-step check can't appear in the run list as a result.

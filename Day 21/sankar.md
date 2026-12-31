# Day 21 (Thu 31 Dec 2026): Shankar

**Role:** geometry, grids and visualisation
**Today:** tidy my branch, bring Days 12–21 into `main`, and time the training on my laptop

## Tidying my branch

- **`package-lock.json` at the top level** came in with yesterday's commit by mistake (npm run outside `dashboard/`).
  Removed.
- **The README status** now describes 31 Dec: what's on `main`, the Week 3 inverse work, the what-if reference, the
  new dashboard shell, and that training is still to do.
- **`dashboard/public/data/sensor_layout.json`** re-exported from Ritika's Day 20 layout. Only the date in its status
  text changed; the sensors are the same. Once her file is on the same branch, the test comparing the two passes.

## Integration into `main`

`integrate_day21.sh` builds `integration-day21`:

- `main`, plus Pavan's, Babur's and my branches, one merge commit each
- Ritika's branch only if she has merged her clean-up branch
- merged inside git without checking anything out, then checked: no stray top-level files, no copy folders, no file
  names that clash on Windows

I tested the result in a separate folder before opening the pull request, then merged it with **Create a merge
commit**.

_(Fill in: whether Ritika's branch was included, the pull request number, and the `python -m pytest` line from the
test folder.)_

## Timing the training

After the merge, on `main`, `python -m scripts.timing_run` trained the rod and the plate for 200 steps each, as a
stopwatch; those models mean nothing.

_(Fill in from your terminal: the device line and the ms/step and projected minutes for each problem. Then decide:
if 6000 steps of the plate take more than about 3 hours, use 3000 steps or a free GPU notebook, and write down which.)_

## Files

| File | What changed |
| --- | --- |
| `package-lock.json` (top level) | removed |
| `Readme.md` | status on 31 Dec |
| `dashboard/public/data/sensor_layout.json` | re-exported from Ritika's Day 20 layout |
| `Day 21/sankar.md` | this log |

`integrate_day21.sh` is a one-off tool and isn't committed.

## Next (Day 22)

- Dashboard phase 2:
  - a settings panel: Ritika's ranges, Babur's `POST /reference/simulate`
  - a PINN-vs-reference view
- Start the plate comparison. All three set-ups need Ritika's work on `main`; until then, `--variants band,deepxde`.

## In my own words

_(Write this yourself: why the integration is built in a separate branch and tested before the pull request.)_

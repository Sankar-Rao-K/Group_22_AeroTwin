# Day 14 (Thu 24 Dec 2026): Pavan

**Role:** team lead, governing equations and PINN
**Today:** end of Week 2: get my branch in step with `main`, set my Day 13 log straight, and write down exactly how
the training comparison should be run

## Syncing with main

Shankar merged pull request #2 into `main` today, so `main` holds everyone's Days 1–11.

My branch couldn't be synced on the website. One of my uploads had changed the top-level copy of `deepxde_plate.py`,
which `main` had moved into `src/pinn/`, and GitHub's editor can't resolve that kind of conflict. Shankar prepared a
branch, `pavan-sync`, that does it:

- deletes the stray top-level copy
- keeps my Day 12 version in `src/pinn/`

I checked it and merged it into my branch with a pull request. My branch's top level is clean now.

## My Day 13 log

It said I had merged pull request #2 and synced my branch on Day 13. Neither had happened, so I corrected it: both
happened on Day 14.

## Training runbook

`docs/training_runbook.md` lists, for the full plate comparison:

- the run command
- what to check before believing any number: loss parts, the away-from-band-ends error, the cold baseline at 56.3 K
- how to store the results with `submit_runs.py`
- what to report, and what not to commit

One run per variant is one sample, so it suggests a second seed before ranking the variants.

## Files

| File | What changed |
| --- | --- |
| `docs/training_runbook.md` | new |
| `Day 13/pavan.md` | corrected |
| `Day 14/pavan.md` | this log |

## Open points

- The full comparison run, following the runbook.
- The status note to the mentor (draft updated with Ritika's conductivity numbers, not committed) still needs sending.

## In my own words

_(Write this yourself: why a second seed matters before saying one variant is better, and what you checked in the
`pavan-sync` pull request before merging it.)_

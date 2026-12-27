# Day 14 (Thu 24 Dec 2026): Shankar

**Role:** geometry, grids and visualisation
**Today:** end of Week 2. A script for the mid-review demo, the README status, and a way for Pavan to sync his
branch.

_First committed on Fri 25 Dec (they didn't reach GitHub before midnight on the 24th); corrected on Sun 27 Dec._

## Mid-review demo script

`docs/mid_review_demo.md` is a ten-step script for showing the frontend, API and database working together:

- the API and its `/docs` page
- each of the four dashboard views
- the fallback when the API stops
- Babur's 14-check integration test
- the Runs view
- the test suite

Each step has the command, what appears on screen and what to say. It also covers:

- how to show a run in the table with smoke runs in a scratch database, labelled as meaningless
- what goes wrong most often (ports, the wrong folder)
- what not to claim

The README's status section now describes the end of Week 2.

## A clean sync for Pavan

Pavan's branch can't be synced on the website. One of his uploads changed a top-level copy of `deepxde_plate.py`
that `main` has moved into `src/pinn/`, and GitHub's conflict editor can't handle a file that one side changed and
the other deleted.

I prepared `sync_pavan.sh`. Once pull request #2 is merged, it:

- makes a branch `pavan-sync`: his branch with `main` merged in
- deletes the stray top-level copy
- keeps his Day 12 version in `src/pinn/` (the one with `return_model`)
- stops if anything else unexpected turns up

Pavan then merges `pavan-sync` into his own branch on GitHub, so the sync commit is his. On a fresh clone with #2
merged locally, his synced branch passes 225 tests and only the expected files are left at the top level.

## Files

| File | What changed |
| --- | --- |
| `docs/mid_review_demo.md` | new: the demo script |
| `Readme.md` | status at the end of Week 2 |
| `Day 14/sankar.md` | this log |

`sync_pavan.sh` is a one-off tool, not committed.

## Open points

- At the end of the day, pull request #2 (Days 1–11 of all four branches into `main`) was still open, as it had been
  since 22 Dec. The same Days 1–11 went into `main` on 27 Dec (Day 17), through a fresh pull request that
  replaced #2 (see `Day 17/sankar.md`).
- The next integration pull request (Days 12–14) once Babur's and Ritika's Day 12–13 work is on their branches.

## In my own words

_(Write this yourself: why the web editor couldn't fix Pavan's conflict, and which parts of the demo prove that the
frontend, API and database are connected.)_

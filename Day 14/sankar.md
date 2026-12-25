# Day 14 (Thu 24 Dec 2026): Shankar

**Role:** geometry, grids and visualisation
**Today:** end of Week 2. `main` finally gets everyone's work, Pavan gets a conflict-free way to sync, and the team
gets a script for the mid-review demo.

## Merging pull request #2

Pull request #2 (all four branches, Days 1–11, into `main`) had been open since 22 Dec, waiting for Pavan. The mid
review checks the whole project, and `main` still had only the first commit. As the repository owner, and after
telling Pavan, I merged it today with **Create a merge commit**. GitHub had reported it "Able to merge" since Day 12.

## A clean sync for Pavan

Pavan's branch can't be synced on the website. One of his uploads changed a top-level copy of `deepxde_plate.py`
that `main` has moved into `src/pinn/`, and GitHub's conflict editor can't handle a file that one side changed and
the other deleted.

`sync_pavan.sh` makes a branch `pavan-sync`: his branch with `main` merged in. It deletes the stray top-level copy and
keeps his Day 12 version in `src/pinn/` (the one with `return_model`). It stops if anything else unexpected turns up.
Pavan merges `pavan-sync` into his own branch on GitHub, so the sync commit is his.

Tested on a fresh clone: his synced branch passes 225 tests, and only the expected files are left at the top level.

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

## Files

| File | What changed |
| --- | --- |
| `docs/mid_review_demo.md` | new: the demo script |
| `Readme.md` | status at the end of Week 2 |
| `Day 14/sankar.md` | this log |

`sync_pavan.sh` is a one-off tool I ran from the Day 14 pack. It isn't committed.

## Open points

- The next integration pull request (Days 12–14 into `main`) once Babur's and Ritika's Day 12–13 work is on their
  branches.
- Pull request #1 (from Ritika's branch) is covered by #2 and should be closed.
- The full training runs, then storing them with `submit_runs.py`.

## In my own words

_(Write this yourself: why the web editor couldn't fix Pavan's conflict, and which parts of the demo prove that the
frontend, API and database are connected.)_

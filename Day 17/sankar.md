# Day 17 (Sun 27 Dec 2026): Shankar

**Role:** geometry, grids and visualisation
**Today:** give `main` its first full merge, get Pavan's branch synced, correct my logs, and get the project running
on my laptop.

## Why not pull request #2

Pull request #2 merges the `integration` branch, which held Days 1–11 of all four branches as tested on 22 Dec. Since
then, more has been pushed to `integration` directly:

- **On 25 Dec,** pull request #3 merged Ritika's `week3-sensors` branch into it.
- **On 27 Dec,** five more commits went straight onto it.

That added Ritika's `Day 01`–`Day 15` folders (copies of source files), her sensor code and data, a test workflow, an
inverse-k benchmark, and two stray files at the top level (`HOW_TO_COMMIT.md`, `test_conductivity.py`). It also
changed the README, removing the physics summary and the line saying training is still to do. None of it had been
through the Days 1–11 check.

Rather than undo her commits, I:

1. pushed a new branch, `days-1-11`, at the commit tested on 22 Dec (`19342a2`)
2. opened a fresh pull request from it into `main`, and merged it with **Create a merge commit**
3. closed #2 with a comment saying why

Ritika's work is untouched on `integration` and her own branches. It goes into a later integration once we have gone
through it together.

## Pavan's sync

I ran `sync_pavan.sh` again. I changed its safety check to look for the tested commit in `main` instead of the tip of
`integration`, which has moved on. It made `pavan-sync`: Pavan's branch with `main` merged in, the stray top-level
`deepxde_plate.py` removed and his Day 12 version kept in `src/pinn/`. Pavan merges it into his branch himself.

## My branch

- Merged `main` into `Sankar`.
- Corrected three files I had uploaded from the old Day 14 zip, which said #2 was merged on 24 or 25 Dec:
  `Readme.md`, `Day 14/sankar.md` and `Day 15/sankar.md`.

## Running it on my laptop

_(Fill this in from your own terminal: your Python version, the last line of `python -m pytest`, the `npm test`
result, and whether the dashboard and the API's `/docs` page opened. Write down any error you hit and how you fixed
it.)_

## Files

| File | What changed |
| --- | --- |
| `Readme.md` | date of the `main` merge corrected |
| `Day 14/sankar.md`, `Day 15/sankar.md` | corrected: #2 wasn't merged on those days |
| `Day 17/sankar.md` | this log |

## Open points

- Go through Ritika's work on `integration` with her: what goes into the next integration, and where. Her `Day NN`
  folders copy source files, so they would duplicate code in `main`.
- Babur's Day 12, 13 and 15 work is still not on GitHub.
- The next integration pull request (Days 12–15 of all four branches into `main`).

## In my own words

_(Write this yourself: why a fresh branch at the tested commit was safer than merging #2 as it stood.)_

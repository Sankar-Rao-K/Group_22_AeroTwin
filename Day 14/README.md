# Day 14 (Thu 24 Dec 2026): Ritika

**Role:** physical modelling, configuration, PINN point sets
**Today:** end of Week 2: get my Day 12 and Day 13 work onto my branch properly, and tidy what yesterday's uploads left
behind

## What went wrong, and the fix

My uploads on 24 Dec (19:17–19:44) didn't bring my Day 12 and Day 13 code onto GitHub:

- the guide file `HOW_TO_COMMIT.md` landed at the top of my branch
- `test_conductivity.py` landed at the top level without the module it tests

I moved the test files into `tests/` and then removed the two that referred to modules not yet on the branch, so the
tests would pass. The real fix is to upload the work itself:

1. Deleted `HOW_TO_COMMIT.md` from the top of my branch (it was a guide, not project code).
2. Brought `main` into my branch now that pull request #2 is merged, and closed my pull request #1, which #2 covers.
3. Uploaded my Day 12 work as one commit and my Day 13 work as another, dragging whole folders so the paths stay as
   they are. The logs describe the work as it was done; the commits are dated today.

After these, my branch passes 241 tests. The depth packing, the exact blade thickness bound, the audit script and the
conductivity table are all on it.

## Still to check

- On the SMC-045 PDF, which Table 5 column is "annealed" and which "annealed and aged". Our config's 11.4 W/(m·K)
  matches column 2.

## In my own words

_(Write this yourself: what you'll do differently with uploads, and what the Week 2 audit numbers showed about where
training points were going.)_

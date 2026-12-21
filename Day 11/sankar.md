# Day 11 (Mon 21 Dec 2026): Shankar

**Role:** geometry, grids and visualisation
**Today:** let the dashboard talk to Babur's API, and move through time with a slider

## Why

Until today the dashboard could only show one moment, 10 s, from a CSV file copied in by hand. That file was also
out of date: it came from the old test values (α = 4.88 × 10⁻⁶), not INCONEL 718. Babur's API can now give the rod
profile at any time from 0 to 10 s, so the dashboard should ask it. It still has to work when nobody has started the
API, for example in a quick demo.

## What I did

**Profile loader with a fallback** (`dashboard/src/profileSource.js`). `loadProfile()` first asks the API for
`/reference/rod/profile?t=…`. If the API doesn't answer within 1.5 s, answers with an error, or sends something that
isn't a proper profile, it quietly falls back to the static file. It never throws: the worst case is an empty
profile and a note in the legend. The API address defaults to `http://127.0.0.1:8000` and can be changed with
`VITE_API_URL`.

**Time slider.** A slider at the bottom right moves from 0 to 10 s in half-second steps. When the API is running,
each move fetches that moment's profile, and an earlier request still in flight is cancelled. When it isn't
running, the slider is greyed out and the dashboard shows the 10 s file. The legend says which source is in use.

**Up-to-date fallback file.** `public/data/profile_10s.csv` is now Babur's Day 7 regenerated profile, made with
Ritika's INCONEL config. `profile_metadata.json` records where it came from: his commit and the file's SHA-256, which
matches the one in his `data/metadata.json`. I only changed the line endings.

**Tests** (`src/profileSource.test.js`, 7 tests), with a fake `fetch` so no server is needed:

- the API answers → its profile is used, at the requested time
- the API is down, sends a broken profile, or answers 500 → the 10 s file is used (3 tests)
- the API hangs → the loader gives up after the timeout and uses the file
- the API and the file are both missing → an empty profile, no crash
- the shape check catches mismatched or non-numeric arrays

| With the API running (t = 2 s) | Without it (static 10 s file) |
| --- | --- |
| ![API](dashboard_day11_api.png) | ![file](dashboard_day11_fallback.png) |

**Branch clean-up, second try.** Yesterday's commit added my Day 10 files but missed the `git rm` step, so the 14
duplicate files from 17 Dec and `placeholder_box.stl` are still at the top of my branch. They go in this commit.

## Files

| File | What changed |
| --- | --- |
| `dashboard/src/profileSource.js`, `profileSource.test.js` | new: API first, file fallback; 7 tests |
| `dashboard/src/App.jsx`, `Legend.jsx`, `index.css` | time slider, source shown in the legend |
| `dashboard/public/data/profile_10s.csv`, `profile_metadata.json` | INCONEL profile from Babur's Day 7 run |
| `dashboard/package.json` | `npm test` runs all three test files |
| `.gitignore` | the team's combined version, the same file on all four branches (adds `*.pt`, `*.pth`, `results/*.db`) |
| 14 duplicate root files + `placeholder_box.stl` | deleted |

## How to check

```bash
python -m pytest
cd dashboard
npm test
npm run build
npm run dev
```

With Babur's API running (`uvicorn api.main:app` on his branch, or on `main` after the merge), the legend says "live
from the API" and the slider works. Stop it and reload: the legend says "static file" and shows 10 s. Expected: 29
Python tests and 14 JavaScript tests pass.

## Open points

- The colours still come from the 1D rod spread across the chord. A proper blade field needs the blade PINN, which
  is Week 3 work. The legend keeps saying "demo colouring".
- Babur's new plate map endpoint (`/reference/plate/field`) could give a 2D heatmap panel next.
- I need the API on `main` to demo this without switching branches. That depends on Pavan's merge.

## In my own words

_(Write this yourself: why the loader falls back instead of showing an error, and why the old CSV had to be replaced.)_

## Tomorrow (Day 12)

A small 2D heatmap of the partly heated plate from Babur's plate map endpoint, using the same 300–800 K colours and
the same time slider.

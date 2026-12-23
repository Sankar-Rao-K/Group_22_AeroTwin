# Day 13 (Wed 23 Dec 2026): Shankar

**Role:** geometry, grids and visualisation
**Today:** a fourth dashboard view, **Runs**, that shows the PINN training runs stored in the API's database

## Why

The mid review checks that the frontend, the API and the database work together. Until today the dashboard only read
reference data from the API; nothing it showed came from the database. Pavan can now store training results
(`scripts/submit_runs.py`), and Babur's API lists them with a summary of their errors. The Runs view puts them on
screen.

## What it does

- **Loader** (`dashboard/src/runsSource.js`) asks `GET /runs/pinn` for the newest runs.
  - With Babur's Day 13 API, each run arrives with a short summary, so one request is enough.
  - With the older API it fetches up to 10 runs one by one and reads the same numbers itself, so the view works
    either way.
  - Missing values become empty, never 0, so a run that didn't report an error doesn't look perfect.
  - Like the other loaders it gives up after 1.5 s and never crashes the page.
- **Table** (`dashboard/src/RunsPanel.jsx`). Each row shows:
  - id, time stored, case, variant (band, depth, DeepXDE), steps and seed
  - RMSE on the 2 mm grid, the aligned-grid RMSE away from the band ends, and the maximum error
  - a small bar chart for the chosen error

  You can filter by case and sort by any of the three errors.
- **Honest labels:**
  - Smoke runs are greyed out, tagged "smoke", and sorted after real runs, with a warning that their errors are
    meaningless.
  - The heading says the runs are unverified submissions, as the API labels them.
  - The empty and API-off states say what to do next.

| Three smoke runs in a scratch database | An empty database |
| --- | --- |
| ![runs](dashboard_day13_runs.png) | ![empty](dashboard_day13_runs_empty.png) |

The three runs in the left screenshot are 30-step smoke runs (band, depth, DeepXDE), stored in a scratch database
with `--allow-smoke` and deleted afterwards. They show that the whole path works:

training script → API → SQLite → API → dashboard

Their errors (about 200 K) mean nothing.

## Files

| File | What changed |
| --- | --- |
| `dashboard/src/runsSource.js`, `runsSource.test.js` | new: run loader with summary or per-run fallback, sorting, bar lengths; 9 tests |
| `dashboard/src/RunsPanel.jsx` | new: the Runs table, filter, sort, states |
| `dashboard/src/App.jsx`, `index.css` | fourth view; no time slider on it |
| `dashboard/package.json`, `dashboard/README.md` | new test file; Runs view described |
| `Day 13/sankar.md` + 2 screenshots | log |

## How to check

```powershell
cd dashboard
npm test
npm run build
npm run dev
```

In a second window, from the repo root, run `uvicorn api.main:app`, then open Runs.

Expected: 34 JavaScript tests pass and the build succeeds. With an empty database the view says "No runs stored yet".

## Open points

- Real runs appear once the full training comparison has been run and submitted.
- Showing a stored run's predicted plate next to the reference needs the predictions, which the API doesn't store
  (it keeps metrics only). That's a choice for the team: store predictions on a coarse grid, or keep the view to
  numbers.
- A second integration pull request (Day 12–13 work into `main`) at the end of the week.

## In my own words

_(Write this yourself: the path a training result takes from Pavan's script to this table, and why smoke runs are
greyed out.)_

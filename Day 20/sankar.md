# Day 20 (Wed 30 Dec 2026): Shankar

**Role:** geometry, grids and visualisation
**Today:** the plan to 4 Jan, and phase 1 of the dashboard upgrade: a proper app shell and an Overview page

## The plan

The project has to be complete by Mon 4 Jan. The team plan, `AeroTwin: plan to completion (30 Dec – 4 Jan)`, sets
out:

- what "done" means
- day by day, what each of us does and pushes
- the training commands, which I run on my laptop
- the brief items we report honestly: GPU, CFD comparison, constant properties

The mentor's requests from the review get their own slot in it.

## Dashboard phase 1

Until today the dashboard was one fixed-height viewer, with the four views behind a small button group and a long
explanation under it. Now:

- **App shell:**
  - a header with the project name and a **live API status** (green "API live" or amber "Static data"), checked
    against `GET /health` every 10 s
  - **side navigation** between the views
  - the page fills the screen, and a narrow window gets a top row of tabs instead
- **Overview page (new, the landing page):**
  - what the project is
  - the set-up, live from `GET /reference/config` when the API runs: material, k, ρ, c<sub>p</sub>, α, heating,
    plate, blade, and √(αt) ≈ 5.7 mm
  - an honest status list, which says the full training runs haven't been done
  - a diagram of how the parts connect
  - the team
- **Every view gets a page head:** a title and one-line description, the time slider moved up beside it, and the
  long explanation under "About this view".
- **One theme:** the Runs table and the plate panel now use the same dark theme as the rest.

The views themselves (blade, training points, plate, runs) work as before. Without the API, the Overview shows the
values from a copy of `config/material_config.json`, and `overview.test.js` fails if that copy and the config ever
disagree.

![Overview, API live](dashboard_day20_overview.png)

![Plate view in the new shell](dashboard_day20_plate.png)

## Tests

- `apiStatus.test.js`: 4 tests. Healthy, unhealthy, refused, too slow.
- `overview.test.js`: 4 tests. The copy matches the config; α and the diffusion length; a partial config gives no
  numbers; the status list says training hasn't been run.

That makes 47 dashboard tests in all; the build works. The 217 Python tests are unchanged (1 skipped).

## Files

| File | What changed |
| --- | --- |
| `dashboard/src/Shell.jsx`, `Overview.jsx`, `apiStatus.js`, `overview.js` and the two test files | new |
| `dashboard/src/App.jsx` | the views inside the shell |
| `dashboard/src/index.css` | shell, cards, theme |
| `dashboard/package.json` | runs the new tests |
| `Day 20/sankar.md` + 3 screenshots | this log |

## Next (Day 21)

- Integration pull request #6: Days 12–20 of all four into `main`.
- Phase 2 of the dashboard: the settings panel, once Babur's override endpoint exists, and the PINN-vs-reference
  view.
- The 200-step timing run, to see how long the full training will take on my laptop.

## In my own words

_(Write this yourself: why the Overview reads the set-up from the API, and what the status pill checks.)_

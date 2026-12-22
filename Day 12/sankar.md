# Day 12 (Tue 22 Dec 2026): Shankar

**Role:** geometry, grids and visualisation
**Today:** put everyone's work on `main` through a pull request, then add a 2D plate heatmap to the dashboard

## Part 1: getting `main` up to date

`main` still had only the first commit from 10 Dec. Every branch had moved on, and web uploads had left copies of
files at the top level of some branches. Before the mid review, the whole project needs to sit on `main`.

I built an `integration` branch from `main` and merged all four branches into it at fixed commits:

| Branch | Commit |
| --- | --- |
| Pavan | `b33c3f4` |
| mine | `546753e` |
| Babur | `2479074` |
| Ritika | `03683f7` |

Fixing the commits means the result doesn't change if someone pushes while I'm working.

**Line-ending rule first.** I added a `.gitattributes` that stores text files with LF line endings. Without it, files
uploaded from Windows conflict with the same files from Linux even when nothing else changed. CSV files are excluded,
so Babur's data files keep their exact bytes and his SHA-256 checks still pass.

**Conflicts, and what I kept:**

- **Babur's merge:** `.gitignore` (kept the shared version), `api/README.md`, `evaluation.py` and `problems.py`. I
  took Babur's version of the last three. His `problems.py` is Ritika's Day 10 file plus his two fixes from Day 8.
- **Ritika's merge:** `.gitignore` and `problems.py`, the same choices again.
- **Pavan's `README.md`:** it clashes with `Readme.md` on Windows (same name, different case), so I dropped it. Its
  content is already in `Day 9/README.md`.

**Tidy-up commit:**

- removed 34 top-level duplicates (each has a copy in its proper folder)
- moved stray files into `src/`, `tests/`, `scripts/`, `docs/` and `notebooks/`
- added a project `Readme.md`
- included the corrected copies of three of Pavan's logs

A fresh clone of the branch passes 213 Python tests and 14 JavaScript tests, and the dashboard builds. I opened the
pull request with these details for Pavan to review (`PR_DESCRIPTION.md`).

Then I brought the result into my own branch. This also removes the duplicate files I had failed to delete on Days
10 and 11.

## Part 2: plate heatmap

Babur's API can now send the temperature map of the 0.1 × 0.05 m plate at any time
(`/reference/plate/field`). The dashboard has a third view for it, **Plate (2D)**.

- **Loader** (`dashboard/src/plateSource.js`). It works like the rod loader from Day 11: ask the API first, give up
  after 1.5 s, and otherwise fall back to a static file. The static file only holds partial heating on the 2 mm grid
  at 10 s. The API sends the map as rows of y, each with all the x values. The loader checks that shape and flattens
  it into one array.
- **Shared timeout code.** The timeout-and-cancel logic is now one function, `fetchJsonWithTimeout`, used by both
  loaders.
- **Heatmap** (`dashboard/src/PlateHeatmap.jsx`). It draws one canvas pixel per grid node and scales the canvas up
  without smoothing, so you see the real grid cells rather than a blurred picture.
  - The top row of pixels is the top of the plate, so the picture isn't upside down. A test checks this.
  - An orange mark on the left edge shows the heated part. For partial heating that's 15–35 mm, read from the
    config.
  - Hover over the plate to read the temperature at the nearest node.
  - Buttons switch between partial and full-edge heating, and between Babur's 2 mm grid and his aligned grid. The
    aligned grid puts the band ends on nodes; he still marks it as under review, and the legend says so.
- **The time slider** from Day 11 also drives the plate.
- **Static file** (`scripts/export_plate_field.py`). It writes `public/data/plate_partial_10s.json` using the same
  code the API uses. One test checks that it matches the API field, and another checks that the file in the repo is
  still up to date with the config.

The map is mostly dark, and that's the physics, not a bug. INCONEL conducts heat slowly. After 10 s, the nodes more
than 1 K above 300 K reach 24 mm into the plate, which is about a fifth of the nodes. The rest of the plate hasn't
warmed yet.

| API running, t = 2 s, 2 mm grid | Aligned grid (1 mm, band ends on nodes) | No API: static 10 s file |
| --- | --- | --- |
| ![api](dashboard_day12_plate_api.png) | ![aligned](dashboard_day12_plate_aligned.png) | ![file](dashboard_day12_plate_fallback.png) |

## Files

| File | What changed |
| --- | --- |
| `dashboard/src/plateSource.js`, `plateSource.test.js` | new: plate loader with fallback, pixels, hover readout; 11 tests |
| `dashboard/src/PlateHeatmap.jsx` | new: the heatmap panel |
| `dashboard/src/App.jsx`, `index.css` | third view, slider shared with the plate |
| `dashboard/src/profileSource.js` | timeout code moved into `fetchJsonWithTimeout` |
| `dashboard/public/data/plate_partial_10s.json` | static fallback (10 kB) |
| `scripts/export_plate_field.py`, `tests/test_export_plate_field.py` | makes the static file; 2 tests |
| `dashboard/package.json`, `dashboard/README.md`, `Readme.md` | new test file in `npm test`; plate view described |

## How to check

```powershell
python -m pytest
cd dashboard
npm test
npm run build
npm run dev
```

In a second terminal, from the repository root, start the API with `uvicorn api.main:app`. Then open Plate (2D) and
move the slider. Stop the API and reload: the legend should say "static file".

Expected: 215 Python tests and 25 JavaScript tests pass.

## Open points

- The plate view shows the reference only. Once Pavan's comparison run has a trained plate model, its prediction
  and its error could go next to the reference, on the same colour scale.
- Pavan needs to review and merge the pull request.
- The blade view still uses the 1D demo colouring. The blade PINN is Week 3.

## In my own words

_(Write this yourself: what the merge conflicts were and why you kept each version, and why the plate map is mostly
cold after 10 s.)_

## Tomorrow (Day 13)

Show a trained plate model next to the reference in the plate view, with the difference map, once Pavan's comparison
run has a checkpoint.

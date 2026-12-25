# Day 15 (Fri 25 Dec 2026): Shankar

**Role:** geometry, grids and visualisation
**Today:** get `main` up to date and Pavan's branch synced, commit yesterday's files, then start Week 3 in the
dashboard: show where the mock sensors sit on the plate.

## Merging pull request #2

Pull request #2 (all four branches, Days 1–11, into `main`) had been open since 22 Dec. GitHub had reported it "Able
to merge" since Day 12, the review looks at `main`, and the rest of the day depended on it. As the repository owner,
and after telling Pavan, I merged it with **Create a merge commit**.

## Pavan's sync

I ran `sync_pavan.sh` (written on Day 14). It made `pavan-sync`, his branch with `main` merged in and the
stray top-level `deepxde_plate.py` removed, and pushed it for him to merge.

My Day 14 files (the demo script and the README status) went in as a separate commit before today's.

## Sensors on the plate view

Week 3 tests whether the PINN can estimate α from a few noisy temperature readings. Ritika has proposed where the
mock sensors go (`config/sensor_layout.json`). The Plate view now shows them:

- **Cyan dots with labels** at each sensor position, drawn over Babur's reference field.
- **A list in the legend:** each sensor's position and the reference temperature there at the time on the slider. On
  the 2 mm grid, most sensors sit between nodes, so the value is interpolated from the four nodes around it (exact at
  a node).
- **A tick box** to hide the dots.

The sensors are synthetic, and the footer says so.

How the pieces fit:

- **`dashboard/src/sensors.js`:** reads the layout, refusing repeated or empty names and missing positions. It works
  out where each dot goes and the value at each sensor.
- **`scripts/export_sensor_layout.py`:** copies Ritika's config into `dashboard/public/data/sensor_layout.json`, with
  a note saying where it came from, so the view works without the API.
  - The copy in this commit was exported from her Day 15 layout.
  - `tests/test_export_sensor_layout.py` fails if the copy and the config ever disagree, once the config is on the
    same branch.
- **Tests:** 5 new JavaScript tests (39 in all) and 3 Python tests. One of the Python tests is skipped until Ritika's
  config reaches my branch.

![Plate view with the mock sensors](dashboard_day15_sensors.png)

At 10 s on the 2 mm grid, S1 (2 mm from the heated edge) reads 693.1 K and S4 (15 mm in) 325.7 K. These are values
from the reference field shown, not measurements and not PINN results. They change with the grid: Babur's finer grid
gives slightly different numbers at the same points.

## Files

| File | What changed |
| --- | --- |
| `dashboard/src/sensors.js`, `sensors.test.js` | new |
| `dashboard/src/PlateHeatmap.jsx` | sensor dots and list |
| `dashboard/src/App.jsx` | loads the layout for the plate view; footer |
| `dashboard/src/index.css` | sensor styles |
| `dashboard/package.json` | runs the new tests |
| `dashboard/public/data/sensor_layout.json` | exported layout |
| `dashboard/README.md` | the new data file |
| `scripts/export_sensor_layout.py`, `tests/test_export_sensor_layout.py` | new |
| `Day 15/sankar.md` + 2 screenshots | this log |

## Open points

- **Integration pull request #3** (Days 12–15 of all four branches into `main`) once everyone has pushed today's work.
- **Readings against the PINN in the plate view**, once there are inverse runs.
- **The Plate view's pixels and the dots use slightly different mappings** (pixel edges against node positions),
  which puts a dot up to half a pixel off the node it sits on. That's visible only on the 2 mm grid.

## In my own words

_(Write this yourself: why a sensor at 5 mm needs interpolation on the 2 mm grid, and why the dashboard keeps its own
copy of the layout.)_

# Mid-review demo: frontend, API and database together

Shankar, 24 Dec 2026. A step-by-step script for showing AeroTwin in about ten minutes. Run it from a branch that has
everyone's Week 2 work: after the next integration pull request, that is `main`. Every expected number below comes
from a run of the same commands on 23–24 Dec.

## Before the review (once)

```powershell
pip install -r requirements.txt
cd dashboard; npm install; cd ..
python -m pytest            # everything green
```

Use two terminal windows, both in the repository folder.

## The demo

| # | Do | Show | What to say |
| --- | --- | --- | --- |
| 1 | Window 1: `uvicorn api.main:app` | `Application startup complete` | The backend: FastAPI serving the finite-difference reference and the run database (SQLite). |
| 2 | Browser: http://127.0.0.1:8000/docs | the endpoint list | Every endpoint can be tried here; `/runs/pinn` is the database. |
| 3 | Window 2: `cd dashboard; npm run dev`, then open http://localhost:5173 | the 3D blade | The frontend: React and Three.js. The blade is the NACA 0012 mesh, 3362 vertices and 6720 triangles. |
| 4 | **Temperature demo**, move the slider | colours change; the legend says "live from the API" | Each slider move is a request to `/reference/rod/profile?t=…`. This colouring is a demo from the 1D rod, not a blade simulation. |
| 5 | **Training points** | coloured dots | One batch of the PINN's blade training points: inside, heated strip, insulated surface, root and tip caps. |
| 6 | **Plate (2D)**, t = 2 s, hover near the band | heatmap and a readout | The partly heated plate from `/reference/plate/field`. Switch to "Aligned": the band ends sit on grid nodes. |
| 7 | Stop the API (Ctrl+C in window 1), reload the page | the legend says "static file" | The page still works without the backend: after 1.5 s it falls back to saved data. Start the API again. |
| 8 | Window 1: `python -m scripts.check_api_integration` | `14/14 checks passed` | Every endpoint, storing a run, reading it back, the case filter, error codes and CORS, against a temporary database. |
| 9 | **Runs** view | the run table, or "No runs stored yet" | Training results arrive here through `POST /runs/pinn` (Pavan's `scripts/submit_runs.py`). Until the full training runs are done, the honest state is an empty table. |
| 10 | Window 1: `python -m pytest` | all tests pass | About 266 Python tests with everyone's Week 2 work, plus 34 dashboard tests (`npm test`). |

## If the reviewer asks to see a run in the table

Show the path with smoke runs in a **scratch** database, and say clearly that their numbers mean nothing:

```powershell
$env:AEROTWIN_DB = "$env:TEMP\demo.db"; uvicorn api.main:app       # window 1: API on a scratch database
python -m scripts.compare_plate_runs --smoke --output $env:TEMP\smoke  # window 2: 30 steps each, a few seconds
python -m scripts.submit_runs $env:TEMP\smoke --allow-smoke
```

The Runs view then shows three rows, greyed out and tagged "smoke". Afterwards, delete `demo.db` and close the window
so `AEROTWIN_DB` is forgotten.

## If something goes wrong

- **The dashboard always says "static file".** Is the API running, on port 8000? Is the dashboard on port 5173? The
  API only accepts requests from 5173 (CORS).
- **`No module named src`.** Run Python commands from the repository's top folder.
- **`npm run dev` picks port 5174.** Something is already on 5173. Close it and start again.

## What not to claim

- No PINN accuracy numbers yet: the full training runs haven't been done.
- The blade colours in the temperature demo come from the 1D rod. They are not a blade simulation.
- Stored runs are what the training script reported; the API labels them unverified.

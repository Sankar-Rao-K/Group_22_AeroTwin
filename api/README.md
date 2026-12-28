# AeroTwin reference and run registry API (Babur)

This is a local research prototype. The numerical endpoints return 1D/2D finite-difference references, not a 3D blade field or trained PINN result. The registry stores reported PINN results but cannot independently establish that training occurred.

## Start from repository root

```bash
python -m pip install -r api/requirements.txt
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs for interactive OpenAPI documentation.

| Endpoint | Purpose |
| --- | --- |
| GET /health | Liveness (not deployment certification) |
| GET /reference/config | Shared configuration and diffusivity |
| GET /reference/rod/profile?t=2 | x_m, temperature_K, time_s for the dashboard |
| GET /reference/plate/field?t=10&case=partial | x_m, y_m and temperature_K[y][x] |
| POST /runs/pinn | Store Pavan's metrics/history JSON |
| GET /runs/pinn | List IDs and compact metrics summaries, latest first |
| GET /runs/pinn/{id} | Retrieve the stored result |

For reference queries, omitting t returns the configured final time; an out-of-range time returns HTTP 422. Off-grid time uses linear interpolation between adjacent solver levels. The response identifies the finite-difference source and interpolation bracket, uses metres, seconds and kelvin, includes a configuration hash, and explicitly marks it as not a blade solution. It uses the same Day 7 grids and solver rather than outdated CSVs.

The default SQLite file is `results/aerotwin.db` (created only when run records are accessed). Override with `AEROTWIN_DB`. Metrics with nonfinite or negative core errors and histories with invalid order/loss are rejected. The registry does not upload checkpoints or mark records as verified. Dashboard requests from the local Vite origin are allowed (localhost:5173, 127.0.0.1:5173).

After Pavan has actually produced and reviewed a result file, send it:
```bash
curl -X POST http://127.0.0.1:8000/runs/pinn -H 'Content-Type: application/json' --data-binary @results/day10/day10_plate.json
```

The expected structure is the team's `{"metrics": {...}, "history": [...]}` format. Do not use a mock training history as a real model result. Keep the database and checkpoints out of Git. There is no authentication, rate limiting or production deployment hardening; bind to loopback for the local demo.

Tests:
```bash
python -m unittest discover -s tests -p 'test_reference_api.py' -v
```


## Day 13: dashboard run listing

`GET /runs/pinn?case=plate_partial_2d&limit=20` filters before limiting; omit
`case` to list all cases. Supported values: `rod_1d`, `rod_1d_day9`,
`plate_partial_2d`, `plate_default_2d`. Invalid cases and limits return 422.
Each record contains `id`, `created_at`, `case`, `provenance` and a
`summary` with `variant`, `status`, `seed`, `adam_steps`, `rmse_K`,
`mae_K`, `max_abs_K`, `warmed_rmse_K`, `aligned_away_rmse_K` and
`aligned_near_max_abs_K`. Missing optional fields are null. Aligned fields
are extracted from the submitted `metrics.aligned` object. The full
metrics/history remain available at `GET /runs/pinn/{id}`. Summaries are
unverified submissions, not evidence of model accuracy.

Run the isolated end-to-end fixture check from the repository root:
```bash
python -m scripts.check_api_integration
python -m unittest discover -s tests -p test_run_listing.py -v
```

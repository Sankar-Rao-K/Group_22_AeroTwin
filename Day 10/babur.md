# Day 10 — Babur Reyan: reference API and run database

## Objective
Supply the dashboard's rod profile endpoint and the plate field endpoint, and store reported PINN run metadata from the team's training scripts. This bridges Week 1 solver data with Week 2 training and visualization. Day 10 API scope is based on Pavan's plate-training note (/runs/pinn) and Sankar's dashboard API contract (/reference/rod/profile and /reference/plate/field).

## Work completed
- FastAPI health/config and numerical reference routes, returning consistent physical units and source labels.
- Cached 1D and 2D solutions, interpolation at requested times, partial or full-edge plate cases.
- Persistent SQLite run registry using Python's built-in sqlite3; no additional database server required.
- Validation for submitted metrics/history, explicit unverified provenance, local dashboard CORS, and ignored database artifacts.
- API smoke evidence from a local test client; no fake trained-model results stored.

## How to check
```bash
python -m pip install -r api/requirements.txt
python -m unittest discover -s tests -p 'test_reference_api.py' -v
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000/docs. See `api/README.md` for endpoint details and run submission format.

Eight new API tests passed, including numerical agreement, intermediate-time interpolation, partial and full plate fields, invalid parameter rejection, record persistence/reopening, run validation and CORS. The local smoke result is in `api_smoke.json`. PyTorch and DeepXDE are not installed in this execution environment; pytest was also unavailable. The new tests use unittest and can additionally be discovered by pytest when installed. No production backend or trained PINN is claimed.

## In my own words
_(Explain how a dashboard can use a numerical profile at arbitrary times, and why submitting metrics is not a model validation.)_

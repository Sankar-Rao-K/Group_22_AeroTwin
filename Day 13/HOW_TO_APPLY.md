# Day 13 — Reproduce

```bash
python -m scripts.check_api_integration
python -m unittest discover -s tests -p test_run_listing.py -v
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Open the API documentation at http://127.0.0.1:8000/docs.
Use `GET /runs/pinn?case=plate_partial_2d&limit=20` for one case.
The integration check uses a temporary database and does not populate the
actual run registry with fake training records.

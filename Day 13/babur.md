# Day 13 — Run registry and API integration

Prepared on 28 December 2026 from the Day 13 instructions (originally scheduled
23 December).

The SQLite run list now returns a compact metrics summary, including optional
aligned-grid scores. The dashboard can filter by case in a single API call;
the full metrics and training history remain available by ID. Filtering is
performed before the limit. The API continues to label records as unverified
user submissions, and missing optional scores are null rather than invented.

The isolated API integration diagnostic passed **14 of 14** checks. It includes
the reference endpoints, CORS, configuration fingerprint, synthetic PINN
submission, summary, filter, detail, persistence and invalid inputs. Four
new run-list tests passed. This tests the HTTP/API/database path with a test
client; it is not a browser end-to-end or real-model training test.

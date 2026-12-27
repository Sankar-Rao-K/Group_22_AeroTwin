# Day 6 — Babur Reyan

Exploratory data analysis of the numerical reference fields (Week 1).

[Notebook](../notebooks/eda_reference.ipynb) · [Day 6 report](../docs/daily/2026-12-15/babur_day6.md) · [Updated data contract](../docs/data_contract.md)

- Distribution, exact and near-initial-temperature counts.
- Temperature histories at x=2, 10 and 20 mm.
- 1%-rise heat front versus square root of time.
- Partial-edge plate maps at 1, 2, 5 and 10 s.
- Reproducible JSON and three figures per run: [shared configuration](../docs/daily/2026-12-15/day6/shared/eda_summary.json) and [historical fixture](../docs/daily/2026-12-15/day6/fixture/eda_summary.json).

Run from the repository root:

```sh
python3 -m pip install numpy scipy matplotlib pytest nbconvert ipykernel
python3 -m pytest tests
AEROTWIN_EDA_MODE=fixture python3 -m nbconvert --to notebook --execute --output-dir /tmp --output eda_reference_fixture.ipynb notebooks/eda_reference.ipynb
```

The notebook's stored outputs are from a temporary shared-config integration copy. The fixture mode runs without the unmerged team dependencies. No other contributor's code was changed; no full NPZ data are committed. Review the daily report and complete the personal explanation/teammate feedback before submitting.

# Contributing

## Branches
* `main` holds merged, working code. Only the team lead (Pavan) merges, through pull requests.
* Each member works on their own branch (`pavan`, `ritika`, `babur`, `shankar`); individual commit activity is checked per branch.

## Every day
```bash
git checkout <your-name> && git pull origin main
python -m pytest                       # and for the dashboard: npm run lint && npm run build
git add <files> && git commit -m "<area>: <what changed>"
git push origin <your-name>
```
* Commit real work every day (code, tests, docs, config). Add `docs/daily/YYYY-MM-DD/<name>.md`.
* Never commit `.venv/`, `node_modules/`, `data/*.npz` or the database. Trained models in `models/` are small (~100 KB) and may be committed.
* Never commit company documents.

## Code rules
* SI units; input order (x, y, z, t); arrays (t, y, x) with x fastest (`docs/conventions.md`).
* All numbers come from `config/`; change them only through a reviewed pull request.
* Every new module gets tests in `tests/`.

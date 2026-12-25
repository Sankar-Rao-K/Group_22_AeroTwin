# AeroTwin Day 12 (Tue 22 Dec 2026): Ritika

**Today:**

1. Depth-focused training points for the blade too.
2. Replace the 0.501 blade envelope with the exact NACA maximum.
3. Rename your audit script so it doesn't clash with Babur's.
4. Add the Week 1 files and logs that never reached GitHub.

**Branch:** `Ritika.B`

## Sync with `main` first

Shankar is putting all four branches on `main` today through a pull request, and Pavan merges it. Your Day 10
`problems.py` is in it, with Babur's two fixes added. Your three loose top-level files are also moved:

- `audit_day9_points.py` → `scripts/`
- `sensitivity_alpha.ipynb` → `notebooks/`
- the empty `__init__.py` is removed

**After Pavan has merged it**, on GitHub:

1. Go to **Pull requests → New pull request**.
2. Set **base: Ritika.B ← compare: main**.
3. Click **Create pull request**, then **Merge pull request**, and confirm.

Check: the top of your branch now shows folders (`config`, `docs`, `scripts`, `src`, `tests`, …) and only a few
files such as `Readme.md` and `pytest.ini`.

## What's in this zip

Everything goes into folders that already exist after the sync.

```
AeroTwin_Day12_Ritika/
├── HOW_TO_COMMIT.md      ← this file
└── repo/
    ├── src/pinn/problems.py          (blade focus option, exact max_half_thickness, keeps Babur's two fixes)
    ├── scripts/audit_collocation.py  (your collocation audit; new name)
    ├── tests/test_focus.py, test_problems.py, test_derived.py
    └── docs/
        ├── collocation.md, collocation_audit.json, collocation_compare.json
        ├── material_properties.md, blade_profile.png   (Week 1 files that never landed)
        └── Day 4, Day 5, Day 10, Day 11, Day 12 - Ritika.md
```

## Before you commit (Infotact requires original work)

1. Get your synced branch on your computer (**Code → Download ZIP** on your branch, then unzip).
2. Copy the contents of `repo/` into it, replacing files.
3. Run:

   ```powershell
   python -m pytest
   python -m scripts.audit_collocation --compare --count 3000 --seed 2026
   ```

   Expect **235 passed**. The comparison should print these six numbers:

   | Case | band | depth |
   | --- | --- | --- |
   | rod | 23.9% | 50.0% |
   | plate | 15.3% | 45.3% |
   | blade | 66.2% | 74.8% |

4. Read your logs line by line. Change anything that isn't true for you, and write "In my own words".

## Upload (GitHub website)

1. Open your branch `Ritika.B` and choose **Add file → Upload files**.
2. Open the zip's `repo` folder in File Explorer. Select the **four folders** `docs`, `scripts`, `src`, `tests`
   **together** and drag them onto the upload box. Dragging folders keeps the paths. Don't drag single files.
3. The list should show paths such as:
   - `src/pinn/problems.py`
   - `scripts/audit_collocation.py`
   - `docs/Day 12 - Ritika.md`

   There should be 15 files.
4. Commit message: `Day 12: blade depth focus, exact blade thickness bound, audit script renamed; Week 1 docs and logs`
5. Choose **Commit directly to the Ritika.B branch** and click **Commit changes**.
6. Check: nothing new at the top level, and `src/pinn/problems.py` shows today's commit.

# Day 3 (Sat 12 Dec 2026): Ritika

**Role:** physical modelling, domain and configuration
**Today:** sourced material values, derived quantities, and the folder structure fixed on my branch

## What I did

**Material values.** I chose INCONEL alloy 718 and took k, ρ and cp from the Special Metals technical bulletin
(SMC-045). The values are 11.4 W/(m·K), 8190 kg/m³ and 435 J/(kg·K), all at 21 °C. They are in
`config/material_config.json` with the source and temperature, and the status is now `"sourced"`. The checker
rejects a "sourced" config with an empty source field.

**Derived quantities.** `src/physics/derived.py` works out α and what it means for our 10 s run:

| Quantity | Value |
| --- | --- |
| α | 3.20 × 10⁻⁶ m²/s, 34 % lower than the placeholder |
| √(α·t) | 5.7 mm |
| depth of a 1 % rise | 20.6 mm |
| Fourier number, rod | 0.0032 |
| time for heat to cross the 0.1 m rod | about 3,100 s |

Running `python -m src.physics.derived` prints them.

`docs/material_properties.md` compares the old and new values, including the new stability limits for Babur:
0.625, 0.313 and 0.208 s at 2 mm spacing.

**Folder structure.** My Day 2 upload put every file at the top of the branch, and `src/physics/config.py` was
missing, so the tests couldn't run. This commit puts everything back in its folder and removes the misplaced
copies at the top.

## Files

| File | Purpose |
| --- | --- |
| `config/material_config.json` | sourced INCONEL 718 values, boundary types, open temperature question |
| `src/physics/config.py` | loader and checks (restored; now also checks the source field) |
| `src/physics/derived.py` | α, diffusion length, heated depth, Fourier number, crossing time, heating ramp |
| `tests/test_config.py`, `tests/test_derived.py` | tests for both |
| `docs/material_properties.md` | values, sources, what changed, the open decision |
| `docs/domain_and_units.md`, `docs/material_candidates.md` | moved into `docs/` |

## How to check

```bash
python -m pytest tests
python -m src.physics.derived
```

Expected: 21 passed, then the table of derived values.

## Open points

- **Which temperature?** The values are for 21 °C, but our run spans 300–800 K, and k and cp rise with temperature.
  Pavan and Babur need to agree on one of three options before this is merged: keep these values, take mid-range
  values from the same bulletin, or make k depend on T. The details are in `docs/material_properties.md`.
- **Blade spec tomorrow.** `config/blade_spec.json` needs a size from the mentor or a cited source.

## In my own words

_(Write this yourself: why α going down by a third means heat reaches less far in 10 s, and which temperature
option you would pick.)_

## Tomorrow (Day 4)

Blade geometry spec and the NACA profile function, handed to Shankar for the mesh.

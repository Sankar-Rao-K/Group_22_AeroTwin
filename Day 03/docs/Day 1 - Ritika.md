# Domain and configuration requirements

**Ritika** · Physical modelling: domain and configuration · Day 1 "Understand" · Thursday 10 December 2026 · Infotact Solutions, AeroTwin project (PINNs)

**What Day 1 was about.** I wanted to pin down the physical domain we are simulating and list every configuration value that the other three members rely on. That way, nobody ends up building on a number that is only a placeholder.

## 1. What the current configuration says

These values come from `mathematical_modelling/shared/material_config.json` on Babur's branch. The file is marked `"status": "provisional"`, and the shared README says the values are only illustrative. They are not verified turbine specifications.

| Parameter | Value in repo | Unit | Status |
|---|---|---|---|
| Thermal conductivity k | 20 | W/(m·K) | Provisional, no source |
| Density ρ | 8200 | kg/m³ | Provisional, no source |
| Specific heat cp | 500 | J/(kg·K) | Provisional, no source |
| Length L (x direction) | 0.1 | m | Illustrative rod/plate size |
| Width W (y direction) | 0.05 | m | Illustrative |
| Initial temperature | 300 | K | Assumed |
| Hot boundary (x = 0) | 800 | K | Assumed, ramps linearly |
| Heating ramp | 1 | s | Assumed |
| Cold boundary (x = L) | 300 | K | Must equal initial value (solver rule) |
| Top and bottom edges | insulated | — | Only option the solver accepts |
| Duration | 10 | s | From the project brief (10-second window) |

## 2. What these numbers mean (computed from the repo)

| Quantity | Value | Meaning |
|---|---|---|
| α = k/(ρ·cp) | 4.8780e-06 m²/s | How quickly heat spreads |
| Diffusion length √(α·t) at 10 s | 7.0 mm | Roughly how deep heat gets in 10 s |
| Time to cross the whole rod L²/α | 2050 s (about 34 min) | Much longer than our 10 s window |
| Fourier number α·t/L² at 10 s | 0.0049 | Very small: only the hot end changes |
| Last point above 301 K at 10 s | x = 28 mm | From Babur's solver output |
| T at x = 2, 10, 20 mm at 10 s | 718 K, 449 K, 319.0 K | Sharp drop within 20 mm |
| Time when x = 10 mm passes 301 K | 1.4 s | Heat takes a while to arrive |

![Temperature along the rod](figure1.png)

*Figure 1. Temperature along the rod at 0, 1, 2, 5 and 10 s, from Babur's solver. Only the first few centimetres ever change.*

**What this tells us.** In 10 seconds, heat only gets about 7 mm into the rod, and most of it stays at 300 K. That is fine for a first demo, but it has two consequences. Sensors need to be close to the hot edge to pick up anything, and the way the hot boundary behaves controls almost the entire result. This makes the boundary conditions the most important thing to define carefully.

![Temperature history at four positions](figure2.png)

*Figure 2. Temperature over time at four positions. Points deeper in the rod respond later and much less.*

## 3. Constraints built into the solver

Babur's `validate_config()` only accepts a configuration if all of these are true:

- every value is a finite positive number
- both the top and bottom boundaries are "insulated"
- the cold boundary temperature equals the initial temperature
- the hot boundary is not colder than the initial temperature

If anyone wants to propose a convective boundary or a different cold temperature, Babur needs to hear about it first, because the solver code would have to change.

## 4. Requirements checklist

| Item to collect | Why we need it | Used by | Status |
|---|---|---|---|
| Source and citation for k, ρ, cp (and the temperature range they apply to) | These properties change with temperature. Our model treats them as constants, so we have to say which temperature they represent. | Babur (solver), Pavan (α in the PDE) | To do |
| Realistic blade dimensions (length, thickness) and a licence-free CAD or airfoil source | The rod and plate are only stand-ins. The 3D viewer and meshing need real geometry. | Shankar, Babur | To do |
| Boundary condition definition (hot gas side, cooled side, convection coefficient if used) | Right now it is a fixed 800 K ramp. Real blades are heated and cooled by convection. | Babur, Pavan | Ask mentor |
| Maximum temperature and time window that make physical sense | Sets the colour scale on the dashboard and the sensor ranges. | Shankar, Pavan | To do |
| Unit and symbol sheet (SI only) | Stops us mixing up mm and m, or °C and K. | All | Draft in data_contract.md |
| Sign-off on the shared config pull request | The README says Ritika owns the physical assumptions and Babur owns resolution. | All | Day 3 |

## 5. Questions for the mentor

- Is a heat-conduction model enough, or do you also expect fluid flow and thermal stress? (The weekly plan only builds the heat equation.)
- Will Infotact give us blade geometry or sensor data, or should we generate our own and label it as synthetic?
- Can we use a simplified rod, plate and extruded airfoil instead of a real blade CAD?

## 6. Next steps

- Day 2: write up the domain bounds, units and geometry notes, and start finding material properties with citations.
- Day 3: open a pull request proposing the sourced values. I will not overwrite the shared file until Babur and Pavan have reviewed it.

Reference: Babur's repository, branch `module1/numerical-solver` (commits of 5 Dec 2026). I cloned it, ran `python -m pytest -q` (8 passed) and ran the solver with the default settings.

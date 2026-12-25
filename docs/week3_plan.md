# Week 3 plan (Days 15–21, 25–31 Dec 2026)

Proposed by Pavan on 25 Dec. Nothing here is agreed until the team confirms it. It will change with the mentor's
answers.

## Goal

Run the PINN in reverse: estimate α from mock sensor readings on the plate. Show the readings and the result in the
dashboard. Keep `main` in step with the branches.

## Days

| Day | Ritika | Babur | Pavan | Shankar |
| --- | --- | --- | --- | --- |
| 15 (25 Dec) | sensor layout and its check | readings generator | inverse code, this plan | merge #2, sync script, sensor markers on the plate view |
| 16 | — | readings check on the team layout; API endpoint for readings | storing inverse results | integration pull request #3 (Days 12–15 into `main`) |
| 17–19 | k(T) follow-up, if the mentor wants it | — | — | dashboard: readings against the reference |
| 21 | Week 3 summary (all) | | | |

The cells marked — are open; we fill them in as things come up.

## Training (the team's runs, on our own machines)

- the plate comparison, following `docs/training_runbook.md`
- the inverse runs, in the order in `docs/inverse_problem.md`: no noise, then σ = 1 K, then a second seed
- the blade PINN, which is still due from Week 2

## Waiting on the mentor

- constant properties, or k(T)?
- convective boundary conditions on the blade, and values for them
- whether the heated leading-edge strip (0.1 × chord) is acceptable for the demo

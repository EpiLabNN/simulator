# Simulator: Jaden's starting point

**Coordinator: Jaden Bongco.** This folder defines how synthetic epidemics evolve.
The simulator already works; your next job is to review the assumptions, verify
the behavior, and explain the simulation clearly enough for the final report.
All teammates can contribute here; Jaden coordinates changes and handoffs.

## What is in this folder

| File or interface | What it does |
| --- | --- |
| `sir.py` | Stochastic simulation and deterministic expected-flow calculation |
| `SIRConfig` | Population, initial conditions, gamma, days, reporting probability |
| `simulate_sir(beta, config, rng)` | Returns a `SIRTrajectory` for one outbreak |
| `expected_reports(beta, config)` | Returns daily expected reports for the baseline |
| `__init__.py` | Exposes the public simulator interfaces |

Trajectories contain S/I/R arrays of length `days + 1`, including day zero.
`new_infections`, `recoveries`, and `reported_cases` each have length `days`.
The model input is **21 daily reported new infections**, rather than the number
of people currently infected.

## What Jaden should do next

- [ ] Review the SIR equations and simultaneous daily updates. New infections and
  recoveries must both use the state at the start of that day.
- [ ] Confirm the starter population, initial conditions, and fixed gamma with
  Hassan and Kaining; record the agreed settings in the project plan/configuration.
- [ ] Check outbreaks across low, medium, and high beta, including early extinction.
  Keep low-case and all-zero observations as valid simulation outcomes.
- [ ] Verify population conservation, nonnegative compartments, reports no greater
  than new infections, and reproducibility with an explicitly seeded RNG.
- [ ] Review `expected_reports` with Kaining. It must use the same daily hazards
  and reporting assumptions; it is a mean-field approximation to stochastic behavior.
- [ ] Give Nicolas sample trajectories and explain the expected patterns for figures.
- [ ] Write the simulation-method paragraph and limitations for the final report.

Do not change the 21-day input format or simulation defaults without telling the
data, neural-network, and baseline coordinators. The experiment runner reads
[configs/default.json](../configs/default.json); `SIRConfig()` also has Python defaults
that should stay consistent with the agreed assumptions.

## Inputs, outputs, and handoffs

Inputs are a known beta, a shared `SIRConfig`, and an optional NumPy random generator.
Pass `np.random.default_rng(seed)` when reproducibility matters; leaving out `rng`
creates an unseeded generator.

Give [Hassan in data](../data/README.md) reproducible trajectories and the exact
observation definition. Give [Kaining in baseline](../baseline/README.md) the
deterministic expected reports and all fixed parameters. Coordinate any change to
these interfaces before updating them.

Your deliverable is reviewed simulation code, passing invariant checks, documented
assumptions, and examples that explain low-case and growing outbreaks.

## Run and check

Keep the component repositories together as sibling folders under EpiLab. Run these
commands from the **EpiLab root**, after the [shared setup](../README.md#quick-start):

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -p test_pipeline.py -k SimulationTests -v
.\venv\Scripts\python.exe -m data.generate_epilab_dataset --num-outbreaks 100 --seed 3346 --output artifacts/simulator_check/dataset.csv
```

The second command exercises the simulator through the dataset generator and saves
the generated CSV plus its metadata. Use the [project plan](../docs/PROJECT_PLAN.md)
to record decisions and outstanding work. Commit simulator changes in this folder's
repository; root configuration and shared tests must be shared separately.

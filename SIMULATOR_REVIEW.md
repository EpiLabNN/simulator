# SIR simulator review for Alan and Nicolas

The supplied simulator matches the model described in Alan’s handoff. It simulates 21 days in a population of 100,000, starting with 99,990 susceptible, 10 infected and 0 recovered. Each day uses the starting counts to draw infections with probability 1 − exp(−βI/N) per susceptible person and recoveries with probability 1 − exp(−0.1), about 9.52% per infected person. Both counts are drawn before the groups update. Each new infection has an independent 70% chance of being reported that day.

The simulator passed 1,600 seeded checks covering population conservation, repeatability, zero new infections at β = 0, and reports bounded by new infections. The supplied implementation needs no correction for these checks.

**Alan’s confirmation run.** The report and work log in the neural-network archive at commit `0aabb21` record matching SIR settings, confirmation seeds 4346, 4347 and 4348, and 12 passing shared tests. Alan describes a paired 50% condition with both estimators still calibrated to 70%. My 1,600 simulator checks above are separate from the shared tests Alan reports.

**Pending independent verification.** Ask Alan for the root `run_experiment.py`, `configs/alan_candidate.json`, `artifacts/alan_candidate_final/run_settings.json`, `tests/test_pipeline.py` and the simulator revision or copy used for confirmation. Compare the requested and saved settings with the reviewed simulator. Check that the runner retains each existing held-out report independently with probability 5/7, since 0.70 × (5/7) = 0.50. The outbreak IDs and β labels should match across conditions, with the same fitted network and a baseline set to 70%. Run the shared simulator tests, then record the result here. If a correction changes the simulated observations or the comparison, document it before the team decides on a new evaluation.

**Limitations for Nicolas.** People mix uniformly, rates stay fixed within each outbreak, and reports arrive the same day. A short series with few or zero reports can fit several β values. The baseline’s smooth curve approximates an average outbreak.

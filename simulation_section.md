# SIR simulation

## Methods

We simulated 21 days for each outbreak in a population of 100,000. On day zero, 99,990 people were susceptible, 10 were infected, and nobody had recovered. For each outbreak, the dataset generator drew a transmission rate (β) uniformly from the range $0.08 \leq \beta < 0.45$ per day. That rate stayed fixed for the 21 days. We also fixed the recovery rate (γ) at 0.1 per day.

At the start of each day, we used the current number of infected people, $I$, and the population, $N$, to calculate the chance that a susceptible person would become infected, $1-e^{-\beta I/N}$. Each person already infected had a recovery probability of $1-e^{-0.1}$, about 9.52%. We used binomial draws to count new infections and recoveries, then updated all three groups together. This means that someone infected today could first recover tomorrow.

Each new infection had an independent 70% chance of being reported that day. The 21 daily report counts formed the model input. The known β was the target. For example, one simulation started with 10 infected people, gained 4 new infections and had 1 recovery on day one. That left 13 people infected at the end of the day. Two of the 4 new infections were reported, so the first model input was **2**. The 10 people already infected at the start contributed no day-one reports.

The classical baseline used the same infection, recovery and reporting rules. For each candidate β, it replaced the random draws with their expected counts and compared the resulting 21 reports with the observations. This smooth curve approximates an average outbreak. Random differences early in an outbreak also change how many people can become infected later.

## Verification results

The simulator passed 1,600 combinations of β, reporting probability and random seed, plus a check starting with zero infected people. The checks verified that the population stayed at 100,000, all counts stayed nonnegative, reports never exceeded new infections, and rerunning a seed reproduced every daily count. We also checked the daily changes in each group. At 0% reporting, all reports were zero. At 100%, every new infection appeared in the reports.

The following examples use the starter 70% reporting setting. We selected seed 545 to illustrate an outbreak that died out. All three β values fall inside the dataset's sampling range.

| β per day | Seed | Total new infections | Total reports | Infected at end of day 21 |
| --- | --- | --- | --- | --- |
| 0.09 | 545 | 1 | 0 | 0 |
| 0.25 | 42 | 375 | 269 | 244 |
| 0.42 | 42 | 6,267 | 4,413 | 4,834 |

![Daily new infections, reported cases and expected reports for each example](sample_trajectories.png)

**Figure.** Bars show new infections, dots show the cases reported, and the dashed curve shows expected reports at the known β. Each panel uses its own vertical scale. At β = 0.09, the only new infection occurred on day 2 and went unreported. By the end of day 17, nobody was infected. At β = 0.42, daily reports reached 1,054 by day 21.

In a separate run, the team's dataset generator produced 5,000 outbreaks using seed 3346. Saving and reloading preserved all 21 daily counts, β labels, outbreak IDs and splits. There were 3,500 training, 750 validation and 750 test outbreaks. Across the full dataset, **557 outbreaks had at most 20 total reports**, including **1 with zero reports**. All were retained. As a check of the baseline interface, fitting the smooth curves recovered their three input β values to within 0.000001 per day. Fitting the all-zero observation returned the lower bound of 0.08.

## Limitations

People mix uniformly in this model. The population stays fixed, recovered people stay immune, and transmission and reporting stay constant within an outbreak. Real case counts can also be delayed. A short series with few reports gives little information about β. In the zero-report example, the estimator could see neither the initial 10 infections nor the one later infection. For the group's planned sensitivity check, each existing report from the same held-out outbreaks is kept with probability $0.50/0.70$. This gives each new infection a 50% chance of being observed while the network and baseline keep their original 70% calibration.

## Reproducing these results

From the EpiLabNN root, with the component folders side by side, run the following command. It checks the simulator, dataset and baseline and regenerates the example CSV and figure beside the script.

```bash
python -m simulator.check_simulator --project --figure
```

To keep a copy of the full dataset and its configuration for comparison with the team's run, use the project generator.

```bash
python -m data.generate_epilab_dataset --num-outbreaks 5000 --seed 3346 --output artifacts/simulator_check/dataset.csv
```

This verification used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. The run used the supplied Python defaults. The final report should name the settings and seeds the team actually used.

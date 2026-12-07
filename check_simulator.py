import argparse
import csv
from dataclasses import asdict, fields
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

if __package__:
    from .sir import SIRConfig, SIRTrajectory, expected_reports, simulate_sir
else:
    from sir import SIRConfig, SIRTrajectory, expected_reports, simulate_sir


EXAMPLES = [(0.09, 545), (0.25, 42), (0.42, 42)]


def outbreak(beta, config, seed):
    return simulate_sir(beta, config, np.random.default_rng(seed))


def check(beta, config, seed):
    path = outbreak(beta, config, seed)
    repeat = outbreak(beta, config, seed)
    for field in fields(SIRTrajectory):
        values = getattr(path, field.name)
        assert np.issubdtype(values.dtype, np.integer)
        assert np.all(values >= 0)
        np.testing.assert_array_equal(values, getattr(repeat, field.name))

    s, i, r = path.susceptible, path.infected, path.recovered
    assert len(s) == len(i) == len(r) == config.days + 1
    assert len(path.new_infections) == len(path.recoveries) == len(path.reported_cases) == config.days
    assert s[0] == config.population - config.initial_infected - config.initial_recovered
    assert i[0] == config.initial_infected and r[0] == config.initial_recovered
    assert np.all(s + i + r == config.population)
    assert np.all(path.new_infections <= s[:-1])
    assert np.all(path.recoveries <= i[:-1])
    assert np.all(path.reported_cases <= path.new_infections)
    np.testing.assert_array_equal(np.diff(s), -path.new_infections)
    np.testing.assert_array_equal(np.diff(i), path.new_infections - path.recoveries)
    np.testing.assert_array_equal(np.diff(r), path.recoveries)

    if config.reporting_probability == 0:
        assert not path.reported_cases.any()
    if config.reporting_probability == 1:
        np.testing.assert_array_equal(path.reported_cases, path.new_infections)
    if beta == 0 or config.initial_infected == 0:
        assert not path.new_infections.any()


def check_expected_curve(beta, config):
    susceptible = config.population - config.initial_infected - config.initial_recovered
    infected = config.initial_infected
    daily_reports = []
    for _ in range(config.days):
        new = susceptible * (1 - np.exp(-beta * infected / config.population))
        recovered = infected * (1 - np.exp(-config.gamma))
        daily_reports.append(new * config.reporting_probability)
        susceptible -= new
        infected += new - recovered
    np.testing.assert_allclose(expected_reports(beta, config), daily_reports)


def check_project(config):
    if not __package__:
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from baseline import SIRFitter
    from data import generate_dataset, load_dataset, save_dataset

    dataset = generate_dataset(n_outbreaks=5000, seed=3346, config=config)
    with TemporaryDirectory() as folder:
        csv_path = save_dataset(dataset, Path(folder) / "outbreaks.csv")
        saved = load_dataset(csv_path)
    for column in ("counts", "beta", "split", "outbreak_id"):
        np.testing.assert_array_equal(getattr(saved, column), getattr(dataset, column))
    assert saved.metadata == dataset.metadata
    assert saved.metadata["sir_config"] == asdict(config)
    assert saved.metadata["observation"] == "reported_new_infections"
    assert saved.counts.shape == (5000, 21)
    for name, size in [("train", 3500), ("validation", 750), ("test", 750)]:
        assert np.count_nonzero(saved.split == name) == size

    rng = np.random.default_rng(3346)
    labels = rng.uniform(0.08, 0.45, size=5000)
    np.testing.assert_array_equal(saved.beta, labels)
    first = simulate_sir(labels[0], config, rng)
    np.testing.assert_array_equal(saved.counts[0], first.reported_cases)

    fitter = SIRFitter(config)
    for beta, _ in EXAMPLES:
        estimate = fitter.fit_one(expected_reports(beta, config))
        np.testing.assert_allclose(estimate, beta, rtol=0, atol=1e-6)
    zero_counts = np.zeros(config.days, dtype=int)
    np.testing.assert_allclose(fitter.fit_one(zero_counts), 0.08)

    totals = saved.counts.sum(axis=1)
    print(f"5,000 outbreaks: {np.count_nonzero(totals <= 20)} with at most 20 reports, "
          f"{np.count_nonzero(totals == 0)} with zero reports.")
    print("Dataset round trip, split sizes, first outbreak and baseline checks passed.")


def write_examples(examples, file_path):
    with file_path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["beta", "seed", "day", "S_end", "I_end", "R_end",
                         "new_infections", "recoveries", "reported_cases", "expected_reports"])
        for beta, seed, path, curve in examples:
            for index, reported in enumerate(path.reported_cases):
                day = index + 1
                writer.writerow([beta, seed, day, path.susceptible[day], path.infected[day],
                                 path.recovered[day], path.new_infections[index],
                                 path.recoveries[index], reported, curve[index]])


def draw_examples(examples, file_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator, StrMethodFormatter

    fig, axes = plt.subplots(1, 3, figsize=(11.4, 4.45), sharex=True)
    for ax, (beta, _, path, curve) in zip(axes, examples):
        days = np.arange(1, len(curve) + 1)
        bars = ax.bar(days, path.new_infections, color="#becbd4", width=0.75,
                      label="New infections")
        reports, = ax.plot(days, path.reported_cases, "o-", color="#125775",
                           markersize=3.6, linewidth=1.6, label="Reported cases")
        mean, = ax.plot(days, curve, "--", color="#a34223", linewidth=2.0,
                        label="Expected reports")
        ax.set_title(f"β = {beta:.2f} per day", loc="left", fontsize=13)
        ax.set_xticks([1, 5, 10, 15, 21])
        ax.set_xlim(0.4, 21.6)
        ax.set_ylim(0, max(path.new_infections.max(), curve.max(), 1) * 1.12)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.grid(axis="y", alpha=0.25)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        reports.set_clip_on(False)
    axes[0].set_ylabel("Cases per day")
    fig.suptitle("Daily cases in three simulated outbreaks", x=0.065, ha="left",
                 fontsize=18, fontweight="bold")
    fig.legend([bars, reports, mean], ["New infections", "Reported cases", "Expected reports"],
               loc="upper left", bbox_to_anchor=(0.058, 0.895), ncol=3, frameon=False)
    fig.text(0.985, 0.85, "Each panel uses its own vertical scale.", ha="right",
             va="center", fontsize=9, color="#42515b")
    fig.supxlabel("Day of outbreak", y=0.06, fontsize=11)
    fig.subplots_adjust(left=0.065, right=0.985, bottom=0.21, top=0.68, wspace=0.30)
    fig.savefig(file_path, dpi=200, facecolor="white")
    plt.close(fig)


def main(project=False, figure=False):
    config = SIRConfig()
    for probability in (0, 0.5, 0.7, 1):
        settings = SIRConfig(reporting_probability=probability)
        for beta in (0, 0.09, 0.25, 0.42):
            for seed in range(100):
                check(beta, settings, seed)
            check_expected_curve(beta, settings)
    check(0.25, SIRConfig(initial_infected=0), 42)
    print("1,600 seeded simulator checks and the zero-infected check passed.")
    if project:
        check_project(config)

    examples = []
    for beta, seed in EXAMPLES:
        path = outbreak(beta, config, seed)
        examples.append((beta, seed, path, expected_reports(beta, config)))
        print(f"β={beta:.2f}, seed={seed}: {path.new_infections.sum()} infections, "
              f"{path.reported_cases.sum()} reports, {path.infected[-1]} infected on day 21.")
    folder = Path(__file__).resolve().parent
    write_examples(examples, folder / "sample_trajectories.csv")
    if figure:
        draw_examples(examples, folder / "sample_trajectories.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", action="store_true", help="Also check the data and baseline packages.")
    parser.add_argument("--figure", action="store_true", help="Also draw the examples with Matplotlib.")
    args = parser.parse_args()
    main(project=args.project, figure=args.figure)

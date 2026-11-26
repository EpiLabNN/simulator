"""Discrete-day SIR simulation with independently reported new infections."""

from dataclasses import dataclass
from numbers import Integral

import numpy as np


@dataclass(frozen=True)
class SIRConfig:
    """Shared assumptions for synthetic outbreaks and the fitting baseline."""

    population: int = 100_000
    initial_infected: int = 10
    initial_recovered: int = 0
    gamma: float = 0.1
    days: int = 21
    reporting_probability: float = 0.7

    def __post_init__(self) -> None:
        for name in ("population", "initial_infected", "initial_recovered", "days"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, Integral):
                raise ValueError(f"{name} must be an integer")
        if self.population <= 0 or self.days <= 0:
            raise ValueError("population and days must be positive")
        if self.initial_infected < 0 or self.initial_recovered < 0:
            raise ValueError("initial compartment counts cannot be negative")
        if self.initial_infected + self.initial_recovered > self.population:
            raise ValueError("initial infected and recovered exceed the population")
        if not np.isfinite(self.gamma) or self.gamma < 0:
            raise ValueError("gamma must be finite and nonnegative")
        if not np.isfinite(self.reporting_probability) or not 0 <= self.reporting_probability <= 1:
            raise ValueError("reporting_probability must lie between 0 and 1")


@dataclass(frozen=True)
class SIRTrajectory:
    """Compartments include day zero; event arrays contain one value per day."""

    susceptible: np.ndarray
    infected: np.ndarray
    recovered: np.ndarray
    new_infections: np.ndarray
    recoveries: np.ndarray
    reported_cases: np.ndarray


def _validate_beta(beta: float) -> None:
    if not np.isfinite(beta) or beta < 0:
        raise ValueError("beta must be finite and nonnegative")


def simulate_sir(
    beta: float,
    config: SIRConfig = SIRConfig(),
    rng: np.random.Generator | None = None,
) -> SIRTrajectory:
    """Draw daily infections and recoveries from the state at that day's start.

    New infections have probability ``1-exp(-beta*I/N)`` and recoveries have
    probability ``1-exp(-gamma)``. Only new infections, not active infections,
    are thinned by the reporting probability.
    """
    _validate_beta(beta)
    rng = np.random.default_rng() if rng is None else rng
    susceptible = np.empty(config.days + 1, dtype=np.int64)
    infected = np.empty_like(susceptible)
    recovered = np.empty_like(susceptible)
    new_infections = np.empty(config.days, dtype=np.int64)
    recoveries = np.empty_like(new_infections)
    reported_cases = np.empty_like(new_infections)
    susceptible[0] = config.population - config.initial_infected - config.initial_recovered
    infected[0] = config.initial_infected
    recovered[0] = config.initial_recovered
    recovery_probability = -np.expm1(-config.gamma)
    for day in range(config.days):
        infection_probability = -np.expm1(-beta * infected[day] / config.population)
        new_infections[day] = rng.binomial(susceptible[day], infection_probability)
        recoveries[day] = rng.binomial(infected[day], recovery_probability)
        reported_cases[day] = rng.binomial(new_infections[day], config.reporting_probability)
        susceptible[day + 1] = susceptible[day] - new_infections[day]
        infected[day + 1] = infected[day] + new_infections[day] - recoveries[day]
        recovered[day + 1] = recovered[day] + recoveries[day]
    return SIRTrajectory(susceptible, infected, recovered, new_infections, recoveries, reported_cases)


def expected_reports(beta: float, config: SIRConfig = SIRConfig()) -> np.ndarray:
    """Return the mean-field daily reported incidence for least-squares fitting.

    This deterministic recursion substitutes expected flows into the same
    discrete hazards. It approximates a stochastic outbreak's mean trajectory.
    """
    _validate_beta(beta)
    susceptible = float(config.population - config.initial_infected - config.initial_recovered)
    infected = float(config.initial_infected)
    reports = np.empty(config.days, dtype=float)
    recovery_probability = -np.expm1(-config.gamma)
    for day in range(config.days):
        infections = susceptible * -np.expm1(-beta * infected / config.population)
        recoveries = infected * recovery_probability
        reports[day] = infections * config.reporting_probability
        susceptible -= infections
        infected += infections - recoveries
    return reports

"""Synthetic epidemic simulation."""

from .sir import SIRConfig, SIRTrajectory, expected_reports, simulate_sir

__all__ = ["SIRConfig", "SIRTrajectory", "expected_reports", "simulate_sir"]

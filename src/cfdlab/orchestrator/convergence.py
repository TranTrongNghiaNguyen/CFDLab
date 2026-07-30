"""Convergence checks: iterative residuals and grid (mesh) convergence.

Two questions every CFD study must answer:

* Did the solver converge? :func:`residual_converged` inspects a residual
  history and reports whether it fell below a tolerance and stopped changing.
* Is the mesh fine enough? :func:`grid_convergence` applies the Richardson
  extrapolation and Grid Convergence Index (GCI) procedure to three
  systematically refined grids, following Roache's standard method.

This module analyzes numbers only; it runs no solver and owns no mesher.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import log


class ConvergenceError(ValueError):
    """Raised when a convergence analysis has invalid inputs."""


@dataclass(frozen=True, slots=True)
class ResidualReport:
    """Verdict on an iterative residual history."""

    converged: bool
    final_residual: float
    iterations: int
    reason: str


def residual_converged(history: Sequence[float], tolerance: float = 1e-6, plateau_window: int = 5, plateau_rtol: float = 1e-3) -> ResidualReport:
    """Decide whether a residual history indicates convergence.

    Convergence requires the final residual to be at or below ``tolerance``.
    A stalled solve is also flagged: if the last ``plateau_window`` residuals
    vary by less than ``plateau_rtol`` relative to their mean while still above
    tolerance, the run has plateaued and is reported as not converged.
    """

    if not history:
        raise ConvergenceError("Residual history is empty.")
    if tolerance <= 0:
        raise ConvergenceError("Tolerance must be positive.")
    final = float(history[-1])
    iterations = len(history)
    if final <= tolerance:
        return ResidualReport(True, final, iterations, f"final residual {final:.3e} <= tol {tolerance:.3e}")
    if iterations >= plateau_window:
        window = [float(value) for value in history[-plateau_window:]]
        mean = sum(window) / len(window)
        spread = max(window) - min(window)
        if mean != 0 and spread / abs(mean) < plateau_rtol:
            return ResidualReport(False, final, iterations, f"plateaued above tol: last {plateau_window} within {plateau_rtol:.1e}")
    return ResidualReport(False, final, iterations, f"final residual {final:.3e} > tol {tolerance:.3e}")


@dataclass(frozen=True, slots=True)
class GridConvergenceReport:
    """Result of a three-grid Richardson / GCI study."""

    observed_order: float
    extrapolated_value: float
    gci_fine: float
    gci_medium: float
    asymptotic_ratio: float

    @property
    def in_asymptotic_range(self) -> bool:
        """True when the GCI ratio is near 1, i.e. grids are in the asymptotic range."""

        return abs(self.asymptotic_ratio - 1.0) < 0.1


def grid_convergence(
    fine: float,
    medium: float,
    coarse: float,
    refinement_ratio: float,
    safety_factor: float = 1.25,
) -> GridConvergenceReport:
    """Richardson extrapolation and GCI for three grids with constant ratio.

    ``fine``/``medium``/``coarse`` are the same scalar quantity (e.g. CL) on
    grids refined by ``refinement_ratio`` r (>1) each step. Returns the observed
    order of accuracy p, the extrapolated (zero-grid) value, and the fine/medium
    Grid Convergence Indices as fractions (multiply by 100 for percent).
    """

    if refinement_ratio <= 1.0:
        raise ConvergenceError("Refinement ratio must be greater than 1.")
    if safety_factor <= 0:
        raise ConvergenceError("Safety factor must be positive.")
    eps_medium_fine = medium - fine
    eps_coarse_medium = coarse - medium
    if eps_medium_fine == 0:
        raise ConvergenceError("Fine and medium grids give identical values; order is undefined.")
    ratio = eps_coarse_medium / eps_medium_fine
    if ratio <= 0:
        raise ConvergenceError("Non-monotonic convergence: cannot compute observed order.")
    observed_order = log(ratio) / log(refinement_ratio)
    denominator = refinement_ratio**observed_order - 1.0
    # Richardson extrapolation toward zero grid spacing (Roache):
    #   f_exact = f_fine + (f_fine - f_medium) / (r^p - 1)
    extrapolated = fine - eps_medium_fine / denominator

    rel_fine = abs(eps_medium_fine / fine) if fine != 0 else abs(eps_medium_fine)
    rel_medium = abs(eps_coarse_medium / medium) if medium != 0 else abs(eps_coarse_medium)
    gci_fine = safety_factor * rel_fine / denominator
    gci_medium = safety_factor * rel_medium / denominator
    asymptotic_ratio = gci_medium / (refinement_ratio**observed_order * gci_fine) if gci_fine != 0 else float("inf")
    return GridConvergenceReport(observed_order, extrapolated, gci_fine, gci_medium, asymptotic_ratio)
